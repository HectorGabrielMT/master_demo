from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth import logout

from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib import messages

def inicio_sesion(request):
    # 🔒 Si el usuario ya está autenticado, redirigir al panel
    if request.user.is_authenticated:
        messages.info(request, "Ya tienes una sesión activa.")
        return redirect('panel_principal')

    if request.method == 'POST':
        nombre_usuario = request.POST.get('usuario', '').strip()
        clave = request.POST.get('clave', '').strip()

        if not nombre_usuario or not clave:
            messages.error(request, "Debes completar ambos campos.")
            return render(request, 'autenticacion/inicio_sesion.html', {'usuario_val': nombre_usuario})

        try:
            usuario = User.objects.get(username=nombre_usuario)
        except User.DoesNotExist:
            messages.error(request, "No existe una cuenta con ese nombre de usuario.")
            return render(request, 'autenticacion/inicio_sesion.html', {'usuario_val': nombre_usuario})

        usuario_autenticado = authenticate(request, username=usuario.username, password=clave)

        if usuario_autenticado is not None:
            login(request, usuario_autenticado)
            messages.success(request, f"Bienvenido, {usuario_autenticado.username}.")
            return redirect('panel_principal')
        else:
            messages.error(request, "Contraseña incorrecta.")
            return render(request, 'autenticacion/inicio_sesion.html', {'usuario_val': nombre_usuario})

    return render(request, 'autenticacion/inicio_sesion.html')


def cerrar_sesion(request):
    if request.user.is_authenticated:
        nombre_usuario = request.user.username
        logout(request)
        messages.success(request, f"Hasta pronto, {nombre_usuario}. Has cerrado sesión correctamente.")
    else:
        messages.info(request, "No has iniciado sesión.")

    return redirect('login')