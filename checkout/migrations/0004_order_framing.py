"""Add the framing choice and the dispatch time to orders (#41)."""

from django.db import migrations, models


def copy_dispatch_days(apps, schema_editor):
    """Give existing orders the dispatch time of their artwork."""
    Order = apps.get_model('checkout', 'Order')
    for order in Order.objects.select_related('auction__artwork'):
        order.dispatch_days = order.auction.artwork.dispatch_days
        order.save(update_fields=['dispatch_days'])


class Migration(migrations.Migration):

    dependencies = [
        ('checkout', '0003_order_paid_at'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='framed',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='order',
            name='framing_price',
            field=models.DecimalField(
                decimal_places=2, default=0, max_digits=8
            ),
        ),
        migrations.AddField(
            model_name='order',
            name='dispatch_days',
            field=models.PositiveSmallIntegerField(default=0),
        ),
        migrations.RunPython(copy_dispatch_days, migrations.RunPython.noop),
    ]
