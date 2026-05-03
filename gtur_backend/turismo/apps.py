from django.apps import AppConfig


class TurismoConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "turismo"

    icon = "fa-solid fa-map-location-dot"
    divider_title = "Gestão"
    priority = 10
    hide = False