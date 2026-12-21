from unittest.mock import AsyncMock, patch

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from services.openai_voice_service import OpenAIVoiceService
from voice_tutor import models


class VoiceAssessmentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        university = models.UniversityMaster.objects.create(name='University', code='U')
        course = models.CourseMaster.objects.create(name='Course', code='C', university=university)
        term = models.SessionMaster.objects.create(name='Term', start_year=2025, end_year=2026)
        subject = models.SubjectMaster.objects.create(name='Math', code='M', course=course, session=term)
        other = models.SubjectMaster.objects.create(name='Biology', code='B', course=course, session=term)
        topic = models.TopicMaster.objects.create(subject=subject, code='F', name='Fractions')
        empty = models.TopicMaster.objects.create(subject=subject, code='G', name='Geometry')
        models.TopicMaster.objects.create(subject=other, code='C', name='Cells')

        role = models.UserRoleMaster.objects.create(role_name='Student', role_code='student')
        student = models.UserProfile.objects.create(
            user=User.objects.create(username='learner'), role=role, email='student@example.org'
        )
        cls.batch = models.Batch.objects.create(code='B1', name='Batch')
        cls.batch.students.add(student)
        allocation = models.ProfessorAllocation.objects.create(subject=subject, batch=cls.batch, professor=student)
        private = models.ProfessorAllocation.objects.create(
            subject=subject, batch=models.Batch.objects.create(code='B2', name='Other'), professor=student
        )

        def assignment(code, topic, allocation):
            return models.Assignment.objects.create(
                topic=topic, code=code, title=code, professor_allocation=allocation
            )

        def question(parent, order, content):
            return models.AssignmentQuestion.objects.create(
                assignment=parent, code=f'Q{order}', content=content, order=order,
                question_type='mcq', correct_answer='answer-key'
            )

        first = assignment('A1', topic, allocation)
        question(first, 2, 'Second problem')
        q = question(first, 1, 'First problem')
        models.QuestionOption.objects.create(question=q, option_letter='A', option_text='One half')
        question(assignment('A2', topic, allocation), 1, 'Third problem')
        question(assignment('A3', topic, private), 1, 'Private problem')
        question(assignment('A4', empty, private), 1, 'Private geometry')
        question(assignment('A5', empty, allocation), 1, '   ')

    def setUp(self):
        session = self.client.session
        session['user'] = {'role': 'student', 'id': 'learner', 'email': 'student@example.org'}
        session.save()
        self.page = reverse('voice_tutor:openai_voice_tutor')
        self.api = reverse('voice_tutor:api_create_openai_voice_session')
        self.selection = {'subject_id': 'M', 'topic_id': 'F'}
        self.direct = {'assignment_id': 'A1', 'question_id': 'Q1', 'student_answer': 'A'}

    def start(self, **data):
        return self.client.post(self.api, data, content_type='application/json')

    def test_catalog_exposes_only_accessible_names_and_availability(self):
        page = self.client.get(self.page)
        self.assertEqual(page.context['voice_catalog'], [
            {'name': 'Math', 'code': 'M', 'topics': [
                {'name': 'Fractions', 'code': 'F', 'available': True},
                {'name': 'Geometry', 'code': 'G', 'available': False},
            ]},
        ])
        self.assertNotContains(page, 'First problem')
        self.assertNotContains(page, 'answer-key')
        self.assertContains(page, 'id="voice-topic"')

    @patch('voice_tutor.views.get_openai_voice_service')
    def test_start_uses_only_verified_questions_in_order(self, service):
        create = service.return_value.create_realtime_session = AsyncMock(return_value={'session_id': 's'})
        response = self.start(**self.selection, user_id='another', questions=['unrelated'], topic='fake')
        self.assertEqual(response.status_code, 200)
        create.assert_awaited_once_with(user_id='student@example.org', scope={
            'subject': 'Math', 'topic': 'Fractions', 'questions': [
                {'question': 'First problem', 'options': {'A': 'One half'}},
                {'question': 'Second problem', 'options': {}},
                {'question': 'Third problem', 'options': {}},
            ],
        })

    @patch('voice_tutor.views.get_openai_voice_service')
    def test_missing_empty_mismatched_and_revoked_scope_cannot_start(self, service):
        self.assertEqual(self.start().status_code, 400)
        self.assertEqual(self.start(subject_id='M', topic_id='G').status_code, 400)
        self.assertEqual(self.start(subject_id='B', topic_id='F').status_code, 404)
        self.assertEqual(self.start(subject_id='M', topic_id='C').status_code, 404)
        self.assertEqual(self.start(**self.selection, assignment_question=self.direct).status_code, 400)
        self.assertEqual(self.start(assignment_question=dict(self.direct, assignment_id='A3')).status_code, 404)
        self.batch.students.clear()
        self.assertEqual(self.start(**self.selection).status_code, 404)
        self.client.logout()
        self.assertEqual(self.start(**self.selection).status_code, 401)
        service.assert_not_called()

    @patch('voice_tutor.views.get_openai_voice_service')
    def test_questions_removed_after_page_load_disable_start(self, service):
        client = Client(enforce_csrf_checks=True)
        client.cookies = self.client.cookies
        page = client.get(self.page)
        self.assertTrue(page.context['voice_catalog'][0]['topics'][0]['available'])
        models.AssignmentQuestion.objects.filter(assignment__code__in=['A1', 'A2']).delete()
        response = client.post(
            self.api, self.selection, content_type='application/json',
            HTTP_X_CSRFTOKEN=str(page.context['csrf_token']),
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['code'], 'no_questions')
        service.assert_not_called()

    @patch('voice_tutor.views.get_openai_voice_service')
    def test_assignment_link_stays_on_one_question(self, service):
        page = self.client.get(self.page, self.direct)
        self.assertContains(page, 'First problem')
        self.assertNotContains(page, 'id="voice-subject"')
        self.assertNotContains(page, 'answer-key')
        create = service.return_value.create_realtime_session = AsyncMock(return_value={})
        self.assertEqual(self.start(assignment_question=self.direct).status_code, 200)
        scope = create.await_args.kwargs['scope']
        self.assertEqual(scope['topic'], 'Fractions')
        self.assertEqual(scope['question'], 'First problem')
        self.assertEqual(scope['selected_option'], 'A')
        self.assertNotIn('questions', scope)

    @patch('services.openai_voice_service.aiohttp.ClientSession')
    @patch('services.openai_voice_service.get_mem0_service')
    @patch.dict('os.environ', OPENAI_API_KEY='test')
    async def test_realtime_provider_receives_limited_instructions(self, memory, client):
        client.return_value.__aenter__.return_value = client.return_value
        post = client.return_value.post
        response = post.return_value.__aenter__.return_value
        response.status = 200
        response.json = AsyncMock(return_value={'value': 'secret'})
        scope = {'subject': 'Math', 'topic': 'Fractions', 'questions': [{'question': 'First problem'}]}
        await OpenAIVoiceService().create_realtime_session('learner', scope)
        session = post.call_args.kwargs['json']['session']
        instructions = session['instructions']
        self.assertIn('one question at a time', instructions)
        self.assertIn('Fractions', instructions)
        self.assertIn('First problem', instructions)
        self.assertNotIn('DSA', instructions)
        self.assertIn('final answer', instructions)
        self.assertIn('end_voice_session', instructions)
        self.assertEqual([tool['name'] for tool in session['tools']], ['end_voice_session'])

        await OpenAIVoiceService().create_realtime_session('learner', {'question': 'First problem'})
        discussion = post.call_args.kwargs['json']['session']
        self.assertEqual(discussion['tools'], session['tools'])
        self.assertIn('end_voice_session', discussion['instructions'])
        self.assertIn('resolved this question', discussion['instructions'])
        memory.return_value.retrieve_memories.assert_not_called()
