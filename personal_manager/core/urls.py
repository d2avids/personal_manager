from django.urls import path

from core.views import IndexView, RefIndexView


app_name = 'core'

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('ref/', RefIndexView.as_view(), name='ref'),
]
