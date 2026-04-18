
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('payroll_app', '0044_merge_20220608_0732'),

    ]

    operations = [
        migrations.AlterField(
            model_name='mercytime',
            name='year',
            field=models.CharField(choices=[('', '--SELECT--'), (2022, 2022), (2021, 2021), (2020, 2020), (2019, 2019), (2018, 2018), (2017, 2017), (2016, 2016), (2015, 2013), (2014, 2014), (2013, 2013), (2012, 2012)], default=None, max_length=150),
        ),
        migrations.AlterField(
            model_name='salarysheets',
            name='year',
            field=models.IntegerField(choices=[('', '--SELECT--'), (2022, 2022), (2021, 2021), (2020, 2020), (2019, 2019), (2018, 2018), (2017, 2017), (2016, 2016), (2015, 2013), (2014, 2014), (2013, 2013), (2012, 2012)], default=None),
        ),
    ]
