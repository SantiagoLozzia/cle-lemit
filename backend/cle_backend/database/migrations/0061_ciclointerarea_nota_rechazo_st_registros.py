from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('database', '0060_cicloinforme_informe_area_confirmado'),
    ]

    operations = [
        migrations.AddField(
            model_name='ciclointerarea',
            name='nota_rechazo_st_registros',
            field=models.TextField(blank=True, null=True),
        ),
    ]
