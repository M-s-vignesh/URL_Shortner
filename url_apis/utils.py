from rest_framework.exceptions import NotAuthenticated
from rest_framework.views import exception_handler


def custom_login_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None and isinstance(exc, NotAuthenticated):
        response.data = {'error' : 'Please Login first',
                         'login_url' : '/API/login'}
    return response