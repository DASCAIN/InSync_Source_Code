import logging
import re
import uuid
from pathlib import Path
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.db.models import Q
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.utils import timezone

logger = logging.getLogger(__name__)

class VoiceCall(models.Model):
    conversation_id = models.CharField(max_length=255, primary_key=True)
    lead_id = models.CharField(max_length=255, null=True, blank=True)
    user_id = models.CharField(max_length=255, null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=50, null=True, blank=True)

    class Meta:
        db_table = 'voice_calls'
        managed = True  # Allows Django migrations to track it, but we fake the initial run

class AuditModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='%(class)s_created')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='%(class)s_updated')

    class Meta:
        abstract = True

class UserRoleMaster(AuditModel):
    role_name = models.CharField(max_length=100)
    role_code = models.CharField(max_length=50, unique=True) # e.g. student, professor, admin

    def __str__(self):
        return self.role_name

    class Meta:
        db_table = 'user_role_master'

class UserProfile(AuditModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    role = models.ForeignKey(UserRoleMaster, on_delete=models.PROTECT, related_name='users')
    avatar = models.CharField(max_length=255, null=True, blank=True)
    
    # Sign up and role-specific fields
    mobile_number = models.CharField(max_length=20, null=True, blank=True)
    dob = models.DateField(null=True, blank=True)
    university = models.ForeignKey('UniversityMaster', on_delete=models.SET_NULL, null=True, blank=True, related_name='profiles')
    emp_id = models.CharField(max_length=50, null=True, blank=True)
    enrollment_number = models.CharField(max_length=100, null=True, blank=True)
    course = models.ForeignKey('CourseMaster', on_delete=models.SET_NULL, null=True, blank=True, related_name='profiles')
    session = models.ForeignKey('SessionMaster', on_delete=models.SET_NULL, null=True, blank=True, related_name='profiles')
    preferred_subjects = models.ManyToManyField('SubjectMaster', blank=True, related_name='preferred_by_users')
    is_approved = models.BooleanField(default=False)
    last_login_at = models.DateTimeField(null=True, blank=True)
    last_active_at = models.DateTimeField(null=True, blank=True, db_index=True)

    def __str__(self):
        return f"{self.name} ({self.role.role_name})"


    class Meta:
        db_table = 'user_profile'


class UniversityMaster(AuditModel):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)
    address = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.code})"

    class Meta:
        db_table = 'university_master'

class CourseMaster(AuditModel):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)
    university = models.ForeignKey(UniversityMaster, on_delete=models.CASCADE, related_name='courses')

    def __str__(self):
        return f"{self.name} ({self.code})"

    class Meta:
        db_table = 'course_master'

class SessionMaster(AuditModel):
    name = models.CharField(max_length=100) # e.g. "2024 to 2028"
    start_year = models.IntegerField()
    end_year = models.IntegerField()

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'session_master'

class SubjectMaster(AuditModel):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True) # e.g. SUB001
    course = models.ForeignKey(CourseMaster, on_delete=models.CASCADE, related_name='subjects')
    session = models.ForeignKey(SessionMaster, on_delete=models.CASCADE, related_name='subjects')
    semester_or_year = models.CharField(max_length=100) # e.g. Semester 5
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.code})"

    class Meta:
        db_table = 'subject_master'

class ModuleMaster(AuditModel):
    name = models.CharField(max_length=255)
    subject = models.ForeignKey(SubjectMaster, on_delete=models.CASCADE, related_name='modules')
    order = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.subject.code} - {self.name}"

    class Meta:
        db_table = 'module_master'
        ordering = ['order']

class TopicMaster(AuditModel):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True) # e.g. TOP001
    module = models.ForeignKey(ModuleMaster, on_delete=models.CASCADE, related_name='topics', null=True, blank=True)
    subject = models.ForeignKey(SubjectMaster, on_delete=models.CASCADE, related_name='topics')
    description = models.TextField(null=True, blank=True)
    learning_objectives = models.TextField(null=True, blank=True) # JSON array of strings
    date_time = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.code} - {self.name}"

    class Meta:
        db_table = 'topic_master'

