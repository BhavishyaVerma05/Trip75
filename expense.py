"""Expense tracking: splits, payments, balances, and settlement graph."""
import json
from budget import split_equal, split_percent, split_custom

def compute_balances(expenses: list, payments: list, members: list, names: dict) -> dict:
    """
    expenses: rows from db (id, split_type, split_data JSON, amount, paid_by)
    payments: rows (expense_id, user_id, amount)
    members:  list of user_ids; names: {user_id: username}
    Returns {user_id: balance} — positive = owes, negative = is owed.
    """
    if not members:
        return {}

    balances = {uid: 0.0 for uid in members}
    exp_map = {e["id"]: e for e in expenses}

    for e in expenses:
        shares = json.loads(e.get("split_data") or "{}")
        amt = float(e.get("amount", 0.0))
        stype = e.get("split_type", "equal")
        n = max(1, len(members))

        if stype == "equal":
            parts = split_equal(amt, n)
        elif stype == "percent":
            percents = [float(shares.get(str(uid), 100.0 / n)) for uid in members]
            parts = split_percent(amt, percents)
        else:  # custom
            sh_list = [float(shares.get(str(uid), 1.0)) for uid in members]
            parts = split_custom(amt, sh_list)

        for uid, part in zip(members, parts):
            balances[uid] += part

        payer_id = e.get("paid_by")
        if payer_id in balances:
            balances[payer_id] -= amt

    for p in payments:
        p_uid = p.get("user_id")
        p_amt = float(p.get("amount", 0.0))
        e_id = p.get("expense_id")
        
        # Debtor owes less
        if p_uid in balances:
            balances[p_uid] -= p_amt

        # Creditor (who originally paid for the expense) is owed less
        if e_id in exp_map:
            creditor_id = exp_map[e_id].get("paid_by")
            if creditor_id in balances:
                balances[creditor_id] += p_amt

    return {uid: round(b, 2) for uid, b in balances.items()}

def get_settlements(balances: dict, names: dict) -> list:
    """
    Minimizes transaction count for settling debts.
    Returns list of dicts: {'from': username, 'to': username, 'amount': float}.
    """
    debtors = []   # owes money (balance > 0)
    creditors = [] # is owed money (balance < 0)

    for uid, bal in balances.items():
        if bal > 0.01:
            debtors.append({"uid": uid, "amt": bal})
        elif bal < -0.01:
            creditors.append({"uid": uid, "amt": -bal})

    debtors.sort(key=lambda x: x["amt"], reverse=True)
    creditors.sort(key=lambda x: x["amt"], reverse=True)

    settlements = []
    i, j = 0, 0
    while i < len(debtors) and j < len(creditors):
        d = debtors[i]
        c = creditors[j]
        settle_amt = min(d["amt"], c["amt"])

        if settle_amt > 0.01:
            settlements.append({
                "from": names.get(d["uid"], f"User {d['uid']}"),
                "to": names.get(c["uid"], f"User {c['uid']}"),
                "amount": round(settle_amt, 2),
            })

        d["amt"] -= settle_amt
        c["amt"] -= settle_amt

        if d["amt"] <= 0.01:
            i += 1
        if c["amt"] <= 0.01:
            j += 1

    return settlements
