from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('database', '0063_cicloinforme_area_corr'),
    ]

    operations = [
        migrations.AddField(model_name='cicloinforme', name='codigo_informe',
                            field=models.CharField(blank=True, db_index=True, max_length=40, null=True)),
        migrations.AddField(model_name='cicloinforme', name='hash_pdf_final',
                            field=models.CharField(blank=True, db_index=True, max_length=64, null=True)),
        migrations.AddField(model_name='ciclointerarea', name='codigo_informe',
                            field=models.CharField(blank=True, db_index=True, max_length=40, null=True)),
        migrations.AddField(model_name='ciclointerarea', name='hash_pdf_final',
                            field=models.CharField(blank=True, db_index=True, max_length=64, null=True)),
    ]
