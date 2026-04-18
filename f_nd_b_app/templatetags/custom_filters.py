from django import template
import os
register = template.Library()

@register.filter
def custom_round_to_decimals(value, decimals=4):
    """Rounds a number to the specified decimal places."""
    try:
        return round(float(value), int(decimals))
    except (ValueError, TypeError):
        return value  # Return the original value if conversion fails
    

@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)

@register.filter
def sum_attr(queryset, attr):
    return sum(getattr(obj, attr, 0) or 0 for obj in queryset)

@register.filter
def dict_key(d, key):
    return d.get(key, '')

@register.filter
def filename(value):
    return os.path.basename(value.name)

@register.filter
def money(value):
    return f"{value:,.2f}"

@register.filter
def get_item(dictionary, key):
    """Safely get a value from a dictionary using a dynamic key"""
    if isinstance(dictionary, dict):
        return dictionary.get(key, '')
    return ''

@register.filter(name='multiply')
def multiply(value, arg):
    return value * arg

@register.filter
def dict_key(d, key):
    return d.get(key, '')