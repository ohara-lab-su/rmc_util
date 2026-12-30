# Manual by Task

To compare measured and calculated S(Q), start with the [first run](../tutorial/first_run.md).
Use the results to [choose between changing settings and continuing the search](workflow.md).
If you already have output files, go to [result analysis](../tutorial/analysis.md).

RMC_UTIL is a Python library for preparing inputs, launching RMC_POT and reading
and analyzing its results. Obtain the RMC_POT engine separately. For background
and specifications, see [input files](input.md), [output files](output.md) and
[RMC and RMC_POT](overview.md). Use the table below to integrate the library
into your own program.

## Mapping Tasks to Modules

| Task | Main modules | Documentation and API |
| --- | --- | --- |
| Place editable scripts | `install` | [Installation API](../api/install.md), [README-Based Manual](readme_manual.md) |
| Run RMC_POT | `RmcPot`, `runners.run_rmc` | [Planning a run](workflow.md), [RmcPot](../api/rmc_pot.md), [Python example and API](../api/runners_run_rmc.md) |
| Read and write `.dat` files | `RmcPotDat`, `RmcPotDatFixed`, `RmcPotDatFree` | [Common API](../api/rmc_pot_dat.md), [Fixed Format](../api/rmc_pot_dat_fixed.md), [Free Format](../api/rmc_pot_dat_free.md) |
| Manipulate FNC constraints | `RmcPotDatFnc` | [FNC API](../api/rmc_pot_dat_fnc.md), [Structural Constraints](constraints.md) |
| Manipulate topology files | `RmcPotDatTop` | [Topology API](../api/rmc_pot_dat_top.md), [Input Files](input.md) |
| Manipulate SNC constraints | `RmcPotSnc` | [SNC API](../api/rmc_pot_snc.md), [Structural Constraints](constraints.md) |
| Read execution logs | `RmcPotLog` | [Log API](../api/rmc_pot_log.md), [Output Files](output.md) |
| Read history files | `RmcPotHst` | [History API](../api/rmc_pot_hst.md), [Output Files](output.md) |
| Read fitting results | `RmcPotFit` | [Fit API](../api/rmc_pot_fit.md), [Output Files](output.md) |
| Read partial pair correlation functions | `RmcPotPpcf` | [PPCF API](../api/rmc_pot_ppcf.md), [Output Files](output.md) |
| Convert atomic configuration formats | `util.cif2vasp`, `util.cfg2poscar`, `util.poscar2cfg` | [CIF→VASP](../api/util_cfg2poscar.md#cif2vasp), [CFG→POSCAR](../api/util_cfg2poscar.md), [POSCAR→CFG](../api/util_poscar2cfg.md) |

## Preparing Inputs

For a fit, supply the atomic configuration `*.cfg` and experimental data.
The launcher can generate the calculation parameters `*.dat` from `rmc_init.py`.
In RMC_POT, the order of atom types in `*.cfg` determines the order of partial correlations; it must therefore agree with the partial-specific cutoffs and scattering coefficients in `*.dat`. Fixed-format and free-format `.dat` files have different syntax. In particular, free-format `#002` and `#003` use different default handling of X-ray scattering coefficients, so changing only the first line does not make them equivalent.

FNC is relevant when molecular connectivity must be preserved, while `*.top` is relevant to topology-based interactions. These input files serve different purposes; structural constraints must not be conflated with potentials. See [RMC_POT Input Files Explained](../reference/rmcpot_input_explained.md) and [Structural Constraints](constraints.md) for their formats.

## Running a Calculation

For the [first run](../tutorial/first_run.md), supply the initial zeolite
configuration and X-ray data, run `python rmc.py` and compare the measured
and calculated S(Q). The [worked examples](../tutorial/workflow.md) show how
to compare maximum displacements from the same initial structure and how to
continue from a final configuration. Experimental residuals and the chosen
structural constraints enter the evaluation of trial moves. After the run,
[analyze the results](../tutorial/analysis.md) to evaluate the fit and structure.

## Examining Results

After a run, use logs, history, fitting results, and partial pair correlation functions for different purposes. Logs help inspect execution status and objective values; history records changes during iterations; fitting results allow comparison of calculated and experimental data; and PPCFs support analysis of local structure by atom-type pair. Agreement with experimental data alone does not guarantee a unique structure, so interpret it together with distance, coordination, and bond-angle constraints. See [RMC_POT Output Files Explained](../reference/rmcpot_output_explained.md) for output formats.

## Distinguishing Distribution Names and Execution Environments

`rmc-util` is the distribution package name, while `rmc_util` is the Python import name. Editable scripts placed in a working directory by `rmc_util install` are distinct from the implementation in the installed package. Updating the package does not automatically update scripts already placed in the working directory. See the [README-Based Manual](readme_manual.md) for operational procedures and the [Implementation-Based API Index](../api/implementation_index.md) for the available methods.

*References: RMC_POT user guide 2023.1, I.A, I.K–I.Q, II.C–II.I. Feature names follow the existing RMC_UTIL API documentation.*
