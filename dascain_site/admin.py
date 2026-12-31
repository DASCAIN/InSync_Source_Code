from django.contrib import admin
from django_summernote.admin import SummernoteModelAdmin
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
    InsyncLegalPage,
    DascainEnquiry,
)


@admin.register(DascainSiteSettings)
class DascainSiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('site_name', 'contact_email', 'phone', 'insync_url', 'show_proof', 'updated_at')
    fieldsets = (
        ('Brand & Logo', {
            'fields': (
                'site_name', 'legal_name', 'acronym_expansion', 'brand_line',
                'tagline', 'logo_url', 'canonical_origin', 'footer_summary', 'uen',
            )
        }),
        ('Navigation & Global Button URLs', {
            'fields': (
                'insync_url', 'header_cta_label', 'header_cta_url',
                'calendar_url', 'brochure_url', 'ga4_measurement_id',
            )
        }),
        ('Contact & Social Details', {
            'fields': (
                'contact_email', 'secondary_email', 'dpo_email', 'phone',
                'address', 'maps_url', 'linkedin_url', 'youtube_url',
                'response_sla', 'nda_note',
            )
        }),
        ('InSync Product Card Copy', {
            'fields': (
                'insync_badge_label', 'insync_card_title', 'insync_home_summary',
                'insync_solutions_summary', 'insync_about_summary', 'insync_card_cta_label',
            )
        }),
        ('Reusable Bottom CTA Band', {
            'fields': (
                'cta_band_heading', 'cta_band_body',
                'cta_band_primary_label', 'cta_band_primary_url',
                'cta_band_secondary_label', 'cta_band_secondary_url',
            )
        }),
        ('Social Proof & Testimonial', {
            'fields': (
                'show_proof', 'proof_metrics',
                'proof_testimonial_quote', 'proof_testimonial_author',
            )
        }),
    )

    def has_add_permission(self, request):
        return not DascainSiteSettings.objects.exists()


@admin.register(DascainPageSection)
class DascainPageSectionAdmin(admin.ModelAdmin):
    list_display = ('page_slug', 'section_key', 'heading', 'primary_cta_label', 'primary_cta_url', 'order', 'is_active')
    list_filter = ('page_slug', 'is_active')
    list_editable = ('order', 'is_active')
    search_fields = ('page_slug', 'section_key', 'eyebrow', 'heading', 'body')
    ordering = ('page_slug', 'order', 'section_key')


@admin.register(DascainSolution)
class DascainSolutionAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'icon', 'show_on_home', 'cta_url', 'order', 'is_active')
    list_filter = ('show_on_home', 'is_active')
    list_editable = ('show_on_home', 'order', 'is_active')
    search_fields = ('title', 'slug', 'short_desc', 'h1')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(DascainIndustry)
class DascainIndustryAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'icon', 'secondary', 'cta_url', 'order', 'is_active')
    list_filter = ('secondary', 'is_active')
    list_editable = ('secondary', 'order', 'is_active')
    search_fields = ('title', 'slug', 'short_desc', 'h1')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(DascainProcessStep)
class DascainProcessStepAdmin(admin.ModelAdmin):
    list_display = ('number', 'title', 'duration', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(DascainWhyItem)
class DascainWhyItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(DascainEngagementModel)
class DascainEngagementModelAdmin(admin.ModelAdmin):
    list_display = ('title', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(DascainResponsibleAIPrinciple)
class DascainResponsibleAIPrincipleAdmin(admin.ModelAdmin):
    list_display = ('title', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(DascainRegulatoryRegion)
class DascainRegulatoryRegionAdmin(admin.ModelAdmin):
    list_display = ('region', 'frameworks', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(DascainTeamMember)
class DascainTeamMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'show_on_home', 'linkedin_url', 'order', 'is_active')
    list_filter = ('is_active', 'show_on_home')
    list_editable = ('show_on_home', 'order', 'is_active')
    search_fields = ('name', 'role', 'bio')


@admin.register(DascainValue)
class DascainValueAdmin(admin.ModelAdmin):
    list_display = ('text', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(DascainFAQ)
class DascainFAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'link_url', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    search_fields = ('question', 'answer')


@admin.register(DascainCaseStudy)
class DascainCaseStudyAdmin(admin.ModelAdmin):
    list_display = ('title', 'industry', 'region', 'is_template', 'is_published', 'order')
    list_filter = ('industry', 'region', 'is_template', 'is_published')
    list_editable = ('is_published', 'order')
    search_fields = ('title', 'summary', 'industry', 'solution')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(DascainInsightPost)
class DascainInsightPostAdmin(SummernoteModelAdmin):
    summernote_fields = ('key_takeaways_html', 'body_html')
    list_display = ('title', 'category', 'status', 'is_published', 'order')
    list_filter = ('category', 'status', 'is_published')
    list_editable = ('is_published', 'order')
    search_fields = ('title', 'summary', 'category', 'subtitle')
    prepopulated_fields = {'slug': ('title',)}
    fieldsets = (
        (None, {
            'fields': (
                'slug', 'title', 'subtitle', 'category', 'status', 'is_published', 'order',
            ),
        }),
        ('Listing card', {
            'fields': ('summary', 'featured_image', 'featured_image_alt'),
        }),
        ('Byline', {
            'fields': ('author', 'publish_date_label', 'read_time', 'medium_tags'),
        }),
        ('Article body', {
            'fields': ('key_takeaways_html', 'body_html', 'key_takeaways', 'body'),
            'description': (
                'Use Summernote for Key takeaways and Body. Legacy JSON fields are optional fallbacks.'
            ),
        }),
    )


@admin.register(DascainOpenRole)
class DascainOpenRoleAdmin(admin.ModelAdmin):
    list_display = ('title', 'location', 'role_type', 'order', 'is_active')
    list_filter = ('is_active', 'role_type')
    list_editable = ('order', 'is_active')


@admin.register(DascainLegalPage)
class DascainLegalPageAdmin(admin.ModelAdmin):
    list_display = ('slug', 'title', 'updated_at')
    search_fields = ('slug', 'title')


@admin.register(InsyncLegalPage)
class InsyncLegalPageAdmin(SummernoteModelAdmin):
    summernote_fields = ('body_html',)
    list_display = ('title', 'slug', 'footer_label', 'show_in_footer', 'is_active', 'order', 'updated_at')
    list_filter = ('is_active', 'show_in_footer')
    list_editable = ('show_in_footer', 'is_active', 'order')
    search_fields = ('title', 'slug', 'footer_label')
    prepopulated_fields = {'slug': ('title',)}
    fieldsets = (
        (None, {
            'fields': ('slug', 'title', 'footer_label', 'is_active', 'show_in_footer', 'order'),
        }),
        ('SEO', {
            'fields': ('seo_title', 'meta_description'),
        }),
        ('Content', {
            'fields': ('body_html', 'sections'),
            'description': 'Use Summernote for the main body. Sections JSON is a fallback if body_html is empty.',
        }),
    )


@admin.register(DascainEnquiry)
class DascainEnquiryAdmin(admin.ModelAdmin):
    list_display = ('enquiry_type', 'email', 'first_name', 'last_name', 'company', 'industry', 'country', 'created_at')
    list_filter = ('enquiry_type', 'industry', 'country', 'marketing_opt_in', 'created_at')
    search_fields = ('email', 'first_name', 'last_name', 'company', 'message')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
