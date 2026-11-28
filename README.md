# Repairability and r-Localness of Closed Knight's Tours

This repository contains the source code, computational certificates, verification scripts, and experimental data accompanying a study of the repairability and locality of closed knight's tours after two vertex deletions.

The experiments use randomized Warnsdorff's heuristic with backtracking to generate tours and integer linear programming with subtour elimination to compute repairs. The number of removed surviving tour edges is minimized first, and the locality radius is then minimized among minimum-cost repairs.

## Repository structure

| Directory | Contents |
| --- | --- |
| `src/` | C++ implementation of tour generation and repair optimization |
| `certificates/` | Computational certificates for Lemma 1, the main theorem, and the counterexample |
| `verifier/` | Independent Python verification scripts |
| `data/` | Generated tours, deletion pair classifications, experimental parameters, and summary statistics |

## Requirements

- A GNU-compatible C++17 compiler (the source uses `bits/stdc++.h`).
- Gurobi Optimizer 13.0.2 and a valid Gurobi license for repair optimization.
- Python 3.8 or later for verification (standard library only).

Gurobi is not required for tour generation alone or for running the verifiers.

## Reproducing the experiments

### Tour generation only

From the repository root, compile and run:

```bash
g++ -std=c++17 -O2 -DGENERATION_ONLY src/research.cpp -o research_generate
./research_generate 3862263958 100 6 14 1 generate
```

### Tour generation and repair optimization

Compile `src/research.cpp` with the Gurobi C++ API, using libraries compatible with your compiler and operating system. For example, on Linux with `GUROBI_HOME` configured:

```bash
g++ -std=c++17 -O2 src/research.cpp -I"$GUROBI_HOME/include" -L"$GUROBI_HOME/lib" -lgurobi_c++ -lgurobi130 -o research
```

Run the full experiment:

```bash
./research 3862263958 100 6 14 1 repair
```

On Windows, use your corresponding Gurobi build configuration and executable name. See the [Gurobi build documentation](https://support.gurobi.com/hc/en-us/articles/360032925011-How-do-I-build-C-C-projects-on-Windows).

The arguments specify the random seed, target number of unique tours per board, minimum and maximum board sizes, solver thread count, and execution mode. Results are written to a new run directory under `data/`.

The original experiment used GCC 16.1.0 on Windows, Gurobi 13.0.2, and one solver thread. See [`data/run_info.txt`](data/run_info.txt) and [`data/gurobi.prm`](data/gurobi.prm) for the recorded configuration. Different C++ library or solver versions may affect reproducibility of the exact generated tours or repair witnesses.

## Experimental data

The experiments cover 500 distinct tours on boards of sizes 6 × 6, 8 × 8, 10 × 10, 12 × 12, and 14 × 14, with 100 tours per size and 3,700,200 tour-deletion pair cases in total.

The lightweight experimental files are included in [`data/`](data/). The complete dataset, including all individual repair records, is archived separately on Zenodo:

**DOI:** [10.5281/zenodo.24621048](https://doi.org/10.5281/zenodo.24621048)

To verify the full dataset, download `experimental_data.zip`, extract it into the repository root, and run:

```bash
python verifier/Verifier.py data/run_1795778531166_seed_3862263958
```

The verifier checks tour validity and uniqueness, repair witnesses, preliminary Hamiltonicity conditions, repair costs, locality radii, and the consistency of recorded statistics. Recorded solver bounds and statuses are not independently certified proofs of optimality or general infeasibility.

## Verifying the computational certificates

Run the following commands from the repository root:

```bash
python verifier/verify_lemma_1.py
python verifier/verify_main_theorem.py
python verifier/verify_5_2.py
```

These scripts verify the computational certificates for Lemma 1 and the main theorem, and the counterexample to the former Conjecture 5.2, respectively. The certificate files must remain in the `certificates/` directory.

## Citation

To cite the implementation, use [`CITATION.cff`](CITATION.cff) or the **Cite this repository** option on GitHub. Cite the experimental dataset separately using its Zenodo DOI. Please also cite the accompanying research paper when available.

## License

The source code and verification scripts are licensed under the [MIT License](LICENSE). The experimental data is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
