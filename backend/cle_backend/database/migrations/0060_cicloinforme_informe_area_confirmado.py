from django.db import migrations, models


def marcar_existentes(apps, schema_editor):
    Ciclo = apps.get_model('database', 'CicloInforme')
    Ciclo.objects.exclude(adjunto_informeArea='').exclude(adjunto_informeArea__isnull=True).update(informe_area_confirmado=True)


class Migration(migrations.Migration):

    dependencies = [
        ('database', '0059_ciclointerarea_informe_area_confirmado'),
    ]

    operations = [
        migrations.AddField(
            model_name='cicloinforme',
            name='informe_area_confirmado',
            field=models.BooleanField(default=False),
        ),
        migrations.RunPython(marcar_existentes, migrations.RunPython.noop),
    ]
