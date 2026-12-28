"""MAHSULOT_SAHIFA_DIZAYN.md XH-10: mahsulot sahifasidagi qulfli ma'lumotni hamyondan ochish.

- narx `CreditPrice(action_code="production_contacts")` dan (admin'da o'zgaradi, kodda qattiq yozilmaydi);
- ochilgan mahsulot `PRODUCTION_UNLOCK_HOURS` (standart 24) soat ochiq, shu vaqt ichida qayta ochish pul yechmaydi;
- alohida model yo'q: ochilish — shu mahsulot bo'yicha hamyondagi oxirgi `spend` yozuvi (qaytarilmagan bo'lsa);
- ochiladigan ro'yxat bo'sh bo'lsa pul yechilmaydi (`no_contacts`);
- qo'mita xodimlari (`is_staff`) uchun bepul.
"""
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.credits import service as credits
from apps.credits.models import CreditLedger, CreditWallet

from . import catalog

ACTION_CODE = "production_contacts"
UNLOCK_HOURS = getattr(settings, "PRODUCTION_UNLOCK_HOURS", 24)


def price():
    p = credits.price_of(ACTION_CODE)
    return float(p) if p is not None else None


def unlocked_until(wallet, slug, now=None):
    """Ochiq bo'lsa tugash vaqti, aks holda None."""
    if wallet is None:
        return None
    now = now or timezone.now()
    since = now - timedelta(hours=UNLOCK_HOURS)
    last = (CreditLedger.objects.filter(wallet=wallet, kind="spend", action_code=ACTION_CODE, object_ref=slug,
                                        created_at__gte=since).order_by("-created_at").first())
    if last is None:
        return None
    refunded = CreditLedger.objects.filter(wallet=wallet, kind="refund", action_code=ACTION_CODE, object_ref=slug,
                                           created_at__gte=last.created_at).exists()
    return None if refunded else last.created_at + timedelta(hours=UNLOCK_HOURS)


def state(user, product):
    """Sahifa uchun qulf holati: narx, ochilganmi, nima yetishmaydi."""
    slug = product["slug"]
    out = {"price": price(), "hours": UNLOCK_HOURS, "contacts_count": catalog.contacts_count(product),
           "unlocked": False, "expires_at": None, "balance": None, "reason": None}
    if not user or not user.is_authenticated:
        out["reason"] = "login"
        return out
    if user.is_staff:
        out.update(unlocked=True, free="staff")
        return out
    wallet = credits.wallet_of(user)
    out["balance"] = float(credits.balance(wallet))
    until = unlocked_until(wallet, slug)
    if until:
        out.update(unlocked=True, expires_at=until)
    elif out["price"] is None:
        out["reason"] = "unavailable"
    elif out["contacts_count"] == 0:
        out["reason"] = "no_contacts"
    elif out["balance"] < out["price"]:
        out["reason"] = "insufficient"
    return out


def unlock(user, product):
    """Ochadi. -> {"unlocked": True, "charged": float, "balance": float, "expires_at": ...}"""
    slug = product["slug"]
    if user.is_staff:
        return {"unlocked": True, "charged": 0.0, "free": "staff", "balance": None, "expires_at": None}
    cost = credits.price_of(ACTION_CODE)
    if cost is None:
        raise credits.CreditError("unavailable", "Bu amal hozir mavjud emas.", status=409)
    if catalog.contacts_count(product) == 0:
        raise credits.CreditError("no_contacts", "Bu mahsulot uchun korxonalar ro'yxati hali yuklanmagan, "
                                                 "hamyondan pul yechilmadi.", status=409)
    wallet = credits.wallet_of(user, create=True)
    with transaction.atomic():
        CreditWallet.objects.select_for_update().get(pk=wallet.pk)   # parallel ochishlar ketma-ket bo'lsin
        until = unlocked_until(wallet, slug)
        if until:
            return {"unlocked": True, "charged": 0.0, "free": "active", "balance": float(credits.balance(wallet)),
                    "expires_at": until}
        left = credits.spend(wallet, cost, action_code=ACTION_CODE, object_ref=slug, user=user,
                             reason=product["name"])
    return {"unlocked": True, "charged": float(cost), "balance": float(left),
            "expires_at": timezone.now() + timedelta(hours=UNLOCK_HOURS)}


def can_view(user, product):
    if not user or not user.is_authenticated:
        return False
    if user.is_staff:
        return True
    return unlocked_until(credits.wallet_of(user), product["slug"]) is not None
