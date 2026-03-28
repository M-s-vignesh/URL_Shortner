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
