from django.urls import path

from api.v1.transactions.views import (
    AggregatedTransactionsAPIView,
    TransactionsByProjectsAPIView,
    TransactionsByCategoriesAPIView
)

app_name = 'transactions'


urlpatterns = [
    path('aggregated/', AggregatedTransactionsAPIView.as_view(), name='aggregated-transactions'),
    path('by-projects/', TransactionsByProjectsAPIView.as_view(), name='transactions-by-projects'),
    path('by-categories/', TransactionsByCategoriesAPIView.as_view(), name='transactions-by-categories'),
]
