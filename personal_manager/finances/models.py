from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxLengthValidator
from django.utils import timezone

from core.currencies import CURRENCIES
from core.dto.transactions import TransactionRecord


class Project(models.Model):
    user = models.ForeignKey(
        to='users.User',
        on_delete=models.CASCADE,
        related_name='projects',
        verbose_name=_('User')
    )
    name = models.CharField(
        max_length=200,
        verbose_name=_('Name')
    )
    description = models.TextField(
        blank=True,
        null=True,
        verbose_name=_('Description'),
        validators=[MaxLengthValidator(4096)],
    )
    start_datetime = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Project started at')
    )
    end_datetime = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Project finished at')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created at'),
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Updated at')
    )

    @property
    def is_ongoing(self):
        return self.end_datetime is None or timezone.now() < self.end_datetime

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'name'], name='unique_user_project'),
            models.CheckConstraint(
                check=models.Q(end_datetime__gte=models.F('start_datetime')),
                name='end_date_after_start_datetime'
            ),
        ]
        indexes = [
            models.Index(fields=['user', 'end_datetime'], name='user_end_datetime_idx'),
            models.Index(fields=['user', 'start_datetime', 'end_datetime'], name='user_start_end'),
        ]
        verbose_name = _('Project')
        verbose_name_plural = _('Projects')

    def __str__(self):
        return self.name


class Category(models.Model):
    user = models.ForeignKey(
        to='users.User',
        on_delete=models.CASCADE,
        related_name='categories',
        verbose_name=_('User')
    )
    name = models.CharField(
        max_length=200,
        verbose_name=_('Name'),
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'name'], name='unique_user_category'),
        ]
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')

    def __str__(self):
        return self.name


class Subcategory(models.Model):
    category = models.ForeignKey(
        to='finances.Category',
        on_delete=models.CASCADE,
        related_name='subcategories',
        verbose_name=_('Subcategory')
    )
    name = models.CharField(
        max_length=200,
        verbose_name=_('Name'),
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['category', 'name'], name='unique_category_subcategory'),
        ]
        verbose_name = _('Subcategory')
        verbose_name_plural = _('Subcategories')

    def __str__(self):
        return self.name


class Transaction(models.Model):
    user = models.ForeignKey(
        to='users.User',
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name=_('User')
    )
    currency = models.CharField(
        max_length=3,
        verbose_name=_('Currency'),
        default='USD'
    )
    amount = models.DecimalField(
        decimal_places=2,
        max_digits=25,
        validators=[MinValueValidator],
        verbose_name=_('Amount'),
    )
    project = models.ForeignKey(
        to='finances.Project',
        on_delete=models.PROTECT,
        related_name='transactions',
        verbose_name=_('Project'),
        blank=True,
        null=True
    )
    category = models.ForeignKey(
        to='finances.Category',
        on_delete=models.PROTECT,
        related_name='transactions',
        verbose_name=_('Category')
    )
    subcategory = models.ForeignKey(
        to='finances.Subcategory',
        on_delete=models.PROTECT,
        related_name='transactions',
        blank=True,
        null=True,
        verbose_name=_('Subcategory'),
    )
    transaction_datetime = models.DateTimeField(
        verbose_name=_('Transaction Date and Time')
    )
    is_income = models.BooleanField(
        verbose_name=_('Is Income'),
        help_text=_('Indicates if the transaction is income (True) or expense (False)')
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(amount__gt=0),
                name='amount_greater_zero',
                violation_error_message='Amount should be greater than zero'
            )
        ]
        indexes = [
            models.Index(fields=['user', 'project', 'category', 'subcategory'], name='user_transaction_index'),
            models.Index(fields=['user', 'category'], name='category_transaction_index'),
        ]
        verbose_name = _('Transaction')
        verbose_name_plural = _('Transactions')

    def to_dto(self) -> TransactionRecord:
        return TransactionRecord(
            currency=self.currency,
            date=self.transaction_datetime,
            amount=self.amount,
            project_id=int(self.project_id) if self.project_id else None
        )

    def __str__(self):
        return f"{self.amount} {self.currency}"
