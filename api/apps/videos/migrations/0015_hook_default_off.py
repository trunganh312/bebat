from django.db import migrations, models


def turn_off_hooks(apps, schema_editor):
    VideoFlow = apps.get_model("videos", "VideoFlow")
    VideoFlow.objects.filter(enable_hook=True).update(enable_hook=False)


class Migration(migrations.Migration):
    dependencies = [("videos", "0014_cover_image")]

    operations = [
        migrations.AlterField(
            model_name="videoflow",
            name="enable_hook",
            field=models.BooleanField(default=False, verbose_name="Bật câu hook giật tít đè lên video (mặc định TẮT, đã có ảnh bìa)"),
        ),
        migrations.RunPython(turn_off_hooks, migrations.RunPython.noop),
    ]
