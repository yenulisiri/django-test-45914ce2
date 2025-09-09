from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculatorAPIView(APIView):
    """
    API endpoint for performing basic calculations.
    """

    def post(self, request):
        """
        Performs the calculation and returns the result.
        """
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            num1 = serializer.validated_data['num1']
            num2 = serializer.validated_data['num2']
            operation = serializer.validated_data['operation']

            try:
                if operation == '+':
                    result = num1 + num2
                elif operation == '-':
                    result = num1 - num2
                elif operation == '*':
                    result = num1 * num2
                elif operation == '/':
                    if num2 == 0:
                        return Response({"error": "Cannot divide by zero"}, status=status.HTTP_400_BAD_REQUEST)
                    result = num1 / num2
                else:
                    return Response({"error": "Invalid operation"}, status=status.HTTP_400_BAD_REQUEST)

                serializer.validated_data['result'] = result
                serializer.save(result=result) # Save with the calculated result

                return Response(serializer.data, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        """
        Lists all calculations.
        """
        calculations = Calculation.objects.all()
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)

    def delete(self, request):
        """
        Clear all calculation records.
        """
        Calculation.objects.all().delete()
        return Response({"message": "Calculator history cleared."}, status=status.HTTP_204_NO_CONTENT)

class CalculationDetailAPIView(APIView):
    """
    Retrieve, update or delete a calculation instance.
    """
    def get_object(self, pk):
        try:
            return Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            raise status.HTTP_404_NOT_FOUND

    def get(self, request, pk, format=None):
        calculation = self.get_object(pk)
        serializer = CalculationSerializer(calculation)
        return Response(serializer.data)

    def put(self, request, pk, format=None):
        calculation = self.get_object(pk)
        serializer = CalculationSerializer(calculation, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, format=None):
        calculation = self.get_object(pk)
        calculation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)