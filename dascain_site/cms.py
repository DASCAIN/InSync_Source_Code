"""
Dynamic CMS loader for dascain_site.
Reads active content from Django Admin models and gracefully falls back to
dascain_site.defaults whenever tables are empty or not yet migrated.
"""

from django.db.utils import OperationalError, ProgrammingError

from . import defaults
from .models import (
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
    DascainOpenRole,
    DascainLegalPage,
)


def _safe_db(fn, fallback):
    try:
        result = fn()
        return result if result is not None else fallback
    except (OperationalError, ProgrammingError):
        return fallback


def get_site_settings():
    data = dict(defaults.DEFAULT_SITE_SETTINGS)

    def _load():
        obj = DascainSiteSettings.objects.first()
        if not obj:
            return None
        return {
            "site_name": obj.site_name,
            "legal_name": obj.legal_name,
            "acronym_expansion": obj.acronym_expansion,
            "brand_line": obj.brand_line,
            "tagline": obj.tagline,
            "logo_url": obj.logo_url or defaults.LOGO_URL,
            "canonical_origin": obj.canonical_origin.rstrip("/"),
            "footer_summary": obj.footer_summary,
            "uen": obj.uen,
            "insync_url": obj.insync_url or defaults.INSYNC_URL,
            "header_cta_label": obj.header_cta_label,
            "header_cta_url": obj.header_cta_url,
            "calendar_url": obj.calendar_url,
            "brochure_url": obj.brochure_url,
            "ga4_measurement_id": obj.ga4_measurement_id,
            "contact_email": obj.contact_email,
            "secondary_email": obj.secondary_email,
            "dpo_email": obj.dpo_email,
            "phone": obj.phone,
            "address": obj.address,
            "maps_url": obj.maps_url,
            "linkedin_url": obj.linkedin_url,
            "youtube_url": obj.youtube_url,
            "response_sla": obj.response_sla,
            "nda_note": obj.nda_note,
            "insync_badge_label": obj.insync_badge_label,
            "insync_card_title": obj.insync_card_title,
            "insync_home_summary": obj.insync_home_summary,
            "insync_solutions_summary": obj.insync_solutions_summary,
            "insync_about_summary": obj.insync_about_summary,
            "insync_card_cta_label": obj.insync_card_cta_label,
            "cta_band_heading": obj.cta_band_heading,
            "cta_band_body": obj.cta_band_body,
            "cta_band_primary_label": obj.cta_band_primary_label,
            "cta_band_primary_url": obj.cta_band_primary_url,
            "cta_band_secondary_label": obj.cta_band_secondary_label,
            "cta_band_secondary_url": obj.cta_band_secondary_url,
            "show_proof": obj.show_proof,
            "proof_metrics": obj.proof_metrics or defaults.DEFAULT_SITE_SETTINGS["proof_metrics"],
            "proof_testimonial_quote": obj.proof_testimonial_quote,
            "proof_testimonial_author": obj.proof_testimonial_author,
        }

    loaded = _safe_db(_load, None)
    if loaded:
        data.update(loaded)

    # Normalize real vs placeholder URLs & helper fields
    data["year"] = defaults.current_year()
    data["phone_href"] = "".join(ch for ch in (data.get("phone") or "") if ch.isdigit() or ch == "+")
    data["has_linkedin"] = defaults.is_real_url(data.get("linkedin_url", ""))
    data["has_youtube"] = defaults.is_real_url(data.get("youtube_url", ""))
    data["has_maps"] = defaults.is_real_url(data.get("maps_url", ""))
    data["has_calendar"] = defaults.is_real_url(data.get("calendar_url", ""))
    return data


