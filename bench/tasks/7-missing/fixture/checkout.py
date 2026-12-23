from config import FLAT_SHIPPING, FREE_SHIPPING_THRESHOLD


def shipping(subtotal):
    if FREE_SHIPPING_THRESHOLD is not None and subtotal >= FREE_SHIPPING_THRESHOLD:
        return 0.0
    return FLAT_SHIPPING
