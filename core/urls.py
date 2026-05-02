from django.urls import path

from core.views import landing_view, login_view


urlpatterns = [
        path('', landing_view, name='landing'),
        path('login/', login_view, name='login')
]