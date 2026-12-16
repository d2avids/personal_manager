from rest_framework import serializers


class ErrorResponseSerializer(serializers.Serializer):
    detail = serializers.DictField(
        child=serializers.ListField(
            child=serializers.CharField()
        ),
        help_text='Validation error details'
    )
