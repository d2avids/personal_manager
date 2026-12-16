from rest_framework import serializers


class TransactionParamsSerializer(serializers.Serializer):
    type = serializers.ChoiceField(
        choices=['income', 'expense'],
        default='income',
        help_text="Transaction type: 'income' or 'expense'."
    )
    currency = serializers.CharField(
        required=False,
        help_text='Currency code, e.g. USD'
    )
    startDate = serializers.DateField(
        required=False,
        help_text='Start date in YYYY-MM-DD'
    )
    endDate = serializers.DateField(
        required=False,
        help_text='End date in YYYY-MM-DD'
    )
    groupBy = serializers.ChoiceField(
        choices=['week', 'month', 'quarter'],
        default='quarter',
        help_text='Grouping period'
    )


class TransactionsByProjectsParamsSerializer(serializers.Serializer):
    type = serializers.ChoiceField(
        choices=['income', 'expense'],
        help_text="Transaction type: 'income' or 'expense'."
    )
    startDate = serializers.DateField(
        required=False,
        help_text='Start date in YYYY-MM-DD'
    )
    endDate = serializers.DateField(
        required=False,
        help_text='End date in YYYY-MM-DD'
    )
    currency = serializers.CharField(
        default='USD',
        help_text='Currency code, e.g. USD'
    )


class TransactionsByCategoriesParamsSerializer(serializers.Serializer):
    type = serializers.ChoiceField(
        choices=['income', 'expense'],
        default='income',
        help_text="Transaction type: 'income' or 'expense'."
    )
    currency = serializers.CharField(
        default='USD',
        help_text='Currency code, e.g. USD'
    )
