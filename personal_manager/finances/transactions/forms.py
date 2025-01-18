from django import forms
from django.utils.translation import gettext_lazy as _

from finances.models import Subcategory, Transaction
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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        category = None

        if self.data:
            category = self.data.get('category')
        elif self.initial:
            category = self.initial.get('category')

        if category:
            try:
                self.fields['subcategory'].queryset = Subcategory.objects.filter(category=category)
            except Subcategory.DoesNotExist:
                self.fields['subcategory'].queryset = Subcategory.objects.none()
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
