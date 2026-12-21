"""
Default content and seed data for the DASCAIN Pte. Ltd. corporate website.
Used both as fallback if CMS tables are empty/unmigrated and as initial seed
data for Django Admin via `python manage.py seed_dascain_site`.
"""

from datetime import datetime, timezone

# ── Real Contact Details (Synced with existing InSync website) & Defaults ─────
INSYNC_URL = "/insync"
LOGO_URL = "/static/images/dascain-logo.png"
CONTACT_EMAIL = "Connect@dascain.com"
SECONDARY_EMAIL = "gunjandadheech@dascain.com"
DPO_EMAIL = "[dpo@dascain.com]"
PHONE = "+91–929950092"
ADDRESS = "68 CIRCULAR ROAD, #02-01, SINGAPORE 049422"
MAPS_URL = "https://maps.google.com/?q=68+Circular+Road+%2302-01+Singapore+049422"
UEN = "[UEN]"
LINKEDIN_URL = "https://www.linkedin.com/company/dascain/"
YOUTUBE_URL = "https://youtube.com/@dascainpteltd?si=mBijv-v3LdJ2Qkq1"
FOUNDER_LINKEDIN_URL = ""
CALENDAR_URL = "https://bookings.cloud.microsoft/bookwithme/user/e58e24fe21304f41b9ef241cb89de91e%40dascain.com/meetingtype/fwB8e9ZS9Uea5pj-0isD1Q2?anonymous&ismsaljsauthenabled"
BROCHURE_URL = "[Brochure PDF URL]"
GA4_MEASUREMENT_ID = "[GA4_MEASUREMENT_ID]"
RESPONSE_SLA = "[1 business day]"
SHOW_PROOF = False


def is_real_url(value: str) -> bool:
    """Return True only when a URL is populated and not a square-bracket placeholder."""
    val = (value or "").strip()
    return bool(val) and not (val.startswith("[") and val.endswith("]")) and (
        val.startswith("http://")
        or val.startswith("https://")
        or val.startswith("/")
        or val.startswith("mailto:")
        or val.startswith("tel:")
    )


DEFAULT_SITE_SETTINGS = {
    "site_name": "DASCAIN",
    "legal_name": "DASCAIN Pte. Ltd.",
    "acronym_expansion": "Data Science And Intelligence",
    "brand_line": "Data Science And Intelligence — for banking, financial services and insurance.",
    "tagline": "Custom AI, built by people who know banking.",
    "logo_url": LOGO_URL,
    "canonical_origin": "https://www.dascain.com",
    "footer_summary": (
        "Custom AI for banking, financial services and insurance. "
        "Headquartered in Singapore, serving clients worldwide."
    ),
    "uen": UEN,
    "insync_url": INSYNC_URL,
    "header_cta_label": "Book an assessment",
    "header_cta_url": "/contact",
    "calendar_url": CALENDAR_URL,
    "brochure_url": BROCHURE_URL,
    "ga4_measurement_id": GA4_MEASUREMENT_ID,
    "contact_email": CONTACT_EMAIL,
    "secondary_email": SECONDARY_EMAIL,
    "dpo_email": DPO_EMAIL,
    "phone": PHONE,
    "address": ADDRESS,
    "maps_url": MAPS_URL,
    "linkedin_url": LINKEDIN_URL,
    "youtube_url": YOUTUBE_URL,
    "response_sla": RESPONSE_SLA,
    "nda_note": "We'll happily sign an NDA before we look at any data.",
    "insync_badge_label": "DASCAIN product",
    "insync_card_title": "InSync — AI learning intelligence",
    "insync_home_summary": (
        "Our AI learning intelligence platform for colleges, universities and corporate L&D — "
        "including BFSI workforce training."
    ),
    "insync_solutions_summary": (
        "InSync is DASCAIN's AI learning intelligence platform. It helps colleges, universities and "
        "corporate learning teams — including banks and insurers training their workforce — "
        "understand how people learn, not just what they complete."
    ),
    "insync_about_summary": (
        "DASCAIN's AI learning intelligence platform for higher education and corporate L&D teams."
    ),
    "insync_card_cta_label": "Explore InSync ↗",
    "cta_band_heading": "Have a problem your data should be solving?",
    "cta_band_body": (
        "Book a free 45-minute AI Opportunity Assessment. You'll leave with 2–3 prioritised use "
        "cases, a feasibility view and an indicative plan."
    ),
    "cta_band_primary_label": "Book your assessment",
    "cta_band_primary_url": "/contact",
    "cta_band_secondary_label": "Download the brochure",
    "cta_band_secondary_url": BROCHURE_URL,
    "show_proof": SHOW_PROOF,
    "proof_metrics": [
        {"value": "[Metric]", "caption": "[Client type · Region]"},
        {"value": "[Metric]", "caption": "[Client type · Region]"},
        {"value": "[Metric]", "caption": "[Client type · Region]"},
    ],
    "proof_testimonial_quote": "[Testimonial quote]",
    "proof_testimonial_author": "[Name, Title, Company]",
}

