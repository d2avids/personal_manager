from django import forms
from django.utils.translation import gettext_lazy as _

from finances.models import Subcategory, Transaction, Project, Category
from core.currencies import CURRENCIES


class TransactionForm(forms.ModelForm):
    currency = forms.ChoiceField(
        choices=[(key, key) for key in sorted(CURRENCIES.keys())],
        widget=forms.Select(attrs={'class': 'form-control'}, )
    )

    class Meta:
        model = Transaction
        fields = (
            'project',
            'category',
            'subcategory',
            'currency',
            'amount',
            'transaction_datetime',
            'is_income'
        )
        widgets = {
            'project': forms.Select(attrs={'class': 'form-control'}, ),
            'category': forms.Select(attrs={'class': 'form-control'}, ),
            'subcategory': forms.Select(attrs={'class': 'form-control'}, ),
            'amount': forms.NumberInput(attrs={'class': 'form-control'}, ),
            'transaction_datetime': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            ),
            'is_income': forms.CheckboxInput(
                attrs={'class': 'form-control', },
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

        if user:
            self.fields['project'].queryset = Project.objects.filter(user=user)
            self.fields['category'].queryset = Category.objects.filter(user=user)
        else:
            self.fields['project'].queryset = Project.objects.none()
            self.fields['category'].queryset = Category.objects.none()

        category_id = None
        if self.data.get('category'):
            category_id = self.data.get('category')
        elif self.initial.get('category'):
            category_id = self.initial.get('category')

        if category_id:
            self.fields['subcategory'].queryset = Subcategory.objects.filter(
                category_id=category_id,
            )
        else:
            self.fields['subcategory'].queryset = Subcategory.objects.none()


    def clean_currency(self):
        currency = self.cleaned_data['currency'].upper()
        if currency not in CURRENCIES:
            raise forms.ValidationError(
                _(f'Invalid currency: %(currency)s. Available currencies: %(currencies)s'),
                params={
                    'currency': currency,
                    'currencies': ", ".join(sorted(CURRENCIES.keys()))
                },
            )
        return currency
