from django import template
from django.urls import translate_url

register = template.Library()


@register.simple_tag
def change_lang_url(request, language_code):
    """
    Retorna a URL atual traduzida para outro idioma.
    Ex: /pt-br/sobre/ -> /en/about/
    """
    return translate_url(request.get_full_path(), language_code)