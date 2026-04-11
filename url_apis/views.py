import uuid
import requests
from datetime import timedelta
from django.utils import timezone
from django.views import View
from django.shortcuts import (redirect,
                              get_object_or_404,
                              HttpResponse,
                              )
from rest_framework.viewsets import ModelViewSet
from .serializers import UrlShortnerSerializer
from .models import UrlShortner, ClickAnalytics
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import action
from .permissions import CustomLoginPermission
from .tasks import add_user_details
# Create your views here.


class ShortUrl(ModelViewSet):
    serializer_class = UrlShortnerSerializer
    queryset = UrlShortner.objects.all()
    permission_classes = [CustomLoginPermission]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return UrlShortner.objects.none()
        if user.is_staff or user.is_superuser:
            return UrlShortner.objects.all()
        return UrlShortner.objects.filter(created_by=user)
    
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
        return Response({"short_url": short_url,
                         "created_at": created_at}, status=status_code)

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

    @action(detail=False, methods=['get'], url_path='short-urls')
    def get_short_url(self, request):
        queryset = UrlShortner.objects.filter(is_active=True)

        data = []
        for val in queryset:
            data.append({"short_url": request.build_absolute_uri(f"/{val.code}")})
        return Response(data, status=status.HTTP_200_OK)
        

class UrlRedirect(View):
    def get(self, request, code):
        obj = get_object_or_404(UrlShortner, code=code, is_active=True)
        if obj:
            if obj.expires_at and obj.expires_at >= timezone.now():
                ip = self.get_client_ip(request)
                agent = self.get_user_agent(request)
                refer = self.get_referer(request)
                city = self.get_city_and_country(ip=ip)
                add_user_details.delay(ip,
                                       agent,
                                       refer,
                                       city.get('city'),
                                       city.get('country'),
                                       obj.id)
                return redirect(obj.long_url)
            obj.is_active = False
            obj.save()
        return HttpResponse('Link Expired or Not found', status=404)
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')
    
    def get_user_agent(self, request):
        return request.META.get('HTTP_USER_AGENT')

    def get_referer(self, request):
        return request.META.get('HTTP_REFERER')
    
    def get_city_and_country(self, *args, **kwargs):
        ip = kwargs.get('ip')
        try:
            if ip in ["127.0.0.1", "0.0.0.0"]:
                return {"country": "Local", "city": "Local"}
            response = requests.get(f'https://ipapi.co/{ip}/json/', timeout=3)
            data = response.json()
            return {
                "country" : data.get('country'),
                "city": data.get('city')
            }
        except Exception as e:
            return {
                "country": None,
                "city": None
            }

        
    