from django.db import migrations, models


def backfill_delivered_at(apps, schema_editor):
    Order = apps.get_model("orders", "Order")
    OrderStatusHistory = apps.get_model("orders", "OrderStatusHistory")
    for order in Order.objects.filter(
        status="delivered", delivered_at__isnull=True
    ).iterator():
        delivered = (
            OrderStatusHistory.objects.filter(order_id=order.pk, to_status="delivered")
            .order_by("-changed_at", "-pk")
            .first()
        )
        if delivered is not None:
            order.delivered_at = delivered.changed_at
            order.save(update_fields=["delivered_at"])


class Migration(migrations.Migration):

    dependencies = [
        ("orders", "0010_order_order_payref_idx_order_order_placed_idx_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="order",
            name="delivered_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.RunPython(backfill_delivered_at, migrations.RunPython.noop),
    ]
