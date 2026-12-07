import json
from io import StringIO
from unittest.mock import MagicMock, patch

from django.contrib.auth.models import User
from django.core.files.storage import FileSystemStorage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from services.video_storage_service import (
    get_topic_videos_payload,
    parse_youtube_embed_url,
    resolve_video_playback_url,
)
from voice_tutor.admin import TutorialVideoAdminForm
from voice_tutor.models import (
    Batch,
    CourseMaster,
    ProfessorAllocation,
    SessionMaster,
    SubjectMaster,
    SummaryNotes,
    TopicMaster,
    TutorialVideo,
    UniversityMaster,
    UserProfile,
    UserRoleMaster,
    get_video_storage,
)


@override_settings(DEBUG=False)
class TopicVideoTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.student_role = UserRoleMaster.objects.create(role_name="Student", role_code="student")
        self.prof_role = UserRoleMaster.objects.create(role_name="Professor", role_code="professor")
        self.univ = UniversityMaster.objects.create(name="InSync Univ", code="INS")
        self.course = CourseMaster.objects.create(name="CS", code="CSE", university=self.univ)
        self.session = SessionMaster.objects.create(name="2024-2028", start_year=2024, end_year=2028)

        self.prof_user = User.objects.create_user(username="prof_1", email="prof@example.com", password="pw")
        self.prof_profile = UserProfile.objects.create(
            user=self.prof_user, name="Prof One", email="prof@example.com", role=self.prof_role, is_approved=True
        )

        self.enrolled_user = User.objects.create_user(username="stu_enrolled", email="enrolled@example.com", password="pw")
        self.enrolled_profile = UserProfile.objects.create(
            user=self.enrolled_user, name="Enrolled Student", email="enrolled@example.com", role=self.student_role, is_approved=True
        )

        self.other_user = User.objects.create_user(username="stu_other", email="other@example.com", password="pw")
        self.other_profile = UserProfile.objects.create(
            user=self.other_user, name="Other Student", email="other@example.com", role=self.student_role, is_approved=True
        )

        self.dsa_subject = SubjectMaster.objects.create(
            name="Data Structures and Algorithms",
            code="SUB003",
            course=self.course,
            session=self.session,
            semester_or_year="Semester 3",
        )
        self.other_subject = SubjectMaster.objects.create(
            name="Physics",
            code="SUB999",
            course=self.course,
            session=self.session,
            semester_or_year="Semester 3",
        )

        self.dsa_topic = TopicMaster.objects.create(
            name="Dynamic Programming",
            code="DSA112",
            subject=self.dsa_subject,
        )
        self.other_topic = TopicMaster.objects.create(
            name="Kinematics",
            code="PHY101",
            subject=self.other_subject,
        )

        self.dsa_note = SummaryNotes.objects.create(
            topic=self.dsa_topic,
            title="DP Notes",
            content="# Dynamic Programming\nMemoization and tabulation.",
        )

        self.dsa_batch = Batch.objects.create(code="B_DSA", name="DSA Batch")
        self.dsa_batch.students.add(self.enrolled_profile)
        ProfessorAllocation.objects.create(
            batch=self.dsa_batch,
            subject=self.dsa_subject,
            professor=self.prof_profile,
        )

        self.other_batch = Batch.objects.create(code="B_PHY", name="Physics Batch")
        self.other_batch.students.add(self.other_profile)
        ProfessorAllocation.objects.create(
            batch=self.other_batch,
            subject=self.other_subject,
            professor=self.prof_profile,
        )

    def _login_as(self, profile):
        session = self.client.session
        session["user"] = {
            "id": profile.user.username,
            "name": profile.name,
            "role": profile.role.role_code,
            "email": profile.email,
        }
        session.save()

    def test_legacy_static_video_resolves(self):
        video = TutorialVideo.objects.create(
            topic=self.other_topic,
            code="VID001",
            title="Bagging",
            storage_backend="static",
            src="/videos/boosting.mp4",
        )
        self.assertEqual(resolve_video_playback_url(video), "/static/videos/boosting.mp4")

    def test_enrolled_student_sees_inline_and_dedicated_external_video(self):
        TutorialVideo.objects.create(
            topic=self.dsa_topic,
            code="VID_DSA_12",
            title="Dynamic Programming Walkthrough",
            storage_backend="external",
            src="https://cdn.example.com/dp.mp4",
        )
        self._login_as(self.enrolled_profile)

        detail_resp = self.client.get(reverse("voice_tutor:student_note_detail", args=[self.dsa_note.id]))
        tab_resp = self.client.get(reverse("voice_tutor:student_note_detail", args=[self.dsa_note.id]) + "?section=video")
        page_resp = self.client.get(reverse("voice_tutor:student_note_video", args=[self.dsa_note.id]))
        api_resp = self.client.get(reverse("voice_tutor:api_student_note_videos", args=[self.dsa_note.id]))

        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, "https://cdn.example.com/dp.mp4")
        self.assertContains(detail_resp, "Topic Walkthrough")
        self.assertEqual(tab_resp.status_code, 200)
        self.assertContains(tab_resp, "https://cdn.example.com/dp.mp4")
        self.assertEqual(page_resp.status_code, 200)
        self.assertContains(page_resp, "https://cdn.example.com/dp.mp4")
        self.assertEqual(api_resp.status_code, 200)
        self.assertEqual(json.loads(api_resp.content)["videos"][0]["url"], "https://cdn.example.com/dp.mp4")

    def test_unenrolled_student_blocked_on_detail_video_and_api(self):
        TutorialVideo.objects.create(
            topic=self.dsa_topic,
            code="VID_DSA_12",
            title="Dynamic Programming Walkthrough",
            storage_backend="external",
            src="https://www.youtube.com/watch?v=Vgkyp-dcUP4",
        )
        self._login_as(self.other_profile)

        detail_resp = self.client.get(reverse("voice_tutor:student_note_detail", args=[self.dsa_note.id]))
        page_resp = self.client.get(reverse("voice_tutor:student_note_video", args=[self.dsa_note.id]))
        api_resp = self.client.get(reverse("voice_tutor:api_student_note_videos", args=[self.dsa_note.id]))

        self.assertEqual(detail_resp.status_code, 403)
        self.assertEqual(page_resp.status_code, 403)
        self.assertEqual(api_resp.status_code, 403)

    def test_topic_page_view_uses_resolved_playback_url(self):
        TutorialVideo.objects.create(
            topic=self.dsa_topic,
            code="VID_DSA_12",
            title="Dynamic Programming Walkthrough",
            storage_backend="external",
            src="https://cdn.example.com/topic-dp.mp4",
        )
        self._login_as(self.enrolled_profile)

        resp = self.client.get(reverse("voice_tutor:topic_page", args=[self.dsa_subject.code, self.dsa_topic.code]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "https://cdn.example.com/topic-dp.mp4")

    def test_sync_topic_videos_command_maps_topics_idempotently(self):
        TopicMaster.objects.create(
            name="Introduction and Complexity Analysis",
            code="DSA101",
            subject=self.dsa_subject,
        )
        out = StringIO()
        call_command("sync_topic_videos", subject="SUB003", prefix="topicvideos/SUB003", stdout=out)
        call_command("sync_topic_videos", subject="SUB003", prefix="topicvideos/SUB003", stdout=out)

        self.assertEqual(TutorialVideo.objects.filter(topic__subject=self.dsa_subject).count(), 2)
        dp_video = TutorialVideo.objects.get(topic=self.dsa_topic)
        self.assertEqual(dp_video.storage_backend, "static")
        self.assertEqual(dp_video.src, "topicvideos/SUB003/Unit 12 - Dynamic Programming.mp4")
        self.assertEqual(dp_video.order, 12)

    def test_admin_form_rejects_non_video_extension_and_empty_source(self):
        bad_file = SimpleUploadedFile("notes.pdf", b"%PDF-1.4", content_type="application/pdf")
        form_bad_ext = TutorialVideoAdminForm(
            data={"topic": self.dsa_topic.id, "title": "Bad", "storage_backend": "external", "order": 1, "is_active": True},
            files={"video_file": bad_file},
        )
        self.assertFalse(form_bad_ext.is_valid())
        self.assertIn("video_file", form_bad_ext.errors)

        form_empty = TutorialVideoAdminForm(
            data={"topic": self.dsa_topic.id, "title": "Empty", "storage_backend": "external", "src": "", "order": 1, "is_active": True}
        )
        self.assertFalse(form_empty.is_valid())

    def test_inactive_video_is_excluded(self):
        TutorialVideo.objects.create(
            topic=self.dsa_topic,
            code="VID_HIDDEN",
            title="Hidden",
            storage_backend="external",
            src="https://www.youtube.com/watch?v=Vgkyp-dcUP4",
            is_active=False,
        )
        self.assertEqual(get_topic_videos_payload(self.dsa_topic), [])

    def test_get_video_storage_returns_filesystem_storage(self):
        self.assertIsInstance(get_video_storage(), FileSystemStorage)

    def test_tutorial_video_save_syncs_uploaded_file_name_to_src(self):
        uploaded = SimpleUploadedFile("Unit 12 - Dynamic Programming.mp4", b"ftypmp42", content_type="video/mp4")
        video = TutorialVideo(
            topic=self.dsa_topic,
            code="VID_UP",
            title="Uploaded DP",
            storage_backend="static",
            video_file=uploaded,
        )
        field = TutorialVideo._meta.get_field("video_file")
        mock_storage = MagicMock()
        mock_storage.get_available_name.side_effect = lambda name, max_length=None: name
        mock_storage.save.return_value = "topicvideos/SUB003/Unit 12 - Dynamic Programming.mp4"
        with patch.object(field, "storage", mock_storage):
            video.save()

        video.refresh_from_db()
        self.assertEqual(video.src, "topicvideos/SUB003/Unit 12 - Dynamic Programming.mp4")

    def test_youtube_url_parsing_variants(self):
        self.assertEqual(
            parse_youtube_embed_url("https://www.youtube.com/watch?v=Vgkyp-dcUP4"),
            "https://www.youtube-nocookie.com/embed/Vgkyp-dcUP4?rel=0",
        )
        self.assertEqual(
            parse_youtube_embed_url("https://youtu.be/Vgkyp-dcUP4?t=1m30s"),
            "https://www.youtube-nocookie.com/embed/Vgkyp-dcUP4?rel=0&start=90",
        )
        self.assertEqual(
            parse_youtube_embed_url("https://www.youtube.com/shorts/Vgkyp-dcUP4"),
            "https://www.youtube-nocookie.com/embed/Vgkyp-dcUP4?rel=0",
        )
        self.assertIsNone(parse_youtube_embed_url("https://example.com/video.mp4"))

    def test_youtube_tutorial_video_renders_iframe_across_notes_and_topic(self):
        video = TutorialVideo.objects.create(
            topic=self.dsa_topic,
            code="VID_YT_12",
            title="Dynamic Programming Walkthrough",
            src="https://www.youtube.com/watch?v=Vgkyp-dcUP4",
        )
        self.assertEqual(video.storage_backend, "external")

        self._login_as(self.enrolled_profile)
        detail_resp = self.client.get(reverse("voice_tutor:student_note_detail", args=[self.dsa_note.id]))
        tab_resp = self.client.get(reverse("voice_tutor:student_note_detail", args=[self.dsa_note.id]) + "?section=video")
        page_resp = self.client.get(reverse("voice_tutor:student_note_video", args=[self.dsa_note.id]))
        topic_resp = self.client.get(reverse("voice_tutor:topic_page", args=[self.dsa_subject.code, self.dsa_topic.code]))
        api_resp = self.client.get(reverse("voice_tutor:api_student_note_videos", args=[self.dsa_note.id]))

        expected_embed = "https://www.youtube-nocookie.com/embed/Vgkyp-dcUP4?rel=0"
        for resp in (detail_resp, tab_resp, page_resp, topic_resp):
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, "<iframe")
            self.assertContains(resp, expected_embed)
            self.assertContains(resp, 'referrerpolicy="strict-origin-when-cross-origin"')
            self.assertNotContains(resp, "<video")

        data = json.loads(api_resp.content)
        self.assertTrue(data["videos"][0]["is_youtube"])
        self.assertEqual(data["videos"][0]["url"], expected_embed)
