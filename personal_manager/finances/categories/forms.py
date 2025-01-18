from django import forms
from django.utils.translation import gettext_lazy as _

from finances.models import Category, Subcategory


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name',)
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'},),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user')
        super().__init__(*args, **kwargs)

    def clean_name(self):
        name = self.cleaned_data['name']
        if Category.objects.filter(user=self.user, name=name).exists():
            raise forms.ValidationError(
                _('Category with name %(name)s already exists'),
                params={'name': name}
            )
        return name


class SubcategoryForm(forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=Category.objects.none(),
        widget=forms.Select(attrs={'class': 'form-control'},),
    )

    class Meta:
        model = Subcategory
        fields = ('category', 'name')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'},),
        }

    def __init__(self, *args, user=None, initial=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(
            user=user
        ).order_by('name')
        if initial and 'category' in initial:
            self.fields['category'].initial = initial['category']

    def clean_name(self):
        category, name = self.cleaned_data['category'], self.cleaned_data['name']
        if Subcategory.objects.filter(category=category, name=name).exists():
            raise forms.ValidationError(
                _('Subcategory with name %(name)s already exists for Category %(category)s'),
                params={
                    'name': name,
                    'category': category
                }
            )
        return name

    def clean_category(self):
        """Prevents the category being modified when editing subcategory."""
        if self.instance and self.instance.pk:
            return self.instance.category
        return self.cleaned_data['category']
