"""Price only the approved wing hardware outside the general €20 limit."""
from decimal import Decimal

BASE_CAP = Decimal('20')
WING_CAP = Decimal('25')


def check_budget(rows):
    costs = {}
    for row in rows:
        sku = row['item'].split(' · ')[-1]
        if sku in costs:
            raise ValueError(f'Duplicate SKU {sku}')
        costs[sku] = int(row['qty']), Decimal(row['eur'])
    total = sum(qty * unit for qty, unit in costs.values())
    addon = Decimal('0')
    if '001693' in costs or '004171' in costs:
        for sku in ('001693', '004171', '002062'):
            if costs.get(sku, (0,))[0] != 2:
                raise ValueError('Expected two panels, two diodes and two switches')
            addon += costs[sku][1] * (1 if sku == '002062' else 2)
    if total - addon > BASE_CAP:
        raise ValueError('Base basket exceeds €20')
    if total > WING_CAP:
        raise ValueError('Micro-Sat with wings exceeds €25')
    return total, addon
