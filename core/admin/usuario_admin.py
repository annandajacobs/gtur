from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from core.models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Extras", {
            "fields": ("telefone", "foto"),
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Extras", {
            "fields": ("telefone", "foto"),
        }),
    )

    list_display = ("username", "email", "first_name", "last_name", "is_staff")