# ── Every Editable Page Section Across All 12 Pages ──────────────────────────
DEFAULT_PAGE_SECTIONS = [
    # HOME (/)
    {
        "page_slug": "home",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "Data Science And Intelligence · Global BFSI · Singapore HQ",
        "heading": "Custom AI, built by people who",
        "heading_highlight": "know banking.",
        "subheading": (
            "DASCAIN designs, builds and runs machine-learning and GenAI solutions shaped around "
            "your data, your workflows and your regulators — for banks, lenders, insurers, wealth "
            "managers and fintechs across APAC, the Middle East, the UK & Europe, the US and India."
        ),
        "primary_cta_label": "Book a free AI Opportunity Assessment",
        "primary_cta_url": "/contact",
        "secondary_cta_label": "Explore solutions",
        "secondary_cta_url": "/solutions",
        "chips": ["Credit risk", "Fraud & AML", "Collections", "Insurance", "Wealth", "GenAI copilots"],
        "items": [
            {"label": "Decisions", "value": "Reason codes"},
            {"label": "Controls", "value": "Drift checks"},
            {"label": "Ownership", "value": "Client VPC"},
        ],
        "note": "Credit risk model · Explainable · Monitored",
    },
    {
        "page_slug": "home",
        "section_key": "trust_strip",
        "order": 2,
        "heading": "Built by practitioners with experience in credit risk, lending, fraud and data engineering.",
        "note": "Examples of frameworks we design for. Not a certification.",
        "chips": ["MAS", "RBI", "FCA/PRA", "EU AI Act", "SR 11-7"],
    },
    {
        "page_slug": "home",
        "section_key": "problem_promise",
        "order": 3,
        "eyebrow": "Why Custom AI",
        "heading": "Off-the-shelf AI wasn't built for your portfolio.",
        "body": (
            "Every bank, lender and insurer has different customers, products and risk appetite — "
            "and a regulator who expects you to explain every model. Generic tools give everyone "
            "the same answers. DASCAIN builds AI around what makes your institution different, "
            "and hands you models you can explain, govern and own."
        ),
    },
    {
        "page_slug": "home",
        "section_key": "solutions_header",
        "order": 4,
        "eyebrow": "Solutions",
        "heading": "What we build",
        "primary_cta_label": "View all solutions →",
        "primary_cta_url": "/solutions",
    },
    {
        "page_slug": "home",
        "section_key": "industries_header",
        "order": 5,
        "eyebrow": "Industries",
        "heading": "Built for financial services",
        "primary_cta_label": "Explore all industries →",
        "primary_cta_url": "/industries",
    },
    {
        "page_slug": "home",
        "section_key": "how_we_work_header",
        "order": 6,
        "eyebrow": "How We Work",
        "heading": "From first conversation to production AI — in weeks, not quarters.",
        "note": "Indicative timelines; scope is agreed in Discover.",
        "primary_cta_label": "See deliverables & engagement models →",
        "primary_cta_url": "/how-we-work",
    },
    {
        "page_slug": "home",
        "section_key": "why_dascain_header",
        "order": 7,
        "eyebrow": "Why DASCAIN",
        "heading": "Why DASCAIN",
        "subheading": "Practitioners first. Engineers always.",
    },
    {
        "page_slug": "home",
        "section_key": "responsible_ai_teaser",
        "order": 8,
        "eyebrow": "Responsible AI & Security",
        "heading": "Responsible AI, built in — not bolted on.",
        "body": (
            "Explainability, documentation, fairness testing, human oversight and monitoring come "
            "as standard — designed to support your obligations under frameworks such as MAS FEAT "
            "and AI Risk Management Guidelines, RBI's responsible-AI guidance, FCA/PRA model-risk "
            "expectations, the EU AI Act and SR 11-7."
        ),
        "primary_cta_label": "Our approach to responsible AI & security →",
        "primary_cta_url": "/responsible-ai",
        "note": "We support your compliance programme; regulatory accountability remains with your institution.",
    },
    {
        "page_slug": "home",
        "section_key": "founder_strip",
        "order": 9,
        "eyebrow": "Leadership",
        "heading": "Founded by practitioners",
        "body": (
            "DASCAIN was co-founded by Gunjan Dadhich, who brings 12+ years across AI, data and "
            "software engineering — including credit-risk work with HDFC Bank, AU Small Finance "
            "Bank and Syntel, five years leading data teams, and senior data-science leadership "
            "at BTS since 2019."
        ),
        "primary_cta_label": "Meet the team →",
        "primary_cta_url": "/about",
    },
    {
        "page_slug": "home",
        "section_key": "faq_header",
        "order": 10,
        "eyebrow": "FAQ",
        "heading": "Common questions",
    },
    # SOLUTIONS (/solutions)
    {
        "page_slug": "solutions",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "Solutions",
        "heading": "Custom AI solutions, from first model to production",
        "subheading": (
            "Every engagement starts with a business outcome — lower losses, fewer false alerts, "
            "faster decisions, better retention. Choose a starting point; we'll shape the solution "
            "around your data and your controls."
        ),
    },
    {
        "page_slug": "solutions",
        "section_key": "services_header",
        "order": 2,
        "eyebrow": "Services",
        "heading": "Custom AI & data engineering services",
    },
    {
        "page_slug": "solutions",
        "section_key": "products_header",
        "order": 3,
        "eyebrow": "Products",
        "heading": "Products from DASCAIN",
    },
    # INDUSTRIES (/industries)
    {
        "page_slug": "industries",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "Industries",
        "heading": "AI for every corner of financial services",
        "subheading": (
            "We've built models inside banks and lenders. We know what it takes for AI to clear "
            "a credit committee, a model-risk review and an audit — anywhere in the world."
        ),
    },
    # CASE STUDIES (/case-studies)
    {
        "page_slug": "case-studies",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "Case Studies",
        "heading": "Case studies",
        "subheading": "Real-world financial-services AI engagements, documented with outcomes, architecture and governance controls.",
    },
    {
        "page_slug": "case-studies",
        "section_key": "empty_state",
        "order": 2,
        "body": "Case studies are being prepared. In the meantime, book an assessment to hear how we've approached similar problems.",
        "primary_cta_label": "Book an assessment",
        "primary_cta_url": "/contact",
    },
    # HOW WE WORK (/how-we-work)
    {
        "page_slug": "how-we-work",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "How We Work",
        "heading": "A simple, low-risk path to production AI",
        "subheading": "We start small, measure against your current baseline and scale only when the numbers and controls justify production investment.",
    },
    {
        "page_slug": "how-we-work",
        "section_key": "deliverables_header",
        "order": 2,
        "eyebrow": "Deliverables",
        "heading": "What you get",
    },
    {
        "page_slug": "how-we-work",
        "section_key": "engagement_header",
        "order": 3,
        "eyebrow": "Engagement models",
        "heading": "Structured around your stage",
    },
    {
        "page_slug": "how-we-work",
        "section_key": "working_globally",
        "order": 4,
        "heading": "Working globally",
        "body": "Remote-first delivery from Singapore, with on-site workshops as needed. Your data can stay in your environment.",
    },
    # RESPONSIBLE AI (/responsible-ai)
    {
        "page_slug": "responsible-ai",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "Responsible AI & Security",
        "heading": "Responsible AI and security, built into every engagement",
        "subheading": "Financial institutions cannot afford opaque models or unclear data boundaries. Governance, explainability and security are designed into our engineering process from day one.",
    },
    {
        "page_slug": "responsible-ai",
        "section_key": "principles_header",
        "order": 2,
        "eyebrow": "Core principles",
        "heading": "Six principles behind every model",
    },
    {
        "page_slug": "responsible-ai",
        "section_key": "in_practice",
        "order": 3,
        "eyebrow": "Engineering controls",
        "heading": "In practice",
        "items": [
            "Model documentation and lineage",
            "Bias and fairness testing",
            "Reason codes and explainability",
            "Human-in-the-loop design",
            "Drift and performance monitoring",
            "GenAI evaluation, guardrails and red-teaming",
            "Audit logs",
        ],
    },
    {
        "page_slug": "responsible-ai",
        "section_key": "security",
        "order": 4,
        "eyebrow": "Information security",
        "heading": "How we protect your data",
        "items": [
            "NDAs as standard",
            "Least-privilege access",
            "Encryption in transit and at rest",
            "Work inside client environments/VPCs",
            "Client data never used to train models for others",
        ],
    },
    {
        "page_slug": "responsible-ai",
        "section_key": "regulatory",
        "order": 5,
        "eyebrow": "Global coverage",
        "heading": "Regulatory landscape we design for (examples, not certifications)",
        "note": "We support your compliance programme; regulatory accountability remains with your institution. This page is not legal advice.",
    },
    # ABOUT (/about)
    {
        "page_slug": "about",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "About DASCAIN",
        "heading": "Data Science And Intelligence — that's our name, and our method.",
        "subheading": (
            "DASCAIN Pte. Ltd. is a Singapore-headquartered AI company that builds custom AI for "
            "banking, financial services and insurance worldwide. We were founded on a simple "
            "observation: the AI that creates real value is rarely generic. It is built around a "
            "specific portfolio, customer base and set of rules — by people who understand them."
        ),
    },
    {
        "page_slug": "about",
        "section_key": "team_header",
        "order": 2,
        "eyebrow": "Leadership & Team",
        "heading": "Built by senior practitioners",
    },
    {
        "page_slug": "about",
        "section_key": "values_header",
        "order": 3,
        "eyebrow": "How we think",
        "heading": "Our values",
    },
    {
        "page_slug": "about",
        "section_key": "locations",
        "order": 4,
        "eyebrow": "Locations",
        "heading": "Singapore headquarters, global delivery",
        "body": "Serving APAC, the Middle East, the UK & Europe, the US and India.",
    },
    # INSIGHTS (/insights)
    {
        "page_slug": "insights",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "Insights",
        "heading": "Insights on AI in financial services",
        "subheading": "Practitioner notes on credit modelling, financial-crime analytics, GenAI governance and production MLOps.",
    },
    {
        "page_slug": "insights",
        "section_key": "newsletter",
        "order": 2,
        "eyebrow": "Newsletter",
        "heading": "Get new articles when published",
        "body": "Occasional practitioner notes on AI in banking and insurance. No spam.",
    },
    # CAREERS (/careers)
    {
        "page_slug": "careers",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "Careers",
        "heading": "Build AI that financial institutions trust",
        "subheading": "We're a team of data scientists and software engineers who like hard, real problems. If you want to work on credit, fraud and GenAI systems that go to production — with senior people — talk to us.",
    },
    {
        "page_slug": "careers",
        "section_key": "open_roles",
        "order": 2,
        "eyebrow": "Open roles",
        "heading": "Current openings",
        "note": "No open roles right now — send us your profile.",
    },
    # CONTACT (/contact)
    {
        "page_slug": "contact",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "AI Opportunity Assessment",
        "heading": "Let's look at your problem together",
        "subheading": "Tell us about your institution and the challenge you're facing. A senior data scientist will reply within [1 business day].",
    },
    {
        "page_slug": "contact",
        "section_key": "next_steps",
        "order": 2,
        "eyebrow": "Process",
        "heading": "What happens next",
        "items": [
            "We reply within [1 business day]",
            "45-minute assessment call with a senior data scientist",
            "Written summary with 2–3 prioritised use cases",
        ],
    },
    # THANK YOU (/thank-you)
    {
        "page_slug": "thank-you",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "Assessment requested",
        "heading": "Thank you — we'll be in touch within [1 business day].",
        "body": "A senior data scientist from DASCAIN will review your details and follow up to arrange your free 45-minute AI Opportunity Assessment.",
        "primary_cta_label": "Pick a time now ↗",
        "primary_cta_url": CALENDAR_URL,
        "secondary_cta_label": "Return to homepage",
        "secondary_cta_url": "/",
    },
    # 404 PAGE
    {
        "page_slug": "404",
        "section_key": "hero",
        "order": 1,
        "eyebrow": "404 · DASCAIN",
        "heading": "This page has moved.",
        "body": "The page you're looking for may have been part of our previous site.",
        "primary_cta_label": "Go to homepage",
        "primary_cta_url": "/",
        "secondary_cta_label": "Explore InSync ↗",
        "secondary_cta_url": INSYNC_URL,
    },
]

