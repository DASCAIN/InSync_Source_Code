from django.db import models


class DascainSiteSettings(models.Model):
    """Singleton global settings for the DASCAIN corporate website."""

    # Brand & Logo
    site_name = models.CharField(max_length=120, default='DASCAIN')
    legal_name = models.CharField(max_length=200, default='DASCAIN Pte. Ltd.')
    acronym_expansion = models.CharField(max_length=200, default='Data Science And Intelligence')
    brand_line = models.CharField(
        max_length=255,
        default='Data Science And Intelligence — for banking, financial services and insurance.',
    )
    tagline = models.CharField(
        max_length=255,
        default='Custom AI, built by people who know banking.',
    )
    logo_url = models.CharField(
        max_length=500,
        default='/static/images/dascain-logo.png',
        help_text='Path or full URL to the DASCAIN brand logo.',
    )
    canonical_origin = models.CharField(max_length=255, default='https://www.dascain.com')
    footer_summary = models.TextField(
        default='Custom AI for banking, financial services and insurance. Headquartered in Singapore, serving clients worldwide.'
    )
    uen = models.CharField(max_length=100, default='[UEN]')

    # Header & Global Button URLs
    insync_url = models.CharField(
        max_length=500,
        default='/insync',
        help_text='URL for the InSync product website (default /insync).',
    )
    header_cta_label = models.CharField(max_length=120, default='Book an assessment')
    header_cta_url = models.CharField(max_length=500, default='/contact')
    calendar_url = models.CharField(max_length=500, default='[Calendar booking link]')
    brochure_url = models.CharField(max_length=500, default='[Brochure PDF URL]')
    ga4_measurement_id = models.CharField(max_length=120, default='[GA4_MEASUREMENT_ID]')

    # Contact & Social (Pre-filled from InSync website)
    contact_email = models.CharField(max_length=200, default='Connect@dascain.com')
    secondary_email = models.CharField(max_length=200, blank=True, default='gunjandadheech@dascain.com')
    dpo_email = models.CharField(max_length=200, default='[dpo@dascain.com]')
    phone = models.CharField(max_length=100, default='+91–929950092')
    address = models.CharField(max_length=300, default='68 CIRCULAR ROAD, #02-01, SINGAPORE 049422')
    maps_url = models.CharField(
        max_length=500,
        blank=True,
        default='https://maps.google.com/?q=68+Circular+Road+%2302-01+Singapore+049422',
    )
    linkedin_url = models.CharField(
        max_length=500,
        blank=True,
        default='https://www.linkedin.com/company/dascain/',
    )
    youtube_url = models.CharField(
        max_length=500,
        blank=True,
        default='https://youtube.com/@dascainpteltd?si=mBijv-v3LdJ2Qkq1',
    )
    response_sla = models.CharField(max_length=100, default='[1 business day]')
    nda_note = models.CharField(
        max_length=255,
        default="We'll happily sign an NDA before we look at any data.",
    )

    # Secondary InSync Product Card Copy
    insync_badge_label = models.CharField(max_length=120, default='DASCAIN product')
    insync_card_title = models.CharField(max_length=200, default='InSync — AI learning intelligence')
    insync_home_summary = models.TextField(
        default='Our AI learning intelligence platform for colleges, universities and corporate L&D — including BFSI workforce training.'
    )
    insync_solutions_summary = models.TextField(
        default="InSync is DASCAIN's AI learning intelligence platform. It helps colleges, universities and corporate learning teams — including banks and insurers training their workforce — understand how people learn, not just what they complete."
    )
    insync_about_summary = models.TextField(
        default="DASCAIN's AI learning intelligence platform for higher education and corporate L&D teams."
    )
    insync_card_cta_label = models.CharField(max_length=120, default='Explore InSync ↗')

    # Global Bottom CTA Band
    cta_band_heading = models.CharField(
        max_length=255,
        default='Have a problem your data should be solving?',
    )
    cta_band_body = models.TextField(
        default="Book a free 45-minute AI Opportunity Assessment. You'll leave with 2–3 prioritised use cases, a feasibility view and an indicative plan."
    )
    cta_band_primary_label = models.CharField(max_length=120, default='Book your assessment')
    cta_band_primary_url = models.CharField(max_length=500, default='/contact')
    cta_band_secondary_label = models.CharField(max_length=120, default='Download the brochure')
    cta_band_secondary_url = models.CharField(max_length=500, default='[Brochure PDF URL]')

    # Proof & Testimonial Section
    show_proof = models.BooleanField(default=False)
    proof_metrics = models.JSONField(default=list, blank=True)
    proof_testimonial_quote = models.TextField(blank=True, default='[Testimonial quote]')
    proof_testimonial_author = models.CharField(max_length=255, blank=True, default='[Name, Title, Company]')

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'dascain_site_settings'
        verbose_name = 'Site Settings'
        verbose_name_plural = 'Site Settings'

    def __str__(self):
        return f"{self.site_name} Site Settings"


