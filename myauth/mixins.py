from django.contrib.auth.mixins import AccessMixin
from django.shortcuts import render


class LoginRequired401Mixin(AccessMixin):

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return render(request, 'myauth/401.html', status=401)
        return super().dispatch(request, *args, **kwargs)
