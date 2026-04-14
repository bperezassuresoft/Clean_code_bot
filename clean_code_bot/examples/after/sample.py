"""Cleaned example output for sample.py"""

def add_numbers(a: float, b: float) -> float:
    """Return the sum of two numbers with a clear function name and types.

    Args:
        a: first operand
        b: second operand

    Returns:
        The sum of a and b.
    """
    return a + b


class Data:
    """Simple data holder with a single responsibility."""

    def __init__(self, value):
        self._value = value

    def get(self):
        """Return the stored value."""
        return self._value