class RawMaterial(AuditModel):
    MATERIAL_TYPES = [
        ('pdf', 'PDF'),
        ('image', 'Image'),
        ('doc', 'Document'),
        ('video', 'Video'),
        ('youtube', 'YouTube Link'),
    ]
    topic = models.ForeignKey(TopicMaster, on_delete=models.CASCADE, related_name='raw_materials')
    title = models.CharField(max_length=255)
    material_type = models.CharField(max_length=50, choices=MATERIAL_TYPES)
    file = models.FileField(upload_to='raw_materials/', null=True, blank=True)
    file_url = models.CharField(max_length=500, null=True, blank=True)

    def __str__(self):
        return f"{self.title} ({self.material_type})"

    class Meta:
        db_table = 'raw_material'

class SummaryNotes(AuditModel):
    topic = models.ForeignKey(TopicMaster, on_delete=models.CASCADE, related_name='summary_notes')
    title = models.CharField(max_length=255)
    content = models.TextField(null=True, blank=True)
    file = models.FileField(upload_to='summary_notes/', null=True, blank=True)
    file_url = models.CharField(max_length=500, null=True, blank=True)

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'summary_notes'

class Assignment(AuditModel):
    topic = models.ForeignKey(TopicMaster, on_delete=models.CASCADE, related_name='assignments', null=True, blank=True)
    code = models.CharField(max_length=50, unique=True) # e.g. A001
    title = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    difficulty = models.CharField(max_length=50, default='beginner') # beginner, intermediate, advanced
    expected_duration = models.IntegerField(default=30) # in minutes
    source_pdf_path = models.CharField(max_length=500, null=True, blank=True)
    professor_allocation = models.ForeignKey('ProfessorAllocation', on_delete=models.SET_NULL, null=True, blank=True, related_name='assignments')
    oral_defense_enabled = models.BooleanField(default=False)
    oral_defense_config = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"{self.code} - {self.title}"

    class Meta:
        db_table = 'assignment'

class AssignmentQuestion(AuditModel):
    QUESTION_TYPES = [
        ('mcq', 'Multiple Choice Question'),
        ('short_answer', 'Short Answer'),
        ('long_answer', 'Long Answer'),
        ('numerical', 'Numerical'),
        ('descriptive', 'Descriptive'),
    ]
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='questions')
    code = models.CharField(max_length=50) # e.g. BQ001, Q001
    content = models.TextField()
    question_type = models.CharField(max_length=50, choices=QUESTION_TYPES)
    correct_answer = models.TextField()
    concept_tags = models.TextField(null=True, blank=True) # JSON array of strings
    difficulty = models.CharField(max_length=50, default='beginner')
    order = models.IntegerField(default=1)
    visualization_data = models.JSONField(null=True, blank=True)
    visualization_approved = models.BooleanField(default=False)
    visualization_approved_at = models.DateTimeField(null=True, blank=True)
    visualization_approved_by = models.ForeignKey(
        UserProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_question_visualizations'
    )

    def __str__(self):
        return f"{self.assignment.code} - {self.code}"

    class Meta:
        db_table = 'assignment_question'
        ordering = ['order']

class QuestionOption(AuditModel):
    question = models.ForeignKey(AssignmentQuestion, on_delete=models.CASCADE, related_name='options')
    option_letter = models.CharField(max_length=10) # e.g. a, b, c, d
    option_text = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.question.code} - {self.option_letter}) {self.option_text}"

    class Meta:
        db_table = 'question_option'
        ordering = ['option_letter']

def get_video_storage():
    """Return S3Boto3Storage when AWS_STORAGE_BUCKET_NAME is configured, else local FileSystemStorage."""
    bucket_name = (getattr(settings, 'AWS_STORAGE_BUCKET_NAME', '') or '').strip()
    if bucket_name:
        try:
            from storages.backends.s3boto3 import S3Boto3Storage
            return S3Boto3Storage(
                bucket_name=bucket_name,
                region_name=getattr(settings, 'AWS_S3_REGION_NAME', 'ap-south-1') or 'ap-south-1',
                access_key=getattr(settings, 'AWS_ACCESS_KEY_ID', None),
                secret_key=getattr(settings, 'AWS_SECRET_ACCESS_KEY', None),
                default_acl=None,
                querystring_auth=True,
                file_overwrite=False,
            )
        except ImportError:
            pass
    return FileSystemStorage()


def tutorial_video_upload_path(instance, filename):
    """Build upload path under topicvideos/<subject_code>/<filename>."""
    subject_code = 'general'
    if instance.topic_id and getattr(instance.topic, 'subject_id', None):
        subject_code = re.sub(r'[^A-Za-z0-9_-]', '_', instance.topic.subject.code) or 'general'
    safe_name = Path(filename).name
    return f"topicvideos/{subject_code}/{safe_name}"


