from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from history.models import PredictionHistory


class DashboardHistoryPaginationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='dashboard-user',
            password='test-password-123',
        )
        for index in range(9):
            PredictionHistory.objects.create(
                user=self.user,
                module='Finance',
                prediction_type=f'Prediction {index}',
                prediction_result='Approved',
            )
        self.client.force_login(self.user)

    def test_dashboard_shows_four_history_records_per_page(self):
        response = self.client.get(reverse('dashboard:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['history_page']), 4)
        self.assertFalse(response.context['history_page'].has_previous())
        self.assertTrue(response.context['history_page'].has_next())
        self.assertNotContains(response, 'Prediction Trends')
        self.assertNotContains(response, 'Module Usage')

    def test_dashboard_history_navigation_uses_four_item_pages(self):
        response = self.client.get(
            reverse('dashboard:dashboard'),
            {'history_page': 2},
        )

        page = response.context['history_page']
        self.assertEqual(page.number, 2)
        self.assertEqual(len(page), 4)
        self.assertTrue(page.has_previous())
        self.assertTrue(page.has_next())
