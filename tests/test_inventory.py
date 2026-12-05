import pytest
from app.inventory import add_stock, low_stock, remove_stock


@pytest.mark.core
def test_add_stock_new_item():
    stock = {}
    add_stock(stock, "pen", 5)
    assert stock == {"pen": 5}


@pytest.mark.core
def test_add_stock_existing_item():
    stock = {"pen": 5}
    add_stock(stock, "pen", 3)
    assert stock["pen"] == 8


@pytest.mark.core
def test_remove_stock_reduces_quantity():
    stock = {"pen": 5}
    remove_stock(stock, "pen", 2)
    assert stock["pen"] == 3


def test_remove_stock_too_much_raises():
    stock = {"pen": 2}
    with pytest.raises(ValueError):
        remove_stock(stock, "pen", 5)


def test_remove_stock_unknown_item_raises():
    with pytest.raises(ValueError):
        remove_stock({}, "pen", 1)


def test_low_stock_lists_items_below_threshold():
    stock = {"pen": 2, "book": 10, "bag": 4}
    assert low_stock(stock, 5) == ["bag", "pen"]


def test_low_stock_empty_when_all_above():
    assert low_stock({"pen": 10}, 5) == []
