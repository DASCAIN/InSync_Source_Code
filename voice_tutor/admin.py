import datetime
from html import unescape
import re
from pathlib import Path
from urllib.parse import urlparse
from django import forms
from django.contrib import admin
from django.db.models import Q, Sum
from django.shortcuts import redirect, render
from django.urls import path, reverse
from django.utils import timezone as dj_timezone
from django.utils.html import format_html
from .models import (
    UserRoleMaster, UserProfile, UniversityMaster, CourseMaster,
    SessionMaster, SubjectMaster, ModuleMaster, TopicMaster,
    RawMaterial, SummaryNotes, Assignment, AssignmentQuestion,
    QuestionOption, TutorialVideo, StudentTopicInteraction,
    StudentTopicAssessmentReview, Batch, ProfessorAllocation,
    UserActivityLog, UserPoints, VoiceCall, ChatSession, ChatMessage,
)

# Custom base ModelAdmin to handle audit logs
class AuditAdmin(admin.ModelAdmin):
    readonly_fields = ('created_at', 'updated_at', 'created_by', 'updated_by')

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for obj in formset.deleted_objects:
            obj.delete()
        for instance in instances:
            # Check if this inline instance has audit fields
            if hasattr(instance, 'created_by') and hasattr(instance, 'updated_by'):
                if not instance.pk:
                    instance.created_by = request.user
                instance.updated_by = request.user
            instance.save()
        formset.save_m2m()

class UserRoleMasterAdmin(AuditAdmin):
    list_display = ('role_name', 'role_code', 'created_at', 'updated_at')
    search_fields = ('role_name', 'role_code')
    ordering = ('role_name',)

def _ist_today_range():
    """Return (start_utc, end_utc, today_ist) for the current IST calendar day."""
    ist_tz = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    now_ist = dj_timezone.now().astimezone(ist_tz)
    start_ist = datetime.datetime.combine(now_ist.date(), datetime.time.min, tzinfo=ist_tz)
    end_ist = start_ist + datetime.timedelta(days=1)
    return start_ist, end_ist, now_ist.date()


class ActivityStatusFilter(admin.SimpleListFilter):
    title = 'activity status'
    parameter_name = 'activity_status'

    def lookups(self, request, model_admin):
        return [
            ('today', 'Active Today (IST)'),
            ('7d', 'Active Last 7 Days'),
            ('never', 'Never Active'),
        ]

    def queryset(self, request, queryset):
        val = self.value()
        if val == 'today':
            start_ist, end_ist, _ = _ist_today_range()
            return queryset.filter(last_active_at__gte=start_ist, last_active_at__lt=end_ist)
        if val == '7d':
            cutoff = dj_timezone.now() - datetime.timedelta(days=7)
            return queryset.filter(last_active_at__gte=cutoff)
        if val == 'never':
            return queryset.filter(last_active_at__isnull=True)
        return queryset


class UserActivityLogInline(admin.TabularInline):
    model = UserActivityLog
    extra = 0
    max_num = 0
    can_delete = False
    fields = ('action', 'detail', 'path', 'created_at')
    readonly_fields = ('action', 'detail', 'path', 'created_at')
    ordering = ('-created_at',)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        recent_ids = list(qs.order_by('-created_at').values_list('pk', flat=True)[:25])
        return qs.filter(pk__in=recent_ids).order_by('-created_at')

    def has_add_permission(self, request, obj=None):
        return False


