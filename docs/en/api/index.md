# API Reference

The RMC_UTIL API reference covers classes, functions, and methods for preparing RMC_POT inputs, running calculations, and analyzing results. The generated Python API provides signatures and docstrings; the accompanying reference pages explain usage and behavior.

```{toctree}
:maxdepth: 2

Generated Python API <generated/modules>

implementation_index

config
install
rmc_pot
rmc_pot_dat
dat_methods
rmc_pot_dat_fixed
rmc_pot_dat_free
rmc_pot_dat_fnc
rmc_pot_dat_top
rmc_pot_fit
rmc_pot_hst
rmc_pot_log
rmc_pot_ppcf
rmc_pot_snc
runners_run_rmc
util_zeolite
util_poscar2cfg
util_cfg2poscar
util_ensure_vasp5_format
util_find_next_log_index
util_resolve_plot_cfg_name
util_gromacs_top_to_rmc_top
```

## API Organization

For the `rmc.py` workflow, start with [DAT methods by task](dat_methods.md).
The script passes a [RmcPotDat](rmc_pot_dat.md) editor to `rmc_init.py`.
Select the format with `init()` before setting the conditions. For example,
the same call specifies target fractions for coordination numbers in either
format. The [side-by-side example](../guide/constraints.md) shows how the
centre type, neighbour range and target distribution appear in each DAT.

The generated Python API displays the source docstrings. The fixed-format
docstrings for `get_time_and_save()` and `get_exp_filename()` contain older
descriptions. In the [fixed format](rmc_pot_dat_fixed.md) described in the
RMC_POT v2023.1 manual, II.C, the save interval on line 9 is in **minutes**.
The first four values on line 10 count datasets. Each GR uses 6 lines, ND 9,
XRD 8 and EXAFS 10. [Free format](rmc_pot_dat_free.md) uses one `[ EXP ]`
section per dataset.

See [RmcPot](rmc_pot.md) for execution and input and output handling, and
[run_rmc()](runners_run_rmc.md) for iteration and archiving. For results,
see the [log](rmc_pot_log.md), [history](rmc_pot_hst.md),
[fit](rmc_pot_fit.md) and [partial pair correlations](rmc_pot_ppcf.md).
