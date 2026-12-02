from django.db import migrations

BUILT_IN_STATUSES = [
    ("available", "Available", "#d1fae5"),
    ("in_use", "In Use", "#dbeafe"),
    ("maintenance", "In Maintenance", "#fef3c7"),
    ("retired", "Retired", "#e5e7eb"),
]


def create_statuses_and_copy_values(apps, schema_editor):
    # Historical models: custom save() methods are not available, so slugs are set explicitly.
    Status = apps.get_model("assets", "Status")
    Asset = apps.get_model("assets", "Asset")

    for slug, name, color in BUILT_IN_STATUSES:
        status, _ = Status.objects.get_or_create(
            slug=slug,
            defaults={"name": name, "color": color, "is_system": True},
        )
        # At this point "status" is still the old CharField holding the slug.
        Asset.objects.filter(status=slug).update(status_new=status)


class Migration(migrations.Migration):

    dependencies = [
        ('assets', '0003_add_status_model'),
    ]

    operations = [
        migrations.RunPython(create_statuses_and_copy_values, migrations.RunPython.noop),
    ]