class DascainPageSection(models.Model):
    """Dynamic editable section for every page on the DASCAIN website."""

    PAGE_CHOICES = [
        ('home', 'Home (/)'),
        ('solutions', 'Solutions (/solutions)'),
        ('industries', 'Industries (/industries)'),
        ('case-studies', 'Case Studies (/case-studies)'),
        ('how-we-work', 'How We Work (/how-we-work)'),
        ('responsible-ai', 'Responsible AI (/responsible-ai)'),
        ('about', 'About (/about)'),
        ('insights', 'Insights (/insights)'),
        ('careers', 'Careers (/careers)'),
        ('contact', 'Contact (/contact)'),
        ('thank-you', 'Thank You (/thank-you)'),
        ('404', '404 Page'),
    ]

    page_slug = models.CharField(max_length=50, choices=PAGE_CHOICES)
    section_key = models.CharField(max_length=80)
    eyebrow = models.CharField(max_length=200, blank=True, default='')
    heading = models.CharField(max_length=300, blank=True, default='')
    heading_highlight = models.CharField(
        max_length=200,
        blank=True,
        default='',
        help_text='Optional highlighted suffix rendered in teal (used on homepage hero H1).',
    )
    subheading = models.TextField(blank=True, default='')
    body = models.TextField(blank=True, default='')
    note = models.TextField(blank=True, default='')
    primary_cta_label = models.CharField(max_length=150, blank=True, default='')
    primary_cta_url = models.CharField(max_length=500, blank=True, default='')
    secondary_cta_label = models.CharField(max_length=150, blank=True, default='')
    secondary_cta_url = models.CharField(max_length=500, blank=True, default='')
    chips = models.JSONField(default=list, blank=True, help_text='JSON list of chip labels.')
    items = models.JSONField(default=list, blank=True, help_text='JSON list of strings or objects for checklists/steps.')
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'dascain_page_sections'
        unique_together = ('page_slug', 'section_key')
        ordering = ['page_slug', 'order', 'section_key']
        verbose_name = 'Page Section'
        verbose_name_plural = 'Page Sections'

    def __str__(self):
        return f"{self.page_slug} / {self.section_key}"


class DascainSolution(models.Model):
    slug = models.SlugField(max_length=100, unique=True)
    title = models.CharField(max_length=200)
    short_desc = models.TextField()
    icon = models.CharField(max_length=60, default='shield-check', help_text='Lucide icon name.')
    show_on_home = models.BooleanField(default=True)
    h1 = models.CharField(max_length=300)
    sub = models.TextField()
    cta_label = models.CharField(max_length=120, default='Book an assessment')
    cta_url = models.CharField(max_length=500, default='/contact')
    problems = models.JSONField(default=list, blank=True, help_text='List of {"title": ..., "desc": ...}')
    what_we_build = models.JSONField(default=list, blank=True, help_text='List of deliverable strings.')
    governance = models.TextField(blank=True, default='')
    related_industries = models.JSONField(default=list, blank=True, help_text='List of industry slugs.')
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dascain_solutions'
        ordering = ['order', 'id']
        verbose_name = 'Solution'
        verbose_name_plural = 'Solutions'

    def __str__(self):
        return self.title


class DascainIndustry(models.Model):
    slug = models.SlugField(max_length=100, unique=True)
    title = models.CharField(max_length=200)
    short_desc = models.TextField()
    icon = models.CharField(max_length=60, default='landmark', help_text='Lucide icon name.')
    secondary = models.BooleanField(default=False, help_text='Render as outline "Also serving" tile (e.g. Retail).')
    h1 = models.CharField(max_length=300)
    sub = models.TextField()
    cta_label = models.CharField(max_length=120, default='Book a free AI Opportunity Assessment')
    cta_url = models.CharField(max_length=500, default='/contact')
    challenges = models.JSONField(default=list, blank=True, help_text='List of {"title": ..., "desc": ...}')
    use_cases = models.JSONField(default=list, blank=True, help_text='List of use-case strings.')
    regulatory = models.TextField(blank=True, default='')
    related_solutions = models.JSONField(default=list, blank=True, help_text='List of solution slugs.')
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dascain_industries'
        ordering = ['order', 'id']
        verbose_name = 'Industry'
        verbose_name_plural = 'Industries'

    def __str__(self):
        return self.title


