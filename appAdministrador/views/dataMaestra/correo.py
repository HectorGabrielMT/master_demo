from django.shortcuts import render, redirect
from django.contrib import messages
from appAdministrador.models import tbl_Correo 
from django.contrib.auth.decorators import login_required


@login_required
def correo(request):
    """
    Maneja la visualización (GET: carga datos para controles) y el guardado/actualización (POST).
    """
    NOMBRE_PLANTILLA = 'dataMaestra/correo/panel_correo.html'
    RUTA_REDIRECCION = 'correo'

    if request.method == 'POST':
        asunto = request.POST.get('asunto', '').strip()
        cuerpo = request.POST.get('cuerpo', '').strip()
        errores = {}

        # Validaciones
        if not asunto:
            errores['asunto'] = "El campo 'Asunto' no puede estar vacío."
        elif len(asunto) > 255:
            errores['asunto'] = "El asunto no puede exceder los 255 caracteres."

        if not cuerpo:
            errores['cuerpo'] = "El campo 'Cuerpo' no puede estar vacío."

        if errores:
            contexto = {
                'valor_asunto': asunto,
                'valor_cuerpo': cuerpo,
                'errores': errores,
            }
            messages.warning(request, "Por favor corrija los errores del formulario.")
            return render(request, NOMBRE_PLANTILLA, contexto)

        # Guardar o actualizar el único registro
        try:
            plantilla, creada = tbl_Correo.objects.update_or_create(
                pk=1,
                defaults={'asunto': asunto, 'cuerpo': cuerpo}
            )
            accion = "creada" if creada else "actualizada"
            messages.success(request, f"Plantilla de correo {accion} con éxito.")
            return redirect(RUTA_REDIRECCION)

        except Exception as error_guardado:
            messages.error(request, f"Ocurrió un error al guardar la plantilla: {error_guardado}")
            return redirect(RUTA_REDIRECCION)

    # Método GET: cargar datos para controles
    try:
        plantilla = tbl_Correo.objects.get(pk=1)
    except tbl_Correo.DoesNotExist:
        plantilla = None

    contexto = {
        'valor_asunto': plantilla.asunto if plantilla else '',
        'valor_cuerpo': plantilla.cuerpo if plantilla else '',
        'errores': {},
    }

    return render(request, NOMBRE_PLANTILLA, contexto)