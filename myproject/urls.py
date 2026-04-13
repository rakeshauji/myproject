from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse

def home(request):
    return HttpResponse("Home Page")

urlpatterns = [
    path('admin/', admin.site.urls),

    # accounts app
    path('accounts/', include('accounts.urls')),

    # allauth
    path('accounts/', include('allauth.urls')),

    # direct pages (ONLY ONCE)
    path('forgot-password/', include('accounts.urls')),
    path('verify-otp/', include('accounts.urls')),
    path('reset-password/', include('accounts.urls')),

    path('', home),
]