class UserProfileAdmin(AuditAdmin):
    list_display = ('user', 'name', 'email', 'role', 'is_approved', 'last_login_at', 'last_active_at')
    list_filter = (ActivityStatusFilter, 'role', 'is_approved', 'created_at', 'university')
    search_fields = ('name', 'email', 'user__username')
    raw_id_fields = ('user',)
    list_editable = ('is_approved',)
    readonly_fields = ('last_login_at', 'last_active_at', 'full_activity_link', 'created_at', 'updated_at', 'created_by', 'updated_by')
    inlines = [UserActivityLogInline]
    actions = ['approve_users']

    @admin.display(description='Activity & Unified Report')
    def full_activity_link(self, obj):
        if not obj or not obj.pk:
            return '-'
        activity_url = reverse('admin:voice_tutor_useractivitylog_changelist') + f'?user__id__exact={obj.pk}'
        report_url = reverse('admin:voice_tutor_user_report_detail', args=[obj.pk])
        return format_html(
            '<a href="{}" style="font-weight:600; margin-right:16px;">View full activity log for {} →</a>'
            '<a href="{}" style="font-weight:600; color:#0f766e;">View Points, Voice Transcripts &amp; Chat →</a>',
            activity_url, obj.name, report_url,
        )

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                'user-report/',
                self.admin_site.admin_view(self.user_report_view),
                name='voice_tutor_user_report',
            ),
            path(
                'user-report/<int:profile_id>/',
                self.admin_site.admin_view(self.user_report_view),
                name='voice_tutor_user_report_detail',
            ),
        ]
        return custom_urls + urls

    def user_report_view(self, request, profile_id=None):
        role_filter = (request.GET.get('role') or '').strip().lower()
        selected_param = (request.GET.get('user_id') or '').strip()
        if not profile_id and selected_param.isdigit():
            return redirect('admin:voice_tutor_user_report_detail', profile_id=int(selected_param))

        profiles_qs = UserProfile.objects.select_related('role', 'user').order_by('role__role_name', 'name')
        if role_filter in ('student', 'professor'):
            profiles_qs = profiles_qs.filter(role__role_code=role_filter)
        profiles = list(profiles_qs)

        selected_profile = None
        if profile_id:
            selected_profile = (
                UserProfile.objects.select_related('role', 'user').filter(pk=profile_id).first()
            )
            if selected_profile and not role_filter:
                role_filter = selected_profile.role.role_code if selected_profile.role else ''

        point_entries = []
        total_points = 0
        voice_interactions = []
        voice_calls = []
        chat_sessions = []
        total_chat_messages = 0

        if selected_profile:
            points_qs = UserPoints.objects.filter(user=selected_profile).order_by('-created_at')
            point_entries = list(points_qs)
            total_points = points_qs.aggregate(total=Sum('points'))['total'] or 0

            voice_interactions = list(
                StudentTopicInteraction.objects.filter(student=selected_profile)
                .select_related('topic', 'topic__subject')
                .order_by('-started_at')
            )

            identifiers = {str(selected_profile.pk)}
            if selected_profile.email:
                identifiers.add(selected_profile.email)
            if selected_profile.user_id:
                identifiers.add(str(selected_profile.user_id))
                if selected_profile.user and selected_profile.user.username:
                    identifiers.add(selected_profile.user.username)
            voice_calls = list(
                VoiceCall.objects.filter(
                    Q(user_id__in=identifiers) | Q(lead_id__in=identifiers)
                ).order_by('-started_at')
            )

            if selected_profile.user_id:
                sessions_qs = (
                    ChatSession.objects.filter(user_id=selected_profile.user_id)
                    .select_related('assignment', 'question')
                    .prefetch_related('messages')
                    .order_by('-updated_at')
                )
                for sess in sessions_qs:
                    msgs = list(sess.messages.all().order_by('created_at'))
                    total_chat_messages += len(msgs)
                    chat_sessions.append({'session': sess, 'messages': msgs})

        context = dict(
            self.admin_site.each_context(request),
            title='User Report — Points, Voice Transcripts & Chat Messages',
            opts=self.model._meta,
            role_filter=role_filter,
            profiles=profiles,
            selected_profile=selected_profile,
            point_entries=point_entries,
            total_points=total_points,
            voice_interactions=voice_interactions,
            voice_calls=voice_calls,
            chat_sessions=chat_sessions,
            total_chat_messages=total_chat_messages,
        )
        return render(request, 'admin/voice_tutor/user_report.html', context)

    def changelist_view(self, request, extra_context=None):
        start_ist, end_ist, today_ist = _ist_today_range()
        active_today_qs = UserProfile.objects.filter(last_active_at__gte=start_ist, last_active_at__lt=end_ist)
        ctx = dict(extra_context or {})
        ctx.update({
            'today_active_total': active_today_qs.count(),
            'today_active_students': active_today_qs.filter(role__role_code='student').count(),
            'today_active_professors': active_today_qs.filter(role__role_code='professor').count(),
            'today_ist_label': f"{today_ist.day} {today_ist.strftime('%b %Y')} IST",
        })
        return super().changelist_view(request, extra_context=ctx)

    @admin.action(description="Approve selected user profiles and activate their accounts")
    def approve_users(self, request, queryset):
        count = 0
        for profile in queryset:
            profile.is_approved = True
            profile.save()
            if profile.user:
                profile.user.is_active = True
                profile.user.save()
            count += 1
        self.message_user(request, f"Successfully approved and activated {count} user profiles.")

    def save_model(self, request, obj, form, change):
        if obj.is_approved and obj.user:
            obj.user.is_active = True
            obj.user.save()
        elif not obj.is_approved and obj.user:
            obj.user.is_active = False
            obj.user.save()
        super().save_model(request, obj, form, change)


