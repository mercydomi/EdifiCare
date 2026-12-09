from django.urls import path
from . import views
from .general import ConsolidadoInterno

urlpatterns = [
    path('interno/fabre/consolidado/', ConsolidadoInterno.as_view()),
    path('pagos/', views.Pagos.as_view()),
    path('pagos/<uuid:pk>/', views.PagoDetalle.as_view()),
    path('pagos/<uuid:pk>/validar/', views.ValidarPago.as_view()),
    path('pagos/<uuid:pk>/rechazar/', views.RechazarPago.as_view()),
    path('cuotas/<uuid:pk>/pagos/', views.HistorialCuota.as_view()),
    path('periodos/<uuid:pk>/balance/', views.BalancePeriodo.as_view()),
    path('balance/', views.BalanceEdificio.as_view()),
    path('periodos/<uuid:pk>/recaudacion/', views.Recaudacion.as_view()),
    path('periodos/<uuid:pk>/gastos/<uuid:gasto_id>/pago/', views.PagoGasto.as_view()),
]
