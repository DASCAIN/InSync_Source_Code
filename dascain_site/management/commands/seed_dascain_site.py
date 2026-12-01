"""
Idempotent management command to seed all DASCAIN Corporate Website CMS models
so every page section, button URL, logo, and real contact detail is immediately
available to edit in Django Admin (/admin/dascain_site/).
"""

from django.core.management.base import BaseCommand

from dascain_site import defaults
from dascain_site.models import (
    DascainSiteSettings,
    DascainPageSection,
    DascainSolution,
    DascainIndustry,
    DascainProcessStep,
    DascainWhyItem,
    DascainEngagementModel,
    DascainResponsibleAIPrinciple,
    DascainRegulatoryRegion,
    DascainTeamMember,
    DascainValue,
    DascainFAQ,
    DascainCaseStudy,
    DascainInsightPost,
    DascainLegalPage,
)


def seed_all_dascain_cms():
    """Populate all DASCAIN CMS tables idempotently without overwriting existing admin edits."""
    created_counts = {}

    if not DascainSiteSettings.objects.exists():
        DascainSiteSettings.objects.create(**defaults.DEFAULT_SITE_SETTINGS)
        created_counts['DascainSiteSettings'] = 1
    else:
        created_counts['DascainSiteSettings'] = 0

    def _seed_by_key(model, items, key_fields):
        created = 0
        for item in items:
            lookup = {k: item[k] for k in key_fields}
            row_defaults = {k: v for k, v in item.items() if k not in key_fields}
            _, was_created = model.objects.get_or_create(**lookup, defaults=row_defaults)
            if was_created:
                created += 1
        created_counts[model.__name__] = created

    _seed_by_key(DascainPageSection, defaults.DEFAULT_PAGE_SECTIONS, ['page_slug', 'section_key'])
    _seed_by_key(DascainSolution, defaults.DEFAULT_SOLUTIONS, ['slug'])
    _seed_by_key(DascainIndustry, defaults.DEFAULT_INDUSTRIES, ['slug'])
    _seed_by_key(DascainProcessStep, defaults.DEFAULT_PROCESS_STEPS, ['number'])
    _seed_by_key(DascainWhyItem, defaults.DEFAULT_WHY_ITEMS, ['title'])
    _seed_by_key(DascainEngagementModel, defaults.DEFAULT_ENGAGEMENT_MODELS, ['title'])
    _seed_by_key(DascainResponsibleAIPrinciple, defaults.DEFAULT_RESPONSIBLE_AI_PRINCIPLES, ['title'])
    _seed_by_key(DascainRegulatoryRegion, defaults.DEFAULT_REGULATORY_REGIONS, ['region'])
    _seed_by_key(DascainTeamMember, defaults.DEFAULT_TEAM_MEMBERS, ['name'])
    _seed_by_key(DascainValue, defaults.DEFAULT_VALUES, ['text'])
    _seed_by_key(DascainFAQ, defaults.DEFAULT_FAQS, ['question'])
    _seed_by_key(DascainCaseStudy, defaults.DEFAULT_CASE_STUDIES, ['slug'])
    _seed_by_key(DascainInsightPost, defaults.DEFAULT_INSIGHTS, ['slug'])
    _seed_by_key(DascainLegalPage, defaults.DEFAULT_LEGAL_PAGES, ['slug'])

    return created_counts


class Command(BaseCommand):
    help = 'Seed all DASCAIN Corporate Website CMS models for Django Admin.'

    def handle(self, *args, **options):
        counts = seed_all_dascain_cms()
        self.stdout.write(self.style.SUCCESS('DASCAIN CMS seed complete:'))
        for model_name, count in counts.items():
            self.stdout.write(f'  - {model_name}: {count} created')
