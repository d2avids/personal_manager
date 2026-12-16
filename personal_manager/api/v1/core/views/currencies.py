from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiExample
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.currencies import CURRENCIES


class CurrenciesListView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        responses=OpenApiTypes.STR,
        description='A list of currency codes',
        examples=[
            OpenApiExample(
                'Sample currencies list',
                summary='Sample currencies list',
                description='Currencies codes list',
                value=['USD', 'EUR', 'GBP', 'JPY'],
                response_only=True,
            )
        ],
    )
    def get(self, request):
        return Response(list(CURRENCIES.keys()))
