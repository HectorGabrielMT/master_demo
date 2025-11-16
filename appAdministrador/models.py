from django.db import models

class tbl_CCPP(models.Model):
    
    id_ccpp = models.CharField(max_length=150, verbose_name="ID CCPP", unique=True)
    nombre = models.CharField(max_length=150, verbose_name="CCPP Residencial")
    fecha_entrega = models.DateField(null=True, blank=True, verbose_name="Fecha de Entrega")
    cantidad_anios = models.IntegerField(default=0, verbose_name="Cantidad de Años")
    direccion = models.CharField(max_length=255, verbose_name="Dirección de la CCPP")
    habilitada = models.BooleanField(default=True, verbose_name="CCPP Habilitada")

    operario_comunidad = models.TextField(verbose_name="Operario Comunidad", blank=True)
    empresa_especializada = models.TextField(verbose_name="Empresa Especializada", blank=True)
    administracion_edificio = models.TextField(verbose_name="Administración del Edificio", blank=True)
    tecnico_especialista = models.TextField(verbose_name="Técnico Especialista", blank=True)
    tecnico_cabecera = models.TextField(verbose_name="Técnico de Cabecera", blank=True)
    copia_oculta = models.TextField(verbose_name="Copia Oculta (Contactos)", blank=True)

    clon_ccpp = models.CharField(max_length=150, verbose_name="Clon", blank=True)

    imagen = models.ImageField(upload_to='imagenes/', null=True, blank=True, verbose_name="Imagen de la ccpp")


class tbl_Unidad(models.Model):
    
    capitulo = models.CharField(max_length=255, verbose_name="Capitulo")
    unidad = models.CharField(max_length=255, verbose_name="Unidad")
    descripcion = models.CharField(max_length=255, verbose_name="Descripcion")
    observacion = models.CharField(max_length=255, verbose_name="Observacion")
    doc = models.CharField(max_length=255, verbose_name="DOC")
    orden = models.IntegerField(verbose_name="Orden", default=0)


class tbl_CCPP_Unidad (models.Model):
    ccpp = models.ForeignKey(tbl_CCPP, on_delete=models.CASCADE, verbose_name="CCPP")
    unidad = models.ForeignKey(tbl_Unidad, on_delete=models.CASCADE, verbose_name="Unidad")


class tbl_inspeccion(models.Model):
    codigo_inspeccion = models.CharField(max_length=100, verbose_name="Código de Inspección", unique=True)
    nombre_inspeccion = models.CharField(max_length=255, verbose_name="Nombre de la Inspección")
    descripcion_inspeccion = models.CharField(max_length=255,verbose_name="Descripción de la Inspección")
    notificacionA_inspeccion = models.CharField(max_length=255, verbose_name="Notificación")
    color_inspeccion = models.CharField(max_length=10, verbose_name="Color de la Inspección", default="#FFFFFF")


class tbl_Cronograma(models.Model):
    ccpp = models.ForeignKey(tbl_CCPP, on_delete=models.CASCADE, verbose_name="CCPP")
    unidad = models.ForeignKey(tbl_Unidad, on_delete=models.CASCADE, verbose_name="Unidad")
    anios = models.IntegerField(verbose_name="Años")

    enero = models.CharField(verbose_name="Enero", max_length=10, null=True, blank=True)
    febrero = models.CharField(verbose_name="Febrero", max_length=10, null=True, blank=True)
    marzo = models.CharField(verbose_name="Marzo",max_length=10, null=True, blank=True)
    abril = models.CharField(verbose_name="Abril", max_length=10, null=True, blank=True)
    mayo = models.CharField(verbose_name="Mayo", max_length=10, null=True, blank=True)
    junio = models.CharField(verbose_name="Junio", max_length=10, null=True, blank=True)
    julio = models.CharField(verbose_name="Julio", max_length=10, null=True, blank=True)
    agosto = models.CharField(verbose_name="Agosto", max_length=10, null=True, blank=True)
    septiembre = models.CharField(verbose_name="Septiembre", max_length=10, null=True, blank=True)
    octubre = models.CharField(verbose_name="Octubre", max_length=10, null=True, blank=True)
    noviembre = models.CharField(verbose_name="Noviembre", max_length=10, null=True, blank=True)
    diciembre = models.CharField(verbose_name="Diciembre", max_length=10, null=True, blank=True)


class tbl_Notificacion(models.Model):
    id_ccpp = models.ForeignKey(tbl_CCPP, on_delete=models.CASCADE, verbose_name="CCPP")
    id_unidad = models.ForeignKey(tbl_Unidad, on_delete=models.CASCADE, verbose_name="Unidad")  
    id_inspeccion = models.ForeignKey(tbl_inspeccion, on_delete=models.CASCADE, verbose_name="Inspección")
    anio = models.IntegerField(verbose_name="Año")
    mes = models.CharField(max_length=20, verbose_name="Mes")
    fecha = models.DateField(verbose_name="Fecha de Notificación")
    para = models.TextField(verbose_name="Para")
    cc = models.TextField(verbose_name="CC", blank=True)
    cco = models.TextField(verbose_name="CCO", blank=True)


class tbl_Correo(models.Model):
    asunto = models.CharField(max_length=255, verbose_name="Asunto")
    cuerpo = models.TextField(verbose_name="Cuerpo del Correo")


