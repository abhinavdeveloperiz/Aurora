from django.shortcuts import redirect
from django.contrib import messages
from social_core.exceptions import AuthCanceled, AuthForbidden

class SocialAuthExceptionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        if isinstance(exception, AuthCanceled):
            messages.error(request, "Login cancelled. Please try again.")
            return redirect('login')
        elif isinstance(exception, AuthForbidden):
            messages.error(request, "Authentication failed. Please try again.")
            return redirect('login')
        return None