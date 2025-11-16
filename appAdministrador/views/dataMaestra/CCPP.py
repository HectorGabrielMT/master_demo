from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.db import transaction
import logging
from appAdministrador.models import tbl_CCPP, tbl_CCPP_Unidad, tbl_Unidad, tbl_Cronograma
logger = logging.getLogger(__name__)
from datetime import date
from datetime import datetime
from django.db.models import IntegerField
from django.db.models.functions import Substr, Cast
from django.contrib.auth.decorators import login_required


def vista_panel_ccpp(request):
    contexto = {}

    try:
        lista_ccpp = tbl_CCPP.objects.all()

        valores_id_ccpp = (
            tbl_CCPP.objects
            .values_list('id_ccpp', flat=True)
            .distinct()
            .order_by('id')
        )

        valores_anios_entrega = (
            tbl_CCPP.objects
            .exclude(fecha_entrega__isnull=True)
            .values_list('fecha_entrega__year', flat=True)
            .distinct()
            .order_by('fecha_entrega__year')
        )

        valores_cantidad_anios = (
            tbl_CCPP.objects
            .values_list('cantidad_anios', flat=True)
            .distinct()
            .order_by('cantidad_anios')
        )

        contexto = {
            'ccpps': lista_ccpp,
            'valores_id_ccpp': valores_id_ccpp,
            'valores_fecha_entrega': valores_anios_entrega,
            'valores_cantidad_anios': valores_cantidad_anios,
        }

    except Exception as error:
        mensaje_error = f"Ocurrió un error al cargar los datos de CCPP: {error}"
        logger.exception(mensaje_error)
        messages.error(request, "Error al cargar el panel de CCPP. Intente nuevamente más tarde.")

    return render(request, 'dataMaestra/ccpp/panel_ccpp.html', contexto)

