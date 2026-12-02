"""
Non-destructive management command to assign ONLY DSA (SUB003) to all existing
InSync users (students and professors) and unlink non-DSA batch/subject mappings
from users WITHOUT deleting any SubjectMaster, ModuleMaster, TopicMaster,
Assignment, SummaryNotes, RawMaterial, TutorialVideo, Batch, or assessment rows
from the database.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from voice_tutor.models import (
    Assignment,
    Batch,
    ProfessorAllocation,
    SubjectMaster,
    UserProfile,
)


def snapshot_current_mappings():
    """Capture a reversible JSON snapshot of current user, batch, and allocation mappings."""
    return {
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "batches": [
            {
                "id": b.id,
                "code": b.code,
                "name": b.name,
                "course_id": b.course_id,
                "session_id": b.session_id,
                "student_emails": list(b.students.values_list("email", flat=True)),
            }
            for b in Batch.objects.all().order_by("id")
        ],
        "professor_allocations": [
            {
                "id": a.id,
                "batch_code": a.batch.code,
                "subject_code": a.subject.code,
                "professor_email": a.professor.email,
                "assignment_codes": list(a.assignments.values_list("code", flat=True)),
            }
            for a in ProfessorAllocation.objects.select_related("batch", "subject", "professor").order_by("id")
        ],
        "user_preferred_subjects": [
            {
                "id": u.id,
                "email": u.email,
                "role": u.role.role_code,
                "preferred_subject_codes": list(u.preferred_subjects.values_list("code", flat=True)),
            }
            for u in UserProfile.objects.select_related("role").order_by("id")
        ],
    }


def assign_dsa_only_non_destructive(subject_code="SUB003", batch_code="C103", dry_run=False):
    """
    Assign all existing users strictly to the target DSA subject & batch without
    deleting any topics, subjects, assignments, notes, batches, or review rows.
    """
    dsa_subject = SubjectMaster.objects.filter(code=subject_code).first()
    if not dsa_subject:
        raise CommandError(f"Subject '{subject_code}' not found.")

    dsa_batch = Batch.objects.filter(code=batch_code).first()
    if not dsa_batch:
        raise CommandError(f"Batch '{batch_code}' not found.")

    students = list(UserProfile.objects.filter(role__role_code="student").order_by("id"))
    professors = list(UserProfile.objects.filter(role__role_code="professor").order_by("id"))
    other_batches = list(Batch.objects.exclude(id=dsa_batch.id).order_by("id"))

    dsa_allocs_on_other_batches = list(
        ProfessorAllocation.objects.filter(subject=dsa_subject)
        .exclude(batch=dsa_batch)
        .select_related("batch", "professor")
    )

    summary = {
        "subject": f"{dsa_subject.code} ({dsa_subject.name})",
        "dsa_topic_count": dsa_subject.topics.count(),
        "batch": f"{dsa_batch.code} ({dsa_batch.name})",
        "students_updated": len(students),
        "professors_updated": len(professors),
        "other_batches_unlinked": [b.code for b in other_batches],
        "allocations_moved_to_dsa_batch": 0,
        "assignments_repointed": 0,
        "professor_allocations_created": 0,
        "rows_deleted": 0,
        "dry_run": dry_run,
    }

    if dry_run:
        for alloc in dsa_allocs_on_other_batches:
            existing_target = ProfessorAllocation.objects.filter(
                batch=dsa_batch, subject=dsa_subject, professor=alloc.professor
            ).first()
            if existing_target:
                summary["assignments_repointed"] += alloc.assignments.count()
            else:
                summary["allocations_moved_to_dsa_batch"] += 1
        for prof in professors:
            exists_on_target = ProfessorAllocation.objects.filter(
                batch=dsa_batch, subject=dsa_subject, professor=prof
            ).exists()
            will_move = any(a.professor_id == prof.id for a in dsa_allocs_on_other_batches)
            if not exists_on_target and not will_move:
                summary["professor_allocations_created"] += 1
        return summary

    with transaction.atomic():
        # 1. Align DSA batch metadata with DSA subject's course/session
        updated_fields = []
        if dsa_subject.course_id and dsa_batch.course_id != dsa_subject.course_id:
            dsa_batch.course_id = dsa_subject.course_id
            updated_fields.append("course")
        if dsa_subject.session_id and dsa_batch.session_id != dsa_subject.session_id:
            dsa_batch.session_id = dsa_subject.session_id
            updated_fields.append("session")
        if updated_fields:
            dsa_batch.save(update_fields=updated_fields)

        # 2. Move existing DSA ProfessorAllocations onto dsa_batch (preserving all DSA assignments)
        for alloc in dsa_allocs_on_other_batches:
            existing_target = ProfessorAllocation.objects.filter(
                batch=dsa_batch, subject=dsa_subject, professor=alloc.professor
            ).first()
            if existing_target:
                moved = Assignment.objects.filter(professor_allocation=alloc).update(
                    professor_allocation=existing_target
                )
                summary["assignments_repointed"] += moved
            else:
                alloc.batch = dsa_batch
                alloc.save(update_fields=["batch", "updated_at"])
                summary["allocations_moved_to_dsa_batch"] += 1

        # 3. Ensure all professors have a DSA allocation on dsa_batch & preferred_subjects = [SUB003]
        for prof in professors:
            _, created = ProfessorAllocation.objects.get_or_create(
                batch=dsa_batch,
                subject=dsa_subject,
                professor=prof,
            )
            if created:
                summary["professor_allocations_created"] += 1
            prof.preferred_subjects.set([dsa_subject])

        # 4. Assign all students strictly to dsa_batch and preferred_subjects = [SUB003]
        dsa_batch.students.set(students)
        for other_batch in other_batches:
            other_batch.students.clear()
        for student in students:
            student.preferred_subjects.set([dsa_subject])

    return summary


class Command(BaseCommand):
    help = (
        "Non-destructively assign only DSA (SUB003) to all existing users and unlink "
        "non-DSA batches/subjects from users without deleting any database rows."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--subject-code",
            default="SUB003",
            help="Subject code to assign (default: SUB003).",
        )
        parser.add_argument(
            "--batch-code",
            default="C103",
            help="Batch code to keep all students enrolled in (default: C103).",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview changes without writing to the database.",
        )
        parser.add_argument(
            "--backup-path",
            default="",
            help="Optional file path to save a JSON snapshot of mappings before applying changes.",
        )

    def handle(self, *args, **options):
        subject_code = options["subject_code"]
        batch_code = options["batch_code"]
        dry_run = options["dry_run"]
        backup_path = (options["backup_path"] or "").strip()

        if backup_path and not dry_run:
            snap = snapshot_current_mappings()
            out = Path(backup_path)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(snap, indent=2), encoding="utf-8")
            self.stdout.write(self.style.NOTICE(f"Saved mapping snapshot to {out}"))

        result = assign_dsa_only_non_destructive(
            subject_code=subject_code,
            batch_code=batch_code,
            dry_run=dry_run,
        )

        prefix = "[DRY-RUN] " if dry_run else ""
        self.stdout.write(self.style.SUCCESS(f"{prefix}DSA-only assignment complete:"))
        for k, v in result.items():
            self.stdout.write(f"  - {k}: {v}")
