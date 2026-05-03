from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from core.models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    model = Usuario

    list_display = [
        "id",
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "is_active",
    ]

    list_display_links = [
        "id",
        "email",
    ]

    list_filter = [
        "is_staff",
        "is_active",
        "is_superuser",
    ]

    search_fields = [
        "email",
        "first_name",
        "last_name",
    ]

    ordering = [
        "email",
    ]

    readonly_fields = [
        "last_login",
        "date_joined",
    ]

    fieldsets = (
        (None, {
            "fields": ("email", "password")
        }),
        ("Informações pessoais", {
            "fields": ("first_name", "last_name", "telefone", "foto")
        }),
        ("Permissões", {
            "fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")
        }),
        ("Datas importantes", {
            "fields": ("last_login", "date_joined")
        }),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "password1", "password2"),
        }),
    )

    filter_horizontal = (
        "groups",
        "user_permissions",
    )