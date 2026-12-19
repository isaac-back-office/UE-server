from django.db import migrations, models


def backfill_return_policy_days(apps, schema_editor):
    SiteConfig = apps.get_model("core", "SiteConfig")
    SiteConfig.objects.filter(return_policy_days__isnull=True).update(
        return_policy_days=models.F("cooling_off_period_days")
    )


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0010_alter_siteconfig_site_name"),
    ]

    operations = [
        migrations.RunPython(backfill_return_policy_days, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="siteconfig",
            name="return_policy_days",
            field=models.PositiveIntegerField(
                default=7,
                help_text="Days allowed for returns after delivery.",
            ),
        ),
        migrations.RemoveField(
            model_name="siteconfig",
            name="cooling_off_period_days",
        ),
    ]
