from django.db import models
from django.core.validators import MaxValueValidator
from datetime import datetime, date
from django.utils import timezone
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

AREA_TEMATICA_CHOICES = [
    ('durabilidad', 'Durabilidad'),
    ('ensayos_mecanicos', 'Ensayos Mecánicos'),
    ('geologia', 'Geología'),
    ('hormigones', 'Hormigones'),
    ('metalurgia', 'Metalurgia'),
    ('patrimonio', 'Patrimonio'),
    ('quimica', 'Química'),
    ('tecnologia_vial', 'Tecnología Vial'),
    ('estudios_especiales', 'Estudios Especiales'),
    ('servicios_tecnologicos', 'Servicios Tecnológicos'),  
    ('direccion', 'Dirección'),  
]

DESCUENTO_CHOICES = [
        (0, '0%'),
        (5, '5%'),
        (10, '10%'),
        (15, '15%'),
        (20, '20%'),
        (25, '25%'),
        (30, '30%'),
        (40, '40%'),
        (50, '50%'),
        (60, '60%'),
        (70, '70%'),
        (80, '80%'),
        (90, '90%'),
        (100, '100%'),
    ]

ESTADO_PRESUPUESTO_CHOICES = [
        ('en_espera', 'En Espera'),
        ('aceptado', 'Aceptado'),
        ('descartado', 'Descartado'),
        ('rechazado', 'Rechazado'),
        ('modificado', 'Modificado'),
        ('actualizado', 'Actualizado'),
    ]

MOTIVO_DESCARTE_CHOICES = [
        ('nuevo_presupuesto', 'Se generó un nuevo presupuesto'),
        ('rechazo', 'Rechazado por el cliente'),
        ('sin_respuesta', 'Sin respuesta del cliente'),
        ('otro', 'Otro'),
    ]

ESTADO_RECEPCION_CHOICES = [
        ('sin_llegar','Sin LLegar'),
        ('parcial', 'Parcial'),
        ('total', 'Total'),
    ]

PAGO_CHOICES = [
        ('0', '0%'),
        ('100', '100%'),
        ('no_arancelado', 'No arancelado'),
        ('pago_diferido', 'Pago diferido'),
]

TIPO_CICLO_CHOICES = [
    ('parcial', 'Parcial'),
    ('complementario', 'Complementario'),
    ('final', 'Final'),
]

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    area_tematica = models.CharField(choices=AREA_TEMATICA_CHOICES, max_length=50)
    rol = models.CharField(max_length=50)
    firma = models.ImageField(upload_to='firmas_usuarios/', null=True, blank=True)
    leyenda = models.CharField(max_length=200, blank=True, default='')

    def __str__(self):
        return f"{self.user.username} - {self.get_area_tematica_display()} - {self.rol}"

    # Crear o actualizar la señal para crear o guardar el UserProfile automáticamente cuando se crea o guarda un User

    @receiver(post_save, sender=User)
    def create_or_update_user_profile(sender, instance, created, **kwargs):
        if created:
            UserProfile.objects.create(user=instance)
        else:
            # Solo actualiza el perfil si el usuario ya existe
            if hasattr(instance, 'userprofile'):
                instance.userprofile.save()

class Solicitante(models.Model):
    nro_solicitante = models.AutoField(primary_key=True)
    nombre_solicitante = models.CharField(max_length=255)
    cuit = models.CharField(max_length=20)
    pais = models.CharField(max_length=50)
    provincia = models.CharField(max_length=50)
    localidad = models.CharField(max_length=50)
    direccion = models.CharField(max_length=255)
    telefono = models.CharField(max_length=15)
    email = models.EmailField(max_length=50)
    codigoPostal = models.CharField(max_length=10)

    def __str__(self):
        return self.nombre_solicitante

