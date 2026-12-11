"""Shaxsiy scoring: kirishlar jurnali va e'tirozlar.

Real ma'lumot ulanganda qo'shiladigan jadvallar (persons, consents, person_facts, employment_history,
credit_history, enforcement_cases, person_scores) hujjatda; hozir faqat to'qima generator ishlaydi.
"""
from django.conf import settings
from django.db import models


class PersonalAccessLog(models.Model):
    """Kim, qachon, kimning kartasini ochgan."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    subject_code = models.CharField(max_length=32)
    action = models.CharField(max_length=32)  # cabinet_login, cabinet_view, analytics_card
    ip = models.GenericIPAddressField(null=True, blank=True)
    synthetic = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Shaxsiy scoring: kirish"
        verbose_name_plural = "Shaxsiy scoring: kirishlar jurnali"


class PersonalDispute(models.Model):
    """Fuqaroning "ma'lumot noto'g'ri" e'tirozi: manba tizimiga yuboriladi."""
    STATUSES = [("new", "Yangi"), ("sent", "Manba tizimiga yuborildi"), ("closed", "Yopildi")]
    subject_code = models.CharField(max_length=32)
    block = models.CharField(max_length=64)
    source_system = models.CharField(max_length=128, blank=True)
    indicator = models.CharField(max_length=64, blank=True)
    comment = models.TextField(max_length=2000)
    status = models.CharField(max_length=16, choices=STATUSES, default="new")
    synthetic = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Shaxsiy scoring: e'tiroz"
        verbose_name_plural = "Shaxsiy scoring: e'tirozlar"