@login_required
@csrf_protect
def nueva_ccpp(request):
    LIMITE_CARACTERES =200
    RUTA_EXITO = 'ccpp'

    if request.method == 'GET':
        ultimo = (
            tbl_CCPP.objects
            .annotate(numero_id=Cast(Substr('id_ccpp', 5), IntegerField()))
            .order_by('-numero_id')
            .first()
        )

        numero = ultimo.numero_id if ultimo else 0
        nuevo_id = f"CCPP{str(numero + 1).zfill(3)}"

        contexto = {
            'valor_id_ccpp': nuevo_id,
            'valor_fecha_entrega': date.today().isoformat(),
            'valor_cantidad_anios': 10,
            'valor_habilitada': True,
        }

        return render(request, 'dataMaestra/ccpp/nueva_ccpp.html', contexto)

    if request.method != 'POST':
        messages.error(request, "Método no permitido.")
        return redirect(reverse(RUTA_EXITO))

    datos_formulario = request.POST
    archivo_imagen = request.FILES.get('imagen') 
    errores = {}
    contexto = {}

    ultimo = (
        tbl_CCPP.objects
        .annotate(numero_id=Cast(Substr('id_ccpp', 5), IntegerField()))
        .order_by('-numero_id')
        .first()
    )

    numero = ultimo.numero_id if ultimo else 0
    nuevo_id = f"CCPP{str(numero + 1).zfill(3)}"

    datos = {
        'id_ccpp': nuevo_id,
        'nombre': datos_formulario.get('ccpp_residencial', '').strip(),
        'fecha_entrega': datos_formulario.get('fecha_entrega') or None,
        'cantidad_anios': datos_formulario.get('cant_anos', '0').strip(),
        'direccion': datos_formulario.get('direccion', '').strip(),
        'habilitada': bool(datos_formulario.get('habilitada')),
        'operario_comunidad': datos_formulario.get('operario_comunidad', '').strip(),
        'empresa_especializada': datos_formulario.get('empresa_especializada', '').strip(),
        'administracion_edificio': datos_formulario.get('administracion_edificio', '').strip(),
        'tecnico_especialista': datos_formulario.get('tecnico_especialista', '').strip(),
        'tecnico_cabecera': datos_formulario.get('tecnico_cabecera', '').strip(),
        'copia_oculta': datos_formulario.get('copia_oculta', '').strip(),
        'imagen': archivo_imagen, 
    }

    # Validaciones defensivas
    if not datos['id_ccpp']:
        errores['id_ccpp'] = "El campo 'ID CCPP' es obligatorio."
    elif len(datos['id_ccpp']) > LIMITE_CARACTERES:
        errores['id_ccpp'] = f"Máximo {LIMITE_CARACTERES} caracteres permitidos."
    elif tbl_CCPP.objects.filter(id_ccpp=datos['id_ccpp']).exists():
        errores['id_ccpp'] = "Ya existe una CCPP registrada con ese ID."

    if not datos['nombre']:
        errores['ccpp_residencial'] = "El campo 'CCPP Residencial' es obligatorio."
    elif len(datos['nombre']) > LIMITE_CARACTERES:
        errores['ccpp_residencial'] = f"Máximo {LIMITE_CARACTERES} caracteres permitidos."

    if not datos['direccion']:
        errores['direccion'] = "El campo 'Dirección' es obligatorio."
    elif len(datos['direccion']) > LIMITE_CARACTERES:
        errores['direccion'] = f"Máximo {LIMITE_CARACTERES} caracteres permitidos."

    if not datos['cantidad_anios']:
        errores['cant_anos'] = "El campo 'Cantidad de Años' es obligatorio."
    else:
        try:
            datos['cantidad_anios'] = int(datos['cantidad_anios'])
            if datos['cantidad_anios'] < 0:
                errores['cant_anos'] = "La cantidad de años no puede ser negativa."
            if datos['cantidad_anios'] > 50:
                errores['cant_anos'] = "La cantidad de años no puede ser mayor a 50."
        except ValueError:
            errores['cant_anos'] = "Debe ingresar un número entero válido."

    if not datos['fecha_entrega']:
        errores['fecha_entrega'] = "El campo 'Fecha de entrega' es obligatorio."

    if archivo_imagen and archivo_imagen.size > 5 * 1024 * 1024:
        errores['imagen'] = "La imagen no debe superar los 5MB."

    if errores:
        contexto = {'errores': errores}
        for clave, valor in datos.items():
            if clave != 'imagen':
                contexto[f'valor_{clave}'] = valor
        messages.warning(request, "Por favor corrija los errores del formulario.")
        return render(request, 'dataMaestra/ccpp/nueva_ccpp.html', contexto)

    try:
        tbl_CCPP.objects.create(**datos)
        messages.success(request, "La CCPP fue registrada exitosamente.")
        return redirect(reverse(RUTA_EXITO))

    except Exception as error_guardado:
        logger.exception(f"Error al guardar la CCPP: {error_guardado}")
        errores['error_bd'] = "Ocurrió un error al guardar la CCPP. Intente nuevamente."
        contexto = {'errores': errores}
        for clave, valor in datos.items():
            if clave != 'imagen':
                contexto[f'valor_{clave}'] = valor
        messages.error(request, errores['error_bd'])
        return render(request, 'dataMaestra/ccpp/nueva_ccpp.html', contexto)


