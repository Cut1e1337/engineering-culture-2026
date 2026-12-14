"""Межові випадки розрахунку вартості.

Тести звертаються тільки до публічної `calculate_order_total`: приватні кроки
модуля можуть змінюватись, а мутанти курсу підміняють файл цілком.
"""

import pytest

from legacy.pricing import calculate_order_total

NO_DISCOUNT_CUSTOMER = "guest"


def order(price, quantity):
    return [{"price": price, "quantity": quantity}]


def test_nine_items_in_a_line_get_no_bulk_discount():
    assert calculate_order_total(order(10, 9), NO_DISCOUNT_CUSTOMER, None, "local") == 90


def test_ten_items_in_a_line_get_bulk_discount():
    assert calculate_order_total(order(10, 10), NO_DISCOUNT_CUSTOMER, None, "local") == 95


def test_regular_customer_at_exactly_500_gets_no_discount():
    assert calculate_order_total(order(250, 2), "regular", None, "local") == 500


def test_regular_customer_just_above_500_gets_five_percent():
    assert calculate_order_total(order(600, 1), "regular", None, "local") == 570


@pytest.mark.parametrize(
    ("customer", "expected"),
    [("regular", 990), ("vip", 935), ("staff", 880)],
)
def test_discount_above_thousand_depends_on_customer_type(customer, expected):
    assert calculate_order_total(order(1100, 1), customer, None, "local") == expected


def test_vip_at_exactly_thousand_gets_the_lower_discount():
    assert calculate_order_total(order(500, 2), "vip", None, "local") == 900


def test_staff_between_500_and_1000_gets_fifteen_percent():
    assert calculate_order_total(order(800, 1), "staff", None, "local") == 680


def test_welcome_promo_takes_five_percent():
    assert calculate_order_total(order(100, 1), NO_DISCOUNT_CUSTOMER, "WELCOME", "local") == 95


def test_spring_promo_takes_fifty_above_300():
    assert calculate_order_total(order(400, 1), NO_DISCOUNT_CUSTOMER, "SPRING", "local") == 350


def test_spring_promo_does_nothing_at_exactly_300():
    assert calculate_order_total(order(300, 1), NO_DISCOUNT_CUSTOMER, "SPRING", "local") == 300


@pytest.mark.parametrize(
    ("price", "region", "expected"),
    [
        (800, "national", 860),
        (801, "national", 801),
        (800, "international", 950),
        (801, "international", 901),
    ],
)
def test_delivery_threshold_is_strictly_above_800(price, region, expected):
    assert calculate_order_total(order(price, 1), NO_DISCOUNT_CUSTOMER, None, region) == expected


def test_lines_with_zero_or_negative_values_are_ignored():
    items = [
        {"price": 100, "quantity": 0},
        {"price": -50, "quantity": 3},
        {"price": 20, "quantity": -1},
        {"price": 40, "quantity": 1},
    ]

    assert calculate_order_total(items, NO_DISCOUNT_CUSTOMER, None, "local") == 40


def test_empty_order_costs_only_delivery():
    assert calculate_order_total([], NO_DISCOUNT_CUSTOMER, None, "national") == 60
