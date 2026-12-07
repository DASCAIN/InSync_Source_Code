"""Non-destructive management command to map local topicvideos/ files to TopicMaster rows."""

import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from services.video_storage_service import (
    CANONICAL_TOPIC_VIDEO_FILES,
    normalize_video_title_key,
)
from voice_tutor.models import SubjectMaster, TopicMaster, TutorialVideo


def _unit_number(filename: str, default: int) -> int:
    match = re.match(r"Unit\s+(\d+)", filename, flags=re.IGNORECASE)
    return int(match.group(1)) if match else default


def _display_title(filename: str) -> str:
    stem = Path(filename).stem
    return re.sub(r"^Unit\s+\d+\s*-\s*", "", stem, flags=re.IGNORECASE).strip() or stem


class Command(BaseCommand):
    help = "Map local topicvideos/ Unit MP4 files to TopicMaster rows in TutorialVideo."

    def add_arguments(self, parser):
        parser.add_argument(
            "--subject",
            default="SUB003",
            help="Subject code whose topics should be matched (default: SUB003).",
        )
        parser.add_argument(
            "--prefix",
            default="topicvideos/SUB003",
            help="Source path prefix for mapped entries (default: topicvideos/SUB003).",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview matched topics without writing to PostgreSQL.",
        )

    def handle(self, *args, **options):
        subject_code = options["subject"].strip()
        prefix = options["prefix"].strip().strip("/")
        dry_run = bool(options["dry_run"])

        subject = SubjectMaster.objects.filter(code=subject_code).first()
        if not subject:
            raise CommandError(f"Subject '{subject_code}' was not found.")

        local_dir = Path(settings.BASE_DIR) / "topicvideos"
        if local_dir.exists():
            video_files = sorted(path.name for path in local_dir.glob("Unit *.mp4"))
        else:
            video_files = list(CANONICAL_TOPIC_VIDEO_FILES)

        if not video_files:
            raise CommandError("No Unit *.mp4 video files found to map.")

        file_by_key = {
            normalize_video_title_key(Path(filename).stem): filename
            for filename in video_files
        }

        topics = list(TopicMaster.objects.filter(subject=subject).order_by("code"))
        matched = []
        unmatched = []
        for topic in topics:
            filename = file_by_key.get(normalize_video_title_key(topic.name))
            if filename:
                matched.append((topic, filename))
            else:
                unmatched.append(topic)

        if not matched:
            raise CommandError(f"No topics under '{subject_code}' matched any video filename.")

        created_count = 0
        updated_count = 0

        if dry_run:
            for topic, filename in matched:
                src_path = f"{prefix}/{filename}" if prefix else filename
                self.stdout.write(f"[DRY RUN] {topic.code} ({topic.name}) -> {src_path}")
            if unmatched:
                self.stdout.write(
                    self.style.WARNING(
                        "Unmatched topics: " + ", ".join(f"{t.code}:{t.name}" for t in unmatched)
                    )
                )
            return

        with transaction.atomic():
            for idx, (topic, filename) in enumerate(matched, start=1):
                unit_num = _unit_number(filename, idx)
                src_path = f"{prefix}/{filename}" if prefix else filename
                code = f"VID_{subject.code}_{unit_num:02d}"
                _, created = TutorialVideo.objects.update_or_create(
                    topic=topic,
                    code=code,
                    defaults={
                        "title": f"{_display_title(filename)} Walkthrough",
                        "storage_backend": "static",
                        "src": src_path,
                        "order": unit_num,
                        "is_active": True,
                    },
                )
                if created:
                    created_count += 1
                else:
                    updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Synced {len(matched)} topic videos for {subject.code}: "
                f"{created_count} created, {updated_count} updated."
            )
        )
        if unmatched:
            self.stdout.write(
                self.style.WARNING(
                    "Unmatched topics: " + ", ".join(f"{t.code}:{t.name}" for t in unmatched)
                )
            )