class DascainProcessStep(models.Model):
    number = models.CharField(max_length=10)
    title = models.CharField(max_length=120)
    duration = models.CharField(max_length=80)
    desc = models.TextField()
    deliverables = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dascain_process_steps'
        ordering = ['order', 'id']
        verbose_name = 'How We Work Step'
        verbose_name_plural = 'How We Work Steps'

    def __str__(self):
        return f"{self.number} {self.title}"


class DascainWhyItem(models.Model):
    title = models.CharField(max_length=200)
    desc = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dascain_why_items'
        ordering = ['order', 'id']
        verbose_name = 'Why DASCAIN Point'
        verbose_name_plural = 'Why DASCAIN Points'

    def __str__(self):
        return self.title


class DascainEngagementModel(models.Model):
    title = models.CharField(max_length=200)
    desc = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dascain_engagement_models'
        ordering = ['order', 'id']
        verbose_name = 'Engagement Model'
        verbose_name_plural = 'Engagement Models'

    def __str__(self):
        return self.title


class DascainResponsibleAIPrinciple(models.Model):
    title = models.CharField(max_length=150)
    desc = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dascain_responsible_ai_principles'
        ordering = ['order', 'id']
        verbose_name = 'Responsible AI Principle'
        verbose_name_plural = 'Responsible AI Principles'

    def __str__(self):
        return self.title


class DascainRegulatoryRegion(models.Model):
    region = models.CharField(max_length=120)
    frameworks = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dascain_regulatory_regions'
        ordering = ['order', 'id']
        verbose_name = 'Regulatory Region'
        verbose_name_plural = 'Regulatory Regions'

    def __str__(self):
        return self.region


class DascainTeamMember(models.Model):
    name = models.CharField(max_length=150)
    role = models.CharField(max_length=150)
    bio = models.TextField()
    photo_url = models.CharField(max_length=500, blank=True, default='', help_text='Leave blank to show human avatar icon.')
    linkedin_url = models.CharField(max_length=500, blank=True, default='', help_text='Leave blank to hide LinkedIn link.')
    show_on_home = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dascain_team_members'
        ordering = ['order', 'id']
        verbose_name = 'Team Member'
        verbose_name_plural = 'Team Members'

    def __str__(self):
        return f"{self.name} ({self.role})"


class DascainValue(models.Model):
    text = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dascain_values'
        ordering = ['order', 'id']
        verbose_name = 'Company Value'
        verbose_name_plural = 'Company Values'

    def __str__(self):
        return self.text


class DascainFAQ(models.Model):
    question = models.CharField(max_length=300)
    answer = models.TextField()
    link_label = models.CharField(max_length=120, blank=True, default='')
    link_url = models.CharField(max_length=500, blank=True, default='')
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dascain_faqs'
        ordering = ['order', 'id']
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'

    def __str__(self):
        return self.question


class DascainCaseStudy(models.Model):
    slug = models.SlugField(max_length=140, unique=True)
    title = models.CharField(max_length=300)
    industry = models.CharField(max_length=120)
    region = models.CharField(max_length=120)
    solution = models.CharField(max_length=160)
    duration = models.CharField(max_length=100, blank=True, default='')
    stack = models.CharField(max_length=255, blank=True, default='')
    summary = models.TextField()
    challenge = models.TextField()
    approach = models.TextField()
    solution_body = models.TextField()
    metrics = models.JSONField(default=list, blank=True)
    governance = models.TextField(blank=True, default='')
    quote = models.TextField(blank=True, default='')
    quote_author = models.CharField(max_length=200, blank=True, default='')
    is_template = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'dascain_case_studies'
        ordering = ['order', 'id']
        verbose_name = 'Case Study'
        verbose_name_plural = 'Case Studies'

    def __str__(self):
        return self.title


class DascainInsightPost(models.Model):
    slug = models.SlugField(max_length=160, unique=True)
    title = models.CharField(max_length=300)
    subtitle = models.CharField(
        max_length=500,
        blank=True,
        default='',
        help_text='Deck line under the title on the article page.',
    )
    category = models.CharField(max_length=100)
    status = models.CharField(max_length=60, default='Coming soon')
    author = models.CharField(max_length=120, default='DASCAIN Research')
    publish_date_label = models.CharField(max_length=80, default='[Publish date]')
    read_time = models.CharField(max_length=60, default='[Read time]')
    summary = models.TextField()
    featured_image = models.ImageField(
        upload_to='insights/featured/',
        blank=True,
        null=True,
        help_text='Hero/card image (optional). Editable in admin; also insert images in the article body.',
    )
    featured_image_alt = models.CharField(
        max_length=200,
        blank=True,
        default='',
        help_text='Alt text for the featured image (accessibility).',
    )
    key_takeaways = models.JSONField(default=list, blank=True)
    key_takeaways_html = models.TextField(
        blank=True,
        default='',
        help_text='Rich “Key takeaways” block (Summernote). Overrides JSON list when set.',
    )
    body = models.JSONField(default=list, blank=True, help_text='Legacy: list of paragraph strings.')
    body_html = models.TextField(
        blank=True,
        default='',
        help_text='Full article HTML (Summernote). Shown on the detail page when set.',
    )
    medium_tags = models.CharField(
        max_length=500,
        blank=True,
        default='',
        help_text='Optional tags line from drafts (e.g. for Medium).',
    )
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'dascain_insight_posts'
        ordering = ['order', 'id']
        verbose_name = 'Insight Post'
        verbose_name_plural = 'Insight Posts'

    def __str__(self):
        return self.title


