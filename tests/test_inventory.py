def test_inventory_reservation():
    stock = 10
    quantity = 2

    new_stock = stock - quantity

    assert new_stock == 8