"""Load InSync legal pages for footer and detail views."""
from __future__ import annotations

from dascain_site import insync_legal_defaults


def _insync_legal_model():
    from dascain_site.models import InsyncLegalPage
    return InsyncLegalPage


def get_insync_legal_footer_pages():
    InsyncLegalPage = _insync_legal_model()
    rows = list(
        InsyncLegalPage.objects.filter(is_active=True, show_in_footer=True).order_by('order', 'slug')
    )
    if rows:
        return [
            {
                'slug': r.slug,
                'footer_label': r.footer_label,
                'title': r.title,
            }
            for r in rows
        ]
    return [
        {
            'slug': p['slug'],
            'footer_label': p['footer_label'],
            'title': p['title'],
        }
        for p in insync_legal_defaults.DEFAULT_INSYNC_LEGAL_PAGES
        if p.get('show_in_footer', True) and p.get('is_active', True)
    ]


def get_insync_legal_page(slug: str):
    InsyncLegalPage = _insync_legal_model()
    obj = InsyncLegalPage.objects.filter(slug=slug, is_active=True).first()
    if obj:
        return {
            'slug': obj.slug,
            'title': obj.title,
            'footer_label': obj.footer_label,
            'seo_title': obj.seo_title or f'{obj.title} | InSync',
            'meta_description': obj.meta_description or '',
            'body_html': obj.body_html or '',
            'sections': obj.sections or [],
        }
    for page in insync_legal_defaults.DEFAULT_INSYNC_LEGAL_PAGES:
        if page['slug'] == slug and page.get('is_active', True):
            return {
                'slug': page['slug'],
                'title': page['title'],
                'footer_label': page['footer_label'],
                'seo_title': page.get('seo_title') or f"{page['title']} | InSync",
                'meta_description': page.get('meta_description', ''),
                'body_html': page.get('body_html', ''),
                'sections': page.get('sections', []),
            }
    return None