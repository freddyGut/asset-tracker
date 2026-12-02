import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('assets', '0004_populate_statuses'),
    ]

    operations = [
        migrations.RemoveField(model_name="asset", name="status"),
        migrations.RenameField(model_name="asset", old_name="status_new", new_name="status"),
        migrations.AlterField(
            model_name="asset",
            name="status",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="assets",
                to="assets.status",
                verbose_name="status",
            ),
        ),
    ]

