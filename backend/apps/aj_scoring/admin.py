from django.contrib import admin

from .models import AJCompany, AJFlag, AJIndicator, AJScore


class IndicatorInline(admin.TabularInline):
    model = AJIndicator
    extra = 0


class FlagInline(admin.TabularInline):
    model = AJFlag
    extra = 0


@admin.register(AJCompany)
class AJCompanyAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "company_type", "sector", "data_date", "is_synthetic")
    list_filter = ("company_type", "is_synthetic")
    search_fields = ("code", "name", "stir", "ticker")
    inlines = [IndicatorInline, FlagInline]


@admin.register(AJScore)
class AJScoreAdmin(admin.ModelAdmin):
    list_display = ("company", "mode", "model_version", "score", "letter", "coverage", "rank_in_type")
    list_filter = ("mode", "model_version", "letter")
    search_fields = ("company__name",)
    readonly_fields = ("details",)
