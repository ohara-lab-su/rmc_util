# Editing RMC_POT input files

Use `RmcPotDat` from a script. The selected editor handles record order and
counts in fixed format or sections and keys in free format. The SiO₂ example
below relates the values in each DAT to the corresponding Python calls.

The [worked cases](dat_cases.md) show format selection and the Python
settings that correspond to existing DAT inputs.

## Edit DAT files directly

This example uses periodic SiO₂ and one XRD dataset. Place `sample.cfg`, `sample.xsq`, and either of the following versions of `sample.dat` in the working directory, then run `rmcp.exe sample`. The CFG type order is Si, O. After its count and title, the experimental file contains `Q, S(Q), c11, c12, c22`. This DAT uses points 1 through 588 and subtracts 1 from column 2 to compare S(Q)−1. Set the density, distances, and point range for your sample.

### Fixed format

The four counts on physical line 10 give GR, ND, XRD and EXAFS datasets. The next eight lines are the XRD block, followed by the constraint counts. This layout is for the standard build without extra fixed-format records. Include the thread count at the end.

```text
SiO2 XRD
0.0665715652 ! Number density [atoms / Å^3]
2.40 1.25 2.10 ! Cutoffs Si-Si, Si-O, O-O [Å]
0.01 0.01 ! Maximum moves Si, O [Å]
0.025 ! Radial bin width [Å]
.false. ! MOVEOUT
0 ! Configurations to collect
5000 ! Progress interval [moves]
15 1 ! Run time and save interval [min]
0 0 1 0 ! GR, ND, XRD, EXAFS counts
sample.xsq
1 588 ! First and last data points
1.0 ! Constant to subtract
0.05 ! Sigma
.false. ! Amplitude renormalization
.true. ! Constant background
.false. ! Linear background
.false. ! Quadratic background
0 ! COS constraints
0 ! COORD constraints
0 ! AVCOORD constraints
0 ! Nonbonded potential off
0 ! FNC / topology off
0 ! Bin shift
1 ! xmax factor
1 ! Atoms per move
200 ! History buffer
10 ! History save multiplier
0 ! Custom move off
0 ! Histogram reload off
5 ! Maximum atoms per grid cell
0 0 ! Swap fraction and pair flag
4 ! Threads
```

### Free format

Set run parameters in `[ GENERAL ]` and describe the measurement in `[ EXP ]`.

```text
#003
[ GENERAL ]
TITLE = SiO2 XRD
CHEMICAL-SYMBOLS = Si O
NDENS = 0.0665715652
CUT-OFF = 2.40 1.25 2.10
MAX-MOVES = 0.01 0.01
R-SPACING = 0.025
MOVEOUT = 0
PRINT-STEP = 5000
RUN-TIME = 15
SAVE-TIME = 1
FNC-TYPE = NONE
BIN-SHIFT = 0
XMAX-FACTOR = 1
HST-BUFFSIZE = 200
HST-STEP-FACTOR = 10
RELOAD = 0
ATOMS-IN-GRIDCELL = 5
THREADS = 4

[ EXP ]
TYPE = XRD
DATAFILE = sample.xsq
POINT-RANGE = 1 588
CONST-SUBTRACT = 1.0
SIGMA = 0.05
READ-COEFFS = 1
RENORM = 0
POLY-BACK-FLAGS = 1 0 0 0
```

Use `set_exp_filename("sample.xsq")`, `set_exp_range(1, 588)`, and `set_sigma_factor(0.05)` for the corresponding Python settings. For distance FNC, use switch 3 and `sample.fnc` in fixed format, `FNC-TYPE = MOVE_IN` in free format, or `set_fnc_switch(3)` in Python. For topology, use fixed switch 4, free-format `[ BPOT ]`, or `set_fnc_switch(4)`. [Input specification](../reference/rmcpot_input_explained.md)