class UniversityMasterAdmin(AuditAdmin):
    list_display = ('name', 'code', 'created_at', 'updated_at')
    search_fields = ('name', 'code')

class CourseMasterAdmin(AuditAdmin):
    list_display = ('name', 'code', 'university', 'created_at')
    list_filter = ('university',)
    search_fields = ('name', 'code')

class SessionMasterAdmin(AuditAdmin):
    list_display = ('name', 'start_year', 'end_year', 'created_at')
    search_fields = ('name',)

class SubjectMasterAdmin(AuditAdmin):
    list_display = ('name', 'code', 'course', 'session', 'semester_or_year')
    list_filter = ('course', 'session', 'semester_or_year')
    search_fields = ('name', 'code')

class ModuleMasterAdmin(AuditAdmin):
    list_display = ('name', 'subject', 'order')
    list_filter = ('subject',)
    search_fields = ('name',)
    ordering = ('subject', 'order')

class TopicMasterAdmin(AuditAdmin):
    list_display = ('name', 'code', 'module', 'subject', 'date_time')
    list_filter = ('subject', 'module', 'date_time')
    search_fields = ('name', 'code')

class RawMaterialAdmin(AuditAdmin):
    list_display = ('title', 'topic', 'material_type', 'file_url', 'created_at')
    list_filter = ('material_type', 'topic__subject')
    search_fields = ('title', 'topic__name')

class SummaryNotesAdmin(AuditAdmin):
    list_display = ('title', 'topic', 'created_at')
    list_filter = ('topic__subject',)
    search_fields = ('title', 'topic__name')

class QuestionOptionInline(admin.TabularInline):
    model = QuestionOption
    extra = 4
    readonly_fields = ('created_at', 'updated_at', 'created_by', 'updated_by')

class AssignmentQuestionInline(admin.TabularInline):
    model = AssignmentQuestion
    extra = 1
    readonly_fields = ('created_at', 'updated_at', 'created_by', 'updated_by')

class AssignmentQuestionAdmin(AuditAdmin):
    list_display = ('code', 'assignment', 'get_topic', 'question_type', 'difficulty', 'order')
    list_filter = ('question_type', 'difficulty', 'assignment__topic__subject', 'assignment__topic')
    search_fields = (
        'content',
        'code',
        'correct_answer',
        'assignment__title',
        'assignment__code',
        'assignment__topic__name',
        'assignment__topic__code',
    )
    inlines = [QuestionOptionInline]

    @admin.display(description='Topic', ordering='assignment__topic')
    def get_topic(self, obj):
        return obj.assignment.topic if obj.assignment else None

class AssignmentAdmin(AuditAdmin):
    list_display = ('title', 'code', 'topic', 'professor_allocation', 'difficulty', 'expected_duration', 'created_at')
    list_filter = (
        'professor_allocation__subject',
        'topic',
        'professor_allocation__professor',
        'professor_allocation__batch',
        'difficulty'
    )
    ordering = ('-created_at',)
    search_fields = ('title', 'code', 'topic__name')
    inlines = [AssignmentQuestionInline]

