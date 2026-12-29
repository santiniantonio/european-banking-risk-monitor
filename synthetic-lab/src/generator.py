"""Independent, unit-consistent teaching ledger. No file or database reader."""
from random import Random

SEED = 43821
SIZE = 100
ZONES = ('Amber', 'Cobalt', 'Jade', 'Violet')
CONTEXTS = [('actual', 0), ('restated', 0)] + [
    (s, t) for s in ('baseline', 'adverse') for t in (1, 2, 3)
]


def generate() -> dict:
    """Return original toy balance and scenario rows from a single local stream."""
    rng = Random(SEED)
    balances, paths = [], []
    for i in range(1, SIZE + 1):
        key = f'SIM-{i:03}'
        size = 70 if i == 1 else round(400 * 1.029**i + rng.uniform(0, 7), 6)
        ratio = .53 if i == 1 else rng.uniform(.085, .255)
        capital = round(size * ratio, 6)
        tier1 = round(capital * (1 + rng.uniform(.01, .16)), 6)
        exposure = round(size * rng.uniform(1.6, 4.2), 6)
        loans = round(exposure * rng.uniform(.32, .68), 6)
        impaired = round(loans * rng.uniform(.001, .085), 6)
        scope = 'loans'
        if i == 2:
            impaired = 0.0
        elif i in (4, 17, 38, 53, 89):
            impaired = None
        elif i in (10, 59, 93):
            scope, loans, impaired = 'outside', None, None
        elif i == 31:
            loans = impaired = 0.0
        balances.append(dict(row=f'B-{i:03}', key=key, name=f'Demo Bank {i:03}',
                             zone=ZONES[(i - 1) % 4], source='TOY-B', year=0,
                             basis='book', unit='MU', scope=scope, cet=capital, trea=size,
                             tier1=tier1, exposure=exposure, gross=loans, npl=impaired))
        c0 = capital * rng.uniform(.97, 1.06)
        t0 = size * rng.uniform(.93, 1.04)
        base_g = rng.uniform(.015, .07)
        hit = rng.uniform(-.011, .075)
        inflation = rng.uniform(-.015, .066)
        if i % 13 == 0:
            hit, inflation = -.023, .004
        for j, (context, year) in enumerate(CONTEXTS):
            if context == 'actual':
                c, t = capital * (1.07 if i == 42 else 1), size
            elif context == 'baseline':
                c, t = c0 * (1 + base_g)**year, t0 * 1.011**year
            else:
                c, t = c0 * (1 - hit)**year, t0 * (1 + inflation)**year
            paths.append(dict(row=f'S-{i:03}-{j}', key=key, source='TOY-S', unit='MU',
                              basis='book' if j == 0 else 'scenario', context=context,
                              year=year, cet=round(c, 6), trea=round(t, 6)))
    return dict(seed=SEED, version='toy-v1', balances=balances, paths=paths)
