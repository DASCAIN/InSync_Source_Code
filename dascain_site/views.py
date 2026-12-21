"""
Dynamic CMS-powered views for the DASCAIN Pte. Ltd. corporate website.
"""

import json
import logging
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render

from . import cms, defaults
from .models import DascainEnquiry

logger = logging.getLogger(__name__)


def _recaptcha_enabled() -> bool:
    return bool(
        (getattr(settings, "RECAPTCHA_SITE_KEY", "") or "").strip()
        and (getattr(settings, "RECAPTCHA_SECRET_KEY", "") or "").strip()
    )


def _get_client_ip(request) -> str:
    xff = (request.META.get("HTTP_X_FORWARDED_FOR") or "").strip()
    if xff:
        return xff.split(",")[0].strip()
    return (request.META.get("REMOTE_ADDR") or "").strip()


def _verify_recaptcha(request):
    """Verify Google reCAPTCHA v2 token server-side when keys are configured."""
    if not _recaptcha_enabled():
        return True, ""

    token = (request.POST.get("g-recaptcha-response") or "").strip()
    if not token:
        return False, "Please complete the reCAPTCHA verification and try again."

    payload = {
        "secret": settings.RECAPTCHA_SECRET_KEY.strip(),
        "response": token,
    }
    remote_ip = _get_client_ip(request)
    if remote_ip:
        payload["remoteip"] = remote_ip

    try:
        req = Request(
            "https://www.google.com/recaptcha/api/siteverify",
            data=urlencode(payload).encode("utf-8"),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urlopen(req, timeout=5) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        if result.get("success") is True:
            return True, ""
        logger.warning("reCAPTCHA verification failed: %s", result.get("error-codes"))
        return False, "reCAPTCHA verification failed. Please check the box and try again."
    except Exception:
        logger.exception("Error verifying reCAPTCHA with Google siteverify")
        return False, "Unable to verify reCAPTCHA right now. Please try again in a moment."


def _base_context(
    *,
    page_slug: str,
    seo_title: str,
    seo_description: str,
    canonical_path: str,
    transparent_header: bool = True,
    breadcrumbs=None,
    extra_jsonld=None,
):
    site = cms.get_site_settings()
    all_solutions = cms.get_solutions()
    all_industries = cms.get_industries()
    sections = cms.get_page_sections(page_slug)

    return {
        "site": site,
        "sections": sections,
        "all_solutions": all_solutions,
        "all_industries": all_industries,
        "seo_title": seo_title,
        "seo_description": seo_description,
        "canonical_url": f"{site['canonical_origin']}{canonical_path}",
        "transparent_header": transparent_header,
        "org_jsonld": json.dumps(defaults.build_organization_jsonld(site)),
        "breadcrumb_jsonld": (
            json.dumps(defaults.build_breadcrumb_jsonld(site["canonical_origin"], breadcrumbs))
            if breadcrumbs
            else ""
        ),
        "extra_jsonld": json.dumps(extra_jsonld) if extra_jsonld else "",
        "recaptcha_site_key": settings.RECAPTCHA_SITE_KEY.strip() if _recaptcha_enabled() else "",
    }


def home_view(request):
    faqs = cms.get_faqs()
    ctx = _base_context(
        page_slug="home",
        seo_title="DASCAIN | Custom AI for Banking, Financial Services & Insurance",
        seo_description=(
            "DASCAIN builds custom AI and machine-learning solutions for banks, lenders, "
            "insurers, wealth managers and fintechs worldwide. Headquartered in Singapore."
        ),
        canonical_path="/",
        transparent_header=True,
        extra_jsonld=defaults.build_faq_jsonld(faqs),
    )
    team = cms.get_team_members()
    home_founder = next((m for m in team if m.get("show_on_home")), team[0] if team else None)
    ctx.update({
        "home_solutions": [s for s in ctx["all_solutions"] if s.get("show_on_home")],
        "process_steps": cms.get_process_steps(),
        "why_dascain": cms.get_why_items(),
        "home_founder": home_founder,
        "faqs": faqs,
    })
    return render(request, "dascain/home.html", ctx)


def solutions_view(request):
    ctx = _base_context(
        page_slug="solutions",
        seo_title="AI Solutions for Banks, Insurers & Fintechs | DASCAIN",
        seo_description=(
            "Credit risk, fraud & AML, customer intelligence, GenAI copilots, forecasting, "
            "MLOps and AI governance — custom-built for financial services."
        ),
        canonical_path="/solutions",
        breadcrumbs=[("Home", "/"), ("Solutions", "/solutions")],
    )
    return render(request, "dascain/solutions.html", ctx)


def solution_detail_view(request, slug):
    solutions = cms.get_solutions()
    solution = next((s for s in solutions if s["slug"] == slug), None)
    if not solution:
        raise Http404("Solution not found")

    site = cms.get_site_settings()
    industries = cms.get_industries()
    industries_by_slug = {i["slug"]: i for i in industries}
    related_industries = [
        industries_by_slug[s]
        for s in solution.get("related_industries", [])
        if s in industries_by_slug
    ]

    ctx = _base_context(
        page_slug="solutions",
        seo_title=f"{solution['h1']} | DASCAIN",
        seo_description=solution["short_desc"],
        canonical_path=f"/solutions/{slug}",
        breadcrumbs=[
            ("Home", "/"),
            ("Solutions", "/solutions"),
            (solution["title"], f"/solutions/{slug}"),
        ],
        extra_jsonld=defaults.build_service_jsonld(site, solution),
    )
    ctx.update({
        "solution": solution,
        "related_industries": related_industries,
    })
    return render(request, "dascain/solution_detail.html", ctx)


def industries_view(request):
    ctx = _base_context(
        page_slug="industries",
        seo_title="AI for every corner of financial services | DASCAIN",
        seo_description=(
            "Custom AI for retail, SME and corporate banking, lending & NBFCs, insurance, "
            "wealth & capital markets, fintech and retail."
        ),
        canonical_path="/industries",
        breadcrumbs=[("Home", "/"), ("Industries", "/industries")],
    )
    return render(request, "dascain/industries.html", ctx)


def industry_detail_view(request, slug):
    industries = cms.get_industries()
    industry = next((i for i in industries if i["slug"] == slug), None)
    if not industry:
        raise Http404("Industry not found")

    solutions_by_slug = {s["slug"]: s for s in cms.get_solutions()}
    related_solutions = [
        solutions_by_slug[s]
        for s in industry.get("related_solutions", [])
        if s in solutions_by_slug
    ]

    ctx = _base_context(
        page_slug="industries",
        seo_title=f"{industry['h1']} | DASCAIN",
        seo_description=industry["sub"],
        canonical_path=f"/industries/{slug}",
        breadcrumbs=[
            ("Home", "/"),
            ("Industries", "/industries"),
            (industry["title"], f"/industries/{slug}"),
        ],
    )
    ctx.update({
        "industry": industry,
        "related_solutions": related_solutions,
    })
    return render(request, "dascain/industry_detail.html", ctx)


def case_studies_view(request):
    ctx = _base_context(
        page_slug="case-studies",
        seo_title="Case studies | DASCAIN",
        seo_description="Financial-services AI case studies and engagement templates from DASCAIN.",
        canonical_path="/case-studies",
        breadcrumbs=[("Home", "/"), ("Case Studies", "/case-studies")],
    )
    ctx["case_studies"] = cms.get_case_studies()
    return render(request, "dascain/case_studies.html", ctx)


def case_study_detail_view(request, slug):
    case_study = next((c for c in cms.get_case_studies() if c["slug"] == slug), None)
    if not case_study:
        raise Http404("Case study not found")

    ctx = _base_context(
        page_slug="case-studies",
        seo_title=f"{case_study['title']} | DASCAIN",
        seo_description=case_study["summary"],
        canonical_path=f"/case-studies/{slug}",
        breadcrumbs=[
            ("Home", "/"),
            ("Case Studies", "/case-studies"),
            (case_study["title"], f"/case-studies/{slug}"),
        ],
    )
    ctx["case_study"] = case_study
    return render(request, "dascain/case_study_detail.html", ctx)


def how_we_work_view(request):
    ctx = _base_context(
        page_slug="how-we-work",
        seo_title="A simple, low-risk path to production AI | DASCAIN",
        seo_description="Discover, Prototype, Deploy and Support — how DASCAIN delivers custom AI in weeks, not quarters.",
        canonical_path="/how-we-work",
        breadcrumbs=[("Home", "/"), ("How We Work", "/how-we-work")],
    )
    ctx.update({
        "process_steps": cms.get_process_steps(),
        "engagement_models": cms.get_engagement_models(),
    })
    return render(request, "dascain/how_we_work.html", ctx)


def responsible_ai_view(request):
    ctx = _base_context(
        page_slug="responsible-ai",
        seo_title="Responsible AI and security, built into every engagement | DASCAIN",
        seo_description=(
            "Explainability, fairness testing, documentation, human oversight and security "
            "designed to support MAS, RBI, FCA/PRA, EU AI Act and SR 11-7."
        ),
        canonical_path="/responsible-ai",
        breadcrumbs=[("Home", "/"), ("Responsible AI", "/responsible-ai")],
    )
    ctx.update({
        "principles": cms.get_responsible_ai_principles(),
        "regulatory_landscape": cms.get_regulatory_regions(),
    })
    return render(request, "dascain/responsible_ai.html", ctx)


def about_view(request):
    ctx = _base_context(
        page_slug="about",
        seo_title="Data Science And Intelligence — that's our name, and our method. | DASCAIN",
        seo_description="About DASCAIN Pte. Ltd., headquartered in Singapore and serving financial institutions worldwide.",
        canonical_path="/about",
        breadcrumbs=[("Home", "/"), ("About", "/about")],
    )
    ctx.update({
        "values": cms.get_values(),
        "team_members": cms.get_team_members(),
    })
    return render(request, "dascain/about.html", ctx)


def insights_view(request):
    insights = cms.get_insights()
    categories = list(defaults.DEFAULT_INSIGHT_CATEGORIES)
    for post in insights:
        if post["category"] and post["category"] not in categories:
            categories.append(post["category"])

    ctx = _base_context(
        page_slug="insights",
        seo_title="Insights on AI in financial services | DASCAIN",
        seo_description="Practitioner perspectives on credit risk, financial crime, GenAI governance and MLOps in BFSI.",
        canonical_path="/insights",
        breadcrumbs=[("Home", "/"), ("Insights", "/insights")],
    )
    ctx.update({
        "categories": categories,
        "insights": insights,
        "newsletter_success": False,
        "newsletter_error": "",
    })

    if request.method == "POST":
        if request.POST.get("website_url", "").strip():
            ctx["newsletter_success"] = True
            return render(request, "dascain/insights.html", ctx)

        email = request.POST.get("email", "").strip()
        consent = request.POST.get("consent") == "on"
        if not email or "@" not in email or not consent:
            ctx["newsletter_error"] = "Please provide a valid email address and accept the consent notice."
        else:
            recaptcha_ok, recaptcha_err = _verify_recaptcha(request)
            if not recaptcha_ok:
                ctx["newsletter_error"] = recaptcha_err
                return render(request, "dascain/insights.html", ctx)
            try:
                DascainEnquiry.objects.create(
                    enquiry_type="newsletter",
                    email=email,
                    consent_accepted=True,
                    marketing_opt_in=True,
                    page_url=request.build_absolute_uri(),
                )
                ctx["newsletter_success"] = True
            except Exception:
                logger.exception("Failed to save newsletter subscription for %s", email)
                ctx["newsletter_error"] = (
                    f"We could not save your subscription right now. Please try again or email {ctx['site']['contact_email']}."
                )

    return render(request, "dascain/insights.html", ctx)


def insight_detail_view(request, slug):
    insights = cms.get_insights()
    post = next((p for p in insights if p["slug"] == slug), None)
    if not post:
        raise Http404("Insight not found")

    related_posts = [p for p in insights if p["slug"] != slug][:2]
    ctx = _base_context(
        page_slug="insights",
        seo_title=f"{post['title']} | DASCAIN",
        seo_description=post["summary"],
        canonical_path=f"/insights/{slug}",
        breadcrumbs=[
            ("Home", "/"),
            ("Insights", "/insights"),
            (post["title"], f"/insights/{slug}"),
        ],
    )
    ctx.update({
        "post": post,
        "related_posts": related_posts,
    })
    return render(request, "dascain/insight_detail.html", ctx)


def careers_view(request):
    ctx = _base_context(
        page_slug="careers",
        seo_title="Build AI that financial institutions trust | DASCAIN",
        seo_description="Join senior data scientists and software engineers building production AI for global financial services.",
        canonical_path="/careers",
        breadcrumbs=[("Home", "/"), ("Careers", "/careers")],
    )
    ctx.update({
        "open_roles": cms.get_open_roles(),
        "career_success": False,
        "career_error": "",
        "form_data": {},
    })

    if request.method == "POST":
        if request.POST.get("website_url", "").strip():
            ctx["career_success"] = True
            return render(request, "dascain/careers.html", ctx)

        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        role_of_interest = request.POST.get("role_of_interest", "").strip()
        linkedin_url = request.POST.get("linkedin_url", "").strip()
        message = request.POST.get("message", "").strip()
        consent = request.POST.get("consent") == "on"
        cv_file = request.FILES.get("cv")

        ctx["form_data"] = {
            "name": name,
            "email": email,
            "role_of_interest": role_of_interest,
            "linkedin_url": linkedin_url,
            "message": message,
        }

        if not name or not email or "@" not in email or not role_of_interest or not consent:
            ctx["career_error"] = "Please complete all required fields and accept the privacy consent."
            return render(request, "dascain/careers.html", ctx)

        recaptcha_ok, recaptcha_err = _verify_recaptcha(request)
        if not recaptcha_ok:
            ctx["career_error"] = recaptcha_err
            return render(request, "dascain/careers.html", ctx)

        cv_filename = ""
        if cv_file:
            if not cv_file.name.lower().endswith(".pdf"):
                ctx["career_error"] = "CV must be uploaded as a PDF file."
                return render(request, "dascain/careers.html", ctx)
            if cv_file.size > 5 * 1024 * 1024:
                ctx["career_error"] = "CV file must be 5 MB or smaller."
                return render(request, "dascain/careers.html", ctx)
            cv_filename = cv_file.name[:255]

        try:
            parts = name.split(" ", 1)
            DascainEnquiry.objects.create(
                enquiry_type="careers",
                first_name=parts[0],
                last_name=parts[1] if len(parts) > 1 else "",
                email=email,
                job_title=role_of_interest,
                linkedin_url=linkedin_url,
                cv_filename=cv_filename,
                message=message,
                consent_accepted=True,
                page_url=request.build_absolute_uri(),
            )
            ctx["career_success"] = True
        except Exception:
            logger.exception("Failed to save career application for %s", email)
            ctx["career_error"] = (
                f"We could not submit your profile right now. Please try again or email {ctx['site']['contact_email']}."
            )

    return render(request, "dascain/careers.html", ctx)


def contact_view(request):
    faqs = cms.get_faqs()
    ctx = _base_context(
        page_slug="contact",
        seo_title="Book a Free AI Opportunity Assessment | DASCAIN",
        seo_description="Book a free 45-minute AI Opportunity Assessment with a senior data scientist from DASCAIN.",
        canonical_path="/contact",
        breadcrumbs=[("Home", "/"), ("Contact", "/contact")],
        extra_jsonld=defaults.build_faq_jsonld(faqs),
    )
    ctx.update({
        "countries": defaults.CONTACT_COUNTRIES,
        "contact_industries": defaults.CONTACT_INDUSTRIES,
        "areas_of_interest": defaults.CONTACT_AREAS_OF_INTEREST,
        "referral_sources": defaults.CONTACT_REFERRAL_SOURCES,
        "faqs": faqs,
        "form_error": "",
        "form_data": {},
        "selected_areas": [],
    })

    if request.method == "POST":
        if request.POST.get("website_url", "").strip():
            return redirect("dascain_site:thank_you")

        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        company = request.POST.get("company", "").strip()
        job_title = request.POST.get("job_title", "").strip()
        country = request.POST.get("country", "").strip()
        industry = request.POST.get("industry", "").strip()
        selected_areas = request.POST.getlist("areas_of_interest")
        message = request.POST.get("message", "").strip()
        referral_source = request.POST.get("referral_source", "").strip()
        consent = request.POST.get("consent") == "on"
        marketing_opt_in = request.POST.get("marketing_opt_in") == "on"

        ctx["form_data"] = {
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "company": company,
            "job_title": job_title,
            "country": country,
            "industry": industry,
            "message": message,
            "referral_source": referral_source,
            "consent": consent,
            "marketing_opt_in": marketing_opt_in,
        }
        ctx["selected_areas"] = selected_areas

        required = [first_name, last_name, email, company, job_title, country, industry, message]
        if not all(required) or "@" not in email or not consent:
            ctx["form_error"] = (
                "Please complete all required fields with a valid work email and accept the privacy consent."
            )
            return render(request, "dascain/contact.html", ctx)

        recaptcha_ok, recaptcha_err = _verify_recaptcha(request)
        if not recaptcha_ok:
            ctx["form_error"] = recaptcha_err
            return render(request, "dascain/contact.html", ctx)

        try:
            DascainEnquiry.objects.create(
                enquiry_type="assessment",
                first_name=first_name,
                last_name=last_name,
                email=email,
                company=company,
                job_title=job_title,
                country=country,
                industry=industry,
                areas_of_interest=selected_areas,
                message=message,
                referral_source=referral_source,
                consent_accepted=True,
                marketing_opt_in=marketing_opt_in,
                page_url=request.POST.get("page_url", "")[:500] or request.build_absolute_uri(),
                utm_source=request.POST.get("utm_source", "")[:120],
                utm_medium=request.POST.get("utm_medium", "")[:120],
                utm_campaign=request.POST.get("utm_campaign", "")[:120],
            )
            return redirect("dascain_site:thank_you")
        except Exception:
            logger.exception("Failed to save assessment enquiry for %s", email)
            ctx["form_error"] = (
                f"We could not submit your request right now. Please try again or email {ctx['site']['contact_email']}."
            )

    return render(request, "dascain/contact.html", ctx)


def thank_you_view(request):
    ctx = _base_context(
        page_slug="thank-you",
        seo_title="Thank you | DASCAIN",
        seo_description="Your AI Opportunity Assessment enquiry has been received by DASCAIN Pte. Ltd.",
        canonical_path="/thank-you",
        transparent_header=False,
    )
    return render(request, "dascain/thank_you.html", ctx)


def legal_view(request, page_slug):
    legal = cms.get_legal_page(page_slug)
    if not legal:
        raise Http404("Legal page not found")

    ctx = _base_context(
        page_slug="home",
        seo_title=legal["seo_title"],
        seo_description=legal["description"],
        canonical_path=f"/{page_slug}",
        breadcrumbs=[("Home", "/"), (legal["title"], f"/{page_slug}")],
    )
    ctx["legal"] = legal
    return render(request, "dascain/legal.html", ctx)


def robots_txt_view(request):
    site = cms.get_site_settings()
    lines = [
        "User-agent: *",
        "Allow: /",
        f"Sitemap: {site['canonical_origin']}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")


def sitemap_xml_view(request):
    site = cms.get_site_settings()
    origin = site["canonical_origin"]
    paths = [
        "/",
        "/solutions",
        *[f"/solutions/{s['slug']}" for s in cms.get_solutions()],
        "/industries",
        *[f"/industries/{i['slug']}" for i in cms.get_industries()],
        "/case-studies",
        "/how-we-work",
        "/responsible-ai",
        "/about",
        "/insights",
        *[f"/insights/{p['slug']}" for p in cms.get_insights()],
        "/careers",
        "/contact",
        "/privacy",
        "/cookies",
        "/terms",
        site["insync_url"] if site["insync_url"].startswith("/") else "/insync",
    ]
    urls_xml = "\n".join(f"  <url><loc>{origin}{p}</loc></url>" for p in paths)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls_xml}\n"
        "</urlset>\n"
    )
    return HttpResponse(xml, content_type="application/xml; charset=utf-8")
