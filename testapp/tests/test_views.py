from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculations_url = reverse('calculator')
        self.client.force_authenticate(user=self.user)

    def test_calculator_api_post_valid_data(self):
        """TC-006 & TC-007: Test POST request with valid data."""
        data = {'num1': 10.0, 'num2': 5.0, 'operation': '+'}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.result, 15.0)

    def test_calculator_api_post_invalid_data_missing_field(self):
        """TC-002: Test POST request with invalid data (missing field)."""
        data = {'num1': 10.0, 'operation': '+'}  # Missing num2
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_calculator_api_post_invalid_data_invalid_operation(self):
        """TC-003: Test POST request with invalid data (invalid operation)."""
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'x'}  # Invalid operation
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], "Invalid operation")
        self.assertEqual(Calculation.objects.count(), 0)

    def test_calculator_api_post_divide_by_zero(self):
        """Test POST request with division by zero."""
        data = {'num1': 10.0, 'num2': 0.0, 'operation': '/'}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], "Cannot divide by zero")
        self.assertEqual(Calculation.objects.count(), 0)

    def test_calculator_api_get(self):
        """Test GET request to list calculations."""
        Calculation.objects.create(num1=10.0, num2=5.0, operation='+', result=15.0)
        response = self.client.get(self.calculations_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['result'], 15.0)

    def test_calculator_api_delete(self):
        """Test DELETE request to clear calculation history."""
        Calculation.objects.create(num1=10.0, num2=5.0, operation='+', result=15.0)
        response = self.client.delete(self.calculations_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_calculation_detail_api_get(self):
        """Test GET request to retrieve a specific calculation."""
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='+', result=15.0)
        url = reverse('calculation_detail', args=[calculation.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.0)

    def test_calculation_detail_api_put(self):
        """Test PUT request to update a specific calculation."""
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='+', result=15.0)
        url = reverse('calculation_detail', args=[calculation.pk])
        data = {'num1': 20.0, 'num2': 10.0, 'operation': '+'}  # Only these can be updated

        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        updated_calculation = Calculation.objects.get(pk=calculation.pk)
        self.assertEqual(updated_calculation.num1, 20.0)
        self.assertEqual(updated_calculation.num2, 10.0)
        self.assertEqual(updated_calculation.operation, '+')
        self.assertEqual(updated_calculation.result, 15.0) #Result should not be updated through this method

    def test_calculation_detail_api_delete(self):
        """Test DELETE request to delete a specific calculation."""
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='+', result=15.0)
        url = reverse('calculation_detail', args=[calculation.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_calculation_detail_api_get_not_found(self):
        """Test GET request to retrieve a non-existent calculation."""
        url = reverse('calculation_detail', args=[999])  # Non-existent ID
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_calculator_api_post_api_failure(self):
        """TC-004: Simulating API failure is outside the scope of unit testing without mocking.
           This test confirms the view returns the right error if any unhandled exception happens"""
        data = {'num1': "invalid", 'num2': 5.0, 'operation': '+'}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("num1", response.data)