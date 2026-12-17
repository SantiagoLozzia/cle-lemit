from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('database', '0057_solicitudinterarea_motivos_rechazo_separados'),
    ]

    operations = [
        migrations.AddField(
            model_name='ciclointerarea',
            name='rechazo_st_tipo',
            field=models.CharField(blank=True, max_length=20, null=True),
        ),
    ]
