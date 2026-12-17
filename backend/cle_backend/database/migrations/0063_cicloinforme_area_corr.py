from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('database', '0062_area_corr_generico'),
    ]

    operations = [
        migrations.AddField(
            model_name='cicloinforme',
            name='area_corr_tipo',
            field=models.CharField(blank=True, max_length=20, null=True),
        ),
        migrations.AddField(
            model_name='cicloinforme',
            name='area_corr_nota_registros',
            field=models.TextField(blank=True, null=True),
        ),
    ]
