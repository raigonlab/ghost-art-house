# Replaces the free-text dimensions with numbers in centimetres and adds
# the details buyers need before bidding: signature and shipping.
# Existing rows get placeholder values (preserve_default=False), which
# the artist then corrects; the field defaults are not kept in the model.

import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('artworks', '0001_initial'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='artwork',
            name='dimensions',
        ),
        migrations.AddField(
            model_name='artwork',
            name='height_cm',
            field=models.PositiveSmallIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1)], verbose_name='Height (cm)'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='artwork',
            name='width_cm',
            field=models.PositiveSmallIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1)], verbose_name='Width (cm)'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='artwork',
            name='depth_cm',
            field=models.PositiveSmallIntegerField(blank=True, help_text='Optional. Leave empty for works on paper.', null=True, validators=[django.core.validators.MinValueValidator(1)], verbose_name='Depth (cm)'),
        ),
        migrations.AddField(
            model_name='artwork',
            name='signed',
            field=models.BooleanField(default=False, verbose_name='Signed by the artist'),
        ),
        migrations.AddField(
            model_name='artwork',
            name='shipping_price',
            field=models.DecimalField(decimal_places=2, default=0, help_text='A fixed price for sending the artwork. 0 for free.', max_digits=7, validators=[django.core.validators.MinValueValidator(0)], verbose_name='Shipping price (€)'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='artwork',
            name='ships_from',
            field=models.CharField(default='', help_text='The country it is sent from.', max_length=60, verbose_name='Ships from'),
            preserve_default=False,
        ),
    ]
