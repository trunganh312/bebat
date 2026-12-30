from decimal import Decimal

from django.db import migrations, models
from django.db.models import F

VND_PER_USD = Decimal("26000")


def to_vnd(apps, schema_editor):
    apps.get_model("aistudio", "AINodeRun").objects.exclude(cost=0).update(cost=F("cost") * VND_PER_USD)
    apps.get_model("aistudio", "AIWorkflowRun").objects.exclude(estimated_cost=0).update(estimated_cost=F("estimated_cost") * VND_PER_USD)


class Migration(migrations.Migration):
    dependencies = [("aistudio", "0001_initial")]

    operations = [
        migrations.RenameField("ainoderun", "cost_usd", "cost"),
        migrations.RunPython(to_vnd, migrations.RunPython.noop),
        migrations.AlterField("ainoderun", "cost", models.DecimalField(decimal_places=0, default=0, max_digits=12, verbose_name="Chi phí (đồng)")),
        migrations.AlterField("aiworkflowrun", "estimated_cost", models.DecimalField(decimal_places=0, default=0, max_digits=12, verbose_name="Giá dự kiến (đồng)")),
    ]
