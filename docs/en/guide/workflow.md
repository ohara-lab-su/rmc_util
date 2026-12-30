# Planning an RMC calculation

This example uses X-ray scattering data to refine an atomic configuration of a zeolite.
Start by choosing the configuration you want to use and the results you want to compare.

| Goal | Starting files | What to do and what to inspect |
| --- | --- | --- |
| See where the model differs from the experiment | Initial `aaa.cfg` and experimental `SQ_AO40.txt` | Generate `aaa.dat` during the [first run](../tutorial/first_run.md) and overlay the measured and calculated profiles from `aaa.fit`. |
| Compare settings starting from the same structure | Original CFG and the same experimental data | Run [two calculations](../tutorial/workflow.md) in separate directories. Check both DAT files before comparing the results. |
| Continue from the previous final configuration | Final `aaa.cfg` and the `aaa.dat` to reuse | [Continue the calculation](../tutorial/workflow.md), keep each run separately and compare [χ² and acceptance rates](../tutorial/analysis.md). |
| Repeat until the search stalls | A fit that records χ² and acceptance rates | Select [automatic repetition](../tutorial/workflow.md) and inspect the fit and local structure when it stops. |

## Choose the settings in the working directory

Run `rmc_util install` to place the scripts. Set the calculation name, experimental
filename and RMC_POT executable in `config.yml`. Set the density, minimum pair
distances and run time in `rmc_init.py`. Use `rmc.py` to choose whether to repeat
the calculation and where to keep results.

With the supplied settings, `python rmc.py` generates a fixed-format DAT, checks
the inputs and FNC consistency with the cutoffs, and starts RMC_POT. Supply the
initial CFG in advance. See [input files](input.md) for FNC and TOP files required
by your constraints or potential.

## Decide which files to keep

- **Before the calculation** Keep the original CFG, experimental data, settings
  and scripts. The working CFG changes during the calculation and supplies the
  configuration for the next run.
- **During the calculation** The save interval in the DAT controls how often
  RMC_POT writes intermediate results. A 15-minute run with a one-minute interval
  still counts as one run for archiving.
- **After each run** Output stays in the working directory. To compare runs,
  enable a separate copy in `rmc.py` before the first launch.
  The [worked examples](../tutorial/workflow.md) also cover interrupted runs
  and checks to make before continuing.

When alternating RMC and VASP, `rmc_dft` manages shared numbering, the restart
stage, selection of numbered initialization scripts and the transfer of CFG
coordinates to POSCAR. See [coupled calculations](integrations.md).
