
from django.db import migrations, models


def preserve_existing_providers(apps, schema_editor):
    Profile = apps.get_model("accounts", "Profile")

    # Existing accounts currently marked as Providers
    # must retain provider access after this migration.
    Profile.objects.filter(role="provider").update(is_provider=True)


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="profile",
            name="is_provider",
            field=models.BooleanField(default=False),
        ),
        migrations.RunPython(
            preserve_existing_providers,
            migrations.RunPython.noop,
        ),
    ]
