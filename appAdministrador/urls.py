from django.urls import path
from appAdministrador.views.dataMaestra import ordenar_capitulos, unidad, CCPP, correo, inspeccion
from appAdministrador.views.gestion import gestion_ccpp, notificacion

from . import views

urlpatterns = [


    # Rutas para las CCPP
    path('ccpp/', CCPP.vista_panel_ccpp , name='ccpp'),
    path('ccpp/nueva', CCPP.nueva_ccpp , name='nueva_ccpp'),
    path('ccpp/editar/<int:ccpp_id>/', CCPP.editar_ccpp , name='editar_ccpp'),
    path('ccpp/eliminar/<int:ccpp_id>/', CCPP.eliminar_ccpp , name='eliminar_ccpp'),
    path('ccpp/unidades/<int:ccpp_id>/', CCPP.gestionUnidades_ccpp , name='gestionUnidades_ccpp'),
    path('ccpp/clonar/<int:ccpp_id>/', CCPP.clonar_ccpp, name='clonar_ccpp'),


    # Rutas para las unidades
    path('unidades/', unidad.vista_unidad , name='unidad'),
    path('unidades/nueva', unidad.nueva_unidad , name='nueva_unidad'),
    path('unidades/eliminar/<int:unidad_id>/', unidad.eliminar_unidad, name='eliminar_unidad'),    
    path('unidades/editar/<int:unidad_id>/', unidad.editar_unidad , name='editar_unidad'),


    # Rutas para Correo
    path('correo/', correo.correo , name='correo'),


    # Ruta para ordenar capitulos
    path('ordenar_capitulos/', ordenar_capitulos.ordenar_capitulos, name='ordenar_capitulos'),



    # Rutas para Inspecciones
    path('inspecciones/', inspeccion.vista_inspecciones , name='inspecciones'),
    path('inspecciones/nueva', inspeccion.nueva_inspeccion , name='nueva_inspeccion'),
    path('inspecciones/editar/<int:inspeccion_id>/', inspeccion.editar_inspeccion , name='editar_inspeccion'),



    # Ruta de pagina principal del administrador
    path('', gestion_ccpp.vista_panel_principal , name='panel_principal'),
    path('gestion_ccpp/<int:ccpp_id>/', gestion_ccpp.vista_gestion_ccpp , name='gestion_ccpp'),




    path('noti/',gestion_ccpp.notificar),
    

    
    # Ruta para la vista de detalle/guardar (la que ya tenías)
    path('notificacion/<int:ccpp_pk>/<int:unidad_pk>/<int:anio>/<str:mes>/<int:inspeccion_pk>/', 
         notificacion.notificacion_detalle, name='notificacion'),
         
    # NUEVA RUTA DE ELIMINACIÓN
    path('notificacion/eliminar/<int:ccpp_pk>/<int:unidad_pk>/<int:anio>/<str:mes>/<int:inspeccion_pk>/', 
         notificacion.notificacion_eliminar, name='eliminar_notificacion'),





    






]