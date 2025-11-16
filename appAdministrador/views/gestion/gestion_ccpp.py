from django.shortcuts import render, get_object_or_404, redirect
from collections import defaultdict # Necesitas importar defaultdict
# ... (Imports) ...
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from datetime import date

from appAdministrador.models import tbl_CCPP, tbl_Unidad, tbl_Cronograma, tbl_inspeccion, tbl_CCPP_Unidad

from django.contrib.auth.decorators import login_required

@login_required
def vista_panel_principal(request):
    """
    Recupera solo las CCPP habilitadas de la base de datos y las pasa a la plantilla.
    """
    # 1. Obtener solo los objetos habilitados
    ccpp_listado = tbl_CCPP.objects.filter(habilitada=True)

    # 2. Definir el contexto que se pasará a la plantilla
    contexto = {
        'ccpp_listado': ccpp_listado
    }

    # 3. Renderizar la plantilla, pasando el contexto
    return render(request, 'gestion/panel_principal.html', contexto)







@login_required
def notificar(request):
    return render(request, 'gestion/notificacion.html')















from datetime import date
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Prefetch

@login_required
def vista_gestion_ccpp(request, ccpp_id):
    MESES_TITULOS = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    MESES_CAMPOS = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
                    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

    ccpp = get_object_or_404(tbl_CCPP, pk=ccpp_id)

    # Cargar inspecciones y mapear por PK
    inspecciones = tbl_inspeccion.objects.all().only('pk', 'codigo_inspeccion', 'color_inspeccion', 'nombre_inspeccion')
    inspecciones_map = {
        str(insp.pk): {'codigo': insp.codigo_inspeccion, 'color': insp.color_inspeccion}
        for insp in inspecciones
    }
    opciones_inspeccion_data = [
        {
            'id': insp.pk,
            'codigo_inspeccion': insp.codigo_inspeccion,
            'nombre_inspeccion': insp.nombre_inspeccion,
            'color_inspeccion': insp.color_inspeccion
        }
        for insp in inspecciones
    ]

    # Calcular años disponibles
    anio_base = ccpp.fecha_entrega.year if ccpp.fecha_entrega else date.today().year
    anos_disponibles = []
    try:
        cantidad_anios = int(ccpp.cantidad_anios or 0)
        if cantidad_anios >= 0:
            anos_disponibles = [
                f"{indice} - {anio_base + indice}"
                for indice in range(cantidad_anios + 1)
            ]
    except ValueError:
        pass

    # Guardado de cronograma (POST)
    if request.method == 'POST':
        actualizaciones = 0
        errores = 0

        for key, value in request.POST.items():
            if '_' not in key:
                continue
            try:
                mes, pk_str = key.split('_')
                if mes not in MESES_CAMPOS:
                    continue

                cronograma = tbl_Cronograma.objects.get(pk=int(pk_str))
                nuevo_valor = str(value) if value else ''
                valor_actual = str(getattr(cronograma, mes))

                if valor_actual != nuevo_valor:
                    setattr(cronograma, mes, nuevo_valor)
                    cronograma.save(update_fields=[mes])
                    actualizaciones += 1

            except Exception as error:
                errores += 1
                messages.error(request, f"Error en campo {key}: {error}")

        if errores:
            messages.warning(request, f"Se omitieron {errores} errores durante el guardado.")
        if actualizaciones:
            messages.success(request, f"Se actualizaron {actualizaciones} registros.")
        elif errores == 0:
            messages.info(request, "No se detectaron cambios.")

        return redirect('gestion_ccpp', ccpp_id=ccpp_id)

    # Lectura de cronograma (GET)
    unidades_ccpp = tbl_CCPP_Unidad.objects.filter(ccpp=ccpp).select_related('unidad').order_by('unidad__orden')
    cronogramas = tbl_Cronograma.objects.filter(ccpp=ccpp).order_by('unidad__orden', 'anios')

    # Agrupar cronogramas por unidad
    cronograma_por_unidad = {}
    for registro in cronogramas:
        nombre_unidad = registro.unidad.unidad
        anio_servicio = registro.anios
        anio_calendario = anio_base + anio_servicio
        anio_formateado = f"{anio_servicio} - {anio_calendario}"

        meses_data = []
        for mes in MESES_CAMPOS:
            pk_guardado = getattr(registro, mes)
            codigo = '--'
            color = '#1F2937'
            if pk_guardado and str(pk_guardado) in inspecciones_map:
                codigo = inspecciones_map[str(pk_guardado)]['codigo']
                color = inspecciones_map[str(pk_guardado)]['color']

            meses_data.append({
                'nombre': mes,
                'valor_select_pk': pk_guardado,
                'codigo_inspeccion_actual': codigo,
                'color_inicial': color,
            })

        if nombre_unidad not in cronograma_por_unidad:
            cronograma_por_unidad[nombre_unidad] = []

        cronograma_por_unidad[nombre_unidad].append({
            'anio': anio_formateado,
            'registro_cronograma_pk': registro.pk,
            'meses_con_valores': meses_data
        })

    contexto = {
        'ccpp': ccpp,
        'meses_titulos': MESES_TITULOS,
        'cronograma_por_unidad': cronograma_por_unidad,
        'opciones_inspeccion': opciones_inspeccion_data,
        'anos_disponibles': anos_disponibles,
    }

    return render(request, 'gestion/gestion_ccpp.html', contexto)