class Presupuesto(models.Model):
    nro_presupuesto = models.AutoField(primary_key=True)
    fecha_presupuesto = models.DateField()
    contacto = models.CharField(max_length=100)
    telefono2 = models.CharField(max_length=20, null=True, blank=True)
    email2 = models.EmailField(max_length=50, null=True, blank=True)
    area_tematica = models.CharField(choices=AREA_TEMATICA_CHOICES)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    descuento = models.IntegerField(choices=DESCUENTO_CHOICES)
    arancel_presupuesto = models.DecimalField(max_digits=10, decimal_places=2)
    observaciones = models.TextField(max_length=255, null=True, blank=True)
    motivo_cancelacion = models.TextField(max_length=500, null=True, blank=True)
    motivo_descarte = models.CharField(max_length=50, choices=MOTIVO_DESCARTE_CHOICES, blank=True, default='')
    estado_presupuesto = models.CharField(choices=ESTADO_PRESUPUESTO_CHOICES)
    nro_solicitante = models.ForeignKey('Solicitante', on_delete=models.PROTECT)
    version_formulario = models.CharField(max_length=10, blank=True, default='')

    def __str__(self):
        return f"Presupuesto #{self.nro_presupuesto} - Solicitante: {self.nro_solicitante.nombre_solicitante}, Área Temática: {self.get_area_tematica_display()}"

    @property
    def detalles_presupuesto(self):
        return DetallePresupuesto.objects.filter(nro_presupuesto=self)
    
class Servicio(models.Model):
    nro_servicio = models.AutoField(primary_key=True)
    servicio = models.CharField(max_length=255)
    norma = models.CharField(max_length=255, blank=True, default='')
    arancel = models.IntegerField(validators=[MaxValueValidator(999999)])
    area_tematica = models.CharField(choices=AREA_TEMATICA_CHOICES)
    modulo = models.IntegerField(validators=[MaxValueValidator(999999)], default=275)
    categoria = models.CharField(max_length=150, blank=True, default='')
    subcategoria = models.CharField(max_length=150, blank=True, default='')
    

    def __str__(self):
        return f"Servicio #{self.nro_servicio} - {self.servicio}"

class DetallePresupuesto(models.Model):
    nro_detalle = models.AutoField(primary_key=True)
    nro_presupuesto = models.ForeignKey('Presupuesto', on_delete=models.CASCADE)
    nro_servicio = models.ForeignKey('Servicio', on_delete=models.CASCADE)
    cant = models.IntegerField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Detalle #{self.nro_detalle} - Presupuesto #{self.nro_presupuesto.nro_presupuesto} - Servicio #{self.nro_servicio.nro_servicio}"
    
class ConceptoFacturacion(models.Model):
    nombre = models.CharField(max_length=200)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Concepto de Facturación'
        verbose_name_plural = 'Conceptos de Facturación'

    def __str__(self):
        return self.nombre

class DataServicio(models.Model):
    nro_dataServicio = models.AutoField(primary_key=True)
    fecha_dataServicio = models.DateField()
    obra = models.CharField(max_length=255, null=True, blank=True)
    plazo_estimado = models.IntegerField()
    cant_numLabs = models.IntegerField()
    muestras = models.TextField()
    observaciones = models.TextField(max_length=255, null=True, blank=True)
    nro_presupuesto = models.ForeignKey('Presupuesto', on_delete=models.CASCADE)
    presupuestos_adicionales = models.ManyToManyField('Presupuesto', related_name='data_servicios_adicionales', blank=True)
    conceptos_facturacion = models.ManyToManyField('ConceptoFacturacion', blank=True, related_name='data_servicios')
    email_factura = models.EmailField(max_length=100, null=True, blank=True)
    email_informe_tecnico = models.EmailField(max_length=100, null=True, blank=True)
    completo = models.BooleanField(default=False)
    nro_circuito = models.OneToOneField('Circuito', on_delete=models.SET_NULL, null=True, related_name='data_servicio')
    finalizado = models.BooleanField(default=False)

    def __str__(self):
        return f"DataServicio #{self.nro_dataServicio} - Circuito #{self.nro_circuito_id}"

