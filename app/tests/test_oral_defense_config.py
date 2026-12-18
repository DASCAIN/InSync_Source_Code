import json
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, MagicMock, patch

from django.contrib.auth.models import User
from django.template.loader import render_to_string
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from voice_tutor import models

from services.oral_defense_service import OralDefenseService, get_level_config


GAME_CONFIG = {
    "enabled": True,
    "title": "Physics Oral Defense",
    "levels": [
        {
            "level": 1,
            "title": "Level 1: Forces",
            "topic": "Newton's laws",
            "question": "Explain how net force changes motion.",
            "knowledge_base": "A net force causes acceleration according to F = ma.",
        },
        {
            "level": 2,
            "title": "Level 2: Energy",
            "topic": "Conservation of energy",
            "question": "Defend the conservation of mechanical energy.",
            "knowledge_base": "In an isolated system, kinetic and potential energy transform while total energy remains constant.",
        },
    ],
}


class OralDefenseRuntimeTests(IsolatedAsyncioTestCase):
    def _service(self):
        service = OralDefenseService.__new__(OralDefenseService)
        service.api_key = "test-key"
        service.model = "test-model"
        service.voice = "onyx"
        service.synthesize_speech = AsyncMock(return_value=None)
        return service

    def _openai_context(self, payload):
        client = MagicMock()
        client.chat.completions.create = AsyncMock(return_value=SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(payload)))]
        ))
        context = MagicMock()
        context.__aenter__ = AsyncMock(return_value=client)
        context.__aexit__ = AsyncMock(return_value=None)
        return context

    def test_resolves_the_requested_professor_level(self):
        self.assertEqual(get_level_config(GAME_CONFIG, 2)["topic"], "Conservation of energy")

    async def test_passed_level_advances_to_next_professor_question(self):
        service = self._service()
        response = {
            "is_sound": True,
            "damage_dealt": 35,
            "boss_dialogue": "A sound defense.",
            "feedback": "You covered the required relationship.",
            "next_round": None,
        }
        with patch(
            "services.oral_defense_service.AsyncOpenAI",
            return_value=self._openai_context(response),
        ):
            result = await service.evaluate_turn(
                round_num=1,
                student_transcript="A net force causes acceleration, described by force equals mass times acceleration.",
                current_boss_hp=100,
                game_config=GAME_CONFIG,
            )

        self.assertEqual(result["next_round"], 2)
        self.assertFalse(result["is_defeated"])
        self.assertIn(GAME_CONFIG["levels"][1]["question"], result["boss_dialogue"])

    async def test_passing_final_level_completes_the_game(self):
        service = self._service()
        response = {
            "is_sound": True,
            "damage_dealt": 40,
            "boss_dialogue": "You have mastered the final challenge.",
            "feedback": "Complete and accurate.",
            "next_round": None,
        }
        with patch(
            "services.oral_defense_service.AsyncOpenAI",
            return_value=self._openai_context(response),
        ):
            result = await service.evaluate_turn(
                round_num=2,
                student_transcript="Energy changes form, but the total remains constant in an isolated system.",
                current_boss_hp=65,
                game_config=GAME_CONFIG,
            )

        self.assertTrue(result["is_defeated"])
        self.assertEqual(result["boss_hp"], 0)


class ProfessorGamePlanPreviewTests(SimpleTestCase):
    def test_preview_shows_the_authored_plan_instead_of_game_iframe(self):
        html = render_to_string("professor/topic_preview.html", {
            "topic": SimpleNamespace(id=1, name="Forces"),
            "subject": SimpleNamespace(name="Physics", code="PHY"),
            "note": None,
            "assignment": SimpleNamespace(code="A_GAME"),
            "questions_json": "[]",
            "question_count": 0,
            "batch_name": "Year 2",
            "game_enabled": True,
            "game_title": GAME_CONFIG["title"],
            "game_levels": GAME_CONFIG["levels"],
        })

        self.assertIn("The complete Oral Defense plan", html)
        self.assertIn("Explain how net force changes motion.", html)
        self.assertIn("Professor evaluation criteria", html)
        self.assertNotIn("game-preview-frame", html)
        self.assertNotIn("Sage AI Voice Tutor Grounding", html)


class OralDefenseScoringTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        university = models.UniversityMaster.objects.create(name='University', code='U')
        course = models.CourseMaster.objects.create(name='Science', code='S', university=university)
        term = models.SessionMaster.objects.create(name='Term', start_year=2025, end_year=2026)
        subject = models.SubjectMaster.objects.create(name='Physics', code='P', course=course, session=term)
        topic = models.TopicMaster.objects.create(subject=subject, code='F', name='Forces')
        assignment = models.Assignment.objects.create(
            topic=topic, code='A1', title='Forces', oral_defense_enabled=True, oral_defense_config=GAME_CONFIG
        )
        student = models.UserProfile.objects.create(
            user=User.objects.create(username='learner'), email='learner@example.org',
            role=models.UserRoleMaster.objects.create(role_name='Student', role_code='student'),
        )
        models.StudentTopicAssessmentReview.objects.create(
            student=student, assignment=assignment, topic=topic, status='completed'
        )

    def setUp(self):
        session = self.client.session
        session['user'] = {'id': 'learner', 'role': 'student'}
        session.save()
        self.page = reverse('voice_tutor:oral_defense_view', args=['A1'])
        self.api = reverse('voice_tutor:api_oral_defense_turn')
        page = self.client.get(self.page)
        self.assertNotContains(page, GAME_CONFIG['levels'][0]['knowledge_base'])
        self.battle = page.context['battle_id']
        service = OralDefenseService.__new__(OralDefenseService)
        service.api_key = service.model = 'test'
        service.synthesize_speech = AsyncMock(return_value=None)
        self.enterContext(patch('services.oral_defense_service.get_oral_defense_service', return_value=service))
        provider = self.enterContext(patch('services.oral_defense_service.AsyncOpenAI'))
        self.grade = provider.return_value.__aenter__.return_value.chat.completions.create = AsyncMock()

    def submit(self, text, score=10, passed=False, level=1, **extra):
        grade = {'is_sound': passed, 'damage_dealt': score, 'next_round': 99,
                 'boss_dialogue': 'Response', 'feedback': 'Feedback'}
        self.grade.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(grade)))]
        )
        return self.client.post(self.api, {
            'assignment_id': 'A1', 'battle_id': self.battle, 'transcript': text, 'round': level, **extra,
        }, content_type='application/json')

    def test_only_new_credit_counts_and_every_level_must_pass(self):
        for text, score, delta, hp in [
            ('Force increases', 10, 10, 90),
            ('Force goes up', 10, 0, 90),
            ('There is acceleration', 20, 10, 80),
            ('Force is involved', 15, 0, 80),
            ('A guess', 0, 0, 80),
        ]:
            result = self.submit(text, score, boss_hp=1).json()
            self.assertEqual((result['damage_dealt'], result['boss_hp']), (delta, hp))
            self.assertEqual(result['next_round'], 1)
            self.assertFalse(result['is_defeated'])

        duplicate = self.submit('  FORCE,   increases!! ', 50, True)
        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual(duplicate.json()['damage_dealt'], 0)
        self.assertEqual(self.grade.await_count, 5)
        result = self.submit('Net force equals mass times acceleration', 40, True).json()
        self.assertEqual((result['next_round'], result['damage_dealt'], result['boss_hp']), (2, 20, 60))
        self.assertEqual(self.submit('Old attempt', 50, True).status_code, 409)
        for i in range(5):
            result = self.submit(f'Energy attempt {i}', 25, level=2).json()
            self.assertEqual(result['boss_hp'], 35)
            self.assertFalse(result['is_defeated'])
        result = self.submit('Energy changes form but is conserved', 30, True, level=2).json()
        self.assertTrue(result['is_defeated'])
        self.assertEqual(result['boss_hp'], 0)
        self.assertEqual(self.submit('One more', 50, True, level=2).status_code, 409)

    def test_invalid_stale_and_skipped_turns_are_rejected_before_grading(self):
        self.assertEqual(self.submit('...').status_code, 400)
        self.assertEqual(self.submit('Skip to final', 50, True, level=2).status_code, 409)
        self.assertEqual(self.submit('Another battle', battle_id='fake').status_code, 409)
        self.client.get(self.page)
        self.assertEqual(self.submit('Previous battle').status_code, 409)
        self.grade.assert_not_awaited()

    def test_invalid_grade_allows_retry_without_losing_or_gaining_credit(self):
        self.submit('Partial answer', 10)
        with patch('voice_tutor.views.logger.exception'):
            self.assertEqual(self.submit('Edited answer', 50, 'false').status_code, 502)
        result = self.submit('Edited answer', 15).json()
        self.assertEqual((result['boss_hp'], result['damage_dealt']), (85, 5))

    def test_stale_parallel_evaluation_cannot_commit(self):
        from django.contrib.sessions.backends.db import SessionStore
        from voice_tutor.views import _commit_defense_turn

        key = self.client.session['oral_defense:A1']
        before = SessionStore(key)['battle']
        self.assertEqual(self.submit('Force increases').status_code, 200)
        self.assertFalse(_commit_defense_turn(key, before, dict(before, hp=0)))
        self.assertEqual(SessionStore(key)['battle']['hp'], 90)

    def test_inconsistent_grades_and_short_non_answers_cannot_advance(self):
        for text, score, passed in [('I do not know', 50, True), ('Some reasoning', 10, True),
                                    ('Incorrect claim', 50, False)]:
            result = self.submit(text, score, passed).json()
            self.assertFalse(result['is_sound'])
            self.assertEqual(result['next_round'], 1)