class TutorialVideoAdminForm(forms.ModelForm):
    ALLOWED_VIDEO_EXTENSIONS = {'.mp4', '.webm', '.mov', '.m4v'}

    class Meta:
        model = TutorialVideo
        fields = '__all__'
        widgets = {
            'embed_code': forms.Textarea(attrs={
                'rows': 4,
                'style': 'width: 100%; max-width: 720px; font-family: monospace; font-size: 12px;',
            }),
            'description': forms.Textarea(attrs={
                'rows': 3,
                'style': 'width: 100%; max-width: 720px;',
            }),
        }
        help_texts = {
            'storage_backend': 'Choose "AWS S3" for uploaded MP4/WebM files, "External URL" for YouTube/direct MP4 links, or "Embedded Video / Interactive App (Iframe)" for interactive embeds.',
            'video_file': 'Upload MP4/WebM/MOV directly to AWS S3 (when configured) or local media storage.',
            'src': 'S3 key, YouTube URL, external HTTPS video URL, /videos/... path, or HTTPS iframe URL.',
            'embed_code': 'Paste full Standalone HTML + Script embed snippet (e.g. CueFrame interactive video) or <iframe> code here.',
        }

    @staticmethod
    def _extract_embed_src(raw_src):
        if '<iframe' not in raw_src.lower():
            return raw_src, False
        match = re.search(r'<iframe\b[^>]*\bsrc\s*=\s*(["\'])(.*?)\1', raw_src, re.IGNORECASE | re.DOTALL)
        if not match:
            return '', True
        return unescape(match.group(2).strip()), True

    def clean(self):
        cleaned_data = super().clean()
        video_file = cleaned_data.get('video_file')
        raw_src = (cleaned_data.get('src') or '').strip()
        embed_code = (cleaned_data.get('embed_code') or '').strip()
        storage_backend = cleaned_data.get('storage_backend') or 's3'

        extracted_src, was_iframe = self._extract_embed_src(raw_src)
        if was_iframe:
            if not extracted_src:
                self.add_error('src', 'Could not find a valid src="..." URL inside the pasted <iframe> code.')
                return cleaned_data
            src = extracted_src
            cleaned_data['src'] = src
            if storage_backend == 's3' and not video_file:
                storage_backend = 'embed'
                cleaned_data['storage_backend'] = 'embed'
        else:
            src = raw_src
            cleaned_data['src'] = src

        if video_file and hasattr(video_file, 'name'):
            ext = Path(video_file.name).suffix.lower()
            if ext not in self.ALLOWED_VIDEO_EXTENSIONS:
                self.add_error(
                    'video_file',
                    f"Unsupported video format '{ext}'. Allowed: {', '.join(sorted(self.ALLOWED_VIDEO_EXTENSIONS))}.",
                )

        if embed_code and not video_file and not src and storage_backend == 's3':
            storage_backend = 'embed'
            cleaned_data['storage_backend'] = 'embed'

        if storage_backend == 'embed':
            if not embed_code:
                parsed = urlparse(src)
                if parsed.scheme not in ('https', 'http') or not parsed.netloc:
                    self.add_error(
                        'src',
                        'Provide a valid https:// embed URL in Src, or paste the full HTML/script snippet in "Embed code" below.',
                    )
        elif not video_file and storage_backend == 's3' and src.lower().startswith(('http://', 'https://')):
            cleaned_data['storage_backend'] = 'external'

        if not video_file and not src and not embed_code:
            raise forms.ValidationError(
                'Upload a video file, enter a URL/S3 key in Src, or paste an HTML snippet in Embed code.'
            )
        return cleaned_data


class TutorialVideoAdmin(AuditAdmin):
    form = TutorialVideoAdminForm
    save_on_top = True
    list_display = ('title', 'topic', 'storage_backend', 'order', 'is_active', 'src', 'created_at')
    list_filter = ('storage_backend', 'is_active', 'topic__subject')
    list_editable = ('order', 'is_active')
    search_fields = ('title', 'code', 'src', 'topic__name')
    ordering = ('topic', 'order', 'id')
    fields = (
        'topic', 'code', 'title', 'storage_backend', 'order', 'is_active',
        'video_file', 'src', 'embed_code', 'description',
        'created_at', 'updated_at', 'created_by', 'updated_by',
    )

class StudentTopicInteractionAdmin(AuditAdmin):
    list_display = ('student', 'get_role', 'topic', 'interaction_type', 'started_at', 'ended_at')
    list_filter = ('interaction_type', 'student__role', 'topic__subject', 'started_at')
    search_fields = ('student__name', 'student__email', 'topic__name', 'transcript')

    @admin.display(description='Role', ordering='student__role__role_name')
    def get_role(self, obj):
        return obj.student.role.role_name if obj.student and obj.student.role else '-'

class StudentTopicAssessmentReviewAdmin(AuditAdmin):
    list_display = ('student', 'topic', 'score', 'engagement_score', 'status', 'created_at')
    list_filter = ('status', 'topic__subject')
    search_fields = ('student__name', 'topic__name')