class Legajo(models.Model):
    nro_legajo = models.AutoField(primary_key=True)
    fecha_legajo = models.DateField()
    rangos_laboratorios = models.CharField(max_length=255)
    pago = models.CharField(choices=PAGO_CHOICES, default='0')
    plazo_pago = models.IntegerField(default=30)
    completo = models.BooleanField(default=False)
    nro_circuito = models.OneToOneField('Circuito', on_delete=models.SET_NULL, null=True, related_name='legajo')
    labs_adicionales_pendientes = models.IntegerField(default=0)
    monto_adicional_pendiente = models.BooleanField(default=False)
    version_formulario = models.CharField(max_length=10, blank=True, default='')

    def __str__(self):
        return f"Legajo #{self.nro_legajo} - Circuito #{self.nro_circuito_id}"

class Recepcion(models.Model):
    nro_recepcion = models.AutoField(primary_key=True)
    nros_remitos = models.CharField(max_length=255, null=True, blank=True)
    estado_recepcion = models.CharField(choices=ESTADO_RECEPCION_CHOICES, default='sin_llegar')
    plazo_muestras = models.IntegerField(default=30)
    completo = models.BooleanField(default=False)
    nro_circuito = models.OneToOneField('Circuito', on_delete=models.SET_NULL, null=True, related_name='recepcion')

    def __str__(self):
        return f"Recepcion #{self.nro_recepcion} - Circuito #{self.nro_circuito_id}"

class OrdenServicio(models.Model):
    nro_ordenServicio = models.AutoField(primary_key=True)
    fecha_ordenServicio = models.DateField()
    observaciones = models.TextField(max_length=255, null=True, blank=True)
    completo = models.BooleanField(default=False)
    modificada = models.BooleanField(default=False)
    nuevo_rango_lab = models.CharField(max_length=255, blank=True, default='')
    nro_circuito = models.OneToOneField('Circuito', on_delete=models.SET_NULL, null=True, related_name='orden_servicio')
    version_formulario = models.CharField(max_length=10, blank=True, default='')
    max_parciales = models.PositiveIntegerField(null=True, blank=True)
    plazos_parciales = models.JSONField(default=list, blank=True)
    tiene_complementario_area = models.PositiveIntegerField(default=0)
    plazo_complementario = models.PositiveIntegerField(null=True, blank=True)
    plazo_final = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return f"OrdenServicio #{self.nro_ordenServicio} - Circuito #{self.nro_circuito_id}"


class SolicitudInterarea(models.Model):
    nro_solicitudInterarea = models.AutoField(primary_key=True)
    fecha_solicitudInterarea = models.DateField()
    areaTematica_origen = models.CharField(choices=AREA_TEMATICA_CHOICES)
    inter_areaTematica = models.CharField(choices=AREA_TEMATICA_CHOICES)
    muestras_solicitudIa = models.TextField()
    num_labs = models.CharField(null=True, blank=True)
    observaciones = models.TextField(max_length=255, null=True, blank=True)
    nro_circuito = models.ForeignKey('Circuito', on_delete=models.SET_NULL, null=True)
    completo = models.BooleanField(default=False)
    genera_informe_parcial = models.BooleanField(default=False)
    confirmado_ap = models.BooleanField(default=False)
    comentario_rechazo_ap = models.TextField(null=True, blank=True)
    comentario_rechazo_informe_ap = models.TextField(null=True, blank=True)
    comentario_rechazo_registros_ap = models.TextField(null=True, blank=True)
    tipo_rechazo_ap = models.CharField(
        max_length=20,
        choices=[('informe', 'Informe'), ('registros_ensayo', 'Registros de ensayo'), ('ambos', 'Ambos')],
        null=True, blank=True
    )
    estado_correc_informe = models.CharField(
        max_length=15,
        choices=[('rechazado', 'Rechazado'), ('subido', 'Subido'), ('confirmado', 'Confirmado')],
        null=True, blank=True
    )
    estado_correc_registros = models.CharField(
        max_length=15,
        choices=[('rechazado', 'Rechazado'), ('subido', 'Subido'), ('confirmado', 'Confirmado')],
        null=True, blank=True
    )
    tipo = models.CharField(
        max_length=20,
        choices=[('parcial', 'Parcial'), ('resultado', 'Resultado'), ('complementario', 'Complementario')],
        default='parcial',
        blank=True
    )
    plazo = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return f"SolicitudInterarea #{self.nro_solicitudInterarea} - Circuito #{self.nro_circuito_id}"

