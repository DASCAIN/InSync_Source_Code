from django.urls import path
from . import views

app_name = 'dascain_site'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('solutions', views.solutions_view, name='solutions'),
    path('solutions/<slug:slug>', views.solution_detail_view, name='solution_detail'),
    path('industries', views.industries_view, name='industries'),
    path('industries/<slug:slug>', views.industry_detail_view, name='industry_detail'),
    path('case-studies', views.case_studies_view, name='case_studies'),
    path('case-studies/<slug:slug>', views.case_study_detail_view, name='case_study_detail'),
    path('how-we-work', views.how_we_work_view, name='how_we_work'),
    path('responsible-ai', views.responsible_ai_view, name='responsible_ai'),
    path('about', views.about_view, name='about'),
    path('insights', views.insights_view, name='insights'),
    path('insights/<slug:slug>', views.insight_detail_view, name='insight_detail'),
    path('careers', views.careers_view, name='careers'),
    path('contact', views.contact_view, name='contact'),
    path('thank-you', views.thank_you_view, name='thank_you'),
    path('privacy', views.legal_view, {'page_slug': 'privacy'}, name='privacy'),
    path('cookies', views.legal_view, {'page_slug': 'cookies'}, name='cookies'),
    path('terms', views.legal_view, {'page_slug': 'terms'}, name='terms'),
    path('robots.txt', views.robots_txt_view, name='robots_txt'),
    path('sitemap.xml', views.sitemap_xml_view, name='sitemap_xml'),
]
