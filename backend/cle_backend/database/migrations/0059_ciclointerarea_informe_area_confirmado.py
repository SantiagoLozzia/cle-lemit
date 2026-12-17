from django.db import migrations, models


def marcar_existentes(apps, schema_editor):
    Ciclo = apps.get_model('database', 'CicloInterarea')
    Ciclo.objects.exclude(adjunto_informeArea='').exclude(adjunto_informeArea__isnull=True).update(informe_area_confirmado=True)


class Migration(migrations.Migration):

    dependencies = [
        ('database', '0058_ciclointerarea_rechazo_st_tipo'),
    ]

    operations = [
        migrations.AddField(
            model_name='ciclointerarea',
            name='informe_area_confirmado',
            field=models.BooleanField(default=False),
        ),
        migrations.RunPython(marcar_existentes, migrations.RunPython.noop),
    ]
