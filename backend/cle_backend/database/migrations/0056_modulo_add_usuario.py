from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('database', '0055_ordenservicio_config_complementario_final'),
    ]

    operations = [
        migrations.AddField(
            model_name='modulo',
            name='usuario',
            field=models.CharField(blank=True, default='', max_length=150),
        ),
    ]
