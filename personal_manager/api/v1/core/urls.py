from django.urls import path
from api.v1.core.views.currencies import CurrenciesListView

app_name = 'core'


urlpatterns = [
    path('available-currencies/', CurrenciesListView.as_view(), name='available-currencies'),
]
