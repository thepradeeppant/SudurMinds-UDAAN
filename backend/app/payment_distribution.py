from flask import abort


def distribute(amount, weights):
    """Largest remainder, with a stable share ID breaking ties."""
    total = sum(weights.values())
    if (
        not weights
        or type(amount) != int
        or amount <= 0
        or amount > total
        or min(weights.values()) < 0
    ):
        abort(409)
    result = {k: amount * v // total for k, v in weights.items()}
    for key in sorted(weights, key=lambda k: (-(amount * weights[k] % total), k))[
        : amount - sum(result.values())
    ]:
        result[key] += 1
    return {k: v for k, v in result.items() if v}
