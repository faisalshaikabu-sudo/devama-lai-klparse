"""Task 3: Payment Run with Exact Decimals

Aggregate delivered kilograms by grower and calculate payments at Rs 24.50/kg.
"""

import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

PRICE_PER_KG = Decimal("24.50")
PAISE = Decimal("0.01")


def payment_for(kilograms: Decimal) -> Decimal:
    """Return the payment for kilograms, rounded to paise, half up."""
    return (kilograms * PRICE_PER_KG).quantize(PAISE, rounding=ROUND_HALF_UP)


def read_deliveries(csv_path: Path) -> dict[str, Decimal]:
    """Read collection rows and sum kg for each grower_code."""
    totals: dict[str, Decimal] = defaultdict(Decimal)
    with csv_path.open(newline="", encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            totals[row["grower_code"]] += Decimal(row["kg"])
    return dict(sorted(totals.items()))


def write_payment_list(totals: dict[str, Decimal], output_path: Path) -> Decimal:
    grand_total = Decimal("0.00")
    with output_path.open("w", newline="", encoding="utf-8") as destination:
        writer = csv.writer(destination)
        writer.writerow(["grower_code", "kilograms", "payment_rupees"])
        for grower, kilograms in sorted(totals.items()):
            payment = payment_for(kilograms)
            grand_total += payment
            writer.writerow([grower, f"{kilograms:.2f}", f"{payment:.2f}"])
    return grand_total


def main() -> None:
    folder = Path(__file__).resolve().parent
    totals = read_deliveries(folder / "collections_2026-11-C2.csv")
    grand_total = write_payment_list(totals, folder / "payments_by_grower.csv")
    print(f"Growers: {len(totals)}")
    print(f"Total kilograms: {sum(totals.values(), Decimal('0.00')):.2f}")
    print(f"Total payment: Rs {grand_total:.2f}")


if __name__ == "__main__":
    main()