@login_required
@csrf_protect
def editar_ccpp(request, ccpp_id):
    LIMITE_CARACTERES = 200
    ccpp_actual = get_object_or_404(tbl_CCPP, pk=ccpp_id)
    
    # Capturamos la cantidad de años ORIGINAL antes de la actualización
    cantidad_anios_original = ccpp_actual.cantidad_anios

    if request.method == 'POST':
        datos = request.POST
        archivo_imagen = request.FILES.get('imagen')
        errores = {}

        nombre = datos.get('ccpp_residencial', '').strip()
        fecha_entrega = datos.get('fecha_entrega', '').strip() or None
        cantidad_anios_str = datos.get('cant_anos', '0').strip() # Usamos un nombre temporal
        direccion = datos.get('direccion', '').strip()
        habilitada = bool(datos.get('habilitada'))

        operario_comunidad = datos.get('operario_comunidad', '').strip()
        empresa_especializada = datos.get('empresa_especializada', '').strip()
        administracion_edificio = datos.get('administracion_edificio', '').strip()
        tecnico_especialista = datos.get('tecnico_especialista', '').strip()
        tecnico_cabecera = datos.get('tecnico_cabecera', '').strip()
        copia_oculta = datos.get('copia_oculta', '').strip()

        
        if not nombre:
            errores['ccpp_residencial'] = "El campo 'CCPP Residencial' es obligatorio."
        elif len(nombre) > LIMITE_CARACTERES:
            errores['ccpp_residencial'] = f"Máximo {LIMITE_CARACTERES} caracteres permitidos."

        if not direccion:
            errores['direccion'] = "El campo 'Dirección' es obligatorio."
        elif len(direccion) > LIMITE_CARACTERES:
            errores['direccion'] = f"Máximo {LIMITE_CARACTERES} caracteres permitidos."

        cantidad_anios = 0
        if not cantidad_anios_str:
            errores['cant_anos'] = "El campo 'Cantidad de Años' es obligatorio."
        else:
            try:
                cantidad_anios = int(cantidad_anios_str)
                if cantidad_anios < 0:
                    errores['cant_anos'] = "La cantidad de años no puede ser negativa."
                if cantidad_anios > 50:
                    errores['cant_anos'] = "La cantidad de años no puede ser mayor a 50."
            except ValueError:
                errores['cant_anos'] = "Debe ingresar un número entero válido."

        if not fecha_entrega:
            errores['fecha_entrega'] = "El campo 'Fecha de entrega' es obligatorio."

        if archivo_imagen and archivo_imagen.size > 5 * 1024 * 1024:
            errores['imagen'] = "La imagen no debe superar los 5MB."

        if errores:
            contexto = {
                'errores': errores,
                'id_ccpp_val': ccpp_actual.id_ccpp,
                'ccpp_residencial_val': nombre,
                'fecha_entrega_val': fecha_entrega,
                'cant_anos_val': cantidad_anios_str, 
                'direccion_val': direccion,
                'habilitada_val': habilitada,
                'operario_comunidad_val': operario_comunidad,
                'empresa_especializada_val': empresa_especializada,
                'administracion_edificio_val': administracion_edificio,
                'tecnico_especialista_val': tecnico_especialista,
                'tecnico_cabecera_val': tecnico_cabecera,
                'copia_oculta_val': copia_oculta,
                'ccpp': ccpp_actual
            }
            messages.warning(request, "Por favor corrija los errores del formulario.")
            return render(request, 'dataMaestra/ccpp/editar_ccpp.html', contexto)

        fecha_entrega_obj = datetime.strptime(fecha_entrega, '%Y-%m-%d').date()

        try:
            with transaction.atomic():
                
                # --- 1. Guardar la CCPP con los nuevos datos ---
                ccpp_actual.nombre = nombre
                ccpp_actual.fecha_entrega = fecha_entrega_obj
                ccpp_actual.cantidad_anios = cantidad_anios
                ccpp_actual.direccion = direccion
                ccpp_actual.habilitada = habilitada
                ccpp_actual.operario_comunidad = operario_comunidad
                ccpp_actual.empresa_especializada = empresa_especializada
                ccpp_actual.administracion_edificio = administracion_edificio
                ccpp_actual.tecnico_especialista = tecnico_especialista
                ccpp_actual.tecnico_cabecera = tecnico_cabecera
                ccpp_actual.copia_oculta = copia_oculta
                
                if archivo_imagen:
                    ccpp_actual.imagen = archivo_imagen
                    
                ccpp_actual.save()
                
                
                unidades_asociadas = tbl_CCPP_Unidad.objects.filter(ccpp=ccpp_actual).values_list('unidad_id', flat=True)
                
                if unidades_asociadas:
                    # CASO A: Reducción de Años (10 -> 5)
                    # Eliminar registros de cronograma para los años que superan el nuevo límite
                    if cantidad_anios < cantidad_anios_original:
                        años_a_eliminar = range(cantidad_anios + 1, cantidad_anios_original + 1)
                        
                        tbl_Cronograma.objects.filter(
                            ccpp=ccpp_actual, 
                            anios__in=años_a_eliminar
                        ).delete()
                        
                    # CASO B: Aumento de Años (10 -> 12)
                    # Crear nuevos registros de cronograma para los años adicionales
                    elif cantidad_anios > cantidad_anios_original:
                        años_a_agregar = range(cantidad_anios_original + 1, cantidad_anios + 1)
                        nuevos_cronogramas = []
                        
                        for unidad_id in unidades_asociadas:
                            for anio in años_a_agregar:
                                # Crea un registro de cronograma en blanco para cada nuevo año/unidad
                                nuevos_cronogramas.append(
                                    tbl_Cronograma(
                                        ccpp=ccpp_actual,
                                        unidad_id=unidad_id,
                                        anios=anio
                                    )
                                )
                        
                        if nuevos_cronogramas:
                            tbl_Cronograma.objects.bulk_create(nuevos_cronogramas)
                
                # NOTA: Si cantidad_anios == cantidad_anios_original, no se hace nada, 
                # y los datos existentes permanecen intactos.
                
            messages.success(request, "CCPP actualizada correctamente y cronograma sincronizado.")
            return redirect('ccpp') # Asumiendo 'ccpp' es la lista o detalle de CCPP

        except Exception as error_guardado:
            messages.error(request, f"Ocurrió un error al actualizar la CCPP: {error_guardado}")
            return redirect('editar_ccpp', ccpp_id=ccpp_id)

    # Lógica GET (mostrar el formulario)
    # ... (Se mantiene igual para poblar el formulario) ...
    fecha_entrega_str = None
    if ccpp_actual.fecha_entrega:
        fecha_entrega_str = ccpp_actual.fecha_entrega.strftime('%Y-%m-%d')

    contexto = {
        'id_ccpp_val': ccpp_actual.id_ccpp,
        'ccpp_residencial_val': ccpp_actual.nombre,
        'fecha_entrega_val': fecha_entrega_str,
        'cant_anos_val': ccpp_actual.cantidad_anios, # Usa el valor entero para el formulario
        'direccion_val': ccpp_actual.direccion,
        'habilitada_val': ccpp_actual.habilitada,
        'operario_comunidad_val': ccpp_actual.operario_comunidad,
        'empresa_especializada_val': ccpp_actual.empresa_especializada,
        'administracion_edificio_val': ccpp_actual.administracion_edificio,
        'tecnico_especialista_val': ccpp_actual.tecnico_especialista,
        'tecnico_cabecera_val': ccpp_actual.tecnico_cabecera,
        'copia_oculta_val': ccpp_actual.copia_oculta,
        'ccpp': ccpp_actual
    }
    return render(request, 'dataMaestra/ccpp/editar_ccpp.html', contexto)


