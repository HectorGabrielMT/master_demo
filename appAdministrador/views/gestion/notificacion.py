# app/views.py

from django.shortcuts import render, redirect, get_object_or_404
from appAdministrador.models import tbl_CCPP, tbl_Unidad, tbl_inspeccion, tbl_Notificacion,tbl_Cronograma
from datetime import date
from django.views.decorators.http import require_POST # Importar para restringir el método

# ... (otras funciones) ...

@require_POST
def notificacion_eliminar(request, ccpp_pk, unidad_pk, anio, mes, inspeccion_pk):
    """
    Elimina una notificación existente y redirige a la vista de detalle.
    """
    # 1. Obtener objetos necesarios
    ccpp = get_object_or_404(tbl_CCPP, pk=ccpp_pk)
    unidad = get_object_or_404(tbl_Unidad, pk=unidad_pk)
    inspeccion = get_object_or_404(tbl_inspeccion, pk=inspeccion_pk)

    # 2. Intentar obtener y eliminar la notificación
    try:
        notificacion = tbl_Notificacion.objects.get(
            id_ccpp=ccpp, 
            id_unidad=unidad, 
            id_inspeccion=inspeccion, 
            anio=anio, 
            mes=mes
        )
        notificacion.delete()
        # Mensaje de éxito opcional aquí: messages.success(...)
        
    except tbl_Notificacion.DoesNotExist:
        # La notificación ya no existe, ignorar o mostrar un error
        pass 
        
    return redirect('notificacion', 
                    ccpp_pk=ccpp_pk, 
                    unidad_pk=unidad_pk, 
                    anio=anio, 
                    mes=mes, 
                    inspeccion_pk=inspeccion_pk)







# app/views.py (Función notificacion_detalle corregida)

def notificacion_detalle(request, ccpp_pk, unidad_pk, anio, mes, inspeccion_pk):
    # 1. Obtener los objetos clave
    ccpp = get_object_or_404(tbl_CCPP, pk=ccpp_pk)
    unidad = get_object_or_404(tbl_Unidad, pk=unidad_pk)
    inspeccion = get_object_or_404(tbl_inspeccion, pk=inspeccion_pk)
    
    # Lista de meses para iterar y para opciones de filtro
    meses_orden = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 
                   'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']

    # ----------------------------------------------------------------------
    # A. MANEJO DE FILTROS Y BÚSQUEDA
    # ----------------------------------------------------------------------
    search_anio = request.GET.get('search_anio', str(anio))
    search_mes = request.GET.get('search_mes', '') 
    
    # 2. Intenta obtener una notificación existente
    try:
        notificacion = tbl_Notificacion.objects.get(
            id_ccpp=ccpp, 
            id_unidad=unidad, 
            id_inspeccion=inspeccion, 
            anio=anio, 
            mes=mes
        )
    except tbl_Notificacion.DoesNotExist:
        notificacion = None

    # 3. Inicializar 'initial_data' para el formulario
    if notificacion:
        initial_data = {
            'fecha': notificacion.fecha, 
            'para': notificacion.para, 
            'cc': notificacion.cc, 
            'cco': notificacion.cco,
        }
    else:
        initial_para = "\n".join(filter(None, [
            ccpp.operario_comunidad, ccpp.empresa_especializada, 
            ccpp.administracion_edificio, ccpp.tecnico_especialista, ccpp.tecnico_cabecera
        ]))
        initial_data = {
            'fecha': date.today(), 
            'para': initial_para,
            'cc': ccpp.copia_oculta if ccpp.copia_oculta else '', 
            'cco': '',
        }

    # 4. Manejar el POST (SOLO GUARDAR/ENVIAR CORREO)
    if request.method == 'POST':
        # Asumimos que esta acción es el envío del formulario principal (Enviar Correo)
        if notificacion:
            instance = notificacion
        else:
            instance = tbl_Notificacion(
                id_ccpp=ccpp, id_unidad=unidad, id_inspeccion=inspeccion, anio=anio, mes=mes
            )

        instance.fecha = request.POST.get('fecha')
        instance.para = request.POST.get('para')
        instance.cc = request.POST.get('cc', '')
        instance.cco = request.POST.get('cco', '')
        
        instance.save()
        
        # NOTA: Aquí debería ir la lógica para enviar el correo electrónico
        # ...
        
        # Redirigir a una página de éxito o recargar la página actual para mostrar el estado 'Notificada'
        return redirect('panel_principal', ccpp_pk=ccpp_pk, unidad_pk=unidad_pk, anio=anio, mes=mes, inspeccion_pk=inspeccion_pk)
    
    # ----------------------------------------------------------------------
    # B. OBTENER CRONOGRAMA FILTRADO Y DETALLADO (sin cambios)
    # ----------------------------------------------------------------------
    cronograma_query = tbl_Cronograma.objects.filter(ccpp__pk=ccpp_pk).select_related('unidad')
    
    if search_anio and search_anio.isdigit():
        cronograma_query = cronograma_query.filter(anios=int(search_anio))

    inspecciones_programadas = []
    
    for cronograma_item in cronograma_query:
        for i, nombre_mes in enumerate(meses_orden):
            
            if search_mes and nombre_mes != search_mes:
                continue 

            inspeccion_id_str = getattr(cronograma_item, nombre_mes)
            
            if inspeccion_id_str:
                try:
                    inspeccion_id = int(inspeccion_id_str) 
                    inspeccion_obj = tbl_inspeccion.objects.get(pk=inspeccion_id)
                    
                    inspecciones_programadas.append({
                        # ... (datos del cronograma) ...
                        'unidad_pk': cronograma_item.unidad.pk,
                        'inspeccion_pk': inspeccion_id,
                        'mes_slug': nombre_mes, 
                        'unidad': cronograma_item.unidad.unidad,
                        'anio': cronograma_item.anios,
                        'mes': nombre_mes.capitalize(),
                        'codigo': inspeccion_obj.codigo_inspeccion,
                        'color': inspeccion_obj.color_inspeccion,
                        'capitulo': cronograma_item.unidad.capitulo,           
                        'doc': cronograma_item.unidad.doc,    
                        'is_current': (
                            cronograma_item.unidad.pk == unidad.pk and 
                            str(cronograma_item.anios) == str(anio) and 
                            nombre_mes == mes
                        )
                    })
                except tbl_inspeccion.DoesNotExist:
                    pass
                except ValueError:
                    pass
    
    # 6. Preparar Contexto
    años_disponibles = tbl_Cronograma.objects.filter(ccpp__pk=ccpp_pk).values_list('anios', flat=True).distinct().order_by('-anios')
    
    context = {
        'ccpp': ccpp,
        'unidad': unidad,
        'inspeccion': inspeccion,
        'anio': anio,
        'mes': mes.capitalize(),
        'initial_data': initial_data, 
        
        'notificacion_existente': notificacion is not None,
        'notificacion': notificacion, 
        
        'inspecciones_programadas': inspecciones_programadas,
        
        'años_disponibles': años_disponibles,
        'meses_orden': [(m, m.capitalize()) for m in meses_orden],
        'search_anio': int(search_anio) if search_anio.isdigit() else anio,
        'search_mes': search_mes,
        
        # URL de eliminación para el HTML (Asegúrate de definir 'nombre_de_tu_ruta_eliminar' en urls.py)
        'delete_url_name': 'nombre_de_tu_ruta_eliminar',
    }
    
    return render(request, 'gestion/notificacion.html', context)