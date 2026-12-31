# BirkhoffCycle

**Hardness of Cyclically Ordering Minimum Birkhoff Decompositions on Connected Subcubic Supports**

Uraz Yavanoğlu · [ORCID 0000-0001-8358-8150](https://orcid.org/0000-0001-8358-8150)

CPU experiments for cyclic ordering of minimum Birkhoff decompositions on connected supports of maximum degree three. Cost counts changed rows, including the return transition. All inputs are generated.

The accompanying manuscript was submitted to [Afyon Kocatepe Üniversitesi Fen ve Mühendislik Bilimleri Dergisi](https://dergipark.org.tr/tr/pub/akufemubid).

## What is being optimized?

A rational doubly stochastic matrix comes with its unique minimum-cardinality convex decomposition into permutation matrices, up to reordering. The task is to visit each supplied state once in a cycle. Two states cost one unit per row whose destination changes. The hardness claim concerns this ordering problem even when the positive bipartite support is connected with maximum degree three. Verifying the input promise is outside the claim.

[Minimum decomposition](https://doi.org/10.1016/j.laa.2016.02.023), [sparse switch scheduling](https://arxiv.org/abs/2011.02752) and [Hamming ordering](https://arxiv.org/abs/1207.2189) are related precedents. The reduction below enforces the simultaneous structural restrictions.

## CPU validation

| Question | Distinct units | Result |
| --- | ---: | --- |
| Exact threshold, all labeled graphs on 3–6 vertices | 33,864 | 10,307 Hamiltonian, zero disagreements |
| Exact construction, CP-SAT | 142 | Exclusion infeasible for distinguishing weights and an alternative found for equal weights on every graph |
| Approximation construction, CP-SAT | 92 | Exclusion infeasible at both one copy and k³ copies on every graph |
| Expanded construction, sampled graph and cycle pairs | 2,905 | All costs agree with the formula |

The solver checks all graphs at k = 3,4 for the approximation construction and ten sampled subcubic graphs each at k = 5,6. Each replicated instance is materialized and its distances compared with the compressed formula. The 184 solver decisions represent paired tests. We identify each labeled graph by its edge mask, so isomorphic graphs with different masks count separately. Some graphs appear in more than one experiment.

## Why the reductions work

Let k ≥ 3 and let A count source edges on the proposed cycle. The selector has L = s(k−1)+1 left rows, with L−1 private columns joining consecutive rows. Its transpose gives the other side. Bridge i joins left row si to right column si. State i takes that bridge and the two remaining path matchings are forced. Each singleton or pair block S is a two-by-two permutation, diagonal for i in S and swapped otherwise. In state zero rotate the destinations of row zero and the first row of every block as one cycle. This reroutes the first bridge through all blocks. Each block keeps at least three internal edges, the selector retains the other bridges and every modified endpoint has degree at most three. Thus the support is connected and subcubic.

Every perfect matching needs one exit from the left rows since all L−1 private columns must be covered. The k positive exits therefore force at least k states. At k states each exit labels one state and determines its weight. Use raw weights 10k³+(2k²+1)t+t² for t=1,…,k, normalized by their sum. They lie strictly above 10k³ and at most 13k³. Singleton and pair sums are separated from other cardinalities. For pairs, dividing the excess over 20k³ by 2k²+1 recovers the sum of indices and the remainder gives their sum of squares, hence the pair. Every rerouted link carries only the first weight. Each block's second-row diagonal mass identifies S uniquely. Its first row is then forced, as are both selector paths. This proves uniqueness for either spacing and every replication count.

Write q for the number of blocks before replication, D_i for incidence counts and m_ij for pair multiplicities. Selector cost is 1+2s|i−j| by counting shifted path assignments. Per copy the block cost is 2(D_i+D_j−2m_ij) off zero. For a transition touching zero it is q+D_0+D_j−2m_0j because every first row changes.

### Exact decision

Use spacing two, one copy and multiplicity (j−i+edge_ij)(1+[i=0]) for i<j, where edge_ij is the edge indicator. Pad singleton blocks to a common maximum incidence D. Summing over the cycle cancels the selector distances, leaving k+4D(k−1)+2q−4A. The threshold obtained at A=k is attained exactly for Hamiltonian graphs. This polynomial construction uses O(k³) rows.

### Approximation lower bound

For subcubic (1,2)-TSP, take the unit-cost edges as the source graph. The source cost is S=2k−A. Use spacing one, M=k³ copies and multiplicity (1+[i=0])edge_ij. Incidences are at most six at zero and four elsewhere. Pad to these targets with singletons, so q=4k+2−|E|−deg(0). This uses O(k⁴) rows. The selector sum R is positive and below 2k². The target cycle costs

    C = R + M[16(k−2)+2(q+10)−4A].

Since |E|≥A and A≤k, the bracket is at most 24k−8−6A ≤ 18S−8. Hence C≤18MS. Comparing any cycle to a source optimum, one lost adjacency costs 4M and the entire selector variation is below 2k². Every target optimum is therefore source optimal. For an integer loss S−S*≥1 we get C−C* ≥ (4M−2k²)(S−S*), also true for zero loss. Thus C≤(1+ε)C* implies

    S / S* ≤ 1 + 18ε/(4−2/k).

For a fixed ε<1/3024 the limit is strictly below 673/672. Choose a constant cutoff large enough that this holds uniformly above the cutoff and solve smaller inputs exactly. This contradicts [Karpinski and Schmied, Theorem 5.1](https://www.numdam.org/item/RO_2015__49_4_651_0.pdf) unless P=NP. This excludes factors strictly below 1+1/3024. The proof leaves open whether an approximation factor of exactly 1+1/3024 is achievable.

### Upper bound for supplied states

Row Hamming distance is a metric on distinct permutations. The [Christofides algorithm](https://doi.org/10.1007/s43069-021-00101-z) takes a minimum spanning tree costing at most OPT. Shortcut the optimum to the odd-degree vertices. Alternating edges split that cycle into two matchings, so a minimum perfect matching costs at most OPT/2. Add it to the tree and shortcut an Euler tour for a 3/2 guarantee. The implementation in audit.py uses NetworkX. It found the optimum on 18,834 of the 33,864 exact-construction graphs. The largest observed ratio was 1.016807 rounded to six decimals. The construction adds a large constant to every tour cost, which pushes the ratios toward one. We use these figures to check for regressions in the implementation.

## Data guide

All data live in `results/`. Graphs have vertices 0 through k−1. Bit j of mask selects edge j of Python's `itertools.combinations(range(k), 2)`. Tour sequences contain space-separated vertex IDs. Reverse order and rotation are identified in exhaustive tour counts.

| Producer | Files | Coverage |
| --- | --- | --- |
| challenge.py | hardness.csv | 144 draws, 142 distinct labeled graphs with 3–10 states. Each is tested twice with CP-SAT |
| audit.py | instances.csv, distinct.csv, threshold.csv | Deduplicated trials and exhaustive threshold and Christofides tests |
| uniqueness.py | uniqueness.csv | Explicit approximation states with one and k³ copies |
| degree.py | graphs.csv, degree.csv | 33,864 simple graphs, 1,978,568 tours, replication k² |
| expanded.py | sampled.csv, expanded.csv | 96 physically expanded cases, 4,800 draws, 2,905 graph and cycle pairs |
| transfer.py | subcubic.csv, transfer.csv | 12,908 graphs with maximum degree three, 733,496 tours, replication k³ |

The exact construction uses selector spacing two and no replication. The exclusion model fixes exit labels and excludes the supplied tuple. Forced means infeasibility with distinguishing weights. Uniform alternative means a different tuple was found and checked for equal weights. The CSV records outcomes, not solver proof traces. To reconstruct a case call `challenge.build(k, edges)` with a set of ordered pairs (i,j) with i less than j.

The other experiments use spacing one. The two graph tables report minimum cycle cost and maximum source edges traversed. Replication and padding differ between them. Corrections count graphs where some unreplicated optimum loses source adjacencies. The expanded cases materialize all repeated rows. The transfer experiment computes repeated distances from one copy. Its ratios normalize target optima by replication times source optimum, and losses by replication times excess source cost. A margin is blank when every tour has the same cost in the source problem. The code regenerates exhaustive tours from masks and stores aggregate statistics and per-graph optima.

## Reproduce on Linux or WSL2

Use CPython 3.12, Bash and GNU coreutils. Run from the repository root.

```bash
sha256sum -c SHA256SUMS
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r src/requirements.txt
python -m unittest discover -s tests -v
bash reproduce.sh
```

The replay runs in a temporary directory and compares every generated file byte for byte with the reference data. Keep assertions enabled. Standalone generators write into their current working directory. Run them in a scratch directory to preserve the reference files. No network access is needed after installing dependencies.

## License

Code uses the MIT license. Data and results use CC BY 4.0. See LICENSE and results/LICENSE.md. Release 1.1.0.
