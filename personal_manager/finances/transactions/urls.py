from django.urls import path

from finances.transactions.views import (TransactionListView, EditTransactionView,
                                         DeleteTransactionView, TransactionAddView)

app_name = 'transactions'


urlpatterns = [
    path('', TransactionListView.as_view(), name='list'),
    path('<int:transaction_id>/edit/', EditTransactionView.as_view(), name='edit'),
    path('<int:transaction_id>/delete/', DeleteTransactionView.as_view(), name='delete'),
    path('add/', TransactionAddView.as_view(), name='add_form'),
]
