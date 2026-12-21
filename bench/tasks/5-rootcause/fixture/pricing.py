from cache import memoize


@memoize
def price(amount, discount=0.0, tax=0.0):
    return amount * (1 - discount) * (1 + tax)
