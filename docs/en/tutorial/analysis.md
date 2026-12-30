# Analyzing calculation results

RMC_UTIL provides separate readers for different RMC_POT output files. File availability and readability, successful termination, agreement with experimental data, and satisfaction of structural constraints must be assessed separately.

| Class | File | Analysis |
| --- | --- | --- |
| `RmcPotLog` | Log | Calculation blocks, generated/attempted/accepted moves, χ², Rw, and termination status |
| `RmcPotHst` | `.hst` | χ² history, move acceptance rate, and stagnation-based convergence detection |
| `RmcPotFit` | `.fit` | Calculated and experimental profiles and scattering functions |
| `RmcPotPpcf` | `.ppcf` | Radial grid and partial pair-correlation functions for atom-type pairs |
| `RmcPotSnc` | `.snc` | Per-central-atom coordination numbers and Qn distributions for Second Neighbour Constraints |

## Did the fit improve from one run to the next?

Check both `aaa.log` files from the [continuation example](workflow.md)
for normal termination and verify that both HST files contain records.
Run this code in `ao40`. For the displacement comparison, run it in the
parent directory of the two calculations and set `folders` to
`("move_001", "move_002")`.

```python
from rmc_util import RmcPotHst

folders = ("log0_rmc", "log1_rmc")
for folder in folders:
    hst = RmcPotHst(hst_name=f"{folder}/aaa.hst")
    print(folder)
    print("tried", hst.get_tried(-1))
    print("chi2/data_point", hst.get_chi2_tot(0), hst.get_chi2_tot(-1))
    print("accepted/tried", hst.get_accepted_per_tried(-1))
```

For each run this prints the final recorded trial count, the first and last
χ² per data point and the final recorded acceptance rate. Compare χ² for
the same point range and weights. If χ² changes little during the second run
but the same peak still differs in `aaa.fit`, inspect residuals around that Q
and check distances and coordination environments using `aaa.ppcf`.
Also check Rw in the log.

## Locate the onset of stagnation

This example checks the working `aaa.hst` for three consecutive comparisons
below both thresholds. The automatic run loop uses two consecutive comparisons.

```python
from rmc_util import RmcPotHst

hst = RmcPotHst(cfg_name="aaa")
loop = hst.detect_convergence(
    rel_tol=1.0e-2,
    acc_tol=1.0e-3,
    min_consecutive=3,
)
print(loop)
```

For this example the result is `-1` for fewer than four records, `None` for
sufficient records with no qualifying interval, or the zero-based starting
index of the first qualifying interval. The relative improvement is the
previous χ² minus the current χ², divided by the previous χ². Comparisons
with a nonpositive previous value are skipped. An increase in χ² also counts
as an improvement below 1%. Stagnation alone cannot establish structural validity.

## Inspecting Qn distributions with SNC

Supply the `.snc` file path to the reader. `get_qn_counts()` returns a dictionary of central-atom counts by Qn for the selected constraint block. If multiple blocks record identical coordination numbers for the same central atoms, `get_common_qn_counts()` can return their common distribution. It raises `ValueError` when those records differ.

```python
from rmc_util.rmc_pot_snc import RmcPotSnc

snc = RmcPotSnc("sample.snc")
qn_counts = snc.get_qn_counts(constraint_index=0)
```

The physical interpretation of Qn depends on the network and the definition of the constraint. Interpret each distribution with reference to the central-atom and second-neighbor selections of its constraint block.

See the [API reference](../api/index.md) for class methods and the [RMC_POT output-file reference](../reference/rmcpot_output_explained.md) for file formats.
