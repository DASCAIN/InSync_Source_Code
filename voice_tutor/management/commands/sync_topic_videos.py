"""Non-destructive management command to map local topicvideos/ files to TopicMaster rows."""

import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from services.video_storage_service import (
    CANONICAL_TOPIC_VIDEO_FILES,
    get_s3_client,
    normalize_video_title_key,
)
from voice_tutor.models import SubjectMaster, TopicMaster, TutorialVideo


def _unit_number(filename: str, default: int) -> int:
    match = re.match(r"Unit\s+(\d+)", filename, flags=re.IGNORECASE)
    return int(match.group(1)) if match else default


def _display_title(filename: str) -> str:
    stem = Path(filename).stem
    return re.sub(r"^Unit\s+\d+\s*-\s*", "", stem, flags=re.IGNORECASE).strip() or stem


def _list_s3_video_keys(prefix: str):
    bucket = (getattr(settings, "AWS_STORAGE_BUCKET_NAME", "") or "").strip()
    if not bucket:
        raise CommandError("AWS_STORAGE_BUCKET_NAME is not configured.")
    client = get_s3_client()
    paginator = client.get_paginator("list_objects_v2")
    list_prefix = f"{prefix.strip('/')}/" if prefix.strip("/") else ""
    allowed_exts = {".mp4", ".webm", ".mov", ".m4v"}
    keys = []
    for page in paginator.paginate(Bucket=bucket, Prefix=list_prefix):
        for obj in page.get("Contents", []):
            key = obj.get("Key", "")
            if key and not key.endswith("/") and Path(key).suffix.lower() in allowed_exts:
                keys.append(key)
    return sorted(keys)


class Command(BaseCommand):
    help = "Map local topicvideos/ or S3 bucket video files to TopicMaster rows in TutorialVideo."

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
            "--from-s3",
            action="store_true",
            help="List video objects directly from AWS_STORAGE_BUCKET_NAME/<prefix>/ and set storage_backend='s3'.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview matched topics without writing to PostgreSQL.",
        )

    def handle(self, *args, **options):
        subject_code = options["subject"].strip()
        prefix = options["prefix"].strip().strip("/")
        from_s3 = bool(options["from_s3"])
        dry_run = bool(options["dry_run"])

        subject = SubjectMaster.objects.filter(code=subject_code).first()
        if not subject:
            raise CommandError(f"Subject '{subject_code}' was not found.")

        if from_s3:
            s3_keys = _list_s3_video_keys(prefix)
            if not s3_keys:
                raise CommandError(f"No video files found in s3://{settings.AWS_STORAGE_BUCKET_NAME}/{prefix}/.")
            key_by_norm = {
                normalize_video_title_key(Path(key).stem): (key, Path(key).name)
                for key in s3_keys
            }
            storage_backend = "s3"
        else:
            local_dir = Path(settings.BASE_DIR) / "topicvideos"
            if local_dir.exists():
                video_files = sorted(path.name for path in local_dir.glob("Unit *.mp4"))
            else:
                video_files = list(CANONICAL_TOPIC_VIDEO_FILES)

            if not video_files:
                raise CommandError("No Unit *.mp4 video files found to map.")

            key_by_norm = {
                normalize_video_title_key(Path(filename).stem): (
                    f"{prefix}/{filename}" if prefix else filename,
                    filename,
                )
                for filename in video_files
            }
            storage_backend = "static"

        topics = list(TopicMaster.objects.filter(subject=subject).order_by("code"))
        matched = []
        unmatched = []
        for topic in topics:
            match = key_by_norm.get(normalize_video_title_key(topic.name))
            if match:
                src_path, filename = match
                matched.append((topic, src_path, filename))
            else:
                unmatched.append(topic)

        if not matched:
            raise CommandError(f"No topics under '{subject_code}' matched any video filename.")

        created_count = 0
        updated_count = 0

        if dry_run:
            for topic, src_path, _filename in matched:
                self.stdout.write(f"[DRY RUN] ({storage_backend}) {topic.code} ({topic.name}) -> {src_path}")
            if unmatched:
                self.stdout.write(
                    self.style.WARNING(
                        "Unmatched topics: " + ", ".join(f"{t.code}:{t.name}" for t in unmatched)
                    )
                )
            return

        with transaction.atomic():
            for idx, (topic, src_path, filename) in enumerate(matched, start=1):
                unit_num = _unit_number(filename, idx)
                code = f"VID_{subject.code}_{unit_num:02d}"
                _, created = TutorialVideo.objects.update_or_create(
                    topic=topic,
                    code=code,
                    defaults={
                        "title": f"{_display_title(filename)} Walkthrough",
                        "storage_backend": storage_backend,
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
