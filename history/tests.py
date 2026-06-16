from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from finance.models import LoanPrediction
from .models import PredictionHistory
from .services import create_prediction_history


class PredictionHistoryDetailTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='history-user',
            email='history@example.com',
            password='test-password-123',
        )
        self.other_user = User.objects.create_user(
            username='other-user',
            password='test-password-123',
        )
        self.prediction = LoanPrediction.objects.create(
            user=self.user,
            gender=1,
            married=1,
            dependents=1,
            education=1,
            self_employed=0,
            applicant_income=7500,
            coapplicant_income=2500,
            loan_amount=180,
            loan_term=360,
            credit_history=1,
            property_area=2,
            prediction_result='Approved',
            approval_probability=88.5,
            eligibility_score=97.4,
            recommendation='Maintain your strong credit profile.',
        )
        with patch('history.services._model_name', return_value='Gradient Boosting Classifier'):
            self.record = create_prediction_history(
                instance=self.prediction,
                module='Finance',
                prediction_type='Loan Approval',
                prediction_result='Approved',
            )

    def test_history_snapshot_contains_only_required_report_metadata(self):
        self.assertEqual(self.record.source_object_id, self.prediction.pk)
        self.assertEqual(self.record.model_name, 'Gradient Boosting Classifier')
        self.assertEqual(self.record.data_source, 'loan_approval_dataset.csv')
        self.assertEqual(self.record.details['confidence'][0]['value'], 88.5)
        self.assertEqual(self.record.details['file_name'], 'loan_approval_dataset.csv')
        self.assertNotIn('recommendation', self.record.details)
        self.assertNotIn('graphs', self.record.details)
        self.assertNotIn('reports', self.record.details)
        self.assertTrue(
            any(item['name'] == 'Applicant Income' for item in self.record.details['inputs'])
        )

    def test_owner_can_view_complete_detail_page(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('history:history_detail', args=[self.record.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Gradient Boosting Classifier')
        self.assertContains(response, 'loan_approval_dataset.csv')
        self.assertContains(response, 'Applicant Income')
        self.assertContains(response, '88.5%')
        self.assertContains(response, 'Download PDF Report')
        self.assertNotContains(response, 'User Information')
        self.assertNotContains(response, 'Suggested Solution / Recommendation')
        self.assertNotContains(response, 'Processing Information')
        self.assertNotContains(response, 'Graphs, Charts & Reports')
        self.assertNotContains(response, 'Maintain your strong credit profile.')

    def test_other_user_cannot_view_detail_or_report(self):
        self.client.force_login(self.other_user)

        detail = self.client.get(reverse('history:history_detail', args=[self.record.pk]))
        report = self.client.get(reverse('history:history_report', args=[self.record.pk]))

        self.assertEqual(detail.status_code, 404)
        self.assertEqual(report.status_code, 404)

    def test_report_download_returns_pdf_with_required_filename(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('history:history_report', args=[self.record.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertEqual(
            response['Content-Disposition'],
            f'attachment; filename="prediction_report_{self.prediction.pk}.pdf"',
        )
        self.assertTrue(response.content.startswith(b'%PDF-'))
        self.assertGreater(len(response.content), 1000)
