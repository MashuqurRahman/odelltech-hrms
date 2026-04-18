from django import template
import calendar
import os
register = template.Library()



register=template.Library()
@register.filter
def dict_iterable(dict,key):
    # print(dict,key)
    return dict[key]
@register.filter
def lookup(lt,key):
    # print(key)
    return lt[key][1]
@register.filter
def addtion(count,value):
    return count+value

@register.filter
def subtract(value1, value2):
    return value1 - value2

@register.filter
def abs_value(value):
    return abs(value)
@register.filter
def month_name(month_number):
    return calendar.month_name[int(month_number)]

@register.filter
def get_item(dictionary, key):
    """Returns the value of a dictionary for a given key."""
    return dictionary.get(key, None)


@register.filter
def filename(value):
    return os.path.basename(value.name)


@register.filter
def money(value):
    return f"{value:,.2f}"
