# EvoSpecWDP

**Evolutionary Winner Determination for Spectrum Auctions**
A proposed competition at [GECCO 2027](https://gecco-2027.sigevo.org/), Kraków, Poland, 12–16 July 2027.

> Status: proposal under review. GECCO 2027 announces accepted competitions on 8 January 2027. Details below may change.

## The problem

An auction offers licences: frequency blocks in service areas. Bidders submit package bids, and at most one bid per bidder can win. The task is to choose the winning bids that maximise total revenue without allocating more blocks than exist. Regulators solve this winner determination problem (WDP) after the supplementary round of a combinatorial clock auction.

## Dataset

One shared dataset for all participants:

| Set | Source | Instances |
|---|---|---|
| Real | Bids published by ISED Canada for its combinatorial clock auctions (700 MHz 2014; 2500 MHz 2015 and 600 MHz 2019 once confirmed) | 1 to 3 |
| Synthetic | Spectrum Auction Test Suite (SATS), Multi-Region Value Model | 20 to 27 |

The dataset, a Python evaluator, a starter kit and baseline algorithms will be released here when the competition opens.

## Evaluation

- Same machine for all entries: one CPU core, 60 seconds per run, 10 runs per instance.
- Score per run: gap to the reference value; infeasible allocations score zero revenue.
- Final ranking: mean rank over all instances, by median gap.
- Entries must include runnable code and a nature-inspired search component.

## Timeline

| Date | Milestone |
|---|---|
| 8 Jan 2027 | GECCO 2027 announces accepted competitions |
| 1 Feb 2027 | Dataset, evaluator and starter kit released |
| 15 Jun 2027 | Final entries with code |
| 12–16 Jul 2027 | Results presented at GECCO 2027 |

## Organizing team

- Dr. Ayi Purbasari (main contact), Universitas Pasundan, Indonesia: pbasari@unpas.ac.id
- Dr. Arief Zulianto, Universitas Langlangbuana, Indonesia: madzul@unla.ac.id
- Rifqi Muhammad Fikri, M.Sc., Telkom University, Indonesia: rifqmff@telkomuniversity.ac.id
- Wanda Gusdya Purnama, Universitas Pasundan, Indonesia: wanda.gusdya@unpas.ac.id
