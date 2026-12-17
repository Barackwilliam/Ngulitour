"""Destination addresses from the SEO blueprint (old addresses redirect, see tours/redirects.py)."""
from django.db import migrations

RENAMES = {"serengeti": "serengeti-national-park", "ngorongoro": "ngorongoro-crater",
           "tarangire": "tarangire-national-park"}


def forwards(apps, schema_editor):
    Destination = apps.get_model("tours", "Destination")
    for old, new in RENAMES.items():
        if not Destination.objects.filter(slug=new).exists():
            Destination.objects.filter(slug=old).update(slug=new)


def backwards(apps, schema_editor):
    Destination = apps.get_model("tours", "Destination")
    for old, new in RENAMES.items():
        Destination.objects.filter(slug=new).update(slug=old)


class Migration(migrations.Migration):
    dependencies = [("tours", "0003_site_v2")]
    operations = [migrations.RunPython(forwards, backwards)]
