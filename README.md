# Closed Knight’s Tours After Two-Square Deletions

A closed knight’s tour visits every square of a board exactly once and returns to its starting square by a knight move. If two squares are deleted, can the knight still complete a closed tour on the remaining board? If it can, how much of a particular original tour can be preserved?

The first question depends only on the board and the deleted pair. To answer the second, we fix an original tour and measure which of its edges change. This repository contains the certificates for the existence theorem and the code and data for the repair experiments.

## Which deletion pairs leave a closed tour?

Let $h,w\geq 6$, with $hw$ even. After two squares are deleted, the remaining $h\times w$ knight graph has a Hamiltonian cycle if and only if both conditions hold.

1. **The deleted squares have opposite colors.** Every knight move changes color. A closed tour therefore uses as many black squares as white squares. Deleting two of the same color leaves unequal color classes.
2. **Neither deleted square is a knight-neighbor of a surviving corner.** A corner has exactly two knight-neighbors. If the corner survives, a tour must use both incident edges to enter and leave it. Deleting either neighbor leaves the corner with degree at most one.

The original paper, *Repairability and r-Localness of Closed Knight’s Tours After Two-Square Deletions*, proves sufficiency for even-by-even boards. The subsequent extension establishes the same characterization when exactly one dimension is odd.

The proof partitions a board into smaller rectangles. A *clean cut* keeps the corners created by the partition and their knight-neighbors intact. When both deletions lie on one side, a tour of the damaged rectangle can be joined to a tour of the intact rectangle by exchanging two edges across the cut. When the deletions lie on opposite sides, the proof uses temporary deletions to balance the colors in each rectangle and restores those squares when joining the tours. The mixed-parity extension also uses a six-column strip for cuts of odd length.

On an even-by-even board, the number of deletion pairs that leave a closed tour is

$$
\frac{h^2w^2-16hw+96}{4}.
$$

For example, on an $8\times8$ board there are 2,016 ways to delete two squares. Exactly 792 leave a closed tour. The computation found a tour for every one of those pairs.

### Verify the certificates

Run the following command from the repository root with Python 3. The verifier uses only the standard library.

```bash
python verifiers/verify_knight_certificates.py
```

| Certificate | Tours stored explicitly | Finite base cases covered |
| --- | --- | --- |
| [Even_by_Even.txt](Certificates/Even_by_Even.txt) | 9 intact-board tours and 4,526 damaged-board tours | 547,236 admissible pairs on 45 board shapes, in 119,709 symmetry classes |
| [Even_by_Odd.txt](Certificates/Even_by_Odd.txt) | 18 intact-board tours, 18 strip cycles, and 17,485 damaged-board tours | 2,180,082 admissible pairs on 108 board shapes, in 553,962 symmetry classes |

For each symmetry class, the verifier reads a stored tour or constructs one from smaller tours. It checks that the cycle visits every surviving square exactly once, that each consecutive pair is a legal knight move, and that the last square is a knight-neighbor of the first.

To print a tour for the $8\times8$ board with squares $(0,0)$ and $(1,0)$ deleted, run the following command.

```bash
python verifiers/verify_knight_certificates.py --tour 8 8 0 1
```

The arguments are the height, width, and two deleted square IDs. Squares are numbered from zero by `row * width + column`, starting in the top-left corner. Each damaged-board record is written as `height width deleted1 deleted2 | tour`, with the closing move implicit.

## How much of the original tour can be preserved?

Let $T$ be the original tour, $D$ the two deleted squares, and $E_T(D)$ the edges of $T$ whose endpoints both survive. A repair $C$ is a closed tour on the remaining board.

**Repair cost** counts how many surviving edges of $T$ must be removed to obtain $C$.

$$
\operatorname{cost}_T(D,C)=|E_T(D)\setminus E(C)|.
$$

A repair can have cost zero even when it adds new edges. For example, if the deleted squares were consecutive **in the tour**, the surviving edges form one path. A zero-cost repair exists exactly when its two endpoints are a knight move apart. If the deleted squares were nonconsecutive, two paths remain. A zero-cost repair exists exactly when two knight moves can pair their endpoints across the paths to form a single cycle.

