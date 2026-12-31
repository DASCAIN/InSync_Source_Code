"""
Copy DASCAIN legal page content into InSync legal pages (same slugs),
replacing DASCAIN branding with InSync in text fields.
"""
from html import escape

from django.core.management.base import BaseCommand

from dascain_site.cms import get_legal_page
from dascain_site.models import InsyncLegalPage

FOOTER_LABELS = {
    'privacy': 'Privacy',
    'cookies': 'Cookies',
    'terms': 'Terms',
}


def _replace_dascain_with_insync(text: str) -> str:
    if not text:
        return text
    pairs = (
        ('DASCAIN Pte. Ltd.', 'InSync'),
        ('DASCAIN PTE. LTD.', 'InSync'),
        ('DASCAIN Pte Ltd', 'InSync'),
        ('DASCAIN', 'InSync'),
        ('Dascain', 'InSync'),
        ('dascain', 'InSync'),
    )
    out = text
    for old, new in pairs:
        out = out.replace(old, new)
    return out


def _sections_to_html(sections: list) -> str:
    parts = []
    for sec in sections:
        heading = _replace_dascain_with_insync(sec.get('heading', ''))
        body = _replace_dascain_with_insync(sec.get('body', ''))
        if heading:
            parts.append(f'<h2>{escape(heading)}</h2>')
        if body:
            parts.append(f'<p>{escape(body)}</p>')
    return '\n'.join(parts)


def _copy_sections(sections: list) -> list:
    return [
        {
            'heading': _replace_dascain_with_insync(sec.get('heading', '')),
            'body': _replace_dascain_with_insync(sec.get('body', '')),
        }
        for sec in (sections or [])
    ]


class Command(BaseCommand):
    help = 'Sync InSync legal pages from DASCAIN legal pages (DASCAIN → InSync text).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Print changes only; do not write to the database.',
        )

    def handle(self, *args, **options):
        dry = options['dry_run']
        slugs = ['privacy', 'cookies', 'terms']
        updated = 0

        for slug in slugs:
            source = get_legal_page(slug)
            if not source:
                self.stderr.write(self.style.WARNING(f'No DASCAIN legal page for slug={slug}'))
                continue

            sections = _copy_sections(source.get('sections') or [])
            body_html = _sections_to_html(sections)
            title = _replace_dascain_with_insync(source.get('title') or slug.title())
            seo_title = _replace_dascain_with_insync(
                source.get('seo_title') or f'{title} | InSync'
            )
            meta_description = _replace_dascain_with_insync(source.get('description') or '')

            payload = {
                'title': title,
                'footer_label': FOOTER_LABELS.get(slug, title),
                'seo_title': seo_title,
                'meta_description': meta_description,
                'sections': sections,
                'body_html': body_html,
                'is_active': True,
                'show_in_footer': True,
            }
            if slug == 'privacy':
                payload['order'] = 1
            elif slug == 'cookies':
                payload['order'] = 2
            else:
                payload['order'] = 3

            if dry:
                self.stdout.write(f'[dry-run] {slug}: {title!r}, sections={len(sections)}, html={len(body_html)} chars')
                continue

            obj, created = InsyncLegalPage.objects.update_or_create(slug=slug, defaults=payload)
            verb = 'Created' if created else 'Updated'
            self.stdout.write(self.style.SUCCESS(f'{verb} InSync legal: {slug}'))
            updated += 1

        if not dry:
            self.stdout.write(self.style.SUCCESS(f'Done ({updated} pages synced).'))
        else:
            self.stdout.write('Dry run complete.')