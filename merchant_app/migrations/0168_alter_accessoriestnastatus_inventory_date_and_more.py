

import datetime
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('merchant_app', '0167_alter_commercialandothercostings_style_and_more'),
    ]

    operations = [

        migrations.AlterField(
            model_name='accessoriestnastatus',
            name='inventory_date',
            field=models.DateField(default=datetime.date(2024, 5, 5)),
        ),
        migrations.AlterField(
            model_name='accessoriestnastatus',
            name='mat_production_date',
            field=models.DateField(default=datetime.date(2024, 5, 5)),
        ),
        migrations.AlterField(
            model_name='accessoriestnastatus',
            name='mat_transit_date',
            field=models.DateField(default=datetime.date(2024, 5, 5)),
        ),
        migrations.AlterField(
            model_name='fabrictnastatus',
            name='inventory_date',
            field=models.DateField(default=datetime.date(2024, 5, 5)),
        ),
        migrations.AlterField(
            model_name='fabrictnastatus',
            name='mat_production_date',
            field=models.DateField(default=datetime.date(2024, 5, 5)),
        ),
        migrations.AlterField(
            model_name='fabrictnastatus',
            name='mat_transit_date',
            field=models.DateField(default=datetime.date(2024, 5, 5)),
        ),
        migrations.AlterField(
            model_name='lotnumbers',
            name='purchase_number',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='lot_numbers_purchange_order', to='merchant_app.purchaseorders'),
        ),
        migrations.AlterField(
            model_name='quotations',
            name='submission_date',
            field=models.DateField(blank=True, default=datetime.datetime(2024, 5, 5, 7, 8, 37, 753441), null=True),
        ),
        migrations.AlterField(
            model_name='quotations',
            name='validity',
            field=models.DateField(blank=True, default=datetime.datetime(2024, 5, 5, 7, 8, 37, 753476), null=True),
        ),
        migrations.AlterField(
            model_name='tnastatus',
            name='production_start_date',
            field=models.DateField(default=datetime.date(2024, 5, 5)),
        ),
        migrations.AlterField(
            model_name='tnastatus',
            name='shipment_date',
            field=models.DateField(default=datetime.date(2024, 5, 5)),
        ),

    ]
