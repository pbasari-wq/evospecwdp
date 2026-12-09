#!/usr/bin/env python3
"""EvoSpecWDP preview evaluator.

Checks a solution against an instance and reports revenue and gap to the reference.

  python evaluator.py instances/S01.json solution.json [reference.csv]

solution.json: {"instance": "S01", "winning_bids": [3, 17, 42]}   (bid ids)
An infeasible solution scores revenue 0 (gap = 1.0).
"""
import json, sys, csv


def evaluate(inst, winning):
    ids = list(winning)
    if len(set(ids)) != len(ids):
        return 0, 'duplicate bid id'
    by_id = {b['id']: b for b in inst['bids']}
    used = [0] * inst['n_items']
    bidders = set()
    total = 0
    for i in ids:
        b = by_id.get(i)
        if b is None:
            return 0, f'unknown bid id {i}'
        if b['bidder'] in bidders:
            return 0, f"bidder {b['bidder']} wins more than one bid"
        bidders.add(b['bidder'])
        for item, k in b['package']:
            used[item] += k
        total += b['price']
    for m, it in enumerate(inst['items']):
        if used[m] > it['capacity']:
            return 0, f"item {m} oversold ({used[m]} > {it['capacity']})"
    return total, 'feasible'


def main():
    inst = json.load(open(sys.argv[1]))
    sol = json.load(open(sys.argv[2]))
    revenue, msg = evaluate(inst, sol['winning_bids'])
    print(f"instance {inst['name']}: {msg}, revenue {revenue}")
    if len(sys.argv) > 3:
        for row in csv.DictReader(open(sys.argv[3])):
            if row['instance'] == inst['name']:
                ref = int(row['reference_value'])
                print(f"reference {ref}, gap {(ref - revenue) / ref:.4%}")


if __name__ == '__main__':
    main()
