from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from api.serializers import ErrorResponseSerializer
from api.v1.transactions.serializers import (
    TransactionParamsSerializer,
    TransactionsByProjectsParamsSerializer,
    TransactionsByCategoriesParamsSerializer
)
from core.currencies import CURRENCIES
from core.services.aggregation.transactions import AggregatedTransactionsService
from core.services.aggregation.transactions_by_projects import TransactionsByProjectsService


class AggregatedTransactionsAPIView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = TransactionParamsSerializer

    @extend_schema(
        parameters=[TransactionParamsSerializer],
        responses={
            200: TransactionParamsSerializer,
            400: OpenApiResponse(description='Bad Request', response=ErrorResponseSerializer),
            401: OpenApiResponse(description='Unauthorized'),
        }
    )
    def get(self, request):
        serializer = self.serializer_class(data=request.GET)
        serializer.is_valid(raise_exception=True)
        params = serializer.validated_data

        is_income = (params['type'] == 'income')
        service = AggregatedTransactionsService(
            is_income=is_income,
            user_id=request.user.id,
            currency=params.get('currency'),
            start_date=params.get('startDate'),
            end_date=params.get('endDate'),
            period_type=params['groupBy'],
        )
        result = service.get()
        sums, currency = result.sums, result.currency
        return Response({
            'labels': result.labels,
            'data': sums,
            'total': sum(sums),
            'currency': currency,
            'currency_symbol': CURRENCIES[currency].symbol,
        }, status=status.HTTP_200_OK)


class TransactionsByProjectsAPIView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = TransactionsByProjectsParamsSerializer

    @extend_schema(
        parameters=[TransactionsByProjectsParamsSerializer],
        responses={
            200: TransactionsByProjectsParamsSerializer,
            400: OpenApiResponse(description='Bad Request', response=ErrorResponseSerializer),
            401: OpenApiResponse(description='Unauthorized'),
        }
    )
    def get(self, request):
        serializer = self.serializer_class(data=request.GET)
        serializer.is_valid(raise_exception=True)
        params = serializer.validated_data
        is_income = (params['type'] == 'income')

        service = TransactionsByProjectsService(
            is_income=is_income,
            user_id=request.user.id,
            currency=params.get('currency'),
            start_date=params.get('startDate'),
            end_date=params.get('endDate'),
        )
        result = service.get_aggregated_transactions_by_projects()
        currency = result.currency

        return Response({
            'labels': result.labels,
            'data': result.sums,
            'currency': currency,
            'currency_symbol': CURRENCIES[result.currency].symbol,
        })


class TransactionsByCategoriesAPIView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = TransactionsByCategoriesParamsSerializer

    @extend_schema(
        parameters=[TransactionsByCategoriesParamsSerializer],
        responses={
            200: TransactionsByCategoriesParamsSerializer,
            400: OpenApiResponse(description='Bad Request', response=ErrorResponseSerializer),
            401: OpenApiResponse(description='Unauthorized'),
        }
    )
    def get(self, request):
        type_param = request.GET.get('type', 'income').lower()
        if type_param not in ('income', 'expense'):
            return Response(
                {'detail': 'Invalid type, use "income" or "expense".'},
                status=status.HTTP_400_BAD_REQUEST
            )
        flag = (type_param == 'income')
        # TODO: Replace with real service call
        data_map = {
            True: [5000, 3000, 7000, 2000, 30000, 15000, 2000, 5000],
            False: [5000, 3000, 7000, 2000, 30000, 15000, 2000, 5000],
        }
        return Response({
            'labels': [
                "Category A", "Category B", "Category C", "Category D",
                "Salary", "Tutoring", "Something", "Emmm"
            ],
            'data': data_map[flag],
            'currency_symbol': CURRENCIES.get(
                request.GET.get('currency', 'USD'),
                CURRENCIES['USD']
            ).symbol,
        })
