from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('database', '0054_solicitudinterarea_plazo'),
    ]

    operations = [
        migrations.AddField(
            model_name='ordenservicio',
            name='tiene_complementario_area',
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name='ordenservicio',
            name='plazo_complementario',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='ordenservicio',
            name='plazo_final',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
    ]