class DascainOpenRole(models.Model):
    title = models.CharField(max_length=200)
    location = models.CharField(max_length=150, default='Singapore / Remote')
    role_type = models.CharField(max_length=100, default='Full-time')
    summary = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'dascain_open_roles'
        ordering = ['order', 'id']
        verbose_name = 'Open Role'
        verbose_name_plural = 'Open Roles'

    def __str__(self):
        return self.title


class DascainLegalPage(models.Model):
    slug = models.SlugField(max_length=80, unique=True)
    title = models.CharField(max_length=200)
    seo_title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    sections = models.JSONField(default=list, blank=True, help_text='List of {"heading": ..., "body": ...}')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'dascain_legal_pages'
        ordering = ['slug']
        verbose_name = 'Legal Page'
        verbose_name_plural = 'Legal Pages'

    def __str__(self):
        return self.title


class InsyncLegalPage(models.Model):
    """Legal pages for the InSync marketing site (/insync). Separate from DascainLegalPage."""

    slug = models.SlugField(max_length=80, unique=True)
    title = models.CharField(max_length=200)
    footer_label = models.CharField(
        max_length=80,
        help_text='Short link text in the InSync footer (e.g. Privacy, Cookies, Terms).',
    )
    seo_title = models.CharField(max_length=255, blank=True, default='')
    meta_description = models.TextField(blank=True, default='')
    body_html = models.TextField(
        blank=True,
        default='',
        help_text='Full page content (HTML). Use the Summernote editor in admin.',
    )
    sections = models.JSONField(
        default=list,
        blank=True,
        help_text='Optional fallback: list of {"heading": "...", "body": "..."} if body_html is empty.',
    )
    is_active = models.BooleanField(default=True)
    show_in_footer = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'insync_legal_pages'
        ordering = ['order', 'slug']
        verbose_name = 'InSync Legal Page'
        verbose_name_plural = 'InSync Legal Pages'

    def __str__(self):
        return self.title


class DascainEnquiry(models.Model):
    """Stores DASCAIN website assessment enquiries, career applications, and newsletter signups."""

    ENQUIRY_TYPE_CHOICES = [
        ('assessment', 'AI Opportunity Assessment'),
        ('careers', 'Careers'),
        ('newsletter', 'Newsletter'),
    ]

    enquiry_type = models.CharField(max_length=30, choices=ENQUIRY_TYPE_CHOICES, default='assessment')
    first_name = models.CharField(max_length=120, blank=True, default='')
    last_name = models.CharField(max_length=120, blank=True, default='')
    email = models.EmailField()
    company = models.CharField(max_length=200, blank=True, default='')
    job_title = models.CharField(max_length=200, blank=True, default='')
    country = models.CharField(max_length=120, blank=True, default='')
    industry = models.CharField(max_length=120, blank=True, default='')
    areas_of_interest = models.JSONField(default=list, blank=True)
    message = models.TextField(blank=True, default='')
    referral_source = models.CharField(max_length=120, blank=True, default='')
    linkedin_url = models.CharField(max_length=500, blank=True, default='')
    cv_filename = models.CharField(max_length=255, blank=True, default='')
    consent_accepted = models.BooleanField(default=False)
    marketing_opt_in = models.BooleanField(default=False)
    page_url = models.CharField(max_length=500, blank=True, default='')
    utm_source = models.CharField(max_length=120, blank=True, default='')
    utm_medium = models.CharField(max_length=120, blank=True, default='')
    utm_campaign = models.CharField(max_length=120, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dascain_enquiries'
        ordering = ['-created_at']
        verbose_name = 'Website Enquiry'
        verbose_name_plural = 'Website Enquiries'

    def __str__(self):
        return f"[{self.enquiry_type}] {self.email} ({self.created_at:%Y-%m-%d})"
