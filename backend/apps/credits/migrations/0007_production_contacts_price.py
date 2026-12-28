"""MAHSULOT_SAHIFA_DIZAYN.md XH-10: "Ishlab chiqarish: xomashyo va hamkorlar" sahifasini ochish narxi (so'm).
Standart 30 000 so'm, admin'da (Amal narxlari) o'zgaradi. Faqat yo'q bo'lsa qo'shiladi."""
from django.db import migrations


def add(apps, schema_editor):
    CreditPrice = apps.get_model("credits", "CreditPrice")
    CreditPrice.objects.get_or_create(
        action_code="production_contacts",
        defaults={"name": "Mahsulot sahifasi: yetkazib beruvchilar va tannarx (24 soat)", "credits": 30000},
    )


class Migration(migrations.Migration):
    dependencies = [("credits", "0006_som_labels")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