class TutorialVideo(AuditModel):
    STORAGE_BACKENDS = [
        ('s3', 'AWS S3'),
        ('static', 'Static Asset'),
        ('external', 'External URL'),
        ('embed', 'Embedded Video / Interactive App (Iframe)'),
    ]

    topic = models.ForeignKey(TopicMaster, on_delete=models.CASCADE, related_name='tutorial_videos')
    code = models.CharField(max_length=50, null=True, blank=True) # e.g. VID001
    title = models.CharField(max_length=255)
    storage_backend = models.CharField(max_length=20, choices=STORAGE_BACKENDS, default='s3')
    video_file = models.FileField(
        upload_to=tutorial_video_upload_path,
        storage=get_video_storage,
        max_length=500,
        null=True,
        blank=True,
    )
    src = models.CharField(max_length=500, blank=True, default='') # S3 key, /videos/... static path, or HTTPS URL
    embed_code = models.TextField(null=True, blank=True) # Standalone HTML/iframe embed snippet from CueFrame, etc.
    description = models.TextField(null=True, blank=True)
    order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        if (
            not self.video_file
            and self.storage_backend == 's3'
            and (self.src or '').strip().lower().startswith(('http://', 'https://'))
        ):
            self.storage_backend = 'external'
        previous_file = None
        if self.pk:
            previous_file = (
                TutorialVideo.objects.filter(pk=self.pk)
                .values_list('video_file', flat=True)
                .first()
            )

        super().save(*args, **kwargs)

        if update_fields is not None and 'video_file' not in update_fields:
            return

        uploaded_name = self.video_file.name if self.video_file else ''
        if uploaded_name and (uploaded_name != previous_file or not self.src):
            TutorialVideo.objects.filter(pk=self.pk).update(src=uploaded_name)
            self.src = uploaded_name
        elif previous_file and not uploaded_name and self.src == previous_file:
            TutorialVideo.objects.filter(pk=self.pk).update(src='')
            self.src = ''

        if previous_file and previous_file != uploaded_name:
            _delete_tutorial_video_storage_file(previous_file)

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'tutorial_video'
        ordering = ['order', 'id']


def _delete_tutorial_video_storage_file(key):
    """Delete an unreferenced TutorialVideo file from S3 or local storage."""
    clean_key = (key or '').strip().lstrip('/')
    if not clean_key or clean_key.lower().startswith(('http://', 'https://')):
        return
    if TutorialVideo.objects.filter(Q(video_file=clean_key) | Q(src=clean_key)).exists():
        return
    try:
        storage = get_video_storage()
        if storage.exists(clean_key):
            storage.delete(clean_key)
    except Exception as exc:
        logger.warning("Failed to delete storage video '%s': %s", clean_key, exc)


@receiver(post_delete, sender=TutorialVideo)
def cleanup_tutorial_video_file_on_delete(sender, instance, **kwargs):
    """Remove the associated S3/storage video file when a TutorialVideo row is deleted."""
    candidate_keys = set()
    if instance.video_file and instance.video_file.name:
        candidate_keys.add(instance.video_file.name)
    if instance.storage_backend == 's3' and instance.src:
        candidate_keys.add(instance.src.strip())
    for key in candidate_keys:
        _delete_tutorial_video_storage_file(key)

class StudentTopicInteraction(AuditModel):
    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='interactions')
    topic = models.ForeignKey(TopicMaster, on_delete=models.CASCADE, related_name='interactions')
    interaction_type = models.CharField(max_length=50) # voice, chat
    transcript = models.TextField(null=True, blank=True) # JSON or text log
    recording_url = models.CharField(max_length=500, null=True, blank=True)
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.student.name} - {self.topic.name} - {self.interaction_type}"

    class Meta:
        db_table = 'student_topic_interaction'

class StudentTopicAssessmentReview(AuditModel):
    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='assessments')
    topic = models.ForeignKey(TopicMaster, on_delete=models.CASCADE, related_name='assessments')
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='assessments', null=True, blank=True)
    score = models.IntegerField(null=True, blank=True)
    questions_completed = models.IntegerField(default=0)
    total_questions = models.IntegerField(default=0)
    time_spent = models.IntegerField(default=0) # in seconds
    hints_used = models.IntegerField(default=0)
    engagement_score = models.IntegerField(default=0)
    status = models.CharField(max_length=50, default='in_progress') # completed, in_progress, not_started
    review_comments = models.TextField(null=True, blank=True)
    saved_answers = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"{self.student.name} - {self.topic.name} - {self.status}"

    class Meta:
        db_table = 'student_topic_assessment_review'

