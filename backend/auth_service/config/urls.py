"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.db import DatabaseError, connection
from django.http import JsonResponse
from cuentas import views
from cuentas import sesion


def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        return JsonResponse({"estado": "error", "base_datos": "no disponible"}, status=503)
    return JsonResponse({"estado": "ok", "base_datos": "conectada"})

urlpatterns = [
    path('health/', health),
    path('admin/', admin.site.urls),
    path('api/auth/login/', views.LoginView.as_view()),
    path('api/auth/refresh/', views.RefreshView.as_view()),
    path('api/auth/logout/', views.LogoutView.as_view()),
    path('api/auth/me/', views.MeView.as_view()),
    path('api/auth/users/', views.UsersView.as_view()),
    path('api/auth/users/<int:pk>/', views.UserDetailView.as_view()),
    path('api/session/csrf/', sesion.CsrfView.as_view()),
    path('api/session/login/', sesion.SessionLoginView.as_view()),
    path('api/session/refresh/', sesion.SessionRefreshView.as_view()),
    path('api/session/logout/', sesion.SessionLogoutView.as_view()),
]
