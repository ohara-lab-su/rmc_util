# Editing RMC_POT input files

`RmcPotDat` provides a common Python interface for fixed-format and free-format `.dat` files.

## Edit DAT files directly

These excerpts show one XRD dataset. In a fixed DAT, set the counts on line 10 and edit the experimental records immediately below it. Lines 11 through 18 in this layout give the file, point range, constant subtraction, sigma, renormalization, and constant, linear, and quadratic background terms.

```text
0 0 1 0  ! GR, ND, XRD, EXAFS dataset counts
sample.xsq
1 588
1.0
0.05
.false.
.true.
.false.
.false.
```

In a free-format `#003` DAT, set atom types and other general parameters in `[ GENERAL ]` and add an `[ EXP ]` section.

```text
[ EXP ]
TYPE = XRD
DATAFILE = sample.xsq
POINT-RANGE = 1 588
SIGMA = 0.05
```

Use `set_exp_filename("sample.xsq")`, `set_exp_range(1, 588)`, and `set_sigma_factor(0.05)` for the corresponding Python settings. For distance FNC, use switch 3 and `sample.fnc` in fixed format, `FNC-TYPE = MOVE-IN` in free format, or `set_fnc_switch(3)` in Python. For topology, use fixed switch 4, free-format `[ BPOT ]`, or `set_fnc_switch(4)`. [Input specification](../reference/rmcpot_input_explained.md)

Free-format angle, coordination and SNC constraints use `[ COS ]`, `[ COORD ]`, and `[ SNC ]`, with `set_angle_constraint()`, `set_coord_constraint()`, and `set_qn_constraint()` in Python. For classical potentials, use free-format `[ NBPOT ]` and `set_lj_potential()` or `set_pair_potential()`. [Structural constraints](constraints.md) · [Potentials](../potentials.md)

## Edit an existing DAT with Python

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(cfg_name="sample", auto_write=False)
rmc_dat.init()
rmc_dat.set_density(0.0665715652)
rmc_dat.set_cutoffs([2.40, 1.25, 2.10])
rmc_dat.set_maximum_moves([0.01, 0.01])
rmc_dat.write()
```

Opening a DAT preserves its format and values. Call setters for the settings you want to change. Passing a conflicting format to `init()` raises an error. For a new fixed-format input, use `init(use_free_format=False, prefer_existing=False)`. Config supplies defaults for new files.

The format-specific implementations are organized in `rmc_pot_dat_fixed` and `rmc_pot_dat_free`, but ordinary input editing should use the common `RmcPotDat` interface. FNC and topology settings are handled by the corresponding support modules. Free-format sections such as coordination and SNC constraints require the free-format functionality; they are not interchangeable with fixed-format text records.

For complete parameter examples, including different atom-type counts and structural constraints, see [Calculation parameters](configure.md) and [Structural constraints](constraints.md). The [API reference](../api/rmc_pot_dat.md) documents the Python interface, while the [RMC_POT input reference](../reference/rmcpot_input_explained.md) describes the file specification.

For direct fixed- and free-format edits and Python setup for a non-periodic sphere, see the {ref}`non-periodic input guide <noper>`.