class Batch(AuditModel):
    code = models.CharField(max_length=50, unique=True) # e.g. B101
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    university = models.ForeignKey(UniversityMaster, on_delete=models.CASCADE, related_name='batches', null=True, blank=True)
    session = models.ForeignKey(SessionMaster, on_delete=models.CASCADE, related_name='batches', null=True, blank=True)
    course = models.ForeignKey(CourseMaster, on_delete=models.CASCADE, related_name='batches', null=True, blank=True)
    students = models.ManyToManyField(UserProfile, related_name='student_batches', limit_choices_to={'role__role_code': 'student'})

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'batch'
        verbose_name = 'Batch'
        verbose_name_plural = 'Batches'



class ProfessorAllocation(AuditModel):
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name='allocations')
    subject = models.ForeignKey(SubjectMaster, on_delete=models.CASCADE, related_name='allocations')
    professor = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='allocated_batches', limit_choices_to={'role__role_code': 'professor'})

    class Meta:
        db_table = 'professor_allocation'
        unique_together = ('batch', 'subject', 'professor')
        verbose_name = 'Professor Allocation'
        verbose_name_plural = 'Professor Allocations'

    def __str__(self):
        return f"{self.batch.name} - {self.subject.name} - {self.professor.name}"

class ChatSession(models.Model):
    session_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_sessions')
    assignment = models.ForeignKey('Assignment', on_delete=models.SET_NULL, null=True, blank=True, related_name='chat_sessions')
    question = models.ForeignKey('AssignmentQuestion', on_delete=models.SET_NULL, null=True, blank=True, related_name='chat_sessions')
    title = models.CharField(max_length=255, default="New Chat")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'chat_sessions'
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.title} ({self.session_id})"

class ChatMessage(models.Model):
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=50) # 'user' or 'assistant' or 'system'
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'chat_messages'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.role} at {self.created_at}"


class CodePatch(models.Model):
    assignment = models.OneToOneField(Assignment, on_delete=models.CASCADE, related_name='code_patch')
    question = models.TextField()
    segments = models.JSONField()
    question_segments = models.JSONField(default=list, blank=True)


class CodePatchSubmission(models.Model):
    patch = models.ForeignKey(CodePatch, on_delete=models.CASCADE)
    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    answers = models.JSONField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['patch', 'student'], name='one_code_patch_submission_per_student')
        ]


class UserActivityLog(models.Model):
    ACTION_CHOICES = [
        ('login', 'Signed In'),
        ('dashboard', 'Viewed Dashboard'),
        ('progress', 'Viewed My Progress'),
        ('study_notes', 'Viewed Study Notes'),
        ('video', 'Watched Topic Video'),
        ('assignment', 'Assignment Activity'),
        ('ai_tutor', 'AI Tutor Session'),
        ('oral_defense', 'Oral Defense'),
        ('code_patch', 'Code Patch Submission'),
    ]

    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='activity_logs')
    action = models.CharField(max_length=50, choices=ACTION_CHOICES, db_index=True)
    detail = models.CharField(max_length=255, blank=True, default='')
    path = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = 'user_activity_log'
        ordering = ['-created_at']
        verbose_name = 'User Activity Log'
        verbose_name_plural = 'User Activity Logs'

    def __str__(self):
        return f"{self.user.name} - {self.get_action_display()}"


class UserPoints(models.Model):
    SOURCE_CHOICES = [
        ('assignment', 'Assignment'),
        ('oral_defense', 'Oral Defense'),
        ('code_patch', 'Code Patch'),
        ('video', 'Topic Video'),
        ('voice', 'Voice Session'),
        ('chat', 'AI Tutor Chat'),
        ('bonus', 'Bonus / Reward'),
        ('adjustment', 'Manual Adjustment'),
    ]

    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='point_entries')
    points = models.IntegerField(default=0)
    source_type = models.CharField(max_length=40, choices=SOURCE_CHOICES, default='bonus', db_index=True)
    reason = models.CharField(max_length=255, blank=True, default='')
    reference_id = models.CharField(max_length=120, blank=True, default='')
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = 'user_points'
        ordering = ['-created_at']
        verbose_name = 'User Points'
        verbose_name_plural = 'User Points'

    def __str__(self):
        return f"{self.user.name}: {self.points:+d} pts ({self.get_source_type_display()})"