class BatchAdmin(AuditAdmin):
    list_display = ('name', 'code', 'university', 'session', 'course', 'created_at')
    list_filter = ('university', 'session', 'course')
    search_fields = ('name', 'code')
    filter_horizontal = ('students',)

# Registering models in admin portal
admin.site.register(UserRoleMaster, UserRoleMasterAdmin)
admin.site.register(UserProfile, UserProfileAdmin)
admin.site.register(UniversityMaster, UniversityMasterAdmin)
admin.site.register(CourseMaster, CourseMasterAdmin)
admin.site.register(SessionMaster, SessionMasterAdmin)
admin.site.register(SubjectMaster, SubjectMasterAdmin)
admin.site.register(ModuleMaster, ModuleMasterAdmin)
admin.site.register(TopicMaster, TopicMasterAdmin)
admin.site.register(RawMaterial, RawMaterialAdmin)
admin.site.register(SummaryNotes, SummaryNotesAdmin)
admin.site.register(Assignment, AssignmentAdmin)
admin.site.register(AssignmentQuestion, AssignmentQuestionAdmin)
admin.site.register(QuestionOption)
admin.site.register(TutorialVideo, TutorialVideoAdmin)
admin.site.register(StudentTopicInteraction, StudentTopicInteractionAdmin)
admin.site.register(StudentTopicAssessmentReview, StudentTopicAssessmentReviewAdmin)
admin.site.register(Batch, BatchAdmin)


@admin.register(UserActivityLog)
class UserActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_role', 'action', 'detail', 'path', 'created_at')
    list_filter = ('action', 'user__role', 'created_at')
    search_fields = ('user__name', 'user__email', 'detail', 'path')
    readonly_fields = ('user', 'action', 'detail', 'path', 'created_at')
    ordering = ('-created_at',)

    @admin.display(description='Role', ordering='user__role__role_name')
    def get_role(self, obj):
        return obj.user.role.role_name if obj.user and obj.user.role else '-'

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

@admin.register(ProfessorAllocation)
class ProfessorAllocationAdmin(admin.ModelAdmin):
    list_display = ('batch', 'subject', 'professor', 'created_at')
    list_filter = ('batch', 'subject', 'professor')
    search_fields = ('batch__name', 'subject__name', 'professor__name')


@admin.register(UserPoints)
class UserPointsAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_role', 'points', 'source_type', 'reason', 'reference_id', 'created_at')
    list_filter = ('source_type', 'user__role', 'created_at')
    search_fields = ('user__name', 'user__email', 'reason', 'reference_id')
    ordering = ('-created_at',)

    @admin.display(description='Role', ordering='user__role__role_name')
    def get_role(self, obj):
        return obj.user.role.role_name if obj.user and obj.user.role else '-'


@admin.register(VoiceCall)
class VoiceCallAdmin(admin.ModelAdmin):
    list_display = ('conversation_id', 'user_id', 'lead_id', 'status', 'started_at', 'ended_at')
    list_filter = ('status', 'started_at')
    search_fields = ('conversation_id', 'user_id', 'lead_id', 'status')
    readonly_fields = ('conversation_id', 'lead_id', 'user_id', 'started_at', 'ended_at', 'status')
    ordering = ('-started_at',)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    max_num = 0
    can_delete = False
    fields = ('role', 'content', 'created_at')
    readonly_fields = ('role', 'content', 'created_at')
    ordering = ('created_at',)

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'assignment', 'question', 'message_count', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('title', 'user__username', 'user__email', 'assignment__title', 'assignment__code')
    readonly_fields = ('session_id', 'user', 'assignment', 'question', 'title', 'created_at', 'updated_at')
    inlines = [ChatMessageInline]
    ordering = ('-updated_at',)

    @admin.display(description='Messages')
    def message_count(self, obj):
        return obj.messages.count()

    def has_add_permission(self, request):
        return False


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('session', 'get_user', 'role', 'short_content', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('content', 'session__title', 'session__user__username', 'session__user__email')
    readonly_fields = ('session', 'role', 'content', 'created_at')
    ordering = ('-created_at',)

    @admin.display(description='User', ordering='session__user__username')
    def get_user(self, obj):
        return obj.session.user.username if obj.session and obj.session.user else '-'

    @admin.display(description='Message')
    def short_content(self, obj):
        text = obj.content or ''
        return text if len(text) <= 100 else text[:97] + '...'

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
