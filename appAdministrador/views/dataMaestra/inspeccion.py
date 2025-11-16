"""INSPECCIONES"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import IntegrityError 
from appAdministrador.models import tbl_inspeccion 
from django.contrib.auth.decorators import login_required


@login_required
def vista_inspecciones(request):

    inspecciones = tbl_inspeccion.objects.all() 

    context = {
        'inspecciones': inspecciones, 
    }
    
    return render(request, 'dataMaestra/inspeccion/panel_inspeccion.html', context)






@login_required
def nueva_inspeccion(request):
    
    # Valores por defecto para el contexto (usados en GET o en caso de error de POST)
    context = {
        'valor_codigo': '',
        'valor_nombre': '',
        'valor_descripcion': '',
        'valor_notifica': '',
        'valor_color_inspeccion': '#FFFFFF',
        'errores': {},
    }

    if request.method == 'POST':
        # --- Lógica de la Petición POST (Guardar) ---
        
        # 1. Obtener los datos del formulario
        codigo_data = request.POST.get('codigo', '').strip()
        nombre_data = request.POST.get('nombre', '').strip()
        descripcion_data = request.POST.get('descripcion', '').strip()
        notifica_data = request.POST.get('notifica', '').strip()
        # >>> AÑADIR NUEVO CAMPO COLOR <<<
        color_data = request.POST.get('color_inspeccion', '#6366f1').strip()
        
        errores = {}
        
        # 2. Validación de Datos (Ajusta la longitud máxima según tu modelo)
        
        # Validaciones de campos existentes
        if not codigo_data:
            errores['codigo'] = "El código es obligatorio."
        elif len(codigo_data) > 1: # Ajustado a max_length=1 como en tu HTML
             errores['codigo'] = "El código no puede exceder 1 caracter."
        # Agrega la validación de unicidad aquí si no se maneja en IntegrityError
        
        if not nombre_data:
            errores['nombre'] = "El nombre es obligatorio."
        elif len(nombre_data) > 255: 
            errores['nombre'] = "El nombre no puede exceder los 255 caracteres."
        
        if len(descripcion_data) > 255: 
            errores['descripcion'] = "La descripción no puede exceder los 255 caracteres."
            
        # Validación para notifica (max 100 caracteres si el HTML está correcto)
        if len(notifica_data) > 100:
            errores['notifica'] = "El campo 'Notifica' no puede exceder los 100 caracteres."

        # >>> VALIDACIÓN DEL CAMPO COLOR (Opcional pero recomendado) <<<
        # Verifica si es un código hexadecimal de 7 caracteres (incluyendo #)
        import re
        if not re.match(r'^#[0-9a-fA-F]{6}$', color_data):
            errores['color_inspeccion'] = "Formato de color inválido (debe ser #RRGGBB)."

        # 3. Guardar si no hay errores
        if not errores:
            try:
                # Simulando la creación del objeto (Asegúrate de importar tbl_inspeccion)
                # if 'tbl_inspeccion' in globals(): # Solo para simulación en este entorno
                #     tbl_inspeccion.objects.create(
                # else:
                # Reemplaza el comentario con tu lógica de guardado real:
                
                tbl_inspeccion.objects.create(
                    codigo_inspeccion=codigo_data,
                    nombre_inspeccion=nombre_data,
                    descripcion_inspeccion=descripcion_data,
                    notificacionA_inspeccion=notifica_data,
                    # >>> AÑADIR NUEVO CAMPO A LA BASE DE DATOS <<<
                    color_inspeccion=color_data 
                )
                
                messages.success(request, f'Inspección "{nombre_data}" creada con éxito.')
                
                # Redirigir a la lista de inspecciones
                return redirect('inspecciones') # Asegúrate de tener esta URL definida

            except IntegrityError:
                # Manejar error de código duplicado u otras restricciones de unicidad
                errores['codigo'] = "Ya existe una inspección con este código."
            except Exception as e:
                # Manejar otros errores
                # Solo para depuración: print(f'Error al guardar la inspección: {str(e)}')
                messages.error(request, f'Error al guardar la inspección: {e}')


        # Si hay errores, actualiza el contexto con los datos del POST
        context['valor_codigo'] = codigo_data
        context['valor_nombre'] = nombre_data
        context['valor_descripcion'] = descripcion_data
        context['valor_notifica'] = notifica_data
        context['valor_color_inspeccion'] = color_data # Mantener el color seleccionado
        context['errores'] = errores
        
        return render(request, 'dataMaestra/inspeccion/nueva_inspeccion.html', context)
        
    else:
        # --- Petición GET (Mostrar formulario vacío/inicial) ---
        return render(request, 'dataMaestra/inspeccion/nueva_inspeccion.html', context)

# views.py



@login_required
def editar_inspeccion(request, inspeccion_id):
    inspeccion = get_object_or_404(tbl_inspeccion, pk=inspeccion_id)

    contexto = {
        'inspeccion': inspeccion,
        'errores': {},
        'valor_codigo': inspeccion.codigo_inspeccion,
        'valor_nombre': inspeccion.nombre_inspeccion,
        'valor_notifica': inspeccion.notificacionA_inspeccion,
        'valor_descripcion': inspeccion.descripcion_inspeccion,
        'valor_color_inspeccion': inspeccion.color_inspeccion,
    }

    if request.method != 'POST':
        return render(request, 'dataMaestra/inspeccion/editar_inspeccion.html', contexto)

    # Captura de datos del formulario
    codigo = request.POST.get('codigo', '').strip()
    nombre = request.POST.get('nombre', '').strip()
    notifica = request.POST.get('notifica', '').strip()
    descripcion = request.POST.get('descripcion', '').strip()
    color = request.POST.get('color_inspeccion', '#FFFFFF').strip()

    errores = {}

    # Validaciones defensivas
    if not codigo:
        errores['codigo'] = "El campo 'Código' es obligatorio."
    elif tbl_inspeccion.objects.filter(codigo_inspeccion=codigo).exclude(pk=inspeccion_id).exists():
        errores['codigo'] = "Ya existe otra inspección con ese código."

    if not nombre:
        errores['nombre'] = "El campo 'Nombre' es obligatorio."

    # Si hay errores, persistimos datos y mostramos mensajes
    if errores:
        contexto.update({
            'errores': errores,
            'valor_codigo': codigo,
            'valor_nombre': nombre,
            'valor_notifica': notifica,
            'valor_descripcion': descripcion,
            'valor_color_inspeccion': color,
        })
        messages.warning(request, "Por favor corrija los errores del formulario.")
        return render(request, 'dataMaestra/inspeccion/editar_inspeccion.html', contexto)

    # Guardado seguro
    inspeccion.codigo_inspeccion = codigo
    inspeccion.nombre_inspeccion = nombre
    inspeccion.notificacionA_inspeccion = notifica
    inspeccion.descripcion_inspeccion = descripcion
    inspeccion.color_inspeccion = color

    try:
        inspeccion.save()
        messages.success(request, "Inspección actualizada correctamente.")
        return redirect('inspecciones')
    except Exception as error_guardado:
        errores['error_bd'] = f"Ocurrió un error al guardar los cambios: {error_guardado}"
        contexto['errores'] = errores
        messages.error(request, errores['error_bd'])
        return render(request, 'dataMaestra/inspeccion/editar_inspeccion.html', contexto)