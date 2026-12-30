"""Pure, bounded quantity search. The database layer supplies eligible candidates."""

from .pricing import cost

LIMIT = 12000


def distribute(demand, choices, forced=None, amount=None, used=None):
    best = []
    best_quantity = 0
    visited = 0
    exhausted = False
    used = set(used or ())
    if forced:
        choices = sorted(choices, key=lambda x: x["listing"] != forced)

    # Try rotation order first. A smaller share can unlock the next kitchen's minimum.
    def visit(i, left, lines, providers):
        nonlocal best, best_quantity, visited, exhausted
        visited += 1
        if visited > LIMIT:
            exhausted = True
            return
        if demand - left > best_quantity:
            best = lines
            best_quantity = demand - left
        if (
            left
            and sum(
                c["available"] for c in choices[i:120] if c["provider"] not in providers
            )
            + demand
            - left
            <= best_quantity
            and len(choices) <= 120
        ):
            return
        if not left or i == len(choices) or i >= 120:
            if left and i >= 120 and i < len(choices):
                exhausted = True
            return
        c = choices[i]
        mandated = forced and not lines
        if mandated and c["listing"] != forced:
            return
        if c["provider"] not in providers:
            step = c["increment"]
            cap = min(c["available"], left)
            for q in (
                [amount]
                if mandated
                else range(cap - cap % step, c["minimum"] - 1, -step)
            ):
                if (
                    q > cap
                    or q < c["minimum"]
                    or q % step
                    or (not c["split"] and q != demand)
                ):
                    if not c["split"]:
                        break
                    continue
                line = c | {
                    "quantity": q,
                    "subtotal": cost(c, q),
                    "units": c["guests"] if c["exclusive"] else q * c["occupancy"],
                }
                if mandated:
                    line["reason"] = "override"
                visit(i + 1, left - q, lines + [line], providers | {c["provider"]})
                if best_quantity == demand or exhausted:
                    return
                if (
                    not mandated
                    and len(choices) <= 120
                    and demand
                    - left
                    + q
                    - step
                    + sum(
                        other["available"]
                        for other in choices[i + 1 :]
                        if other["provider"] not in providers
                        and other["provider"] != c["provider"]
                    )
                    <= best_quantity
                ):
                    break
        visit(i + 1, left, lines, providers)

    visit(0, demand, [], used)
    return best, demand - best_quantity, exhausted
