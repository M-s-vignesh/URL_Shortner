from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response


class CustomLoginPermission(IsAuthenticatedOrReadOnly):
    def message(self):
        return {'error' : 'Not Authenticated',
                         'login_url' : 'API/login'}