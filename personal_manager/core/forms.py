from django import forms
from django.contrib.auth.forms import AuthenticationForm


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Email",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'style': 'background: #3b3b5c; color: #fff; border: 1px solid #6a5acd;',
            'placeholder': 'Enter your email'
        })
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'style': 'background: #3b3b5c; color: #fff; border: 1px solid #6a5acd;',
            'placeholder': 'Enter your password'
        })
    )