# ── Solutions (7 Services) ────────────────────────────────────────────────────
DEFAULT_SOLUTIONS = [
    {
        "slug": "credit-risk",
        "title": "Credit Risk & Decisioning",
        "short_desc": "Scorecards, PD/LGD/EAD, early-warning and collections models, with explainable decisions.",
        "icon": "shield-check",
        "show_on_home": True,
        "order": 1,
        "h1": "Credit decisions you can trust — and explain.",
        "sub": "We build custom credit-risk models shaped around your portfolio, underwriting policy and model-risk governance — from origination to collections.",
        "cta_label": "Book an assessment",
        "cta_url": "/contact",
        "problems": [
            {"title": "Scorecards built for last cycle's customers", "desc": "Legacy scorecards drift as borrower behaviour, macro conditions and product mixes evolve."},
            {"title": "Thin-file and new-to-credit applicants", "desc": "Standard bureau rules reject creditworthy borrowers when alternative signals go unused."},
            {"title": "Collections teams chasing the wrong accounts", "desc": "Unprioritised delinquency queues waste agent capacity and increase roll-rates."},
        ],
        "what_we_build": [
            "Application, behavioural and collections scorecards",
            "PD, LGD and EAD models (IFRS 9 / ECL support)",
            "Alternative-data and thin-file underwriting",
            "Early-warning signals",
            "Limit and pricing strategies",
            "Champion–challenger frameworks",
            "Monitoring dashboards (PSI, Gini/KS, override rates)",
        ],
        "governance": (
            "Every credit model is delivered with full methodology documentation, reason codes, "
            "monotonicity and stability checks, bias testing and validation artefacts designed to "
            "support internal model-risk review and regulatory expectations such as MAS, RBI, "
            "PRA SS1/23, SR 11-7 and the EU AI Act."
        ),
        "related_industries": ["banking", "lending-nbfc", "fintech"],
    },
    {
        "slug": "fraud-aml",
        "title": "Fraud & Financial-Crime Analytics",
        "short_desc": "Fraud detection, AML transaction-monitoring analytics, mule and network detection, alert prioritisation.",
        "icon": "scan-search",
        "show_on_home": True,
        "order": 2,
        "h1": "Fewer false alerts. Faster, explainable decisions.",
        "sub": "Machine-learning and graph analytics tailored to your payment rails, typologies and investigation workflows — built so analysts and compliance teams can trace every flag.",
        "cta_label": "Book an assessment",
        "cta_url": "/contact",
        "problems": [
            {"title": "Alert overload", "desc": "Static rules flood financial-crime teams with false positives while genuine risk hides in the noise."},
            {"title": "New fraud and mule typologies", "desc": "Coordinated mule networks and fast-moving payment scams evade isolated transaction thresholds."},
            {"title": "Black-box tools compliance can't explain", "desc": "Opaque vendor scores fail audit scrutiny when investigators cannot see why an alert fired."},
        ],
        "what_we_build": [
            "Transaction and application fraud models",
            "AML transaction-monitoring analytics and threshold tuning",
            "Mule-account and network (graph) analytics",
            "Alert scoring and prioritisation",
            "Investigator dashboards and GenAI case summaries",
        ],
        "governance": (
            "Models are built with transparent feature attribution, auditable threshold-tuning "
            "evidence, clear human-in-the-loop escalation workflows and ongoing performance tracking "
            "designed to support financial-crime compliance programmes."
        ),
        "related_industries": ["banking", "fintech", "lending-nbfc"],
    },
    {
        "slug": "customer-intelligence",
        "title": "Customer Intelligence & Growth",
        "short_desc": "Propensity, next-best-action, churn, lapse and lifetime-value models.",
        "icon": "users",
        "show_on_home": True,
        "order": 3,
        "h1": "Know which customers to grow, keep and serve next.",
        "sub": "Turn transaction, policy and interaction data into practical retention, cross-sell and relationship-manager prioritisation models.",
        "cta_label": "Book an assessment",
        "cta_url": "/contact",
        "problems": [
            {"title": "Untargeted campaigns with low conversion", "desc": "Broad product pushes fatigue customers and dilute marketing and RM effort."},
            {"title": "Preventable attrition and policy lapses", "desc": "Teams often spot disengagement only after deposits move or renewals lapse."},
            {"title": "Disconnected product silos", "desc": "Customer signals sit across cards, deposits, lending and wealth without a unified view."},
        ],
        "what_we_build": [
            "Segmentation",
            "Propensity and next-best-action",
            "Churn and insurance-lapse prediction",
            "Lifetime value",
            "Campaign uplift measurement",
            "RM and agent prioritisation",
        ],
        "governance": (
            "Designed with consent awareness, fair-treatment checks, clear eligibility guardrails "
            "and holdout uplift measurement so commercial decisions remain transparent and auditable."
        ),
        "related_industries": ["banking", "insurance", "wealth-capital-markets", "retail"],
    },
    {
        "slug": "genai",
        "title": "GenAI Copilots & Document Intelligence",
        "short_desc": "Governed assistants for RMs, underwriters, claims and ops teams; extraction from statements, KYC and claims files.",
        "icon": "bot",
        "show_on_home": True,
        "order": 4,
        "h1": "GenAI your risk team will sign off.",
        "sub": "Private, grounded generative AI assistants and document-extraction pipelines built with evaluation harnesses, access controls and human review from day one.",
        "cta_label": "Book an assessment",
        "cta_url": "/contact",
        "problems": [
            {"title": "Pilots that stall at risk and security review", "desc": "Unchecked prompts, hallucinated policy answers and unclear data boundaries block production sign-off."},
            {"title": "Manual document processing bottlenecks", "desc": "Underwriters, ops and KYC teams spend hours extracting data from statements, payslips and claims files."},
            {"title": "Fragmented institutional knowledge", "desc": "RMs and service teams struggle to locate current policy clauses and product rules under time pressure."},
        ],
        "what_we_build": [
            "Retrieval-augmented assistants on policies, products and procedures",
            "RM, underwriter and claims copilots",
            "Extraction from bank statements, payslips, KYC, trade and claims documents",
            "Summarisation and drafting with human review",
            "Evaluation, guardrails, access control and audit logs",
            "Deployment in your cloud or on-premise",
        ],
        "governance": (
            "Built inside your cloud or VPC with source citations, role-based access control, "
            "automated groundedness evaluation, prompt-injection guardrails, red-teaming and "
            "complete audit logs. Client data is never used to train models for others."
        ),
        "related_industries": ["banking", "insurance", "wealth-capital-markets", "lending-nbfc"],
    },
    {
        "slug": "forecasting-pricing",
        "title": "Forecasting & Pricing",
        "short_desc": "Portfolio, liquidity and cash-flow forecasting; risk-based pricing; retail demand and markdowns.",
        "icon": "trending-up",
        "show_on_home": True,
        "order": 5,
        "h1": "Sharper forecasts, smarter prices.",
        "sub": "Quantify future portfolio losses, cash flows, pricing elasticity and SKU-level demand with models calibrated to real operational constraints.",
        "cta_label": "Book an assessment",
        "cta_url": "/contact",
        "problems": [
            {"title": "Spreadsheet forecasts that break under volatility", "desc": "Manual projections struggle to incorporate macro scenarios and granular segment shifts."},
            {"title": "Flat pricing that misprices risk or demand", "desc": "Coarse pricing bands leave margin on the table or attract adverse selection."},
            {"title": "Inventory and liquidity mismatches", "desc": "Inaccurate demand or cash-flow forecasts tie up capital and erode unit economics."},
        ],
        "what_we_build": [
            "Portfolio, delinquency and loss forecasting",
            "Liquidity and cash-flow forecasting",
            "Risk-based pricing",
            "Insurance pricing support",
            "Retail demand, replenishment and markdown optimisation",
        ],
        "governance": (
            "Backtested against historical baselines and stress scenarios with clear driver "
            "decompositions, sensitivity documentation and fairness reviews for pricing decisions."
        ),
        "related_industries": ["banking", "lending-nbfc", "insurance", "retail"],
    },
    {
        "slug": "data-mlops",
        "title": "Data Engineering & MLOps",
        "short_desc": "Pipelines, feature stores, deployment, monitoring and retraining.",
        "icon": "database",
        "show_on_home": True,
        "order": 6,
        "h1": "Models that keep working after go-live.",
        "sub": "Production-grade data pipelines, feature engineering, API/batch deployment and automated drift monitoring built inside your cloud or on-premise stack.",
        "cta_label": "Book an assessment",
        "cta_url": "/contact",
        "problems": [
            {"title": "Notebooks that never become reliable services", "desc": "Promising models fail to reach production without reproducible pipelines and engineering rigour."},
            {"title": "Silent model decay in production", "desc": "Without drift alerts, data-quality checks and retraining workflows, accuracy erodes unnoticed."},
            {"title": "Fragile training–serving skew", "desc": "Inconsistent feature definitions between offline training and live scoring introduce hidden errors."},
        ],
        "what_we_build": [
            "Data pipelines and feature stores",
            "Deployment (APIs, batch, streaming)",
            "Monitoring, drift detection and alerting",
            "Retraining pipelines",
            "Model registry and lineage",
            "On AWS, Azure, Google Cloud, Databricks, Snowflake or on-premise",
        ],
        "governance": (
            "Enforces versioned data and model lineage, automated validation gates, CI/CD "
            "reproducibility and role-based access controls so every production score is traceable."
        ),
        "related_industries": ["banking", "fintech", "insurance", "retail"],
    },
    {
        "slug": "ai-governance",
        "title": "AI Strategy & Governance",
        "short_desc": "AI inventories, risk assessment, documentation, fairness testing and monitoring.",
        "icon": "scale",
        "show_on_home": False,
        "order": 7,
        "h1": "A clear, governed path from AI ideas to value.",
        "sub": "Practical AI governance, risk-materiality frameworks and validation readiness built by practitioners who have taken models through real bank reviews.",
        "cta_label": "Book an assessment",
        "cta_url": "/contact",
        "problems": [
            {"title": "Unclear prioritisation across competing AI ideas", "desc": "Teams invest in high-effort pilots without verifying data readiness or business return."},
            {"title": "Fragmented model inventories and documentation", "desc": "Risk committees lack visibility into where ML and GenAI are used and how materiality is assessed."},
            {"title": "Evolving global AI expectations", "desc": "Institutions operating across jurisdictions must align controls across MAS, RBI, EU AI Act, PRA and SR 11-7."},
        ],
        "what_we_build": [
            "Use-case discovery and prioritisation",
            "AI inventory and risk-materiality assessment",
            "Model documentation packs",
            "Fairness and explainability testing",
            "Monitoring and lifecycle controls",
            "Readiness reviews against your chosen framework (e.g. MAS, RBI, EU AI Act, SR 11-7)",
        ],
        "governance": (
            "We support your compliance programme; we do not provide legal advice or certification. "
            "Every governance deliverable is structured for direct use by your risk, validation and audit teams."
        ),
        "related_industries": ["banking", "lending-nbfc", "insurance", "wealth-capital-markets"],
    },
]