Use `set_angle_constraint()` for angles and `set_coord_constraint()` for
first-shell coordination in either format. Their free-format sections are
`[ COS ]` and `[ COORD ]`. For second-neighbor connectivity,
`set_qn_constraint()` requires the free-format `[ SNC ]` section.
Use `set_lj_potential()` for LJ and `set_pair_potential()` for external pair
tables. These settings occupy the potential records in fixed format and
`[ NBPOT ]` in free format. Compare [fixed-format Ar](dat_cases.md#ar-lj-fixed)
with separate weights and [free-format Thomas](../potentials.md#thomas-zeolite)
with a shared weight. See [DAT methods by task](../api/dat_methods.md).

[Structural constraints](constraints.md) · [Potentials](../potentials.md)

## Generate a DAT with Python

```python
from rmc_util import RmcPotDat

dat = RmcPotDat(cfg_name="sample", auto_write=False)
dat.init(use_free_format=False, prefer_existing=False)
dat.set_comment("SiO2 XRD", auto_write=False)
dat.set_density(0.0665715652, auto_write=False)
dat.set_cutoffs([2.40, 1.25, 2.10], auto_write=False)
dat.set_maximum_moves([0.01, 0.01], auto_write=False)
dat.set_r_spacing(0.025, auto_write=False)
dat.set_time_and_save(15, 1, auto_write=False)
dat.set_exp_filename("sample.xsq")
dat.set_exp_range(1, 588)
dat.set_xray_weights(number_of_types=2)
dat.set_scale_factor(1.0)
dat.set_sigma_factor(0.05)
dat.set_amplitude_scaling(False)
dat.set_constant_background(True)
dat.set_linear_background(False)
dat.set_quadratic_background(False)
dat.write()
```

This example edits the single XRD dataset in a fresh template. Prepare
`sample.xsq` first. `set_xray_weights()` checks that each point has three
pair weights and that they sum to one within tolerance. For free format,
pass `use_free_format=True` to `init()` and call `dat.set_element_info(["Si", "O"])`
immediately afterwards. Unspecified settings come from the template and Config.

In free format, `set_data_flags()` selects GR, ND, XRD and EXAFS in that order.
It keeps only the first `[ EXP ]` block for each enabled type and creates a
block with only `TYPE` if none exists. It removes blocks for disabled types.
To retain multiple datasets of one type, edit their individual `[ EXP ]`
blocks without calling `set_data_flags()`.

Use `set_exp_filename()` and `set_exp_range()` to edit an existing dataset.
For `exp_index` count from zero in GR, ND, XRD, EXAFS order for a fixed DAT
or in `[ EXP ]` order for a free DAT. Point numbers start at one and include both ends. These
operations leave the dataset count unchanged. Free-format ND and XRD also
support `set_exp_q_range()` for a range in Q.

## Edit an existing DAT with Python

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(cfg_name="sample", auto_write=False)
rmc_dat.init()
rmc_dat.set_density(0.0665715652, auto_write=False)
rmc_dat.set_cutoffs([2.40, 1.25, 2.10], auto_write=False)
rmc_dat.set_maximum_moves([0.01, 0.01], auto_write=False)
rmc_dat.write()
```

Opening a DAT preserves its format and values. Call setters for the settings you want to change. Passing a conflicting format to `init()` raises an error. For a new fixed-format input, use `init(use_free_format=False, prefer_existing=False)`. Config supplies defaults for new files.

`RmcPotDat` delegates to `RmcPotDatFixed` or `RmcPotDatFree`. The fixed editor
stores counts and records for angles and coordination. The free editor writes
one section per constraint. FNC atom pairs and TOP molecule definitions reside
in separate files.

For complete parameter examples, including different atom-type counts and structural constraints, see [Calculation parameters](configure.md) and [Structural constraints](constraints.md). The [API reference](../api/rmc_pot_dat.md) documents the Python interface, while the [RMC_POT input reference](../reference/rmcpot_input_explained.md) describes the file specification.

For a non-periodic sphere, see the [radius and density calculations](../guide/input.md#noper-calculation) and the [fixed DAT, free DAT, and Python mapping](../guide/input.md#noper-dat-python).

(xray-dat)=

(xray-weights)=
## Use partial scattering weights from an X-ray data file

For an X-ray F(Q) fit in RMC_POT v2023.1, put the point count on line 1, a title on line 2, and `Q [Å⁻¹]  observation  w11  w12 ...` on each subsequent line. For `t` atom types, there are `t(t+1)/2` weights per row. The order is `11, 12, 22` for two types and `11, 12, 13, 22, 23, 33` for three. Match the CFG type count and order to those used to prepare the weights. For example, a two-type file prepared in Ni, Fe order has weights for Ni–Ni, Ni–Fe, and Fe–Fe in that order.

At each Q, RMC_POT calculates `F_calc(Q) = Σ w_ij(Q) [S_ij(Q) - 1]`. It uses the supplied weights directly, without applying concentrations again, doubling mixed-type terms, or renormalizing. Ordinary normalized weights sum to 1 on each row. `SIGMA` controls the dataset's residual contribution. For ordinary χ², the sum of squared residuals is divided by `SIGMA²`. This file format has no field for a pointwise measurement uncertainty.

### Edit a fixed DAT directly

For one X-ray dataset in a standard build, start at physical line 10. Continue with the constraint and run records in the complete DAT. If there are preceding datasets, check the counts and the actual position of the X-ray block.

```text
0 0 1 0          ! GR, ND, XRD, EXAFS counts
Ni3Fe1_08W.xsq
1 1065          ! First and last points, 1-based and inclusive
1.0             ! Constant to subtract from the observations
0.01            ! Example SIGMA
.false.         ! Amplitude renormalization
.false.         ! Constant background
.false.         ! Linear background
.false.         ! Quadratic background
```

Fixed-format X-ray F(Q) always reads the weights from the experimental file. The fixed block has no coefficient-mode record.

### Edit a free DAT directly

Add the following to the target `[ EXP ]` in a `#003` file. Choose `SIGMA` for the data and constraints you are fitting. The value here is an example.

```text
[ EXP ]
TYPE = XRD
DATAFILE = Ni3Fe1_08W.xsq
READ-COEFFS = 1
POINT-RANGE = 1 1065
CONST-SUBTRACT = 1.0
SIGMA = 0.01
RENORM = 0
POLY-BACK-FLAGS = 0 0 0 0
```

When `READ-COEFFS` is omitted, `#002` reads file weights and `#003` calculates weights internally. Set `1` to read the file or `0` to calculate. For internal calculation, supply `CHEMICAL-SYMBOLS` in CFG type order under `[ GENERAL ]`. RMC_POT uses the type concentrations in the CFG and its atomic scattering factor table. With `0`, RMC_POT skips the right-hand columns of an F(Q) file, so two columns suffice. `FPRIME-INDEX_FPRIME` supplies a fixed anomalous dispersion correction for internal calculation and is incompatible with external F(Q) weights. In I(Q) mode, `READ-COEFFS = 1` expects unnormalized atomic scattering factors, one per type.

The DAT selects how coefficients are obtained and supplies the chemical symbols. When calculation is selected, RMC_POT computes the coefficients at each Q during the run from atomic scattering factors and the CFG type concentrations.

### Use file weights with Python

This example opens an existing one-XRD DAT. For newly generated input, call the same setter after preparing the XRD block.

```python
from rmc_util import RmcPotDat

dat = RmcPotDat(cfg_name="sample", auto_write=False)
dat.init()  # Use the format of the prepared DAT.
dat.set_exp_filename("Ni3Fe1_08W.xsq", auto_write=False)
dat.set_exp_range(1, 1065, auto_write=False)
dat.set_xray_weights(auto_write=False)
dat.set_scale_factor(1.0, auto_write=False)  # Constant to subtract.
dat.set_sigma_factor(0.01, auto_write=False)
dat.set_amplitude_scaling(False, auto_write=False)  # Disable fitting of the amplitude multiplier a.
dat.set_constant_background(False, auto_write=False)  # Constant background (formerly set_flag_16(), fixed DAT line 16).
dat.set_linear_background(False, auto_write=False)  # Linear background (formerly set_flag_17(), fixed DAT line 17).
dat.set_quadratic_background(False, auto_write=False)  # Quadratic background (formerly set_flag_18(), fixed DAT line 18).
dat.write()
```

The bundled templates enable the constant background. These four calls explicitly disable amplitude renormalization and the background terms to match the direct editing examples.

With no options, `set_exp_filename()` references all original columns in file order and preserves the DAT point range. Set the point range used by RMC_POT with `set_exp_range()`. `columns` writes the selected columns to a separate file and keeps the original point indices.

If another file contains Fe–Fe, Ni–Fe, and Ni–Ni in that order, use one of these routes for a Ni, Fe CFG.

```python
dat.set_exp_filename("reversed.xsq", columns=(1, 2, 5, 4, 3))
dat.set_xray_weights()
```

```python
dat.set_exp_filename("reversed.xsq")
dat.set_xray_weights(weight_columns=(3, 2, 1))
```

`columns` counts from the start of the original file. `weight_columns` counts from column 3 of the file currently referenced by the DAT, including any previous column changes. It keeps Q and the measurement column in place.
In both formats `exp_index` counts all datasets and `xrd_index` counts
only XRD datasets, both from zero. For one ND followed by one XRD, set the
file with `exp_index=1` and call `set_xray_weights()` with `xrd_index=0`.
Reordering columns writes a separate data file immediately
even with `auto_write=False`. Finish with `dat.write()` to save the DAT.

### Switch to coefficients calculated by RMC_POT in free format

Continue from the one-XRD example above. The calls correspond to `CHEMICAL-SYMBOLS = Ni Fe` in `[ GENERAL ]` and `READ-COEFFS = 0` in the XRD block. The switch also works after explicitly selecting the right-hand columns, and the same experimental file stays in use.

```python
dat.set_element_info(["Ni", "Fe"])  # CFG type order
dat.set_calculated_xray_weights(True)
dat.write()
```

Call `dat.set_calculated_xray_weights(False)` and `dat.write()` to return to the right-hand columns, equivalent to `READ-COEFFS = 1`. Use `dat.set_xray_weights()` to validate or select the weight columns. Fixed format uses the right-hand columns and logs a warning if the switch is called.

**Second-column convention.** For a standard build, subtract 1 if column 2 contains `S(Q)`, or 0 if it already contains `S(Q)-1`. Apply this shift once. For a binary built with `MULQ=0`, prepare `Q[S(Q)-1]` before fitting.

**Check a run.** Inspect the applied weights and shifted observations in `.expt`. For the same dataset and output time, take the rowwise dot product of the `.expt` weights with the `.pfq` partial values and compare it with the calculated total in `.fit`. Align Q and pair order, and allow for output rounding. See manual sections I.A (E2–E4), II.C, and II.E.3, and the v2023.1 `ExptsData.cpp`, `CalcData.cpp`, and `ChiSquared.cpp` implementations.

(fnc-top-settings)=

## Switch between distance FNC and TOP

With one XRD dataset, no extra constraints and no potential, the fixed-format
FNC switch is on physical line 23. Use `0` to disable it, `3` for MOVE_IN or
`4` for TOP. `set_fnc_switch()` locates the switch from the dataset counts,
constraint counts and supported potential records. Adding one angle and one
coordination constraint to this example moves the switch to line 25. The
fixed-format tabulated potential (flag 10) requires switch 0.

For distance FNC in free format, set `FNC-TYPE = MOVE_IN` in `[ GENERAL ]` and omit `[ BPOT ]`. For TOP, set `FNC-TYPE = NONE` in `[ GENERAL ]` and add `[ BPOT ]`. Where the executable requires extra options, add them on the fixed switch line or specify `[ BPOT ] COMP-OPTION` in free format. To disable both modes, use `FNC-TYPE = NONE` and omit `[ BPOT ]`.

```python
# Prepare sample.fnc. Clear BPOT first when switching from TOP in free format.
if dat.is_free_format() and dat.get_fnc_switch() == 4:
    dat.set_fnc_switch(0, auto_write=False)
dat.set_fnc_switch(3, auto_write=False)
dat.set_fnc_distance_ranges({1: (1.20, 1.80)})  # rmin and rmax [Å] for FNC type 1.
dat.write()
```

`set_fnc_distance_ranges()` writes the existing `sample.fnc` immediately,
even with `auto_write=False`. `dat.write()` saves the mode in the DAT.

For direct `.fnc` editing, the record after `No. of possible rmin-rmax pairs:` gives the type count. The next two records list `rmin` and `rmax` in type order. Write them as follows for one type. Preserve the existing atom indices, neighbor indices, and constraint type indices.

```text
No. of possible rmin-rmax pairs:
1
1.20
1.80
```

To use TOP in place of distance FNC, call `dat.set_fnc_switch(4)` and prepare bonds, angles, and other entries in the `.top` file. The DAT setting selects the input mode. [FNC file API](../api/rmc_pot_dat_fnc.md) · [TOP file API](../api/rmc_pot_dat_top.md) · [Thomas TOP and LJ example](../potentials.md#thomas-zeolite)

<a id="history-swap-settings"></a>

## Configure history and moves

For a standard one-XRD fixed DAT, lines 26, 27, and 28 set the number of atoms per move, the history buffer size, and the history-save factor. In free format, omit `[ CUSTMOVE ]` for ordinary single-atom moves. `set_num_atoms_per_move(1)` leaves the section absent in a standard free DAT. Custom moves of multiple atoms require `[ CUSTMOVE ] NMOVED-ATOMS` and a corresponding move definition in the executable.

In free format, put `HST-BUFFSIZE = 200` and `HST-STEP-FACTOR = 1` in `[ GENERAL ]`. Their Python equivalents are `set_history_buffer_size(200)` and `set_display_update_interval(1)`. The history factor is relative to `SAVE-TIME`.

To disable swaps in fixed format, use `0 0` for two types. In free format, omit `[ SWAP ]`. `set_swap_settings(0.0, 0)` works in both formats. `set_swap_settings(0.1, 1)` writes the following in free format.

```text
[ SWAP ]
FRACT = 0.1
PAIRS = ALL
```

With two types in fixed format, `set_swap_settings(0.1, 1)` writes `0.1 1`
on line 32 of the standard one-XRD layout. The fixed-format getter
`get_swap_settings()` converts the fraction to an integer and reads only the
first pair flag, returning `(0, 1)` here. Check the saved record for the
fraction and all flags. Free format returns `(0.1, 1)`, where the second
value indicates that swaps are enabled.

To allow only types 1 and 2 to swap in a three-type system, use
`set_swap_settings(0.1, pairs=[1, 0, 0])` for the fixed-format pair order
1–2, 1–3, 2–3. In free format, list the allowed pair with
`set_swap_settings(0.1, 1, pairs=[(1, 2)])`.

(geometry-dat)=

## Add bond-angle and coordination constraints

This example gives type-1 Si four type-2 oxygen neighbors. Neighbor distances are in Å and coordination fractions are between 0 and 1. The angle is in degrees, and the Gaussian width is in `cos θ` space.

**Fixed format.** Replace the three COS, COORD, and average-coordination count lines following the XRD block with these five lines. Keep the potential switch and the subsequent records after them.

```text
1 0.05 ! COS count and cos θ bin width
1 1 2 2 1.40 1.40 1.90 1.90 109.47 0.12 0.01 ! Gaussian O-Si-O
1 1 1 ! COORD count, neighbor type count, and subconstraint count
1 2 1.40 1.90 4 1.0 0.01 ! Four Si-O neighbors
0 ! AVCOORD count
```

**Free format.** Add these two sections.

```text
[ COS ]
DISTRIB-TYPE = GAUSSIAN
CENT-TYPE = 1
NEIGH-TYPE_FROM_TO = 2 1.40 1.90
NEIGH-TYPE_FROM_TO = 2 1.40 1.90
DISTRIB-DEGREES = 109.47
DISTRIB-WIDTH = 0.12
DCOSTH = 0.05
SIGMA = 0.01

[ COORD ]
CENT-TYPE = 1
NEIGH-TYPE_FROM_TO = 2 1.40 1.90
COORDNUM_FRACT_SIGMA = 4 1.0 0.01
```

**Python settings for both formats**  Apply the following calls to the SiO₂
DAT above. The fixed editor updates the counts and inserts the corresponding
records. Setting only the counts would leave the records missing. The free
editor creates `[ COS ]` and `[ COORD ]`. Both calls use the default `index=0`
because these are the first constraints of their respective kinds. If that
index already exists, the call replaces the constraint.

```python
dat.set_angle_constraint(
    central_type=1,
    neighbor1=(2, 1.40, 1.90),
    neighbor2=(2, 1.40, 1.90),
    distribution_type="GAUSSIAN",
    angle_degrees=109.47,
    distribution_width=0.12,
    dcosth=0.05,
    sigma=0.01,
)
dat.set_coord_constraint(
    central_type=1,
    neighbors=[(2, 1.40, 1.90)],
    subconstraints=[(4, 1.0, 0.01)],
)
dat.write()
```

See [structural constraints](constraints.md) for the build requirements and Python examples for SNC/Qn and AENET. For the DAT keywords and Python calls for LJ and external pair tables, see [potentials](../potentials.md).
