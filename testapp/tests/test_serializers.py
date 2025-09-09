from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_calculation_serializer_valid_data(self):
        """Test serializer with valid data."""
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': '+'
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_calculation_serializer_invalid_data_divide_by_zero(self):
        """Test serializer with invalid data (division by zero)."""
        data = {
            'num1': 10.0,
            'num2': 0.0,
            'operation': '/'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)
        self.assertEqual(serializer.errors['non_field_errors'][0], "Cannot divide by zero.")

    def test_calculation_serializer_read_only_fields(self):
        """Test that read-only fields are indeed read-only."""
        data = {
            'id': 999,  # Attempt to set id
            'num1': 10.0,
            'num2': 5.0,
            'operation': '+',
            'result': 15.0,  # Attempt to set result
            'timestamp': '2023-10-27T10:00:00Z'  # Attempt to set timestamp
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())  # Should still be valid if other fields are correct
        calculation = serializer.save()
        self.assertNotEqual(calculation.id, 999) #id should not have changed
        self.assertNotEqual(calculation.result, 15.0) # result should not have changed (as it is calculated)