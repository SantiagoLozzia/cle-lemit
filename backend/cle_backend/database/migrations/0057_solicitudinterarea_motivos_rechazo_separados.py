from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('database', '0056_modulo_add_usuario'),
    ]

    operations = [
        migrations.AddField(
            model_name='solicitudinterarea',
            name='comentario_rechazo_informe_ap',
            field=models.TextField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='solicitudinterarea',
            name='comentario_rechazo_registros_ap',
            field=models.TextField(blank=True, null=True),
        ),
    ]