class DetalleInterarea(models.Model):
    nro_detalle = models.AutoField(primary_key=True)
    nro_solicitudInterarea = models.ForeignKey('SolicitudInterarea', on_delete=models.CASCADE)
    nro_servicio = models.ForeignKey('Servicio', on_delete=models.CASCADE)
    cant = models.IntegerField()

    def __str__(self):
        return f"DetalleInterarea #{self.nro_detalle} - SolicitudInterarea #{self.nro_solicitudInterarea.nro_solicitudInterarea} - Servicio #{self.nro_servicio.nro_servicio}"

class InformeInterarea(models.Model):
    nro_informeInterarea = models.AutoField(primary_key=True)
    fecha_informeInterarea = models.DateField()
    # area_tematica = models.CharField(choices=AREA_TEMATICA_CHOICES)
    adjunto_informeInterarea = models.FileField(upload_to='informes_interarea/')
    nro_solicitudInterarea = models.ForeignKey('SolicitudInterarea', on_delete=models.CASCADE)
    nro_circuito = models.ForeignKey('Circuito', on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"InformeInterarea #{self.nro_informeInterarea} - SolicitudInterarea #{self.nro_solicitudInterarea.nro_solicitudInterarea}"
    
MOTIVO_ARCHIVO_CHOICES = [
    ('exito', 'Finalizado con éxito'),
    ('falta_pago', 'Empresa no abonó'),
    ('vencimiento_muestras', 'Vencimiento del plazo de muestras'),
    ('desistimiento', 'Desistimiento del cliente'),
    ('otro', 'Otro'),
]

class Circuito(models.Model):
    nro_circuito = models.AutoField(primary_key=True)
    finalizado = models.BooleanField(default=False)
    motivo_archivo = models.CharField(
        max_length=30, choices=MOTIVO_ARCHIVO_CHOICES, null=True, blank=True
    )
    nota_archivo = models.TextField(max_length=500, null=True, blank=True)
    fecha_archivo = models.DateTimeField(null=True, blank=True)


class UltimoNumero(models.Model):
    anio = models.IntegerField(default=datetime.now().year)
    ultimo_numero = models.IntegerField(default=0)

    @classmethod
    def obtener(cls):
        """Obtiene el objeto de UltimoNumero para el año actual, o crea uno nuevo si no existe."""
        anio_actual = datetime.now().year
        obj, created = cls.objects.get_or_create(anio=anio_actual, defaults={'ultimo_numero': 0})
        obj._check_and_reset_anio()
        return obj

    @property
    def ultimo_numero_actual(self):
        """Devuelve el último número actual, ajustado si es necesario."""
        self._check_and_reset_anio()
        return self.ultimo_numero

    @ultimo_numero_actual.setter
    def ultimo_numero_actual(self, value):
        """Actualiza el último número y guarda el objeto."""
        self.ultimo_numero = value
        self.save()

    def _check_and_reset_anio(self):
        """Reinicia el número si cambia el año."""
        anio_actual = datetime.now().year
        if self.anio != anio_actual:
            self.anio = anio_actual
            self.ultimo_numero = 0
            self.save()

class Modulo(models.Model):
    fecha   = models.DateTimeField(default=timezone.now)
    valor   = models.IntegerField(default=1000)
    usuario = models.CharField(max_length=150, blank=True, default='')

    @classmethod
    def obtener_ultimo_modulo(cls):
        return cls.objects.latest('fecha')  # Obtiene la última instancia basada en la fecha

    @classmethod
    def actualizar_modulo(cls, nuevo_valor):
        # Crea una nueva instancia con el nuevo valor
        cls.objects.create(valor=nuevo_valor)


class AdjuntoSolicitudServicio(models.Model):
    data_servicio = models.ForeignKey('DataServicio', on_delete=models.CASCADE, related_name='adjuntos')
    archivo = models.FileField(upload_to='solicitudes_servicio/')
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['fecha']


class AdjuntoFactura(models.Model):
    legajo = models.ForeignKey('Legajo', on_delete=models.CASCADE, related_name='adjuntos_factura')
    archivo = models.FileField(upload_to='facturas/')
    monto = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['fecha']


class CicloInforme(models.Model):
    nro_circuito = models.ForeignKey('Circuito', on_delete=models.CASCADE, related_name='ciclos')
    numero = models.PositiveIntegerField(default=1)
    tipo = models.CharField(choices=TIPO_CICLO_CHOICES, max_length=20, default='parcial')

    # Area uploads
    adjunto_informeArea = models.FileField(upload_to='informes_area/', null=True, blank=True)
    fecha_informeArea = models.DateField(null=True, blank=True)
    # El área confirma el envío de su informe (hasta entonces puede reemplazarlo)
    informe_area_confirmado = models.BooleanField(default=False)
    # Identificación del informe emitido y huella (SHA-256) del PDF final firmado
    codigo_informe = models.CharField(max_length=40, null=True, blank=True, db_index=True)
    hash_pdf_final = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    # Rechazo hacia el área (de ST, responsable de área o Dirección): qué se rechaza
    area_corr_tipo = models.CharField(max_length=20, null=True, blank=True)  # informe | registros_ensayo | ambos
    area_corr_nota_registros = models.TextField(null=True, blank=True)  # motivo de los registros cuando tipo = ambos

    # Admin uploads
    adjunto_informeServicio = models.FileField(upload_to='informes_servicio/', null=True, blank=True)
    fecha_informeServicio = models.DateField(null=True, blank=True)

    # Revision
    correcciones = models.TextField(max_length=2500, null=True, blank=True)
    corregir = models.BooleanField(default=False)
    revision_confirmada = models.BooleanField(default=False)

    # Firmas
    firma_responsable_area = models.BooleanField(default=False)
    adjunto_firmado_area = models.FileField(upload_to='informes_firmados/', null=True, blank=True)
    firma_direccion = models.BooleanField(default=False)
    adjunto_firmado_direccion = models.FileField(upload_to='informes_firmados/', null=True, blank=True)

    # Rechazo de dirección
    nota_rechazo_direccion = models.TextField(null=True, blank=True)
    rechazo_destino = models.CharField(max_length=20, null=True, blank=True)  # 'st', 'administracion', 'area'

    # PDF generado por Administración (conversión del Word editable a PDF)
    adjunto_informeServicio_pdf = models.FileField(upload_to='informes_servicio_pdf/', null=True, blank=True)
    pdf_confirmado_admin = models.BooleanField(default=False)

    # Rechazo de responsable de área
    nota_rechazo_area = models.TextField(null=True, blank=True)
    rechazo_area_destino = models.CharField(max_length=20, null=True, blank=True)  # 'st', 'administracion' o 'area'

    # Rechazo de Servicios Tecnológicos
    nota_rechazo_st = models.TextField(null=True, blank=True)
    rechazo_st_destino = models.CharField(max_length=20, null=True, blank=True)  # 'administracion' o 'area'

    # Notificación de cambio de tipo para Administración
    tipo_cambiado_admin = models.BooleanField(default=False)

    class Meta:
        ordering = ['numero']

    def __str__(self):
        return f"Ciclo {self.numero} ({self.tipo}) - Circuito #{self.nro_circuito_id}"


class RegistroEnsayoCiclo(models.Model):
    ciclo = models.ForeignKey(CicloInforme, on_delete=models.CASCADE, related_name='registros_ensayo')
    archivo = models.FileField(upload_to='registros_ensayo/')
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['fecha']


class CicloInterarea(models.Model):
    nro_solicitudInterarea = models.ForeignKey('SolicitudInterarea', on_delete=models.CASCADE, related_name='ciclos')
    numero = models.PositiveIntegerField(default=1)
    tipo = models.CharField(choices=TIPO_CICLO_CHOICES, max_length=20, default='parcial')

    adjunto_informeArea = models.FileField(upload_to='informes_ia_area/', null=True, blank=True)
    fecha_informeArea = models.DateField(null=True, blank=True)
    # El inter-área confirma el envío del informe al área principal (hasta entonces puede reemplazarlo)
    informe_area_confirmado = models.BooleanField(default=False)
    # Identificación del informe emitido y huella (SHA-256) del PDF final firmado
    codigo_informe = models.CharField(max_length=40, null=True, blank=True, db_index=True)
    hash_pdf_final = models.CharField(max_length=64, null=True, blank=True, db_index=True)

    adjunto_informeServicio = models.FileField(upload_to='informes_ia_servicio/', null=True, blank=True)
    fecha_informeServicio = models.DateField(null=True, blank=True)
    adjunto_informeServicio_pdf = models.FileField(upload_to='informes_ia_pdf/', null=True, blank=True)
    pdf_confirmado_admin = models.BooleanField(default=False)

    correcciones = models.TextField(max_length=2500, null=True, blank=True)
    corregir = models.BooleanField(default=False)
    revision_confirmada = models.BooleanField(default=False)

    nota_rechazo_st = models.TextField(null=True, blank=True)
    rechazo_st_destino = models.CharField(max_length=20, null=True, blank=True)
    # Rechazo hacia el área (de ST, responsable de área, área principal o Dirección): qué se rechaza
    area_corr_tipo = models.CharField(max_length=20, null=True, blank=True)  # informe | registros_ensayo | ambos
    area_corr_nota_registros = models.TextField(null=True, blank=True)  # motivo de los registros cuando tipo = ambos
    nota_rechazo_area = models.TextField(null=True, blank=True)
    rechazo_area_destino = models.CharField(max_length=20, null=True, blank=True)
    nota_rechazo_direccion = models.TextField(null=True, blank=True)
    rechazo_destino = models.CharField(max_length=20, null=True, blank=True)

    firma_responsable_area = models.BooleanField(default=False)
    adjunto_firmado_area = models.FileField(upload_to='informes_ia_firmados/', null=True, blank=True)
    firma_responsable_ap = models.BooleanField(default=False)
    adjunto_firmado_ap = models.FileField(upload_to='informes_ia_firmados/', null=True, blank=True)
    firma_direccion = models.BooleanField(default=False)
    adjunto_firmado_direccion = models.FileField(upload_to='informes_ia_firmados/', null=True, blank=True)

    class Meta:
        ordering = ['numero']

    def __str__(self):
        return f"CicloIA {self.numero} ({self.tipo}) - SolicitudIA #{self.nro_solicitudInterarea_id}"


class RegistroEnsayoCicloIA(models.Model):
    ciclo_ia = models.ForeignKey(CicloInterarea, on_delete=models.CASCADE, related_name='registros_ensayo')
    archivo = models.FileField(upload_to='registros_ensayo_ia/')
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['fecha']


class CorreccionIA(models.Model):
    TIPO_CHOICES = [('st', 'ST'), ('area', 'Área'), ('direccion', 'Dirección')]
    DEST_CHOICES = [('administracion', 'Administración'), ('st', 'ST'), ('area', 'Área'), ('direccion', 'Dirección')]
    ESTADO_CHOICES = [('pendiente', 'Pendiente'), ('confirmada', 'Confirmada')]

    ciclo_ia = models.ForeignKey(CicloInterarea, on_delete=models.CASCADE, related_name='historial_correcciones')
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    destinatario = models.CharField(max_length=20, choices=DEST_CHOICES, default='administracion')
    descripcion = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    autor = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ['fecha']


class Correccion(models.Model):
    TIPO_CHOICES = [('st', 'ST'), ('area', 'Área'), ('direccion', 'Dirección')]
    DEST_CHOICES = [('administracion', 'Administración'), ('st', 'ST'), ('area', 'Área'), ('direccion', 'Dirección')]
    ESTADO_CHOICES = [('pendiente', 'Pendiente'), ('confirmada', 'Confirmada')]

    ciclo        = models.ForeignKey(CicloInforme, on_delete=models.CASCADE, related_name='historial_correcciones')
    tipo         = models.CharField(max_length=20, choices=TIPO_CHOICES)
    destinatario = models.CharField(max_length=20, choices=DEST_CHOICES, default='administracion')
    descripcion  = models.TextField()
    fecha        = models.DateTimeField(auto_now_add=True)
    estado       = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    autor        = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ['fecha']


class EventoAuditoria(models.Model):
    usuario      = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='eventos_auditoria')
    accion       = models.CharField(max_length=100)
    descripcion  = models.CharField(max_length=500)
    fecha        = models.DateTimeField(auto_now_add=True)
    nro_circuito = models.ForeignKey('Circuito', on_delete=models.SET_NULL, null=True, blank=True, related_name='eventos_auditoria')

    class Meta:
        ordering = ['-fecha']
        verbose_name = 'Evento de Auditoría'
        verbose_name_plural = 'Eventos de Auditoría'

    def __str__(self):
        usuario = self.usuario.username if self.usuario else 'Sistema'
        return f"{self.fecha.strftime('%d/%m/%Y %H:%M')} - {usuario} - {self.accion}"


