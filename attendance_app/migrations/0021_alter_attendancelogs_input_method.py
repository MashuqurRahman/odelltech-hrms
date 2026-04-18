

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('attendance_app', '0020_attendancelogs_log_deleted'),
    ]

    operations = [
        migrations.AlterField(
            model_name='attendancelogs',
            name='input_method',
            field=models.CharField(choices=[('device', 'Device'), ('menually', 'Manually'), ('movement_entry', 'Movement Entry')], max_length=100),
        ),
    ]