# ── Industries (6) ────────────────────────────────────────────────────────────
DEFAULT_INDUSTRIES = [
    {
        "slug": "banking",
        "title": "Banking",
        "short_desc": "Retail, SME and corporate banking.",
        "icon": "landmark",
        "secondary": False,
        "order": 1,
        "h1": "AI for retail, SME and corporate banking.",
        "sub": "Custom credit, financial-crime, customer and GenAI systems shaped around your portfolios, legacy cores and model-risk standards.",
        "cta_label": "Book a free AI Opportunity Assessment",
        "cta_url": "/contact",
        "challenges": [
            {"title": "Margin pressure and rising credit costs", "desc": "Balancing portfolio growth with disciplined underwriting and early intervention across cycles."},
            {"title": "Financial-crime complexity", "desc": "Managing rising transaction volumes, mule networks and alert backlogs without compromising auditability."},
            {"title": "GenAI pilots that never reach production", "desc": "Bridging the gap between demos and governed assistants that pass security, risk and compliance review."},
        ],
        "use_cases": [
            "Credit scorecards and PD models",
            "Early-warning systems",
            "Collections prioritisation",
            "Fraud and AML analytics",
            "Customer propensity and churn",
            "RM copilots",
            "Document intelligence for onboarding and trade",
            "Liquidity and deposit forecasting",
            "Regulatory-reporting data quality",
        ],
        "regulatory": "Designed to support model-risk and AI-governance expectations such as MAS (Singapore), RBI (India), PRA SS1/23 (UK), SR 11-7 (US) and the EU AI Act's requirements for credit-scoring systems.",
        "related_solutions": ["credit-risk", "fraud-aml", "genai", "ai-governance"],
    },
    {
        "slug": "lending-nbfc",
        "title": "Lending & NBFC",
        "short_desc": "NBFCs, finance companies, consumer, SME and digital lenders.",
        "icon": "hand-coins",
        "secondary": False,
        "order": 2,
        "h1": "Faster, fairer lending decisions — at lower risk.",
        "sub": "For NBFCs, licensed finance companies, consumer and SME lenders, BNPL, microfinance and digital lenders seeking sharper underwriting and collections.",
        "cta_label": "Book a free AI Opportunity Assessment",
        "cta_url": "/contact",
        "challenges": [
            {"title": "Serving thin-file and emerging borrowers", "desc": "Turning bank statements, cash-flow signals and alternative data into dependable credit decisions."},
            {"title": "Controlling early delinquency and fraud", "desc": "Detecting first-payment default and onboarding fraud before balances scale."},
            {"title": "Scaling collections efficiently", "desc": "Directing digital nudges, calls and field capacity to accounts with the highest recovery impact."},
        ],
        "use_cases": [
            "Application and behaviour scorecards",
            "Alternative-data underwriting",
            "Bank-statement and income analysis",
            "Fraud at onboarding",
            "Collections strategy and recovery prediction",
            "Portfolio monitoring",
            "Co-lending and partner risk analytics",
        ],
        "regulatory": "Designed to support responsible-lending, fair-decisioning and model-risk governance expectations across jurisdictions including RBI, MAS, FCA and US fair-lending frameworks.",
        "related_solutions": ["credit-risk", "fraud-aml", "forecasting-pricing", "data-mlops"],
    },
    {
        "slug": "insurance",
        "title": "Insurance",
        "short_desc": "Underwriting, claims and retention.",
        "icon": "umbrella",
        "secondary": False,
        "order": 3,
        "h1": "AI across underwriting, claims and customer retention.",
        "sub": "Practical machine-learning and document-intelligence systems for life, health, general and commercial insurers.",
        "cta_label": "Book a free AI Opportunity Assessment",
        "cta_url": "/contact",
        "challenges": [
            {"title": "Claims leakage and manual triage", "desc": "Slow, document-heavy claims reviews increase loss adjustment expense and customer friction."},
            {"title": "Policy lapse and renewal pressure", "desc": "Identifying at-risk policyholders early enough for proactive retention action."},
            {"title": "Pricing and underwriting precision", "desc": "Incorporating granular risk signals while keeping models explainable for actuaries and regulators."},
        ],
        "use_cases": [
            "Underwriting risk scoring",
            "Claims triage and fraud detection",
            "Claims document intelligence",
            "Lapse and renewal prediction",
            "Agent and channel analytics",
            "Pricing support",
            "Customer-service copilots",
        ],
        "regulatory": "Designed to support fairness, explainability, policyholder-protection and data-privacy expectations across regimes such as MAS FEAT, FCA Consumer Duty, Solvency/actuarial governance and GDPR/PDPA.",
        "related_solutions": ["genai", "customer-intelligence", "forecasting-pricing", "fraud-aml"],
    },
    {
        "slug": "wealth-capital-markets",
        "title": "Wealth & Capital Markets",
        "short_desc": "Advice, distribution and operations at scale.",
        "icon": "line-chart",
        "secondary": False,
        "order": 4,
        "h1": "Personalised advice and smarter operations at scale.",
        "sub": "Equip relationship managers, advisers and operations teams with governed copilots, client-retention models and automated research workflows.",
        "cta_label": "Book a free AI Opportunity Assessment",
        "cta_url": "/contact",
        "challenges": [
            {"title": "Relationship-manager capacity constraints", "desc": "Advisers spend disproportionate time preparing meetings, reviewing research and documenting suitability."},
            {"title": "Silent AUM attrition", "desc": "Detecting subtle shifts in client engagement before assets move elsewhere."},
            {"title": "Strict suitability and audit standards", "desc": "Every recommendation and drafted summary must respect client mandates and compliance controls."},
        ],
        "use_cases": [
            "Next-best-action and product propensity",
            "RM and adviser copilots",
            "Client churn and AUM-at-risk",
            "Portfolio and market analytics",
            "Suitability and documentation support",
            "Research summarisation",
            "Operations and reconciliation automation",
        ],
        "regulatory": "Designed to support suitability documentation, adviser oversight, audit-trail retention and data-confidentiality controls across wealth and capital-markets regulators.",
        "related_solutions": ["customer-intelligence", "genai", "ai-governance", "data-mlops"],
    },
    {
        "slug": "fintech",
        "title": "Fintech",
        "short_desc": "Payments, lending, insurtech and wealthtech.",
        "icon": "smartphone",
        "secondary": False,
        "order": 5,
        "h1": "Senior AI talent for fast-moving fintechs.",
        "sub": "Start with a fixed-scope pilot; scale with a dedicated DASCAIN pod. Built for payments, embedded lending, insurtech and wealthtech teams.",
        "cta_label": "Book a free AI Opportunity Assessment",
        "cta_url": "/contact",
        "challenges": [
            {"title": "Shipping production models without a 12-month hiring cycle", "desc": "Accessing senior BFSI data scientists and ML engineers immediately on high-impact use cases."},
            {"title": "Real-time fraud and credit decisions at scale", "desc": "Balancing low-latency customer onboarding with strong loss and financial-crime controls."},
            {"title": "Meeting bank-partner and licensing scrutiny", "desc": "Demonstrating clean documentation, explainability and monitoring to sponsor banks and regulators."},
        ],
        "use_cases": [
            "Real-time fraud scoring",
            "Credit decisioning for embedded finance",
            "AML analytics",
            "Customer growth models",
            "GenAI support assistants",
            "Data platforms and MLOps that scale with you",
        ],
        "regulatory": "Designed to support sponsor-bank due diligence, payment-institution licensing expectations and responsible-AI governance as you scale across markets.",
        "related_solutions": ["fraud-aml", "credit-risk", "data-mlops", "genai"],
    },
    {
        "slug": "retail",
        "title": "Retail",
        "short_desc": "Demand, pricing and customer analytics.",
        "icon": "shopping-bag",
        "secondary": True,
        "order": 6,
        "h1": "Retail AI that pays for itself in weeks.",
        "sub": "Practical forecasting, pricing, replenishment and customer analytics for retailers and consumer brands — including retail credit and BNPL.",
        "cta_label": "Book a free AI Opportunity Assessment",
        "cta_url": "/contact",
        "challenges": [
            {"title": "Stock-outs alongside excess inventory", "desc": "Granular SKU-store volatility erodes margin when replenishment relies on static averages."},
            {"title": "Inefficient markdowns and promotions", "desc": "Untargeted discounting reduces gross margin without measuring true incremental uplift."},
            {"title": "Customer churn and fragmented loyalty data", "desc": "Understanding lifetime value and purchase frequency across online and store channels."},
        ],
        "use_cases": [
            "SKU-store demand forecasting",
            "Replenishment",
            "Markdown and price optimisation",
            "Promotion uplift",
            "Customer segmentation, churn and CLV",
            "Retail credit and BNPL risk",
        ],
        "regulatory": "Designed to support consumer data-protection expectations (such as PDPA, DPDP Act and GDPR) and transparent credit governance for retail finance and BNPL programmes.",
        "related_solutions": ["forecasting-pricing", "customer-intelligence", "credit-risk", "data-mlops"],
    },
]

