from django.urls import path
from taller.views import (
    ClienteList, ClienteDetail,
    CategoriaList, CategoriaDetail,
    VehiculoList, VehiculoDetail,
    OrdenList, OrdenDetail,
)

urlpatterns = [
    path('clientes/', ClienteList.as_view()),
    path('clientes/<int:pk>/', ClienteDetail.as_view()),

    path('categorias/', CategoriaList.as_view()),
    path('categorias/<int:pk>/', CategoriaDetail.as_view()),

    path('vehiculos/', VehiculoList.as_view()),
    path('vehiculos/<int:pk>/', VehiculoDetail.as_view()),

    path('ordenes/', OrdenList.as_view()),
    path('ordenes/<int:pk>/', OrdenDetail.as_view()),
]
