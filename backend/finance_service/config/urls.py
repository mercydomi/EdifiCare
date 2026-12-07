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
from django.urls import path, include
from django.db import DatabaseError, connection
from django.http import JsonResponse
from seguridad.vistas import VerificarIdentidad, VerificarAdministrador, VerificarAmbito


def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        return JsonResponse({"estado": "error", "base_datos": "no disponible"}, status=503)
    return JsonResponse({"estado": "ok", "base_datos": "conectada"})

urlpatterns = [
    path('api/', include('inmuebles.urls')),
    path('api/', include('cuotas.urls')),
    path('api/', include('pagos.urls')),
    path('health/', health),
    path('api/verificacion/identidad/', VerificarIdentidad.as_view()),
    path('api/verificacion/administrador/', VerificarAdministrador.as_view()),
    path('api/verificacion/ambito/<uuid:edificio_id>/<uuid:departamento_id>/', VerificarAmbito.as_view()),
    path('admin/', admin.site.urls),
]