DEFAULT_PROCESS_STEPS = [
    {"number": "01", "title": "Discover", "duration": "1–2 weeks", "order": 1, "desc": "Workshops with business, risk and technology teams. We map use cases, check data readiness and agree success metrics.", "deliverables": "Use-case shortlist, data-readiness report, success metrics, plan"},
    {"number": "02", "title": "Prototype", "duration": "3–6 weeks", "order": 2, "desc": "A working model or copilot on your data, measured against your current baseline.", "deliverables": "Working model or copilot, results vs baseline, go/no-go recommendation"},
    {"number": "03", "title": "Deploy", "duration": "6–12 weeks", "order": 3, "desc": "Production build, integration with your systems, documentation and validation support.", "deliverables": "Production code, integration, documentation pack, validation support"},
    {"number": "04", "title": "Support", "duration": "Ongoing", "order": 4, "desc": "Monitoring, drift alerts, retraining and knowledge transfer so your team owns the outcome.", "deliverables": "Monitoring, retraining, [SLA]"},
]

DEFAULT_WHY_ITEMS = [
    {"title": "Domain depth, not just code", "order": 1, "desc": "We've worked on credit risk, lending and data problems from the inside. We understand scorecards, delinquency, validation and the business behind them."},
    {"title": "Custom, and yours", "order": 2, "desc": "Built around your data, products and processes. You own the models, code and documentation."},
    {"title": "Senior people on your project", "order": 3, "desc": "Founder-led delivery by experienced data scientists and software engineers."},
    {"title": "Fast, right-sized engagements", "order": 4, "desc": "Start with a focused prototype; scale only when the numbers justify it."},
    {"title": "Global reach, Singapore discipline", "order": 5, "desc": "Headquartered in Singapore, working remotely and on-site with clients worldwide."},
]

