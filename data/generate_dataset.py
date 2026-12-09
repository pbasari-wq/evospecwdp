#!/usr/bin/env python3
"""EvoSpecWDP preview dataset generator (EvoSpec-Synth model).

Produces WDP instances for spectrum combinatorial auctions:
  items   = (licence category x service area), each with an integer capacity (blocks)
  bidders = each submits several XOR package bids (at most one wins)
  bid     = integer price + package {item: blocks}
Reference values are computed with an exact MIP (scipy/HiGHS).

Usage: gen_dataset.py OUTDIR
"""
import json, sys, os, csv, time, random
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

AREAS = ['NL', 'NS & PE', 'NB', 'E. QC', 'S. QC', 'E. ON', 'N. QC', 'S. ON', 'N. ON', 'MB', 'SK', 'AB', 'BC', 'North']
AREA_POP = [0.5, 0.9, 0.7, 2.0, 3.5, 2.5, 0.6, 5.0, 0.9, 1.3, 1.1, 3.6, 4.6, 0.1]  # relative weights, illustrative
CATS = ['A', 'BC', 'DE', 'C1C2']
CAT_VAL = [1.0, 1.3, 0.8, 1.1]

# tier: (name, n_areas, n_cats, n_bidders, bids_per_bidder, instances, time_limit)
TIERS = [
    ('S', 5, 2, 6, 20, 8, 60),
    ('M', 9, 3, 24, 90, 8, 120),
    ('L', 14, 4, 45, 160, 8, 240),
]


def make_instance(tier, idx, seed):
    name, na, nc, nb, bpb, _, _ = tier
    rng = random.Random(seed)
    areas = list(range(na)) if na == 14 else sorted(rng.sample(range(14), na))
    cats = list(range(nc)) if nc == 4 else sorted(rng.sample(range(4), nc))
    items, item_id = [], {}
    cap_by_cat = {c: rng.choice([1, 2, 2, 3]) for c in cats}
    for c in cats:
        for a in areas:
            item_id[(c, a)] = len(items)
            items.append({'id': len(items), 'category': CATS[c], 'area': AREAS[a], 'capacity': cap_by_cat[c]})
    bids, seen = [], set()
    for b in range(nb):
        kind = rng.choices(['national', 'regional', 'local'], [0.2, 0.5, 0.3])[0]
        scale = rng.lognormvariate(0, 0.35)
        if kind == 'national':
            lo, hi = 0, na
        elif kind == 'regional':
            w = max(2, rng.randint(na // 3, (2 * na) // 3))
            lo = rng.randint(0, na - w); hi = lo + w
        else:
            w = max(1, rng.randint(1, max(1, na // 4)))
            lo = rng.randint(0, na - w); hi = lo + w
        foot = list(range(lo, hi))
        made, tries = 0, 0
        while made < bpb and tries < bpb * 20:
            tries += 1
            span = rng.randint(1, len(foot))
            s0 = rng.randint(0, len(foot) - span)
            sel_areas = foot[s0:s0 + span]
            sel_cats = [c for c in cats if rng.random() < (0.5 if kind != 'national' else 0.7)] or [rng.choice(cats)]
            pkg, value = {}, 0.0
            for c in sel_cats:
                for ai in sel_areas:
                    a = areas[ai]
                    k = rng.randint(1, min(2, cap_by_cat[c]))
                    pkg[item_id[(c, a)]] = k
                    base = AREA_POP[a] * CAT_VAL[c]
                    # diminishing returns on a second block (substitutes)
                    value += base * (1 + 0.6 * (k - 1))
            # complementarity: contiguous coverage and holding several categories in the same area
            synergy = 1 + 0.08 * (len(sel_areas) - 1) + 0.10 * (len(sel_cats) - 1)
            value *= synergy * scale * rng.uniform(0.85, 1.15)
            price = max(1, int(round(value * 100 * rng.uniform(0.80, 1.0))))
            key = (b, tuple(sorted(pkg.items())))
            if key in seen:
                continue
            seen.add(key)
            bids.append({'id': len(bids), 'bidder': b, 'price': price,
                         'package': [[i, k] for i, k in sorted(pkg.items())]})
            made += 1
    return {
        'name': f'{name}{idx:02d}', 'format': 'evospecwdp-instance-1', 'seed': seed,
        'n_items': len(items), 'n_bidders': nb, 'n_bids': len(bids),
        'items': items, 'bids': bids,
    }


def solve(inst, time_limit):
    items, bids, nb = inst['items'], inst['bids'], inst['n_bidders']
    n = len(bids)
    A = lil_matrix((len(items) + nb, n))
    ub = np.zeros(len(items) + nb)
    for m, it in enumerate(items):
        ub[m] = it['capacity']
    for b in range(nb):
        ub[len(items) + b] = 1
    for j, bd in enumerate(bids):
        for i, k in bd['package']:
            A[i, j] = k
        A[len(items) + bd['bidder'], j] = 1
    c = -np.array([bd['price'] for bd in bids], dtype=float)
    t0 = time.time()
    res = milp(c, constraints=LinearConstraint(A.tocsr(), -np.inf, ub), integrality=np.ones(n),
               bounds=Bounds(0, 1), options={'time_limit': time_limit, 'mip_rel_gap': 0.0})
    el = time.time() - t0
    if res.x is None:
        raise RuntimeError('no solution ' + inst['name'])
    x = np.round(res.x).astype(int)
    val = int(sum(bd['price'] for bd, xi in zip(bids, x) if xi))
    optimal = res.status == 0
    bound = int(round(-res.mip_dual_bound)) if getattr(res, 'mip_dual_bound', None) is not None else None
    winners = [bd['id'] for bd, xi in zip(bids, x) if xi]
    return val, optimal, bound, el, winners


def main():
    out = sys.argv[1]
    os.makedirs(os.path.join(out, 'instances'), exist_ok=True)
    rows = []
    for ti, tier in enumerate(TIERS):
        for k in range(1, tier[5] + 1):
            inst = make_instance(tier, k, seed=20270201 + ti * 1000 + k)
            val, opt, bound, el, winners = solve(inst, tier[6])
            if not opt and bound is not None and val >= bound:
                opt = True
            inst['reference'] = None  # keep reference in reference.csv only
            del inst['reference']
            path = os.path.join(out, 'instances', inst['name'] + '.json')
            with open(path, 'w') as f:
                json.dump(inst, f, separators=(',', ':'))
            rows.append([inst['name'], inst['n_items'], inst['n_bidders'], inst['n_bids'], val,
                         'optimal' if opt else 'best_known', bound if bound is not None else '', round(el, 2)])
            print(rows[-1], flush=True)
    with open(os.path.join(out, 'reference.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['instance', 'items', 'bidders', 'bids', 'reference_value', 'status', 'upper_bound', 'solve_seconds'])
        w.writerows(rows)


if __name__ == '__main__':
    main()
