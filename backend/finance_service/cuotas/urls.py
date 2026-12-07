from django.urls import path
from . import views

urlpatterns = [
    path('periodos/', views.Periodos.as_view()),
    path('periodos/<uuid:pk>/', views.PeriodoDetalle.as_view()),
    path('periodos/<uuid:pk>/gastos/', views.Gastos.as_view()),
    path('periodos/<uuid:pk>/gastos/<uuid:gasto_id>/', views.GastoDetalle.as_view()),
    path('periodos/<uuid:pk>/resumen/', views.Resumen.as_view()),
    path('periodos/<uuid:pk>/previsualizar/', views.Previsualizar.as_view()),
    path('periodos/<uuid:pk>/generar/', views.Generar.as_view()),
    path('periodos/<uuid:pk>/cuotas/', views.CuotasPeriodo.as_view()),
    path('recibos/', views.MisRecibos.as_view()),
]