DEFAULT_ENGAGEMENT_MODELS = [
    {"title": "Fixed-scope pilot", "order": 1, "desc": "A bounded Discover and Prototype engagement with agreed success metrics, fixed timeline and clear go/no-go evidence before scaling."},
    {"title": "Project delivery", "order": 2, "desc": "End-to-end build, system integration, model documentation and handover for a defined production AI use case."},
    {"title": "Dedicated AI pod", "order": 3, "desc": "Senior data scientists and ML engineers embedded alongside your product, risk and engineering teams across a multi-use-case roadmap."},
    {"title": "Advisory & model-validation support", "order": 4, "desc": "Independent technical reviews, documentation uplift, explainability and fairness testing, and AI-governance readiness."},
]

DEFAULT_RESPONSIBLE_AI_PRINCIPLES = [
    {"title": "Fairness", "order": 1, "desc": "Systematic bias testing across protected and proxy attributes before deployment and during monitoring."},
    {"title": "Explainability", "order": 2, "desc": "Clear global and local reason codes so credit officers, investigators, customers and auditors understand model outputs."},
    {"title": "Accountability", "order": 3, "desc": "Named model owners, complete methodology documentation, lineage tracking and clear approval gates."},
    {"title": "Privacy", "order": 4, "desc": "Data minimisation, least-privilege access, encryption and strict isolation inside client environments."},
    {"title": "Robustness", "order": 5, "desc": "Stress testing, out-of-time validation, drift monitoring and fallback controls for edge cases."},
    {"title": "Human oversight", "order": 6, "desc": "Human-in-the-loop review, override tracking and escalation paths for material decisions."},
]

