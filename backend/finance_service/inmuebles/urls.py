from django.urls import path
from . import views

urlpatterns = [
    path('edificio/', views.EdificioView.as_view()),
    path('departamentos/', views.DepartamentosView.as_view()),
    path('departamentos/indicadores/', views.IndicadoresView.as_view()),
    path('departamentos/<uuid:pk>/', views.DepartamentoDetalleView.as_view()),
    path('interno/edificios/<uuid:edificio_id>/departamentos/<uuid:departamento_id>/', views.VerificarDepartamentoView.as_view()),
]
