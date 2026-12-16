from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, ListView, UpdateView, DeleteView

from finances.models import Category, Subcategory, Transaction
from finances.models import Project
from finances.transactions.forms import TransactionForm


class TransactionListView(ListView):
    template_name = 'finances/transactions/transactions.html'
    model = Transaction
    context_object_name = 'transactions'
    paginate_by = 30
    extra_context = {
        'title': _('Transactions'),
    }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context.update({
            'projects': Project.objects.filter(user=user).order_by('name'),
            'categories': Category.objects.filter(user=user).order_by('name'),
            'subcategories': self.subcategories,
            'project_id': self.project_id,
            'category_id': self.category_id,
            'subcategory_id': self.subcategory_id,
            'type': self.type,
        })
        return context

    def get_filters(self) -> None:
        self.project_id = self.request.GET.get('project_id', '-1')
        self.category_id = self.request.GET.get('category_id', '-1')
        self.subcategory_id = self.request.GET.get('subcategory_id', '-1')
        self.type = self.request.GET.get('type', '-1')

    def get_queryset(self):
        user = self.request.user
        queryset = self.model.objects.filter(user=user).order_by('-transaction_datetime')
        self.get_filters()

        if self.project_id and self.project_id != '-1':
            queryset = queryset.filter(project_id=self.project_id)

        if self.category_id and self.category_id != '-1':
            self.subcategories = Subcategory.objects.filter(category_id=self.category_id)
            queryset = queryset.filter(category_id=self.category_id)
        else:
            self.subcategories = None

        if self.subcategory_id and self.subcategory_id != '-1':
            queryset = queryset.filter(subcategory_id=self.subcategory_id)

        if self.type and self.type != '-1':
            queryset = queryset.filter(is_income=True if self.type == 'income' else False)

        return queryset.select_related('project', 'category', 'subcategory')


class TransactionAddView(CreateView):
    template_name = 'finances/transactions/transaction_form.html'
    form_class = TransactionForm
    model = Transaction
    success_url = reverse_lazy('finances:transactions:list')

    def get(self, request, *args, **kwargs):
        form_html = render_to_string(self.template_name, {'form': self.get_form()}, request=request)
        return JsonResponse({
            'success': True,
            'form_html': form_html
        })

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        self.object = form.save()
        return JsonResponse({
            'success': True,
            'redirect_url': self.success_url
        })

    def form_invalid(self, form):
        form_html = render_to_string(self.template_name, {'form': form}, request=self.request)
        return JsonResponse({'success': False, 'form_html': form_html})


class EditTransactionView(UpdateView):
    template_name = 'finances/transactions/edit_transaction.html'
    form_class = TransactionForm
    context_object_name = 'transaction'
    model = Transaction
    success_url = reverse_lazy('finances:transactions:list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_object(self, queryset=None):
        return get_object_or_404(Transaction, user=self.request.user, pk=self.kwargs.get('transaction_id'))


class DeleteTransactionView(DeleteView):
    template_name = 'finances/transactions/delete_transaction.html'
    model = Transaction
    success_url = reverse_lazy('finances:transactions:list')

    def get_object(self, queryset=None):
        return get_object_or_404(Transaction, user=self.request.user, pk=self.kwargs.get('transaction_id'))
