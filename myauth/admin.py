from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("pk", "full_name", "email", "avatar")
    list_display_links = ("pk", "full_name")
    ordering = ("user__username", "pk")
    search_fields = (
        "user__username",
        "first_name",
        "last_name",
        "middle_name",
        "user__email",
    )

    fieldsets = [
        (None, {
            "fields": ("user", "first_name", "last_name", "middle_name", "avatar")
        }),
    ]

    def full_name(self, obj: Profile) -> str:
        """Отображает ФИО в формате 'Фамилия Имя Отчество'"""
        parts = [obj.last_name, obj.first_name, obj.middle_name]
        return " ".join(filter(None, parts))

    full_name.short_description = "ФИО"

    def email(self, obj: Profile) -> str:
        """Отображает email пользователя"""
        return obj.user.email

    email.short_description = "Email"
