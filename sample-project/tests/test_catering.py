import json
from datetime import date, datetime

import pytest
from lokalebooking.catering import (
    CateringError,
    CateringService,
    format_kroner,
    order_deadline,
)

MENU = [
    {"id": "coffee", "name": "Coffee and tea", "price_ore": 2500},
    {"id": "lunch", "name": "Lunch", "price_ore": 9500},
]
BEFORE = datetime(2026, 12, 1, 10, 0)


@pytest.fixture
def catering(storage, service):
    storage.menu_file.write_text(json.dumps(MENU), encoding="utf-8")
    return CateringService(storage, service)


def test_deadline_is_noon_the_day_before():
    assert order_deadline(date(2026, 12, 9)) == datetime(2026, 12, 8, 12, 0)


def test_deadline_for_monday_is_friday():
    assert order_deadline(date(2026, 12, 7)) == datetime(2026, 12, 4, 12, 0)


def test_place_order(catering):
    order = catering.place_order(1, "coffee", 6, now=BEFORE)

    assert catering.orders_for(1) == [order]


def test_too_late(catering):
    with pytest.raises(CateringError, match="Too late"):
        catering.place_order(1, "coffee", 6, now=datetime(2026, 12, 8, 12, 1))


def test_cannot_order_for_more_than_the_attendees(catering):
    with pytest.raises(CateringError, match="for 6 people"):
        catering.place_order(1, "lunch", 7, now=BEFORE)


def test_unknown_item(catering):
    with pytest.raises(CateringError, match="Unknown menu item"):
        catering.place_order(1, "cake", 1, now=BEFORE)


def test_cancel_for_booking(catering):
    catering.place_order(1, "coffee", 6, now=BEFORE)
    catering.place_order(1, "lunch", 6, now=BEFORE)

    assert catering.cancel_for_booking(1) == 2
    assert catering.orders_for(1) == []


def test_invoice_per_department(catering, directory):
    catering.place_order(1, "lunch", 6, now=BEFORE)

    [line] = catering.invoice(2026, 12, directory)

    assert (line.department, line.quantity, line.amount_ore) == ("HR", 6, 57000)
    assert catering.invoice(2027, 1, directory) == []


def test_format_kroner():
    assert format_kroner(123450) == "1.234,50 kr."
