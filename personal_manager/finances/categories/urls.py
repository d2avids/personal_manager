from django.urls import path

from finances.categories.views import (CategoryListView, EditCategoryView,
                                       DeleteCategoryView, EditSubcategoryView,
                                       DeleteSubcategoryView, AddCategoryView, AddSubcategoryView, AddCategoryFormView,
                                       get_subcategories, get_categories, AddSubcategoryFormView)

app_name = 'categories'

urlpatterns = [
    path('', CategoryListView.as_view(), name='list'),
    path('json/', get_categories, name='json'),
    path('add/', AddCategoryView.as_view(), name='add'),
    path('form/add/', AddCategoryFormView.as_view(), name='add_form'),
    path('<int:category_id>/edit/', EditCategoryView.as_view(), name='edit'),
    path('<int:category_id>/delete/', DeleteCategoryView.as_view(), name='delete'),
    path('<int:category_id>/subcategories/json/', get_subcategories, name='subcategories_json'),
    path('subcategories/<int:subcategory_id>/edit/', EditSubcategoryView.as_view(), name='edit_subcategory'),
    path('subcategories/<int:subcategory_id>/delete/', DeleteSubcategoryView.as_view(), name='delete_subcategory'),
    path('subcategories/add/', AddSubcategoryView.as_view(), name='add_subcategory'),
    path('subcategories/form/add/', AddSubcategoryFormView.as_view(), name='add_subcategory_form'),
]