class ConfigFormulario(models.Model):
    TIPO_CHOICES = [
        ('presupuesto', 'Presupuesto de Servicios Tecnológicos'),
        ('legajo', 'Legajo'),
        ('orden_servicio', 'Orden de Servicio'),
    ]
    tipo = models.CharField(max_length=50, choices=TIPO_CHOICES, unique=True)
    nombre = models.CharField(max_length=200)
    codigo = models.CharField(max_length=50)
    version_actual = models.CharField(max_length=10, default='01')

    class Meta:
        verbose_name = 'Configuración de Formulario'
        verbose_name_plural = 'Configuraciones de Formularios'

    def __str__(self):
        return f"{self.nombre} ({self.codigo}) v{self.version_actual}"


class RevisionFormulario(models.Model):
    formulario = models.ForeignKey('ConfigFormulario', on_delete=models.CASCADE, related_name='revisiones')
    version = models.CharField(max_length=10)
    fecha = models.DateField()
    descripcion = models.TextField()
    aprobado_por = models.CharField(max_length=200)

    class Meta:
        ordering = ['version']
        verbose_name = 'Revisión de Formulario'
        verbose_name_plural = 'Revisiones de Formularios'

    def __str__(self):
        return f"{self.formulario.codigo} v{self.version} ({self.fecha})"


