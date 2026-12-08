# Editing RMC_POT input files

`RmcPotDat` provides a common Python interface for fixed-format and free-format `.dat` files.

## Edit DAT files directly

This example uses periodic SiO₂ and one XRD dataset. Place `sample.cfg`, `sample.xsq`, and either of the following versions of `sample.dat` in the working directory, then run `rmcp.exe sample`. The CFG type order is Si, O. After its count and title, the experimental file contains `Q, F(Q), c11, c12, c22`. This DAT uses points 1 through 588. Set the density, distances, and point range for your sample.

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

Free-format angle, coordination and SNC constraints use `[ COS ]`, `[ COORD ]`, and `[ SNC ]`, with `set_angle_constraint()`, `set_coord_constraint()`, and `set_qn_constraint()` in Python. For classical potentials, use free-format `[ NBPOT ]` and `set_lj_potential()` or `set_pair_potential()`. [Structural constraints](constraints.md) · [Potentials](../potentials.md)

## Generate a DAT with Python

```python
from rmc_util import RmcPotDat

dat = RmcPotDat(cfg_name="sample", auto_write=False)
dat.init(use_free_format=True, prefer_existing=False)
dat.set_comment("SiO2 XRD", auto_write=False)
dat.set_density(0.0665715652, auto_write=False)
dat.set_cutoffs([2.40, 1.25, 2.10], auto_write=False)
dat.set_maximum_moves([0.01, 0.01], auto_write=False)
dat.set_r_spacing(0.025, auto_write=False)
dat.set_time_and_save(15, 1, auto_write=False)
dat.set_exp_filename("sample.xsq")
dat.set_exp_range(1, 588)
dat.set_sigma_factor(0.05)
dat.set_element_info(["Si", "O"])
dat.write()
```

For fixed format, use `init(use_free_format=False, prefer_existing=False)` and omit the element-symbol setter. This example edits the one XRD block supplied by the fresh template. With several free-format datasets, edit the intended `[ EXP ]` section individually. Changing the dataset counts in fixed format requires editing the associated records together.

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

The format-specific implementations are organized in `rmc_pot_dat_fixed` and `rmc_pot_dat_free`, but ordinary input editing should use the common `RmcPotDat` interface. FNC and topology settings are handled by the corresponding support modules. Free-format sections such as coordination and SNC constraints require the free-format functionality; they are not interchangeable with fixed-format text records.

For complete parameter examples, including different atom-type counts and structural constraints, see [Calculation parameters](configure.md) and [Structural constraints](constraints.md). The [API reference](../api/rmc_pot_dat.md) documents the Python interface, while the [RMC_POT input reference](../reference/rmcpot_input_explained.md) describes the file specification.

For direct fixed- and free-format edits and Python setup for a non-periodic sphere, see the {ref}`non-periodic input guide <noper>`.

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

**Python.** Use these calls for free format. The fixed-format count setters do not insert constraint records, so edit the fixed-format example directly.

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
