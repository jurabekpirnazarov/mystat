"""AJ scoring ma'lumotlari: kompaniya, ko'rsatkichlar (manbasi bilan), red flaglar, hisoblangan ballar."""
from django.db import models

TYPE_CHOICES = (("bank", "Bank"), ("insurer", "Sug'urta"), ("nonfin", "Nomoliyaviy"))
SOURCE_CHOICES = (("Real", "Real"), ("Hisoblangan", "Hisoblangan"), ("Sintetik", "Sintetik"))
MODE_CHOICES = (("real", "Faqat real ma'lumot"), ("demo", "Demo: sintetik bilan"))


class AJCompany(models.Model):
    code = models.CharField("Ichki kod", max_length=32, unique=True)
    name = models.CharField("Nomi", max_length=255)
    company_type = models.CharField("Turi", max_length=16, choices=TYPE_CHOICES, db_index=True)
    sector = models.CharField("Sektor", max_length=255, blank=True)
    stir = models.CharField("STIR", max_length=20, blank=True, db_index=True)
    ticker = models.CharField(max_length=32, blank=True)
    isin = models.CharField(max_length=32, blank=True)
    data_date = models.DateField("Ma'lumot sanasi", null=True, blank=True)
    status = models.CharField("Holat", max_length=64, blank=True)
    # To'qima (sinov) kompaniya: real nomlar bilan aralashmasligi uchun alohida belgi
    is_synthetic = models.BooleanField(default=False, db_index=True)
    # Yig'uvchidan: openinfo id, OKONX, hudud, listing belgisi, xom satrlar, tekshiruv izohlari, hisobot havolasi
    meta = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "AJ kompaniya"
        verbose_name_plural = "AJ kompaniyalar"
        ordering = ["name"]

    def __str__(self):
        return self.name


class AJIndicator(models.Model):
    company = models.ForeignKey(AJCompany, on_delete=models.CASCADE, related_name="indicators")
    key = models.CharField("Ko'rsatkich", max_length=64)
    period = models.DateField("Davr", null=True, blank=True)
    value_num = models.FloatField(null=True, blank=True)
    value_text = models.CharField(max_length=64, blank=True)
    source_type = models.CharField("Manba turi", max_length=16, choices=SOURCE_CHOICES, default="Real")
    source_url = models.URLField("Manba havolasi", max_length=500, blank=True)
    standard = models.CharField("Hisob standarti", max_length=32, blank=True)  # MHXS / milliy
    currency = models.CharField(max_length=8, blank=True)
    unit = models.CharField("O'lchov birligi", max_length=32, blank=True)
    fetched_at = models.DateField("Olingan sana", null=True, blank=True)
    check_status = models.CharField("Holat", max_length=32, blank=True,
                                    choices=(("tasdiqlangan", "Tasdiqlangan"), ("tekshirish kerak", "Tekshirish kerak")))

    class Meta:
        verbose_name = "AJ ko'rsatkich"
        verbose_name_plural = "AJ ko'rsatkichlar"
        unique_together = ("company", "key", "period")

    @property
    def value(self):
        return self.value_num if self.value_num is not None else (self.value_text or None)


class AJSyntheticIndicator(models.Model):
    """Sintetik qiymatlar: real ko'rsatkichlar jadvalidan alohida, hech qachon birlashtirilmaydi.

    Faqat demo rejimda va simulyatsiyada ko'rsatish paytida real qiymatlar yoniga qo'yiladi.
    Shu ko'rsatkichning real qiymati kelsa, sintetik yozuv o'chiriladi.
    """
    company = models.ForeignKey(AJCompany, on_delete=models.CASCADE, related_name="synthetic_indicators")
    key = models.CharField(max_length=64)
    value_num = models.FloatField(null=True, blank=True)
    value_text = models.CharField(max_length=64, blank=True)
    generator = models.CharField("Generator versiyasi", max_length=64)
    seed = models.BigIntegerField("Urug'")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "AJ sintetik ko'rsatkich"
        verbose_name_plural = "AJ sintetik ko'rsatkichlar"
        unique_together = ("company", "key")

    @property
    def value(self):
        return self.value_num if self.value_num is not None else (self.value_text or None)


class AJFlag(models.Model):
    """Tashqi manbadan kelgan red flag (qoidalar bo'yicha flaglar hisoblashda avtomatik qo'shiladi)."""
    company = models.ForeignKey(AJCompany, on_delete=models.CASCADE, related_name="flags")
    text = models.CharField(max_length=255)
    source = models.CharField(max_length=1, choices=(("R", "Real"), ("S", "Sintetik")), default="R")


class AJScore(models.Model):
    company = models.ForeignKey(AJCompany, on_delete=models.CASCADE, related_name="scores")
    mode = models.CharField(max_length=8, choices=MODE_CHOICES)
    model_version = models.CharField(max_length=16)
    score = models.FloatField(null=True, blank=True)
    letter = models.CharField(max_length=1, blank=True)
    coverage = models.FloatField(default=0)
    indicative = models.BooleanField(default=False)
    rank_in_type = models.PositiveIntegerField(null=True, blank=True)
    rated_in_type = models.PositiveIntegerField(null=True, blank=True)
    details = models.JSONField(default=dict)
    computed_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "AJ ball"
        verbose_name_plural = "AJ ballar"
        # Metodologiya o'zgarganda eski versiya ballari saqlanib qoladi
        unique_together = ("company", "mode", "model_version")