DEFAULT_REGULATORY_REGIONS = [
    {"region": "Singapore", "order": 1, "frameworks": "MAS FEAT, Veritas, Guidelines on AI Risk Management, PDPA"},
    {"region": "India", "order": 2, "frameworks": "RBI responsible-AI and model-risk guidance, DPDP Act"},
    {"region": "UK", "order": 3, "frameworks": "FCA Consumer Duty, PRA SS1/23, UK GDPR"},
    {"region": "EU", "order": 4, "frameworks": "EU AI Act, GDPR, DORA"},
    {"region": "US", "order": 5, "frameworks": "SR 11-7 / OCC model-risk guidance, fair-lending laws"},
    {"region": "Middle East", "order": 6, "frameworks": "Central-bank AI and data-protection rules"},
]

DEFAULT_TEAM_MEMBERS = [
    {
        "name": "Gunjan Dadhich",
        "role": "Co-founder",
        "bio": (
            "12+ years in AI, data and software engineering; Senior Data Scientist / Associate "
            "Director at BTS since 2019; earlier credit-risk work with HDFC Bank, AU Small "
            "Finance Bank and Syntel; five years leading data teams."
        ),
        "photo_url": "",
        "linkedin_url": FOUNDER_LINKEDIN_URL,
        "show_on_home": True,
        "order": 1,
    },
]

DEFAULT_VALUES = [
    {"text": "Custom beats generic where your edge lives", "order": 1},
    {"text": "Explainable beats impressive", "order": 2},
    {"text": "Production beats pilots", "order": 3},
    {"text": "Senior people do the work", "order": 4},
]

DEFAULT_FAQS = [
    {"question": 'What does "custom AI" mean?', "answer": "We build models and applications for your data, products and processes rather than configuring a generic platform. You own what we build.", "link_label": "", "link_url": "", "order": 1},
    {"question": "Do you work outside Singapore?", "answer": "Yes. We're headquartered in Singapore and work with financial institutions across APAC, the Middle East, the UK & Europe, the US and India — remotely and on-site.", "link_label": "", "link_url": "", "order": 2},
    {"question": "Do we need perfect data to start?", "answer": "No. Discover assesses what you have; we include data engineering where needed.", "link_label": "", "link_url": "", "order": 3},
    {"question": "How do you handle confidential data?", "answer": "Under NDA, with least-privilege access, and inside your environment where required. Your data is never used for other clients.", "link_label": "", "link_url": "", "order": 4},
    {"question": "Will your models pass our model-risk review?", "answer": "We build for review: documentation, explainability, validation evidence and monitoring are standard.", "link_label": "", "link_url": "", "order": 5},
    {"question": "What does it cost?", "answer": "The assessment is free. Discover and Prototype are fixed-scope, fixed-fee.", "link_label": "", "link_url": "", "order": 6},
    {"question": "What is InSync?", "answer": "InSync is DASCAIN's AI learning intelligence platform for education and corporate learning. Visit the InSync site to learn more.", "link_label": "Explore InSync ↗", "link_url": INSYNC_URL, "order": 7},
]

DEFAULT_CASE_STUDIES = [
    {
        "slug": "sample-template",
        "is_template": True,
        "is_published": True,
        "order": 1,
        "title": "[Client type] [achieved outcome] with [solution]",
        "industry": "[Industry]",
        "region": "[Region]",
        "solution": "[Solution]",
        "duration": "[Duration]",
        "stack": "[Stack]",
        "summary": "Sample case-study template showing how published client engagements will be structured.",
        "challenge": "[Challenge — client context, portfolio or operational problem, and constraints to be added upon client approval.]",
        "approach": "[Approach — Discover findings, data readiness, feature design, baseline comparison and stakeholder workshops.]",
        "solution_body": "[Solution — custom model or copilot architecture, integration into client workflows and monitoring controls.]",
        "metrics": ["[Metric]", "[Metric]", "[Metric]"],
        "governance": "[Governance — documentation pack, explainability, bias testing, validation artefacts and human oversight.]",
        "quote": "[Testimonial quote]",
        "quote_author": "[Name, Title]",
    }
]

DEFAULT_INSIGHT_CATEGORIES = [
    "All",
    "Credit Risk",
    "Financial Crime",
    "GenAI",
    "AI Governance",
    "Insurance",
    "Data & MLOps",
]

