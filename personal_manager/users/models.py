from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.translation import gettext_lazy as _

from core.currencies import CURRENCIES


class UserManager(BaseUserManager):
    def create_superuser(self, email, password=None, first_name=None, last_name=None):
        user = self.model(
            email=email,
            first_name=first_name,
            last_name=last_name
        )
        user.set_password(password)
        user.is_staff = True
        user.is_superuser = True
        user.save()
        return user


class User(AbstractUser):
    username = None

    email = models.EmailField(_("email address"), unique=True)
    currency = models.CharField(
        _("Default Currency"),
        choices=[(key, key) for key in sorted(CURRENCIES.keys())],
        max_length=3,
        default="USD",
    )

    objects = UserManager()
    
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ['first_name', 'last_name']