@login_required
@csrf_protect
def eliminar_ccpp(request, ccpp_id):
    nombre_ruta_listado = 'ccpp'
    errores = {}

    try:
        ccpp_actual = get_object_or_404(tbl_CCPP, pk=ccpp_id)
        ccpp_actual.delete()
        messages.success(request, "La CCPP fue eliminada correctamente.")
        return redirect(reverse(nombre_ruta_listado))

    except tbl_CCPP.DoesNotExist:
        errores['error_bd'] = "La CCPP no existe o ya fue eliminada."
        messages.error(request, errores['error_bd'])
        return redirect(reverse(nombre_ruta_listado))

    except Exception:
        errores['error_bd'] = "No se pudo eliminar la unidad."

        messages.error(request, errores['error_bd'])
        return redirect('ccpp')


@login_required
@csrf_protect
def clonar_ccpp(request, ccpp_id):
    """
    Clona una CCPP existente (tbl_CCPP), copia sus unidades asignadas (tbl_CCPP_Unidad)
    y genera automáticamente su cronograma vacío (tbl_Cronograma), incluyendo el Año 0. 
    Todo de forma atómica.
    """
    RUTA_EXITO = 'ccpp'

    # Obtener la CCPP original o devolver 404
    ccpp_original = get_object_or_404(tbl_CCPP, pk=ccpp_id)

    if request.method != 'POST':
        messages.error(request, "Método no permitido para esta acción.")
        return redirect(reverse(RUTA_EXITO))

    try:
        # --- LÓGICA DE GENERACIÓN DEL NUEVO ID (Copiada de nueva_ccpp) ---
        # 1. Buscar el último ID con el formato CCPPXXX
        ultimo = (
            tbl_CCPP.objects
            .annotate(numero_id=Cast(Substr('id_ccpp', 5), IntegerField()))
            .order_by('-numero_id')
            .first()
        )

        # 2. Calcular el nuevo ID (ej: CCPP001 -> CCPP002)
        numero = ultimo.numero_id if ultimo else 0
        nuevo_id = f"CCPP{str(numero + 1).zfill(3)}"
        
        # -----------------------------------------------------------------

        with transaction.atomic():
            # 1. CLONAR LA CCPP
            # Se asigna el nuevo_id calculado antes de guardar
            ccpp_clon = tbl_CCPP(
                id_ccpp=nuevo_id, 
                nombre=f"CLON DE {ccpp_original.nombre}",
                fecha_entrega=ccpp_original.fecha_entrega,
                cantidad_anios=ccpp_original.cantidad_anios,
                direccion=ccpp_original.direccion,
                habilitada=ccpp_original.habilitada,
                operario_comunidad=ccpp_original.operario_comunidad,
                empresa_especializada=ccpp_original.empresa_especializada,
                administracion_edificio=ccpp_original.administracion_edificio,
                tecnico_especialista=ccpp_original.tecnico_especialista,
                tecnico_cabecera=ccpp_original.tecnico_cabecera,
                copia_oculta=ccpp_original.copia_oculta,
                clon_ccpp=ccpp_original.id_ccpp
            )
            ccpp_clon.save() # Se guarda el objeto CON el id_ccpp correcto

            # NOTA: Los pasos 2 y 2.1 (Formatear ID definitivo) del código original
            # se eliminan porque el ID ya está formateado y asignado correctamente.
            
            # --- PREPARACIÓN PARA CREACIÓN EN MASA ---
            
            # Obtener relaciones originales y sus IDs de unidad
            relaciones_originales = tbl_CCPP_Unidad.objects.filter(ccpp=ccpp_original)
            unidades_ids = relaciones_originales.values_list('unidad_id', flat=True)

            # 3. Copiar relaciones de unidades
            nuevas_relaciones = [
                tbl_CCPP_Unidad(ccpp=ccpp_clon, unidad=relacion.unidad)
                for relacion in relaciones_originales
            ]

            if nuevas_relaciones:
                tbl_CCPP_Unidad.objects.bulk_create(nuevas_relaciones)
            
            # 4. Crear cronograma completo (UNIFICADO)
            cronogramas_a_crear = []
            cantidad_anios = ccpp_clon.cantidad_anios or 0
            
            # Definir el rango de años, incluyendo el Año 0
            rango_anios = range(cantidad_anios + 1) 
            
            for anio in rango_anios:
                for unidad_id in unidades_ids:
                    cronogramas_a_crear.append(
                        tbl_Cronograma(
                            ccpp=ccpp_clon,
                            unidad_id=unidad_id,
                            anios=anio
                        )
                    )

            if cronogramas_a_crear:
                tbl_Cronograma.objects.bulk_create(cronogramas_a_crear)

        messages.success(request, f"CCPP '{ccpp_original.nombre}' clonada. Nuevo ID: **{ccpp_clon.id_ccpp}**. Se copiaron {len(nuevas_relaciones)} unidades.")
        return redirect('editar_ccpp', ccpp_id=ccpp_clon.pk) 

    except Exception as error:
        logger.exception(f"Error al clonar la CCPP: {error}")
        messages.error(request, f"Ocurrió un error al clonar la CCPP: {error}. La operación fue revertida.")
        return redirect(reverse(RUTA_EXITO))


