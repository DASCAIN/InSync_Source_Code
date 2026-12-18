import json
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from app.services.generator import save_assignment_to_db
from services.plan_mode_service import generate_questions_with_ai, publish_plan_to_database
from voice_tutor import models


class AssignmentOptionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        university = models.UniversityMaster.objects.create(name='University', code='U')
        course = models.CourseMaster.objects.create(name='Computing', code='C', university=university)
        term = models.SessionMaster.objects.create(name='Term', start_year=2025, end_year=2026)
        subject = models.SubjectMaster.objects.create(name='Algorithms', code='CS201', course=course, session=term)
        cls.topic = models.TopicMaster.objects.create(subject=subject, code='DP', name='Dynamic Programming')

    def test_existing_options_display_one_label_without_changing_grading_values(self):
        assignment = models.Assignment.objects.create(code='A1', title='Assignment', topic=self.topic)
        question = models.AssignmentQuestion.objects.create(
            assignment=assignment, code='Q1', content='Which properties?', question_type='mcq', correct_answer='b'
        )
        for letter, text in [('a', 'A) greedy-choice and sorting'), ('b', 'B) optimal substructure'),
                             ('c', 'A binary tree'), ('d', 'D.length')]:
            models.QuestionOption.objects.create(question=question, option_letter=letter, option_text=text)

        student = models.UserProfile.objects.create(
            user=User.objects.create(username='learner'), email='learner@example.org',
            role=models.UserRoleMaster.objects.create(role_name='Student', role_code='student'),
        )
        models.StudentTopicAssessmentReview.objects.create(
            student=student, assignment=assignment, topic=self.topic, saved_answers={'Q1': 'b'}
        )
        session = self.client.session
        session['user'] = {'id': 'learner', 'role': 'student'}
        session.save()
        page = self.client.get(reverse('voice_tutor:take_assignment', args=['A1']))
        self.assertContains(page, 'A.</span> greedy-choice and sorting')
        self.assertContains(page, 'B.</span> optimal substructure')
        self.assertContains(page, 'C.</span> A binary tree')
        self.assertContains(page, 'D.</span> D.length')
        self.assertContains(page, 'Correct Answer: <span class="font-bold text-foreground">B</span>')
        self.assertContains(page, 'value="b" class="hidden peer"')
        self.assertEqual(json.loads(page.context['saved_answers_json']), {'Q1': 'b'})
        self.assertEqual(page.context['assignment']['questions'][0]['options'][1],
                         {'letter': 'b', 'text': 'optimal substructure', 'is_correct': True})
        self.assertEqual(question.options.get(option_letter='b').option_text, 'B) optimal substructure')

        session = self.client.session
        session['user'] = {'id': 'professor', 'role': 'professor'}
        session.save()
        detail = self.client.get(reverse('voice_tutor:professor_assignment_detail', args=['A1']))
        self.assertContains(detail, 'optimal substructure')
        self.assertNotContains(detail, 'B) optimal substructure')

    @patch('services.plan_mode_service.get_openai_client')
    def test_generated_preview_options_have_no_embedded_labels(self, client):
        question = {'q': 'Which one?', 'o': ['A) one', 'b) two', 'C. three', 'four'], 'a': 1}
        message = SimpleNamespace(content=json.dumps({'questions': [question]}))
        client.return_value.chat.completions.create.return_value.choices = [SimpleNamespace(message=message)]
        draft = generate_questions_with_ai('Algorithms', self.topic.name, 'A topic brief', count=1)
        self.assertEqual(draft[0]['o'], ['one', 'two', 'three', 'four'])
        self.assertEqual(draft[0]['a'], 1)

    def test_plan_publication_only_removes_matching_labels(self):
        result = publish_plan_to_database(
            subject_name='Algorithms', topic_name=self.topic.name, batch_name_or_code='B1', notes_list=[],
            questions_list=[{'q': 'Choose one', 'o': ['a) Θ(n)', 'B. Θ(n²)', '(C) Θ(1)', 'A) and B)'], 'a': 1}],
        )
        question = models.AssignmentQuestion.objects.get(assignment__code=result['assignment_code'])
        self.assertEqual(question.correct_answer, 'b')
        self.assertEqual(list(question.options.values_list('option_letter', 'option_text')),
                         [('a', 'Θ(n)'), ('b', 'Θ(n²)'), ('c', 'Θ(1)'), ('d', 'A) and B)')])

    def test_structured_assignment_preserves_uppercase_keys(self):
        code = save_assignment_to_db({
            'questions': [{'content': 'Which one?', 'question_type': 'mcq', 'correct_answer': 'A',
                           'options': [{'option_letter': 'A', 'option_text': 'A) A balanced tree'}]}]
        }, 'Algorithms', self.topic.name, 'B1')
        option = models.QuestionOption.objects.get(question__assignment__code=code)
        self.assertEqual((option.option_letter, option.option_text), ('A', 'A balanced tree'))
