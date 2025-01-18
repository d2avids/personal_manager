from django.urls import path

from finances.projects.views import (ProjectListView, AddProjectView, ProjectOverviewView,
                                     EditProjectView, DeleteProjectView, AddProjectFormView)

app_name = 'finances'


urlpatterns = [
    path('', ProjectListView.as_view(), name='list'),
    path('add/', AddProjectView.as_view(), name='add'),
    path('<int:project_id>/edit/', EditProjectView.as_view(), name='edit'),
    path('<int:project_id>/delete/', DeleteProjectView.as_view(), name='delete'),
    path('overview/', ProjectOverviewView.as_view(), name='overview'),
    path('form/', AddProjectFormView.as_view(), name='add_form'),
]
