# Closed Knight’s Tours After Two-Square Deletions

Which two squares can be removed from a rectangular chessboard while leaving a closed knight’s tour? On a board of even area with both dimensions at least six, such a tour exists if and only if the deleted squares have opposite colors and neither is a knight-neighbor of a surviving corner.

This repository contains the computational certificates used in the proof. A second study starts with a particular tour and asks how many of its surviving edges must change and how far those changes reach. The code and experimental data for that study are included here.

## Verify the characterization

From the repository root, run the following command with Python 3. The verifier uses only the standard library.

```bash
python verifiers/verify_knight_certificates.py
```

The proof reduces the problem to finitely many boards. For each symmetry class of admissible deletion pairs in that range, the verifier reads a stored tour or constructs one by joining tours on smaller boards. It checks that the tour visits every surviving square exactly once, that every step is a knight move, and that the last square is a knight move from the first.

| Certificate | Stored tours | Finite range checked |
| --- | --- | --- |
| [Even_by_Even.txt](Certificates/Even_by_Even.txt) | 9 intact-board tours and 4,526 damaged-board tours | 119,709 symmetry classes covering 547,236 admissible pairs on 45 board shapes |
| [Even_by_Odd.txt](Certificates/Even_by_Odd.txt) | 18 intact-board tours, 18 strip cycles, and 17,485 damaged-board tours | 553,962 symmetry classes covering 2,180,082 admissible pairs on 108 board shapes |

To see one tour, pass the height, width, and two deleted square IDs. For example, this prints a closed tour on an 8 × 8 board after deleting squares 0 and 1.

```bash
python verifiers/verify_knight_certificates.py --tour 8 8 0 1
```

Squares are numbered from zero using `row * width + column`, starting at the top left. A damaged-board record has the form `height width deleted1 deleted2 | tour`. The tour closes from its last entry to its first. In the mixed-parity file, damaged-board records list the even dimension first. Transposing the board gives the other orientation.

## Repair cost and locality

The experiments use 100 distinct closed tours on each of the 6 × 6, 8 × 8, 10 × 10, 12 × 12, and 14 × 14 boards. Every pair of squares was tested for each tour, giving **3,700,200 tour–deletion cases**. For each repairable case, the solver first minimizes the number of surviving tour edges removed. Among repairs attaining that minimum, it minimizes the maximum knight-graph distance from a changed-edge endpoint to the deleted pair.

The repository includes the original tours, deletion-pair classifications, summary statistics, and solver settings. The complete dataset, including individual repair records, is archived on Zenodo. [Experimental files](data/) · [Zenodo dataset](https://doi.org/10.5281/zenodo.24621048)

To check the archived run, extract `experimental_data.zip` into the repository root and run the following command.

```bash
python verifiers/verify_experiments.py data/run_1795778531166_seed_3862263958
```

This script checks the recorded cycles, costs, locality radii, and summary counts. Optimality and infeasibility statuses in the experimental dataset are reported by Gurobi.

A separate 10 × 10 example has a unique minimum-cost repair with cost 2 and locality radius 6. Its verifier enumerates all candidate repairs of cost at most 2. [Counterexample](Certificates/counterexample.json) · [Verification script](verifiers/verify_5_2.py)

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