def get_page_sections(page_slug: str):
    """Return dict keyed by section_key with DB overrides merged over defaults."""
    result = {}
    for sec in defaults.DEFAULT_PAGE_SECTIONS:
        if sec["page_slug"] == page_slug:
            entry = {
                "eyebrow": "",
                "heading": "",
                "heading_highlight": "",
                "subheading": "",
                "body": "",
                "note": "",
                "primary_cta_label": "",
                "primary_cta_url": "",
                "secondary_cta_label": "",
                "secondary_cta_url": "",
                "chips": [],
                "items": [],
                "is_active": True,
            }
            entry.update(sec)
            result[sec["section_key"]] = entry

    def _load():
        rows = list(DascainPageSection.objects.filter(page_slug=page_slug))
        if not rows:
            return None
        overrides = {}
        for row in rows:
            overrides[row.section_key] = {
                "eyebrow": row.eyebrow,
                "heading": row.heading,
                "heading_highlight": row.heading_highlight,
                "subheading": row.subheading,
                "body": row.body,
                "note": row.note,
                "primary_cta_label": row.primary_cta_label,
                "primary_cta_url": row.primary_cta_url,
                "secondary_cta_label": row.secondary_cta_label,
                "secondary_cta_url": row.secondary_cta_url,
                "chips": row.chips or [],
                "items": row.items or [],
                "is_active": row.is_active,
            }
        return overrides

    overrides = _safe_db(_load, None)
    if overrides:
        result.update(overrides)
    return result


def get_solutions():
    def _load():
        rows = list(DascainSolution.objects.filter(is_active=True).order_by("order", "id"))
        if not rows:
            return None
        return [
            {
                "slug": r.slug,
                "title": r.title,
                "short_desc": r.short_desc,
                "icon": r.icon,
                "show_on_home": r.show_on_home,
                "h1": r.h1,
                "sub": r.sub,
                "cta_label": r.cta_label,
                "cta_url": r.cta_url,
                "problems": r.problems or [],
                "what_we_build": r.what_we_build or [],
                "governance": r.governance,
                "related_industries": r.related_industries or [],
            }
            for r in rows
        ]

    return _safe_db(_load, defaults.DEFAULT_SOLUTIONS)


def get_industries():
    def _load():
        rows = list(DascainIndustry.objects.filter(is_active=True).order_by("order", "id"))
        if not rows:
            return None
        return [
            {
                "slug": r.slug,
                "title": r.title,
                "short_desc": r.short_desc,
                "icon": r.icon,
                "secondary": r.secondary,
                "h1": r.h1,
                "sub": r.sub,
                "cta_label": r.cta_label,
                "cta_url": r.cta_url,
                "challenges": r.challenges or [],
                "use_cases": r.use_cases or [],
                "regulatory": r.regulatory,
                "related_solutions": r.related_solutions or [],
            }
            for r in rows
        ]

    return _safe_db(_load, defaults.DEFAULT_INDUSTRIES)


def get_process_steps():
    def _load():
        rows = list(DascainProcessStep.objects.filter(is_active=True).order_by("order", "id"))
        if not rows:
            return None
        return [
            {"number": r.number, "title": r.title, "duration": r.duration, "desc": r.desc, "deliverables": r.deliverables}
            for r in rows
        ]

    return _safe_db(_load, defaults.DEFAULT_PROCESS_STEPS)


def get_why_items():
    def _load():
        rows = list(DascainWhyItem.objects.filter(is_active=True).order_by("order", "id"))
        if not rows:
            return None
        return [{"title": r.title, "desc": r.desc} for r in rows]

    return _safe_db(_load, defaults.DEFAULT_WHY_ITEMS)


def get_engagement_models():
    def _load():
        rows = list(DascainEngagementModel.objects.filter(is_active=True).order_by("order", "id"))
        if not rows:
            return None
        return [{"title": r.title, "desc": r.desc} for r in rows]

    return _safe_db(_load, defaults.DEFAULT_ENGAGEMENT_MODELS)


def get_responsible_ai_principles():
    def _load():
        rows = list(DascainResponsibleAIPrinciple.objects.filter(is_active=True).order_by("order", "id"))
        if not rows:
            return None
        return [{"title": r.title, "desc": r.desc} for r in rows]

    return _safe_db(_load, defaults.DEFAULT_RESPONSIBLE_AI_PRINCIPLES)


def get_regulatory_regions():
    def _load():
        rows = list(DascainRegulatoryRegion.objects.filter(is_active=True).order_by("order", "id"))
        if not rows:
            return None
        return [{"region": r.region, "frameworks": r.frameworks} for r in rows]

    return _safe_db(_load, defaults.DEFAULT_REGULATORY_REGIONS)