DEFAULT_INSIGHTS = [
    {
        "slug": "mas-eu-ai-act-sr-11-7-compared",
        "title": "What the new AI risk rules mean for model teams: MAS, EU AI Act and SR 11-7 compared",
        "category": "AI Governance",
        "status": "Coming soon",
        "author": "DASCAIN Research",
        "publish_date_label": "[Publish date]",
        "read_time": "[Read time]",
        "summary": "A practical comparison of model-risk and AI-governance expectations for banks operating across Singapore, Europe and the US.",
        "key_takeaways": [
            "How core validation, documentation and explainability controls overlap across MAS, EU AI Act and SR 11-7.",
            "Where credit-scoring and GenAI systems introduce additional oversight obligations.",
            "How model teams can build one coherent documentation pack rather than duplicating effort per jurisdiction.",
        ],
        "body": [
            "This article is currently being prepared by the DASCAIN team.",
            "It will break down practical implementation steps for model-risk, data-science and compliance leaders designing AI controls across jurisdictions.",
        ],
        "is_published": True,
        "order": 1,
    },
    {
        "slug": "five-checks-credit-scorecard-production",
        "title": "Five checks before you trust a credit scorecard in production",
        "category": "Credit Risk",
        "status": "Coming soon",
        "author": "DASCAIN Research",
        "publish_date_label": "[Publish date]",
        "read_time": "[Read time]",
        "summary": "What experienced credit-risk practitioners verify beyond AUC before putting a scorecard in front of real applicants.",
        "key_takeaways": [
            "Out-of-time stability and segment-level performance matter more than headline validation scores.",
            "Monitoring PSI, Gini/KS and underwriter override rates catches drift early.",
            "Clean reason codes and monotonic behaviour simplify credit-committee and model-risk review.",
        ],
        "body": [
            "This article is currently being prepared by the DASCAIN team.",
            "It will cover practical pre-deployment checks drawn from real banking and lending scorecard programmes.",
        ],
        "is_published": True,
        "order": 2,
    },
    {
        "slug": "build-vs-buy-custom-ai-banking",
        "title": "Build vs buy: where custom AI pays off in banking",
        "category": "Data & MLOps",
        "status": "Coming soon",
        "author": "DASCAIN Research",
        "publish_date_label": "[Publish date]",
        "read_time": "[Read time]",
        "summary": "A clear framework for deciding when off-the-shelf software is sufficient and when custom models create durable advantage.",
        "key_takeaways": [
            "Generic tools work well for commodity workflows but underperform where risk appetite and portfolio mix are unique.",
            "Ownership of models, code and documentation reduces long-term vendor lock-in and simplifies validation.",
            "Fixed-scope prototypes allow institutions to test custom ROI before committing to a full build.",
        ],
        "body": [
            "This article is currently being prepared by the DASCAIN team.",
            "It will share a pragmatic decision checklist for banking technology, risk and business leaders.",
        ],
        "is_published": True,
        "order": 3,
    },
    {
        "slug": "genai-copilots-banks-pilot-to-production",
        "title": "GenAI copilots in banks: from pilot to production safely",
        "category": "GenAI",
        "status": "Coming soon",
        "author": "DASCAIN Research",
        "publish_date_label": "[Publish date]",
        "read_time": "[Read time]",
        "summary": "How to design retrieval, evaluation harnesses, guardrails and human review so GenAI assistants earn risk-team sign-off.",
        "key_takeaways": [
            "Grounded retrieval with source citations and access control is essential for policy and RM copilots.",
            "Automated evaluation sets and red-teaming replace subjective demo reviews.",
            "Deploying inside your own cloud or VPC with full audit logs removes the main security blockers.",
        ],
        "body": [
            "This article is currently being prepared by the DASCAIN team.",
            "It will detail the engineering and governance blueprint DASCAIN uses to move financial-services GenAI into production.",
        ],
        "is_published": True,
        "order": 4,
    },
]

DEFAULT_LEGAL_PAGES = [
    {
        "slug": "privacy",
        "title": "Privacy Policy",
        "seo_title": "Privacy Policy | DASCAIN",
        "description": "How DASCAIN Pte. Ltd. collects, uses and safeguards personal data under PDPA, GDPR and UK GDPR.",
        "sections": [
            {"heading": "Who we are", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "What we collect", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "Why we use it", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "Legal bases (GDPR/UK GDPR)", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "PDPA consent and withdrawal", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "International transfers", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "Retention", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "Your rights", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "Contact our Data Protection Officer", "body": f"Data Protection Officer: {DPO_EMAIL}. [Legal text to be provided — reviewed by counsel]"},
        ],
    },
    {
        "slug": "cookies",
        "title": "Cookie Policy",
        "seo_title": "Cookie Policy | DASCAIN",
        "description": "How DASCAIN Pte. Ltd. uses essential and optional analytics cookies and how you can manage your preferences.",
        "sections": [
            {"heading": "What cookies we use", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "Essential cookies", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "Analytics cookies", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "Managing your preferences", "body": "[Legal text to be provided — reviewed by counsel]"},
        ],
    },
    {
        "slug": "terms",
        "title": "Terms of Use",
        "seo_title": "Terms of Use | DASCAIN",
        "description": "Terms governing use of the DASCAIN Pte. Ltd. website.",
        "sections": [
            {"heading": "Use of this website", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "Intellectual property", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "No legal or regulatory advice", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "Limitation of liability", "body": "[Legal text to be provided — reviewed by counsel]"},
            {"heading": "Governing law", "body": "[Legal text to be provided — reviewed by counsel]"},
        ],
    },
]

CONTACT_COUNTRIES = [
    "Singapore", "India", "United Kingdom", "United Arab Emirates", "Saudi Arabia",
    "United States", "Australia", "Hong Kong", "Malaysia", "Indonesia",
    "Germany", "France", "Netherlands", "Switzerland", "Other",
]

CONTACT_INDUSTRIES = [
    "Banking", "Lending & NBFC", "Insurance", "Wealth & Capital Markets",
    "Fintech", "Retail", "Other",
]

CONTACT_AREAS_OF_INTEREST = [
    "Credit risk", "Fraud & AML", "Customer intelligence", "GenAI",
    "Forecasting & pricing", "Data & MLOps", "AI governance",
]

CONTACT_REFERRAL_SOURCES = [
    "LinkedIn", "Search engine", "Colleague or referral",
    "Industry event or conference", "InSync", "Other",
]


def build_organization_jsonld(site):
    same_as = [u for u in (site.get("linkedin_url"), site.get("youtube_url")) if is_real_url(u)]
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": site["legal_name"],
        "alternateName": site["acronym_expansion"],
        "url": site["canonical_origin"],
        "logo": f"{site['canonical_origin']}{site['logo_url']}" if site["logo_url"].startswith("/") else site["logo_url"],
        "sameAs": same_as,
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Singapore",
            "addressCountry": "SG",
            "streetAddress": site["address"],
        },
        "areaServed": [
            "Singapore", "Asia Pacific", "Middle East",
            "United Kingdom", "European Union", "United States", "India",
        ],
    }


def build_faq_jsonld(faqs):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["question"],
                "acceptedAnswer": {"@type": "Answer", "text": item["answer"]},
            }
            for item in faqs
        ],
    }


def build_breadcrumb_jsonld(origin, items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx,
                "name": name,
                "item": f"{origin}{path}",
            }
            for idx, (name, path) in enumerate(items, start=1)
        ],
    }


def build_service_jsonld(site, solution):
    return {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": solution["title"],
        "description": solution["short_desc"],
        "provider": {
            "@type": "Organization",
            "name": site["legal_name"],
            "url": site["canonical_origin"],
        },
        "areaServed": [
            "Singapore", "Asia Pacific", "Middle East",
            "United Kingdom", "European Union", "United States", "India",
        ],
        "url": f"{site['canonical_origin']}/solutions/{solution['slug']}",
    }


def current_year():
    return datetime.now(timezone.utc).year
