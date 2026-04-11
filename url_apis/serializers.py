from rest_framework.serializers import ModelSerializer
from .models import UrlShortner
from rest_framework import serializers
from django.utils import timezone


class UrlShortnerSerializer(ModelSerializer):
    class Meta:
        model = UrlShortner
        fields = '__all__'
        read_only_fields = ['code', 'created_by', 'created_at', 'expires_at', 'is_active']


class UrlResponseSerializer(serializers.Serializer):
    short_url = serializers.CharField()
    created_at = serializers.DateTimeField()

    def __init__(self, instance=None, data=..., **kwargs):
        fields = kwargs.pop('fields', None)
        super().__init__(instance, data, **kwargs)

        if fields:
            allowed = set(fields)
            existing = set(self.fields)
            remaining_fields = existing-allowed
            for field in remaining_fields:
                self.fields.pop(field)
