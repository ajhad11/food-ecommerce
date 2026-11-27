from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()

class AuthenticationAndRoleTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.register_url = '/api/v1/auth/register/'
        self.login_url = '/api/v1/auth/login/'

    def test_customer_registration(self):
        response = self.client.post(self.register_url, {
            'email': 'newcustomer@test.com',
            'username': 'newcustomer',
            'password': 'Password@123',
            'first_name': 'New',
            'last_name': 'User',
            'role': 'CUSTOMER',
            'phone_number': '+91 9999988888'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['email'], 'newcustomer@test.com')

    def test_login_and_jwt_tokens(self):
        User.objects.create_user(
            email='logintest@test.com',
            username='logintest',
            password='TestPassword@123',
            role='CUSTOMER'
        )
        response = self.client.post(self.login_url, {
            'email': 'logintest@test.com',
            'password': 'TestPassword@123'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['role'], 'CUSTOMER')
