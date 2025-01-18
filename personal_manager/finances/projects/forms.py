from django import forms
from django.utils.translation import gettext_lazy as _

from finances.models import Project


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = (
            'name',
            'description',
            'start_datetime',
            'end_datetime',
        )
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'},),
            'description': forms.Textarea(attrs={'class': 'form-control', 'maxlength': 4096},),
            'start_datetime': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            ),
            'end_datetime': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            ),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user')
        super().__init__(*args, **kwargs)

    def clean_name(self):
        name = self.cleaned_data['name']
        if Project.objects.filter(user=self.user, name=name).exists():
            raise forms.ValidationError(
                _('Project with name %(name)s already exists'),
                params={'name': name},
            )
        return name
