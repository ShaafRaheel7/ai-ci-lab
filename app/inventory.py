def add_stock(stock, item, qty):
    """Add qty units of item to the stock dictionary."""
    if qty <= 0:
        raise ValueError("Quantity must be positive")
    stock[item] = stock.get(item, 0) + qty
    return stock


def remove_stock(stock, item, qty):
    """Remove qty units of item; fail if we hold fewer than qty."""
    if qty <= 0:
        raise ValueError("Quantity must be positive")
    if qty > stock.get(item, 0):
        raise ValueError(f"Not enough stock for {item}")
    stock[item] -= qty
    return stock


def low_stock(stock, threshold):
    """Return the items whose quantity is below threshold, sorted by name."""
    return sorted(item for item, qty in stock.items() if qty < threshold)
