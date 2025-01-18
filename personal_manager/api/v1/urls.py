from django.urls import path

from api.v1.views import get_aggregated_income, get_aggregated_expense, get_projects_by_income, get_categories_by_income, get_projects_by_expenses, get_categories_by_expenses

app_name = 'v1'


urlpatterns = [
    path('aggregated_income/', get_aggregated_income, name='aggregated_income'),
    path('aggregated_expense/', get_aggregated_expense, name='aggregated_expenses'),
    path('projects_by_income/', get_projects_by_income, name='projects-by-income'),
    path('categories_by_income/', get_categories_by_income, name='categories-by-income'),
    path('projects_by_expenses/', get_projects_by_expenses, name='projects-by-expenses'),
    path('categories_by_expenses/', get_categories_by_expenses, name='categories-by-expenses'),
]
