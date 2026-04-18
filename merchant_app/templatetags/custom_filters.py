from django import template
import os

register = template.Library()

@register.filter
def zip_formset(formset, object_list):
    return zip(formset, object_list)


@register.filter(name='multiply')
def multiply(value, arg):
    return value * arg

@register.filter
def filename(value):
    return os.path.basename(value.name)

@register.filter
def money(value):
    return f"{value:,.2f}"