"""
Load / refresh DASCAIN Insight articles from content/insights_full.md (PDF export).
Creates rows if missing; updates rich-text and metadata for all four slugs.
"""
from django.core.management.base import BaseCommand

from dascain_site.insight_md_loader import load_articles_from_markdown
from dascain_site.models import DascainInsightPost


class Command(BaseCommand):
    help = 'Populate Insight Posts from PDF markdown (insights_full.md).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Parse only; do not write to the database.',
        )

    def handle(self, *args, **options):
        articles = load_articles_from_markdown()
        if len(articles) != 4:
            self.stderr.write(self.style.WARNING(f'Expected 4 articles, got {len(articles)}'))

        for data in articles:
            slug = data.pop('slug')
            key_takeaways = data.pop('key_takeaways', [])
            body_legacy = []  # clear placeholder paragraphs when HTML is set

            if options['dry_run']:
                self.stdout.write(f'[dry-run] {slug}: {data["title"][:60]}… ({len(data["body_html"])} chars html)')
                continue

            obj, created = DascainInsightPost.objects.update_or_create(
                slug=slug,
                defaults={
                    **data,
                    'key_takeaways': key_takeaways,
                    'body': body_legacy,
                    'is_published': True,
                },
            )
            verb = 'Created' if created else 'Updated'
            self.stdout.write(self.style.SUCCESS(f'{verb} {slug}'))

        if not options['dry_run']:
            self.stdout.write(self.style.SUCCESS('Insight PDF content load complete.'))