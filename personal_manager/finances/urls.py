from django.urls import path, include


app_name = 'finances'

urlpatterns = [
    path('projects/', include('finances.projects.urls', namespace='projects')),
    path('categories/', include('finances.categories.urls', namespace='categories')),
    path('transactions/', include('finances.transactions.urls', namespace='transactions')),
]
