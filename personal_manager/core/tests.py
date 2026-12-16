"""Smoke tests: every page renders, every named URL resolves, the API answers."""
from datetime import timedelta
from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from finances.models import Category, Project, Subcategory, Transaction

User = get_user_model()


class HealthCheckTests(TestCase):
    def test_healthz_is_public(self):
        response = self.client.get('/healthz/')
        self.assertEqual(response.status_code, 200)

    def test_healthz_ignores_allowed_hosts(self):
        response = self.client.get('/healthz/', HTTP_HOST='not-allowed.example')
        self.assertEqual(response.status_code, 200)

    @mock.patch('django.db.backends.base.base.BaseDatabaseWrapper.cursor', side_effect=AssertionError('DB used'))
    def test_healthz_does_not_touch_db(self, _cursor):
        self.assertEqual(self.client.get('/healthz/').status_code, 200)


class UserModelTests(TestCase):
    def test_createsuperuser_without_username(self):
        with mock.patch.dict('os.environ', {'DJANGO_SUPERUSER_PASSWORD': 'pass-Word-123456'}):
            call_command(
                'createsuperuser',
                interactive=False,
                email='admin@example.com',
                first_name='Ad',
                last_name='Min',
                verbosity=0,
            )
        user = User.objects.get(email='admin@example.com')
        self.assertTrue(user.is_superuser and user.is_staff)
        self.assertTrue(self.client.login(username='admin@example.com', password='pass-Word-123456'))
        self.assertEqual(self.client.get('/admin/').status_code, 200)
        self.assertEqual(self.client.get('/admin/users/user/').status_code, 200)
        self.assertEqual(self.client.get(f'/admin/users/user/{user.pk}/change/').status_code, 200)


