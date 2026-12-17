from django.db import migrations, models


def copiar(apps, schema_editor):
    Ciclo = apps.get_model('database', 'CicloInterarea')
    for c in Ciclo.objects.exclude(rechazo_st_tipo__isnull=True):
        c.area_corr_tipo = c.rechazo_st_tipo
        c.area_corr_nota_registros = c.nota_rechazo_st_registros
        c.save(update_fields=['area_corr_tipo', 'area_corr_nota_registros'])


class Migration(migrations.Migration):

    dependencies = [
        ('database', '0061_ciclointerarea_nota_rechazo_st_registros'),
    ]

    operations = [
        migrations.AddField(
            model_name='ciclointerarea',
            name='area_corr_tipo',
            field=models.CharField(blank=True, max_length=20, null=True),
        ),
        migrations.AddField(
            model_name='ciclointerarea',
            name='area_corr_nota_registros',
            field=models.TextField(blank=True, null=True),
        ),
        migrations.RunPython(copiar, migrations.RunPython.noop),
        migrations.RemoveField(model_name='ciclointerarea', name='rechazo_st_tipo'),
        migrations.RemoveField(model_name='ciclointerarea', name='nota_rechazo_st_registros'),
    ]
