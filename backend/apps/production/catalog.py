"""MAHSULOT_SAHIFA_DIZAYN.md XH-02: mahsulotlar katalogi (hozircha `data/products.json` dan).

Ommaviy javobdan pullik qism (`contacts`, tannarx) olib tashlanadi; ular faqat ochilgandan keyin beriladi.
"""
import json
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "data" / "products.json"
CONTACT_GROUPS = ("local", "importers", "wholesale", "logistics")


@lru_cache(maxsize=1)
def load():
    with DATA_FILE.open(encoding="utf-8") as f:
        return json.load(f)


def products():
    return load()["products"]


def get(slug):
    return next((p for p in products() if p["slug"] == slug), None)


def is_ready(product):
    """Mahsulot sahifasi to'liq tayyormi (xomashyo tarkibi bor)."""
    return bool(product.get("inputs"))


def summary(product):
    return {"slug": product["slug"], "name": product["name"], "icon": product.get("icon", "package"),
            "unit": product.get("unit"), "ready": is_ready(product)}


def contacts_count(product):
    """Hamma xomashyo bo'yicha ochiladigan korxonalar soni (to'lovdan oldin ko'rsatiladi)."""
    total = 0
    for groups in (product.get("contacts") or {}).values():
        for key in CONTACT_GROUPS:
            total += len(groups.get(key) or [])
    return total


def public(product):
    data = {k: v for k, v in product.items() if k != "contacts"}
    data["ready"] = is_ready(product)
    data["contacts_count"] = contacts_count(product)
    return data
