from django.db import models
from django.contrib.auth.models import User

# Create your models here.


class UrlShortner(models.Model):
    long_url = models.URLField()
    code = models.CharField(unique=True, max_length=10, db_index=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Original URL : {self.long_url}"