# Clases singleton que podria borrar
# class UltimoNumeroSingleton:
#     _instance = None
#     _ultimo_numero = None
#     _ultimo_anio = None

#     def __new__(cls):
#         if cls._instance is None:
#             cls._instance = super().__new__(cls)
#             # Inicializar el último número y año aquí
#             cls._ultimo_numero = 0
#             cls._ultimo_anio = datetime.now().year  # Obtener el año actual al inicializar
#         return cls._instance
    
#     @property
#     def ultimo_numero(self):
#         return self._ultimo_numero

#     @ultimo_numero.setter
#     def ultimo_numero(self, value):
#         self._ultimo_numero = value

#     def _check_and_reset_anio(self):
#         anio_actual = datetime.now().year
#         if self._ultimo_anio != anio_actual:
#             self._ultimo_anio = anio_actual
#             self._ultimo_numero = 0 # Reiniciar el último número si cambia el año
    
# class ModuloHistory(models.Model):
#     valor = models.IntegerField()
#     fecha_cambio = models.DateTimeField(auto_now_add=True)
    
#     def __str__(self):
#         return f"{self.valor} - {self.fecha_cambio}"

# class Modulo:
#     _instance = None

#     def __new__(cls, *args, **kwargs):
#         if not cls._instance:
#             cls._instance = super(Modulo, cls).__new__(cls, *args, **kwargs)
#             cls._instance._initialize()
#         return cls._instance

#     def _initialize(self):
#         if not hasattr(self, 'valor'):
#             # Aquí puedes inicializar desde la base de datos si lo deseas
#             self.valor = 1000  # Valor inicial
#             self.registrar_cambio(self.valor)

#     def obtener_valor(self):
#         return self.valor

#     def actualizar_valor(self, nuevo_valor):
#         self.valor = nuevo_valor
#         self.registrar_cambio(nuevo_valor)

#     def registrar_cambio(self, valor):
#         ModuloHistory.objects.create(valor=valor)

#     def __str__(self):
#         return f"Modulo(value={self.valor})"