def get_team_members():
    def _load():
        rows = list(DascainTeamMember.objects.filter(is_active=True).order_by("order", "id"))
        if not rows:
            return None
        return [
            {
                "name": r.name,
                "role": r.role,
                "bio": r.bio,
                "photo_url": r.photo_url if defaults.is_real_url(r.photo_url) else "",
                "linkedin_url": r.linkedin_url if defaults.is_real_url(r.linkedin_url) else "",
                "show_on_home": r.show_on_home,
            }
            for r in rows
            if r.name.strip()
        ]

    raw = _safe_db(_load, None)
    if raw is not None:
        return raw
    return [
        {
            **m,
            "photo_url": m["photo_url"] if defaults.is_real_url(m.get("photo_url", "")) else "",
            "linkedin_url": m["linkedin_url"] if defaults.is_real_url(m.get("linkedin_url", "")) else "",
        }
        for m in defaults.DEFAULT_TEAM_MEMBERS
        if m.get("name")
    ]


def get_values():
    def _load():
        rows = list(DascainValue.objects.filter(is_active=True).order_by("order", "id"))
        if not rows:
            return None
        return [r.text for r in rows]

    return _safe_db(_load, [v["text"] for v in defaults.DEFAULT_VALUES])


def get_faqs():
    def _load():
        rows = list(DascainFAQ.objects.filter(is_active=True).order_by("order", "id"))
        if not rows:
            return None
        return [
            {
                "question": r.question,
                "answer": r.answer,
                "link_label": r.link_label,
                "link_url": r.link_url,
            }
            for r in rows
        ]

    return _safe_db(_load, defaults.DEFAULT_FAQS)


def get_case_studies():
    def _load():
        rows = list(DascainCaseStudy.objects.filter(is_published=True).order_by("order", "id"))
        if not rows:
            return None
        return [
            {
                "slug": r.slug,
                "title": r.title,
                "industry": r.industry,
                "region": r.region,
                "solution": r.solution,
                "duration": r.duration,
                "stack": r.stack,
                "summary": r.summary,
                "challenge": r.challenge,
                "approach": r.approach,
                "solution_body": r.solution_body,
                "metrics": r.metrics or [],
                "governance": r.governance,
                "quote": r.quote,
                "quote_author": r.quote_author,
                "is_template": r.is_template,
            }
            for r in rows
        ]

    return _safe_db(_load, defaults.DEFAULT_CASE_STUDIES)


def get_insights():
    def _load():
        rows = list(DascainInsightPost.objects.filter(is_published=True).order_by("order", "id"))
        if not rows:
            return None
        return [
            {
                "slug": r.slug,
                "title": r.title,
                "subtitle": r.subtitle or "",
                "category": r.category,
                "status": r.status,
                "author": r.author,
                "date": r.publish_date_label,
                "read_time": r.read_time,
                "summary": r.summary,
                "featured_image_url": r.featured_image.url if r.featured_image else "",
                "featured_image_alt": r.featured_image_alt or "",
                "key_takeaways": r.key_takeaways or [],
                "key_takeaways_html": r.key_takeaways_html or "",
                "body": r.body or [],
                "body_html": r.body_html or "",
                "medium_tags": r.medium_tags or "",
            }
            for r in rows
        ]

    raw = _safe_db(_load, None)
    if raw is not None:
        return raw
    return [
        {**p, "date": p["publish_date_label"]}
        for p in defaults.DEFAULT_INSIGHTS
    ]


def get_open_roles():
    def _load():
        rows = list(DascainOpenRole.objects.filter(is_active=True).order_by("order", "id"))
        return [
            {"title": r.title, "location": r.location, "type": r.role_type, "summary": r.summary}
            for r in rows
        ]

    return _safe_db(_load, [])


def get_legal_page(slug: str):
    def _load():
        obj = DascainLegalPage.objects.filter(slug=slug).first()
        if not obj:
            return None
        return {
            "slug": obj.slug,
            "title": obj.title,
            "seo_title": obj.seo_title,
            "description": obj.description,
            "sections": obj.sections or [],
        }

    loaded = _safe_db(_load, None)
    if loaded:
        return loaded
    for page in defaults.DEFAULT_LEGAL_PAGES:
        if page["slug"] == slug:
            return page
    return None