**Locality radius** measures how far the changes reach. Take every surviving square incident to an added or removed edge. For each such square, count the fewest knight moves to either deletion in the **original** knight graph. The largest of these distances is the locality radius. Every zero-cost repair has radius at most one, because only the exposed endpoints of the surviving paths acquire new edges.

### Experiments and counterexample

The experiments used randomized Warnsdorff tour generation with backtracking, retaining 100 distinct tours up to symmetry for each of five board sizes. Testing every deletion pair on each tour gave 3,700,200 tour–deletion cases. For each repairable case, the integer program minimized the repair cost first and then the locality radius among repairs of that minimum cost.

| Board | All deletion pairs | Pairs leaving a tour | Mean minimum cost | Largest minimum locality radius at minimum cost |
| --- | ---: | ---: | ---: | ---: |
| 6 × 6 | 630 | 204 | 2.59230 | 3 |
| 8 × 8 | 2,016 | 792 | 2.55331 | 4 |
| 10 × 10 | 4,950 | 2,124 | 2.92278 | 5 |
| 12 × 12 | 10,296 | 4,632 | 3.37103 | 5 |
| 14 × 14 | 19,110 | 8,844 | 3.87438 | 6 |

The pair counts are per board. The means and radii are taken over repairable tour–deletion cases, since different starting tours can require different repairs for the same deleted pair. [Experimental summaries](data/summary.csv) · [Radius distributions](data/radius_counts.csv)

In the sample, the smallest radius attainable at minimum cost was always at most $n/2$. Example 5.2 of the paper gives a separate $10\times10$ tour where this bound fails. Deleting $(0,0)$ and $(1,0)$ leaves exactly one minimum-cost repair. It removes two surviving tour edges, and one changed edge touches $(8,9)$, six knight moves from the nearer deletion. Thus the minimum cost is 2 and the radius is $6>10/2$. The example was found by Samir Erkinov. [Counterexample certificate](Certificates/counterexample.json) · [Exhaustive verifier](verifiers/verify_5_2.py)

### Experimental data and reproduction

The repository includes the generated tours, deletion-pair classifications, solver settings, and summary tables. The Zenodo archive also contains the individual repair records. [Repository data](data/) · [Full dataset on Zenodo](https://doi.org/10.5281/zenodo.24621048)

To check the archived run, extract `experimental_data.zip` into the repository root and run the following command.

```bash
python verifiers/verify_experiments.py data/run_1795778531166_seed_3862263958
```

The script checks the recorded repair witnesses, their costs and radii, and the summary counts. The experimental optimality and infeasibility statuses come from Gurobi.

### Reproduce the experiments

To generate the tours, compile the C++17 program with a GNU-compatible compiler and run it with the original seed.

```bash
g++ -std=c++17 -O2 -DGENERATION_ONLY src/research.cpp -o research_generate
./research_generate 3862263958 100 6 14 1 generate
```

To reproduce the repair optimization, use Gurobi 13.0.2 with a valid license. On Linux, with `GUROBI_HOME` set to the installation directory, build and run the solver as follows.

```bash
g++ -std=c++17 -O2 src/research.cpp -I"$GUROBI_HOME/include" -L"$GUROBI_HOME/lib" -lgurobi_c++ -lgurobi130 -o research
./research 3862263958 100 6 14 1 repair
```

The arguments are the random seed, target number of distinct tours per board, smallest and largest board sizes, solver thread count, and mode. Each run creates a new directory under `data/`. The original run used GCC 16.1.0 on Windows and one Gurobi thread. [Run configuration](data/run_info.txt) · [Solver parameters](data/gurobi.prm)

## Citation and license

Use the repository citation metadata to cite the software. Cite the archived experimental data separately by DOI. [CITATION.cff](CITATION.cff) · [10.5281/zenodo.24621048](https://doi.org/10.5281/zenodo.24621048)

The source code and verifiers use the MIT License. The experimental data use CC BY 4.0. [MIT License](LICENSE) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