class AnonymousAccessTests(TestCase):
    def test_login_page_renders(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_private_pages_redirect_to_login(self):
        urls = [
            reverse('core:index'),
            reverse('finances:transactions:list'),
            reverse('finances:transactions:add_form'),
            reverse('finances:projects:list'),
            reverse('finances:categories:list'),
            reverse('finances:categories:json'),
            reverse('finances:categories:subcategories_json', args=[1]),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response['Location'].startswith(reverse('login')))

    def test_api_rejects_anonymous(self):
        urls = [
            reverse('api:v1:core:available-currencies'),
            reverse('api:v1:transactions:aggregated-transactions'),
            reverse('api:v1:transactions:transactions-by-projects') + '?type=income',
            reverse('api:v1:transactions:transactions-by-categories'),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertIn(self.client.get(url).status_code, (302, 401, 403))


class AuthenticatedSmokeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create(email='user@example.com', currency='USD')
        cls.user.set_password('pass-Word-123456')
        cls.user.save()
        cls.project = Project.objects.create(user=cls.user, name='Project')
        cls.category = Category.objects.create(user=cls.user, name='Category')
        cls.subcategory = Subcategory.objects.create(category=cls.category, name='Subcategory')
        now = timezone.now()
        cls.transaction = Transaction.objects.create(
            user=cls.user, currency='USD', amount=Decimal('100.00'), project=cls.project,
            category=cls.category, subcategory=cls.subcategory,
            transaction_datetime=now - timedelta(days=10), is_income=True,
        )
        Transaction.objects.create(
            user=cls.user, currency='USD', amount=Decimal('40.00'), project=None,
            category=cls.category, transaction_datetime=now - timedelta(days=5), is_income=False,
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_pages_render(self):
        urls = [
            reverse('core:index'),
            reverse('core:ref'),
            reverse('finances:transactions:list'),
            reverse('finances:transactions:list') + f'?category_id={self.category.id}&type=income',
            reverse('finances:transactions:add_form'),
            reverse('finances:transactions:edit', args=[self.transaction.id]),
            reverse('finances:transactions:delete', args=[self.transaction.id]),
            reverse('finances:projects:list'),
            reverse('finances:projects:add'),
            reverse('finances:projects:add_form'),
            reverse('finances:projects:overview'),
            reverse('finances:projects:edit', args=[self.project.id]),
            reverse('finances:projects:delete', args=[self.project.id]),
            reverse('finances:categories:list'),
            reverse('finances:categories:json'),
            reverse('finances:categories:add'),
            reverse('finances:categories:add_form'),
            reverse('finances:categories:edit', args=[self.category.id]),
            reverse('finances:categories:delete', args=[self.category.id]),
            reverse('finances:categories:subcategories_json', args=[self.category.id]),
            reverse('finances:categories:add_subcategory'),
            reverse('finances:categories:add_subcategory_form') + f'?category_id={self.category.id}',
            reverse('finances:categories:edit_subcategory', args=[self.subcategory.id]),
            reverse('finances:categories:delete_subcategory', args=[self.subcategory.id]),
            reverse('api:schema'),
            reverse('api:swagger-ui'),
            reverse('api:redoc'),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_add_forms_return_serializable_redirects(self):
        response = self.client.post(reverse('finances:projects:add_form'), {'name': 'Another project'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['redirect_url'], reverse('finances:transactions:list'))

        response = self.client.post(reverse('finances:categories:add_form'), {'name': 'Another category'})
        self.assertEqual(response.json()['redirect_url'], reverse('finances:transactions:list'))

        response = self.client.post(
            reverse('finances:categories:add_subcategory_form'),
            {'category': self.category.id, 'name': 'Another subcategory'},
        )
        self.assertEqual(response.json()['redirect_url'], reverse('finances:transactions:list'))

        response = self.client.post(reverse('finances:transactions:add_form'), {
            'project': '', 'category': self.category.id, 'subcategory': '', 'currency': 'EUR',
            'amount': '12.50', 'transaction_datetime': '2025-01-01T10:00', 'is_income': 'on',
        })
        self.assertEqual(response.json(), {
            'success': True, 'redirect_url': reverse('finances:transactions:list'),
        })

    def test_edit_and_delete_redirect(self):
        categories_url = reverse('finances:categories:list')

        response = self.client.post(
            reverse('finances:categories:edit', args=[self.category.id]), {'name': 'Renamed'}
        )
        self.assertRedirects(response, categories_url)

        response = self.client.post(
            reverse('finances:categories:edit_subcategory', args=[self.subcategory.id]),
            {'category': self.category.id, 'name': 'Renamed sub'},
        )
        self.assertRedirects(response, categories_url)

        spare_subcategory = Subcategory.objects.create(category=self.category, name='Spare')
        response = self.client.post(
            reverse('finances:categories:delete_subcategory', args=[spare_subcategory.id])
        )
        self.assertRedirects(response, categories_url)

        spare_category = Category.objects.create(user=self.user, name='Spare')
        response = self.client.post(reverse('finances:categories:delete', args=[spare_category.id]))
        self.assertRedirects(response, categories_url)

        spare_project = Project.objects.create(user=self.user, name='Spare')
        response = self.client.post(reverse('finances:projects:delete', args=[spare_project.id]))
        self.assertRedirects(response, reverse('finances:projects:list'))

    def test_api_available_currencies(self):
        response = self.client.get(reverse('api:v1:core:available-currencies'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('USD', response.json())

    def test_api_aggregated_transactions(self):
        url = reverse('api:v1:transactions:aggregated-transactions')
        for group_by in ('week', 'month', 'quarter'):
            for tx_type, total in (('income', 100), ('expense', 40)):
                with self.subTest(group_by=group_by, type=tx_type):
                    response = self.client.get(url, {'groupBy': group_by, 'type': tx_type})
                    self.assertEqual(response.status_code, 200)
                    body = response.json()
                    self.assertEqual(len(body['labels']), len(body['data']))
                    self.assertEqual(body['total'], total)
                    self.assertEqual(body['currency'], 'USD')

    def test_api_aggregated_transactions_converts_currency(self):
        fake_response = mock.Mock()
        fake_response.json.return_value = [
            {'fromCur': 'USD', 'toCur': 'EUR', 'date': '2025-01-01', 'rate': '0.5'},
        ]
        with mock.patch('core.services.currency_converter.requests.post', return_value=fake_response) as post:
            response = self.client.get(
                reverse('api:v1:transactions:aggregated-transactions'),
                {'type': 'income', 'currency': 'eur'},
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['total'], 50)
        self.assertEqual(response.json()['currency'], 'EUR')
        self.assertIsNotNone(post.call_args.kwargs.get('timeout'))

    def test_api_transactions_by_projects(self):
        response = self.client.get(
            reverse('api:v1:transactions:transactions-by-projects'), {'type': 'income'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['labels'], ['Project'])
        self.assertEqual(response.json()['data'], [100])

    def test_api_transactions_by_categories(self):
        response = self.client.get(reverse('api:v1:transactions:transactions-by-categories'))
        self.assertEqual(response.status_code, 200)

    def test_api_rejects_unknown_currency(self):
        for name in ('aggregated-transactions', 'transactions-by-projects'):
            with self.subTest(name=name):
                response = self.client.get(
                    reverse(f'api:v1:transactions:{name}'), {'type': 'income', 'currency': 'NOPE'}
                )
                self.assertEqual(response.status_code, 400)
