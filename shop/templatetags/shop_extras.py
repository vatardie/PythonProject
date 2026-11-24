from django import template

register = template.Library()


@register.filter
def num(value):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return value
    return f"{number:,}".replace(",", "\u00a0")


@register.filter
def rub(value):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return value
    formatted = f"{number:,}".replace(",", "\u00a0")
    return f"{formatted}\u00a0₽"


@register.filter
def items_word(value):
    try:
        number = abs(int(value))
    except (TypeError, ValueError):
        return "товаров"
    if number % 10 == 1 and number % 100 != 11:
        return "товар"
    if 2 <= number % 10 <= 4 and not 12 <= number % 100 <= 14:
        return "товара"
    return "товаров"


@register.simple_tag(takes_context=True)
def query_transform(context, **kwargs):
    query = context["request"].GET.copy()
    for key, value in kwargs.items():
        query[key] = value
    return query.urlencode()
