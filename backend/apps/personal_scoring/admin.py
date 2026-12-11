from django.contrib import admin

from .models import PersonalAccessLog, PersonalDispute


@admin.register(PersonalAccessLog)
class PersonalAccessLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "subject_code", "action", "ip", "synthetic")
    list_filter = ("action", "synthetic")
    readonly_fields = [f.name for f in PersonalAccessLog._meta.fields]


@admin.register(PersonalDispute)
class PersonalDisputeAdmin(admin.ModelAdmin):
    list_display = ("created_at", "subject_code", "block", "status", "synthetic")
    list_filter = ("status", "block")
