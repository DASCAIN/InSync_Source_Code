from django.core.management.base import BaseCommand

from dascain_site.insync_legal_defaults import DEFAULT_INSYNC_LEGAL_PAGES
from dascain_site.models import InsyncLegalPage


class Command(BaseCommand):
    help = 'Seed InSync legal pages (idempotent — does not overwrite existing rows).'

    def handle(self, *args, **options):
        created = 0
        for item in DEFAULT_INSYNC_LEGAL_PAGES:
            slug = item['slug']
            defaults = {
                'title': item['title'],
                'footer_label': item['footer_label'],
                'seo_title': item.get('seo_title', ''),
                'meta_description': item.get('meta_description', ''),
                'body_html': item.get('body_html', ''),
                'sections': item.get('sections', []),
                'is_active': item.get('is_active', True),
                'show_in_footer': item.get('show_in_footer', True),
                'order': item.get('order', 0),
            }
            _, was_created = InsyncLegalPage.objects.get_or_create(slug=slug, defaults=defaults)
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f'InSync legal seed complete ({created} created).'))