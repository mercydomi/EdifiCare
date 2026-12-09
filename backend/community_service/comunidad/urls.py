from django.urls import path
from . import views
from . import servicios_adicionales as extras

urlpatterns = [
    path('servicios/', extras.Catalogo.as_view()),
    path('servicios/<uuid:pk>/', extras.ServicioDetalle.as_view()),
    path('solicitudes-servicios/', extras.Solicitudes.as_view()),
    path('solicitudes-servicios/<uuid:pk>/', extras.SolicitudDetalle.as_view()),
    path('areas/', views.Areas.as_view()),
    path('areas/<uuid:pk>/', views.AreaDetalle.as_view()),
    path('areas/<uuid:pk>/disponibilidad/', views.Disponibilidad.as_view()),
    path('calendario/', views.Calendario.as_view()),
    path('reservas/', views.Reservas.as_view()),
    path('reservas/<uuid:pk>/', views.ReservaDetalle.as_view()),
    path('reservas/<uuid:pk>/historial/', views.ReservaHistorial.as_view()),
    path('reservas/<uuid:pk>/<str:accion>/', views.ReservaAccion.as_view()),
    path('comunicados/', views.Comunicados.as_view()),
    path('comunicados/<uuid:pk>/', views.ComunicadoDetalle.as_view()),
    path('comunicados/<uuid:pk>/<str:accion>/', views.ComunicadoAccion.as_view()),
]
