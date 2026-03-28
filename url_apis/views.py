import uuid
from datetime import timedelta
from django.utils import timezone
from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from .serializers import UrlShortnerSerializer, UrlResponseSerializer
from .models import UrlShortner
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .permissions import CustomLoginPermission
# Create your views here.


class ShortUrl(ModelViewSet):
    serializer_class = UrlShortnerSerializer
    queryset = UrlShortner.objects.all()
    permission_classes = [CustomLoginPermission]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        long_url = serializer.validated_data.get('long_url', '')
        existing = UrlShortner.objects.filter(long_url=long_url,
                                              is_active=True).first()
        if existing:
            obj = existing
            status_code = status.HTTP_200_OK
        else:
            self.perform_create(serializer)
            obj = serializer.instance
            status_code = status.HTTP_201_CREATED
        short_url = request.build_absolute_uri(f"/{obj.code}")
        created_at = obj.created_at
        serialized_data = UrlResponseSerializer({"short_url" : short_url,
                                                "created_at" : created_at})
        return Response(serialized_data.data, status=status_code)


    def perform_create(self, serializer):
        current_time = timezone.now()
        expiry = 2
        expiry_date = current_time + timedelta(days=expiry)
        serializer.save(created_by=self.request.user,
                        expires_at=expiry_date,
                        is_active=1,
                        code=self.generate_code())
    
    def generate_code(self, *args, **kwargs):
        while True:
            code = uuid.uuid4().hex[:8]
            existing = UrlShortner.objects.filter(code=code,
                                                  is_active=True).exists()
            if not existing:
                return code

