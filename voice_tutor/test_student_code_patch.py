import json
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from services.student_code_patch import check_patches
from voice_tutor import models


class StudentCodePatchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        university = models.UniversityMaster.objects.create(name='University', code='UNI')
        course = models.CourseMaster.objects.create(name='Computing', code='CS', university=university)
        session = models.SessionMaster.objects.create(name='Term', start_year=2025, end_year=2026)
        subject = models.SubjectMaster.objects.create(name='Algorithms', code='DSA', course=course, session=session)
        topic = models.TopicMaster.objects.create(name='Arrays', code='ARR', subject=subject)
        role = models.UserRoleMaster.objects.create(role_name='Student', role_code='student')
        cls.student = models.UserProfile.objects.create(
            user=User.objects.create(username='learner'), role=role, email='one@example.org'
        )
        batch = models.Batch.objects.create(code='B1', name='Batch')
        batch.students.add(cls.student)
        allocation = models.ProfessorAllocation.objects.create(subject=subject, batch=batch, professor=cls.student)
        cls.assignment = models.Assignment.objects.create(
            topic=topic, code='A1', title='Array challenge', professor_allocation=allocation
        )
        cls.review = models.StudentTopicAssessmentReview.objects.create(
            student=cls.student, topic=topic, assignment=cls.assignment
        )
        cls.game = models.CodePatch.objects.create(
            assignment=cls.assignment, question='Find the hidden_word.',
            question_segments=[{'text': 'Find the '}, {'answer': 'hidden_word'}, {'text': '.'}],
            segments=[{'text': 'def result():\n    return '}, {'answer': '13579'}],
        )

    def setUp(self):
        session = self.client.session
        session['user'] = {'id': 'learner', 'role': 'student', 'name': 'Learner'}
        session.save()
        self.game_url = self.url('student_code_patch')

    def url(self, name):
        return reverse('voice_tutor:' + name, args=['A1'])

    def complete(self):
        response = self.client.post(self.url('api_complete_assignment'), {'score': 100, 'answers': {}},
                                    content_type='application/json')
        self.assertTrue(response.json()['success'])

    def action(self, **data):
        return self.client.post(self.game_url, data, content_type='application/json')

    def test_unlock_mask_check_submit_and_revisit(self):
        self.assertRedirects(self.client.get(self.game_url), self.url('take_assignment'), fetch_redirect_response=False)
        self.assertEqual(self.action(action='clue', blank=1).status_code, 403)
        self.assertEqual(self.client.get(self.url('oral_defense_view')).status_code, 302)
        self.complete()
        page = self.client.get(self.game_url)
        self.assertContains(page, 'Sage clues')
        self.assertNotContains(page, 'hidden_word')
        self.assertNotContains(page, '13579')
        self.assertEqual(self.action(action='run', answers=['wrong', '13579']).json()['checks'], [False, True])
        self.assertFalse(self.action(action='submit', answers=['wrong', '13579']).json()['submitted'])
        answers = ['HIDDEN_WORD', '(13579)']
        self.assertEqual(self.action(action='run', answers=answers).json()['checks'], [True, True])
        self.assertFalse(models.CodePatchSubmission.objects.exists())
        for _ in range(2):
            self.assertTrue(self.action(action='submit', answers=answers).json()['submitted'])
        self.assertEqual(models.CodePatchSubmission.objects.count(), 1)
        self.assertEqual(self.client.get(self.game_url).context['submission'], answers)

    def test_retry_replaces_saved_solution_only_on_successful_submission(self):
        self.complete()
        original = ['hidden_word', '13579']
        retry = ['HIDDEN_WORD', '(13579)']
        self.assertTrue(self.action(action='submit', answers=original).json()['submitted'])
        self.assertFalse(self.action(action='submit', answers=['', '0']).json()['submitted'])
        self.assertEqual(self.action(action='run', answers=retry).json()['checks'], [True, True])
        self.assertEqual(self.client.get(self.game_url).context['submission'], original)
        self.assertTrue(self.action(action='submit', answers=retry).json()['submitted'])
        self.assertEqual(models.CodePatchSubmission.objects.count(), 1)
        self.assertEqual(self.client.get(self.game_url).context['submission'], retry)

    def test_only_attached_games_shown(self):
        self.complete()
        for boss in (True, False):
            self.assignment.oral_defense_enabled = boss
            self.assignment.oral_defense_config = {
                'title': 'Arena', 'levels': [{'topic': 'Arrays', 'question': 'Explain your reasoning.'}]
            } if boss else None
            self.assignment.save()
            arena = self.client.get(self.url('oral_defense_view'))
            self.assertEqual(arena.status_code, 200 if boss else 302)
            for enabled in (True, False):
                if enabled:
                    models.CodePatch.objects.get_or_create(assignment=self.assignment, defaults={
                        'question': self.game.question, 'segments': self.game.segments,
                    })
                else:
                    models.CodePatch.objects.filter(assignment=self.assignment).delete()
                response = self.client.get(self.url('take_assignment'))
                self.assertEqual(self.game_url in response.content.decode(), enabled)
                self.assertEqual(self.url('oral_defense_view') in response.content.decode(), boss)
        self.assertEqual(self.client.get(self.game_url).status_code, 404)

    def test_another_batch_cannot_open_or_check_game(self):
        self.complete()
        self.assignment.professor_allocation.batch.students.remove(self.student)
        self.assertEqual(self.client.get(self.game_url).status_code, 404)
        self.assertEqual(self.action(action='submit', answers=['hidden_word', '13579']).status_code, 404)

    @patch('services.plan_mode_service.get_openai_client')
    def test_sage_receives_masked_context_and_filters_answer(self, get_client):
        self.complete()
        create = get_client.return_value.with_options.return_value.chat.completions.create
        create.return_value.choices = [SimpleNamespace(message=SimpleNamespace(content='Use 13579.'))]
        response = self.action(action='clue', blank=2)
        self.assertNotIn('13579', response.json()['clue'])
        prompt = json.dumps(create.call_args.kwargs['messages'])
        self.assertNotIn('hidden_word', prompt)
        self.assertNotIn('13579', prompt)
        self.assertIn('[blank 2]', prompt)
        self.assertEqual(self.action(action='clue', blank=3).status_code, 400)

    def test_legacy_question_and_multiline_blanks(self):
        self.game.question_segments = []
        self.game.segments = [{'text': 'def result():\n'}, {'answer': '    x = "a b"\n    return x'}]
        self.game.save()
        self.complete()
        self.assertEqual(self.client.get(self.game_url).context['workspace']['question'], [{'text': self.game.question}])
        self.assertEqual(check_patches(self.game, ['    x="a b"\n    return x']), [True])
        self.assertEqual(check_patches(self.game, ['    x="ab"\n    return x']), [False])
        self.assertEqual(self.action(action='submit', answers=[]).status_code, 400)
