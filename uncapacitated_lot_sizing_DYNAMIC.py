"""Solve the uncapacitated lot-sizing problem in 42114 Exam 2022, Q1.1-1.2.

Enter the number of periods, then one array per prompt. For the exam example:

    Number of periods: 4
    Demand d:          [4, 2, 1, 5]
    Unit cost p:       [2, 3, 3, 2]
    Setup cost f:      [12, 10, 22, 10]
    Holding cost h:    [1, 1, 1]

Inputs must be nonnegative. Holding cost h[t] is charged
per unit left in stock at the end of period t. Supply n-1 values, or n values as
in the exam: the final value has no effect because final stock is zero. For a
single period, the holding cost array may be empty (press Enter).

The model has zero initial and final stock, no backlogging, and no production
capacity limit. A setup cost is paid in each period with positive production.
H(k) is the minimum cost of meeting demand through period k and ending it with
zero stock, with H(0) = 0. For each k, the program tries producing the demand
from t through k in a single batch in period t, adding its cost to H(t-1).
If demand in k is zero, it also considers carrying forward H(k-1).

The program prints every candidate cost, H(k), and one optimal production
and end-of-period inventory plan. All arithmetic is exact. Whole numbers print
as integers and other values as fractions. Python 3 standard library only.
"""

from fractions import Fraction


def read_period_count():
    while True:
        try:
            count = int(input("Number of periods: "))
            if count > 0:
                return count
        except ValueError:
            pass
        print("Enter a positive integer.")


def read_array(prompt, *allowed_lengths):
    expected = " or ".join(str(length) for length in allowed_lengths)
    while True:
        raw = input(f"{prompt} ({expected} values): ").strip()
        if raw.startswith("[") and raw.endswith("]"):
            raw = raw[1:-1]
        try:
            values = [Fraction(item) for item in raw.replace(",", " ").split()]
        except (ValueError, ZeroDivisionError):
            print("Enter numbers separated by commas or spaces.")
            continue
        if len(values) in allowed_lengths and all(value >= 0 for value in values):
            return values
        print(f"Enter {expected} nonnegative values.")


def solve_lot_sizing(demand, unit_cost, setup_cost, holding_cost):
    n = len(demand)
    best_cost = [Fraction(0)]
    last_batch_start = []

    print("\nH(0) = 0")
    for k in range(n):
        print(f"\nPeriod {k + 1}")
        minimum = None
        chosen_start = None
        if demand[k] == 0:
            minimum = best_cost[k]
            print(f"  No new demand: H({k}) = {minimum}")

        quantity = Fraction(0)
        storage = Fraction(0)
        for t in range(k, -1, -1):
            if t < k:
                # All demand already counted must cross the end of period t+1.
                storage += holding_cost[t] * quantity
            quantity += demand[t]
            if quantity == 0:
                continue

            production_cost = unit_cost[t] * quantity
            candidate = best_cost[t] + setup_cost[t] + production_cost + storage
            print(
                f"  Batch in {t + 1} for periods {t + 1}..{k + 1}: "
                f"H({t}) + setup + production + holding = "
                f"{best_cost[t]} + {setup_cost[t]} + {production_cost} + "
                f"{storage} = {candidate}"
            )
            if minimum is None or candidate < minimum:
                minimum = candidate
                chosen_start = t

        best_cost.append(minimum)
        last_batch_start.append(chosen_start)
        print(f"  H({k + 1}) = {minimum}")

    production = [Fraction(0)] * n
    k = n - 1
    while k >= 0:
        t = last_batch_start[k]
        if t is None:
            k -= 1
        else:
            production[t] = sum(demand[t : k + 1])
            k = t - 1

    return best_cost[-1], production


def main():
    n = read_period_count()
    demand = read_array("Demand d", n)
    unit_cost = read_array("Unit production cost p", n)
    setup_cost = read_array("Setup cost f", n)
    holding_cost = read_array("End-of-period holding cost h", n - 1, n)

    minimum_cost, production = solve_lot_sizing(demand, unit_cost, setup_cost, holding_cost)

    print(f"\nMinimum total cost: {minimum_cost}")
    print("Period | Demand | Production | Ending stock")
    stock = Fraction(0)
    for t, (required, produced) in enumerate(zip(demand, production), start=1):
        stock += produced - required
        print(f"{t} | {required} | {produced} | {stock}")


if __name__ == "__main__":
    main()
