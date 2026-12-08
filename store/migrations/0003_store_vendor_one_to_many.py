"""Allow each vendor profile to own more than one store."""

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Change the store owner relationship from one-to-one to many-to-one."""

    dependencies = [
        ("store", "0002_review_verified_purchase_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="store",
            name="vendor",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="stores",
                to="store.vendorprofile",
            ),
        ),
    ]