@login_required
def gestionUnidades_ccpp(request, ccpp_id):
    # Usar 'id_ccpp' para buscar si ese es el campo clave en la URL, o 'id' si usa el PK de Django.
    # Asumo que la URL pasa el 'id' de la tabla, que es el PK. Si es el campo CharField, usa 'id_ccpp'.
    ccpp = get_object_or_404(tbl_CCPP, pk=ccpp_id) 

    if request.method == 'POST':
        # Los IDs del formulario vienen como strings, los convertimos a enteros (o el tipo de tu PK)
        selected_unit_ids = set(int(uid) for uid in request.POST.getlist('selected_units') if uid.isdigit()) 
        current_unit_ids = set(
            tbl_CCPP_Unidad.objects.filter(ccpp=ccpp).values_list('unidad_id', flat=True)
        )

        unidades_a_eliminar = current_unit_ids - selected_unit_ids
        unidades_a_agregar = selected_unit_ids - current_unit_ids

        with transaction.atomic():
            # --- 1. PROCESAR UNIDADES ELIMINADAS ---
            if unidades_a_eliminar:
                # El código original es correcto: Elimina cronograma y asociación.
                tbl_Cronograma.objects.filter(ccpp=ccpp, unidad_id__in=unidades_a_eliminar).delete()
                tbl_CCPP_Unidad.objects.filter(ccpp=ccpp, unidad_id__in=unidades_a_eliminar).delete()

            # --- 2. PROCESAR UNIDADES AGREGADAS (ASOCIACIÓN) ---
            nuevas_asociaciones = []
            unidades_existentes_a_agregar = []
            
            for unit_id in unidades_a_agregar:
                try:
                    unidad = tbl_Unidad.objects.get(pk=unit_id)
                    # Almacenamos la asociación y la unidad
                    nuevas_asociaciones.append(tbl_CCPP_Unidad(ccpp=ccpp, unidad=unidad))
                    unidades_existentes_a_agregar.append(unidad)
                except tbl_Unidad.DoesNotExist:
                    # Ignora IDs inválidos
                    continue

            # Crea las nuevas asociaciones en masa
            tbl_CCPP_Unidad.objects.bulk_create(nuevas_asociaciones)
            
            # --- 3. CREAR CRONOGRAMAS SÓLO PARA LAS UNIDADES NUEVAS ---
            
            # La lógica original 'crear_cronograma_para_ccpp(ccpp)' es reemplazada por esto.
            
            cantidad_anios = ccpp.cantidad_anios or 1 # Usa 1 si es 0
            cronogramas_a_crear = []
            
            # Itera solo sobre las unidades que acabamos de agregar exitosamente
            for unidad_obj in unidades_existentes_a_agregar: 
                for anio in range(cantidad_anios + 1):  # Incluye el año 0
                    cronogramas_a_crear.append(
                        tbl_Cronograma(
                            ccpp=ccpp,
                            unidad=unidad_obj,
                            anios=anio  # Ahora empieza en 0
                        )
                    )

            # Crea los nuevos registros de cronograma en masa
            if cronogramas_a_crear:
                 tbl_Cronograma.objects.bulk_create(cronogramas_a_crear)

        messages.success(request, f'Unidades y cronograma actualizados correctamente para {ccpp.nombre}')
        return redirect('gestionUnidades_ccpp', ccpp_id=ccpp_id)

    else:
        # Lógica GET (mostrar formulario)
        unidades = tbl_Unidad.objects.all()
        assigned_unit_ids = tbl_CCPP_Unidad.objects.filter(ccpp=ccpp).values_list('unidad_id', flat=True)

        # Esta parte es solo para filtros en el template, se mantiene igual
        valores_unidad = tbl_Unidad.objects.values_list('unidad', flat=True).distinct().order_by('unidad')
        valores_capitulo = tbl_Unidad.objects.values_list('capitulo', flat=True).distinct().order_by('capitulo')
        valores_observacion = tbl_Unidad.objects.values_list('observacion', flat=True).distinct().order_by('observacion')
        valores_doc = tbl_Unidad.objects.values_list('doc', flat=True).distinct().order_by('doc')

        context = {
            'ccpp': ccpp,
            'unidades': unidades,
            'assigned_unit_ids': list(assigned_unit_ids),
            'valores_unidad': valores_unidad,
            'valores_capitulo': valores_capitulo,
            'valores_observacion': valores_observacion,
            'valores_doc': valores_doc,
        }

        return render(request, 'dataMaestra/ccpp/gestionUnidades_ccpp.html', context)