from decimal import Decimal
from functools import cache

from .models import Expense, ExpenseShare, Settlement


def calculate_balances(trip):
    balances = {}

    for member in trip.members.all():
        balances[member.id] = {
            "member": member.id,
            "username": member.user.username,
            "paid": Decimal("0.00"),
            "share": Decimal("0.00"),
            "balance": Decimal("0.00"),
        }

    expenses = Expense.objects.filter(trip=trip)

    for expense in expenses:
        balances[expense.paid_by_id]["paid"] += expense.amount

    shares = ExpenseShare.objects.filter(expense__trip=trip)

    for share in shares:
        balances[share.member_id]["share"] += share.amount

    for member in balances.values():
        member["balance"] = member["paid"] - member["share"]
    
    settlements = Settlement.objects.filter(trip=trip)

    for settlement in settlements:
        balances[settlement.from_member_id]["balance"] += settlement.amount
        balances[settlement.to_member_id]["balance"] -= settlement.amount
        
    return list(balances.values())

def calculate_transfers(balances):
    members = [item["member"] for item in balances]
    amounts = tuple(item["balance"] for item in balances)

    if sum(amounts) != 0:
        raise ValueError("Balances must sum to zero.")

    @cache
    def find_transfers(values):
        debtors = [
            i for i, value in enumerate(values) if value < 0
        ]

        creditors = [
            i for i, value in enumerate(values) if value > 0
        ]

        if not debtors:
            return ()

        best = None
        minimum = max(len(debtors), len(creditors))

        for debtor in debtors:
            for creditor in creditors:
                amount = min(
                    -values[debtor], values[creditor]
                )

                remaining = list(values)
                remaining[debtor] += amount
                remaining[creditor] -= amount

                transfers = (
                    (debtor, creditor, amount),
                ) + find_transfers(tuple(remaining))

                if best is None or len(transfers) < len(best):
                    best = transfers

                if len(best) == minimum:
                    return best

        return best

    return [
        {
            "from_member": members[debtor],
            "to_member": members[creditor],
            "amount": amount,
        }
        for debtor, creditor, amount in find_transfers(amounts)
    ]