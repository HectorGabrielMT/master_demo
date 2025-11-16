from django.urls import path
from . import views

urlpatterns = [


    # Rutas para las CCPP
    path('autenticacion/', views.inicio_sesion , name='login'),
    path('cerrar_sesion/',views.cerrar_sesion, name='cerrar_sesion')
]