"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Тести в
`tests/legacy/` фіксують його поведінку, і після рефакторингу вони не
змінювались.

Розрахунок іде в чотири кроки: сума рядків з оптовою знижкою, знижка за типом
клієнта, промокод, доставка. Кожен крок це окрема функція, а всі числа названі
константами нижче.
"""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

# Пороги суми, від яких діє знижка клієнта. Порівняння строге: рівно 1000
# потрапляє в нижчий поріг.
HIGH_TOTAL = 1000
MEDIUM_TOTAL = 500

# Тип клієнта: (знижка понад HIGH_TOTAL, знижка понад MEDIUM_TOTAL).
CUSTOMER_DISCOUNTS = {
    "regular": (0.1, 0.05),
    "vip": (0.15, 0.1),
    "staff": (0.2, 0.15),
}

WELCOME_DISCOUNT = 0.05
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT = 50

FREE_DELIVERY_TOTAL = 800
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY = 150
INTERNATIONAL_DELIVERY_REDUCED = 100


def _discounted(amount, rate):
    return amount - amount * rate


def _items_subtotal(items):
    subtotal = 0
    for item in items:
        if item["quantity"] <= 0 or item["price"] <= 0:
            continue
        line = item["price"] * item["quantity"]
        if item["quantity"] >= BULK_QUANTITY:
            line = _discounted(line, BULK_DISCOUNT)
        subtotal = subtotal + line
    return subtotal


def _apply_customer_discount(total, customer_type):
    rates = CUSTOMER_DISCOUNTS.get(customer_type)
    if rates is None:
        return total
    high_rate, medium_rate = rates
    if total > HIGH_TOTAL:
        return _discounted(total, high_rate)
    if total > MEDIUM_TOTAL:
        return _discounted(total, medium_rate)
    return total


def _apply_promo_code(total, promo_code):
    if promo_code == "WELCOME":
        return _discounted(total, WELCOME_DISCOUNT)
    if promo_code == "SPRING" and total > SPRING_MIN_TOTAL:
        return total - SPRING_DISCOUNT
    return total


def _delivery_cost(total, region):
    if region == "local":
        return 0
    if region == "national":
        return 0 if total > FREE_DELIVERY_TOTAL else NATIONAL_DELIVERY
    if total > FREE_DELIVERY_TOTAL:
        return INTERNATIONAL_DELIVERY_REDUCED
    return INTERNATIONAL_DELIVERY


def calculate_order_total(items, customer_type, promo_code, region):
    total = _items_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total = total + _delivery_cost(total, region)
    return round(max(total, 0), 2)
