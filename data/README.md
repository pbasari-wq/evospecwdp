# EvoSpecWDP preview dataset, v0.1

24 winner determination problem (WDP) instances for spectrum combinatorial auctions, in three sizes.
This is a **preview** release so you can start building and testing before the competition opens on
1 February 2027. The ranking dataset will use the same file format.

| Tier | Instances | Items | Bidders | Bids per instance |
|------|-----------|-------|---------|-------------------|
| S    | S01 to S08 | 10   | 6       | about 90 to 120   |
| M    | M01 to M08 | 27   | 24      | about 1,500 to 2,000 |
| L    | L01 to L08 | 56   | 45      | about 6,000 to 7,000 |

## Where the instances come from

The instances are **synthetic**, produced by the EvoSpec-Synth generator (a simplified regional value model,
not the SATS software and not real ISED Canada bids). Items are licence category x service area, using the
category and area names of Canada's 700 MHz auction for flavour. Bidders are national, regional or local; their
package prices include complementarity (contiguous areas, several categories in one area) and diminishing returns
on a second block of the same item, with a price shading of 0 to 20 percent. All prices and capacities are
integers.

## Instance format (JSON)

```json
{
  "name": "S01", "format": "evospecwdp-instance-1", "seed": 20270202,
  "n_items": 10, "n_bidders": 6, "n_bids": 90,
  "items": [{"id": 0, "category": "BC", "area": "NS & PE", "capacity": 2}, ...],
  "bids":  [{"id": 0, "bidder": 3, "price": 412, "package": [[0, 1], [5, 1]]}, ...]
}
```

- `capacity` is the number of blocks of that item that exist (c_m in the formulation).
- A bid asks for `[item id, blocks]` pairs (a_jm) at one `price` (p_j).
- Bids with the same `bidder` are XOR bids: at most one of them can win.

A solution is feasible when, for every item, the winning bids request at most `capacity` blocks in total, and no
bidder has more than one winning bid. Revenue is the sum of the winning prices.

## Reference values

`reference.csv` lists the best known revenue for every instance. All 24 are proven optimal with an exact MIP solver
(HiGHS), so `status` is `optimal` throughout. Gap = (reference - revenue) / reference.

## Evaluator

```
python evaluator.py instances/S01.json solution.json reference.csv
```

with `solution.json` like `{"instance": "S01", "winning_bids": [3, 17, 42]}`. An infeasible solution scores
revenue 0.

## Files

- `instances/` the 24 instance files
- `reference.csv` reference values
- `evaluator.py` feasibility check, revenue and gap
- `DATA-README.md` this file

Organizer: Dr. Ayi Purbasari, Universitas Pasundan, pbasari@unpas.ac.id
