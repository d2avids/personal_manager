from django.template.loader import render_to_string
from django.views.generic import CreateView, ListView, UpdateView, DeleteView
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.urls import reverse_lazy
from django.http import JsonResponse
from finances.models import Category, Subcategory
from finances.categories.forms import CategoryForm, SubcategoryForm


class CategoryListView(ListView):
    template_name = 'finances/categories/categories.html'
    model = Category
    context_object_name = 'categories'
    extra_context = {
        'title': _('Categories - Personal Manager')
    }

    def get_queryset(self):
        return self.model.objects.filter(user=self.request.user).prefetch_related('subcategories')


class AddCategoryView(CreateView):
    template_name = 'finances/categories/category_form.html'
    model = Category
    form_class = CategoryForm
    success_url = reverse_lazy('finances:categories:list')
    extra_context = {
        'title': _('Add Category')
    }

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class AddCategoryFormView(AddCategoryView):
    success_url = reverse_lazy('finances:transactions:list')

    def get(self, request, *args, **kwargs):
        form_html = render_to_string(
            'finances/categories/category_form.html', {'form': self.get_form()}, request=request
        )
        return JsonResponse({
            'success': True,
            'form_html': form_html
        })

    def form_valid(self, form):
        form.instance.user = self.request.user
        self.object = form.save()
        return JsonResponse({
            'success': True,
            'redirect_url': self.success_url
        })

    def form_invalid(self, form):
        form_html = render_to_string(self.template_name, {'form': form}, request=self.request)
        return JsonResponse({
            'success': False,
            'form_html': form_html
        })


class EditCategoryView(UpdateView):
    template_name = 'finances/categories/edit_category.html'
    model = Category
    form_class = CategoryForm
    success_url = reverse_lazy('finances:categories:list')
    extra_context = {
        'title': _('Edit Category')
    }

    def get_object(self, queryset=None):
        return get_object_or_404(Category, user=self.request.user, pk=self.kwargs.get('category_id'))

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class DeleteCategoryView(DeleteView):
    template_name = 'finances/categories/delete_category.html'
    model = Category
    success_url = reverse_lazy('finances:categories:list')
    extra_context = {
        'title': _('Delete Category')
    }

    def get_object(self, queryset=None):
        return get_object_or_404(Category, user=self.request.user, pk=self.kwargs.get('category_id'))


class AddSubcategoryView(CreateView):
    template_name = 'finances/categories/subcategory_form.html'
    model = Subcategory
    form_class = SubcategoryForm
    success_url = reverse_lazy('finances:categories:list')
    extra_context = {
        'title': _('Add Subcategory')
    }

    def get_initial(self):
        initials = super().get_initial()
        category_id = self.request.GET.get('category_id')
        if category_id:
            category = get_object_or_404(Category, pk=category_id, user=self.request.user)
            initials['category'] = category
        return initials

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class AddSubcategoryFormView(AddSubcategoryView):
    success_url = reverse_lazy('finances:transactions:list')

    def get(self, request, *args, **kwargs):
        form_html = render_to_string(self.template_name, {'form': self.get_form()}, request=request)
        return JsonResponse({
            'success': True,
            'form_html': form_html
        })

    def form_valid(self, form):
        self.object = form.save()
        return JsonResponse({
            'success': True,
            'redirect_url': self.success_url
        })

    def form_invalid(self, form):
        form_html = render_to_string(self.template_name, {'form': form}, request=self.request)
        return JsonResponse({
            'success': False,
            'form_html': form_html
        })


class EditSubcategoryView(UpdateView):
    template_name = 'finances/categories/edit_category.html'
    model = Subcategory
    form_class = SubcategoryForm
    success_url = reverse_lazy('finances:categories:list')
    extra_context = {
        'title': _('Edit Subcategory')
    }

    def get_object(self, queryset=None):
        return get_object_or_404(Subcategory, category__user=self.request.user, pk=self.kwargs.get('subcategory_id'))

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['category'].disabled = True
        return form


class DeleteSubcategoryView(DeleteView):
    template_name = 'finances/categories/delete_category.html'
    model = Category
    success_url = reverse_lazy('finances:categories:list')
    extra_context = {
        'title': _('Delete Category')
    }

    def get_object(self, queryset=None):
        return get_object_or_404(Subcategory, category__user=self.request.user, pk=self.kwargs.get('subcategory_id'))


def get_categories(request):
    return JsonResponse(
        {
            'categories': list(
                Category.objects.filter(user=request.user).values('id', 'name').order_by('name')
            )
        }
    )


def get_subcategories(request, category_id: int):
    return JsonResponse(
        {
            'subcategories': list(
                Subcategory.objects.filter(
                    category_id=category_id, category__user=request.user
                ).values('id', 'name').order_by('name')
            )
        }
    )
