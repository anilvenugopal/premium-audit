"""Money rounding shared by the rule modules and the common helpers. It has no other dependency."""
from decimal import Decimal as D, ROUND_HALF_UP

def m(x):
    """An amount to the cent, rounding half up."""
    return D(str(x)).quantize(D('0.01'), rounding=ROUND_HALF_UP)
