from django.urls import path, include


app_name = 'v1'


urlpatterns = [
    path('', include('api.v1.core.urls', namespace='core')),
    path('transactions/', include('api.v1.transactions.urls', namespace='transactions')),
]
