# rmc_util

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/ohara-lab-su/rmc_util/blob/main/README.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://github.com/ohara-lab-su/rmc_util/blob/main/README.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

`rmc_util` is an **open-source library for preparing RMC_POT input, running calculations, and analyzing results from Python**. While using the existing RMC_POT calculation engine, it enables programmatic automation of input conditions, editing structural constraints, iterative calculations, and convergence evaluation.

Its scope extends from handling `.dat`, FNC, and topology files to analyzing `.log`, `.hst`, `.fit`, and `.ppcf` files. It can be used both for research employing RMC_POT alone and for computational workflows such as RMC-DFT. The package was originally separated from `RMC_DFT`.

**For generating initial structures, the separately published [`packmol_util`](https://github.com/ohara-lab-su/packmol_util) can also be used.** In addition to generating amorphous structures from composition, density, and atom count, it supports generating FNC files for RMC_POT. Both packages can be used independently.

**v0.1.20** adds column selection for X-ray experimental files and lets free-format users switch between file coefficients and coefficients calculated by RMC_POT. [Setup examples](docs/en/tutorial/input_editing.md#xray-dat) · [Changelog](CHANGELOG.md#v0120)

### Installation

Install the package published on PyPI with the following command:

```bash
pip install rmc-util
```

The project name on PyPI is `rmc-util`, whereas the package name used from Python is `rmc_util`.

```python
from rmc_util import RmcPot, RmcPotDat, RmcPotHst
```

To use a development version cloned locally, run the following in the repository root:

```bash
pip install .
```

### Installing the Launcher and Configuration Files

`rmc_util install`, `rmc_util install all`, and `rmc_util install script` all deploy `rmc.py`, `rmc_init.py`, `config.yml`, and the four plotting scripts to the current directory.

```bash
rmc_util install
rmc_util list
rmc_util install plot_fit.py
rmc_util install config
```

`rmc_util list` shows the available filenames and their purpose. For an individual file, the `.py` and `.yml` extensions are optional. For example, `plot_fit` and `plot_fit.py` select the same file, as do `config` and `config.yml`.

Existing files with the same names are skipped rather than overwritten. To explicitly overwrite them, run:

```bash
rmc_util install --force
```

Set the executable and experimental data in `config.yml` and edit calculation parameters in `rmc_init.py`. Updating the package does not automatically update files already installed in working directories.

### Separation of Execution Processing and Calculation Conditions

The RMC execution system separates **execution processing maintained by the package** from **parameters edited for each calculation**. The execution logic remains in the package, while working directories contain the launcher and calculation settings.

- `src/rmc_util/runners/run_rmc.py`: RMC execution processing maintained within the package. It is not copied into individual working directories.
- `scripts/rmc.py`: A script that only launches `rmc_util.runners.run_rmc`. It can be executed with `python rmc.py`.
- `scripts/rmc_init.py` is the editable calculation-parameter template. `rmc.py` applies its settings and passes them to the package runner.
- `scripts/config.yml` is the configuration template that `rmc.py` reads at startup.
- `src/rmc_util/install.py` copies the bundled files into the working directory.
- `next_log_dir_name()` in `find_next_log_index.py`: Searches existing log directories each time to determine the next name. Numbering **starts at 0**, and there is no centrally managed counter. This naming convention associates calculation conditions and execution scripts with their saved results.

The repository-root `scripts/` directory holds editable files for distribution and has a different role from `runners/` inside the Python package. Changes to the runner take effect when the package is updated.

Integration workflows such as `rmc_dft` can call the execution functionality maintained by the package. Standalone RMC execution is also supported.

### Scope of rmc_util

#### RMC_POT Input Conditions and Execution

`RmcPotDat` is the central interface for handling RMC_POT `.dat` files. It allows calculation conditions such as number density, cutoff, maximum atomic displacement, r spacing, experimental data range, calculation time, and save interval to be configured from Python.

Conditions shared by fixed and free formats are handled through the same API. When using an existing `.dat` file with `prefer_existing=True`, its format is detected and the file is read; when creating a new file, the format can be specified. Structural constraints specific to the free format can also be configured through `RmcPotDat`.

`RmcPot` handles RMC_POT execution. The current implementation supports preprocessing, input validation, running RMC_POT, collecting and archiving results after calculation, and checking consistency between FNC distance constraints and interspecies cutoffs.

#### Free-Format Constraints

The following free-format `.dat` structural constraints can be configured from Python.

- angle constraint
- coordination constraint
- SNC / Qn constraint
- BVS constraint

#### Potentials

Python prepares the inputs and RMC_POT evaluates the energies during trial moves. Select an input in the bundled `rmc_init.py` according to the calculation.

| Input | Suitable uses and `rmc_util` support |
| --- | --- |
| **Standard RMC_POT bonded and nonbonded terms** | `RmcPotDatTop` describes harmonic bonds and angles and periodic, harmonic, or Ryckaert–Bellemans dihedrals. `set_lj_potential()` configures built-in LJ and Coulomb interactions. This suits molecules and networks with known flexible connectivity. [RMC_POT paper](https://doi.org/10.1002/jcc.23058) |
| **Thomas (published parameters for built-in RMC_POT terms)** | Uses `NB-TYPE = LJ` to evaluate the built-in LJ and Coulomb terms with Thomas et al.'s parameters and charges. The `[ BPOT ]` section and TOP supply the atom indices and published coefficients for harmonic bonds and angles. `ThomasPotential.from_cfg()` selects four bonds per T and two per O within the specified distance intervals and assigns two oxygen types. You can also supply a verified bond list. The example approximates the published force field by omitting Urey–Bradley terms. [Thomas et al., Eqs. (1)–(4) and Tables 1–2](https://doi.org/10.1016/j.micromeso.2020.110119) |
| **SHIK or custom external pair tables** | Supply distance-dependent energies for an atomic system without a fixed bond list. `ShikPotential.make_potential()` computes Na–Si–Al–O distance–energy tables in eV, and `set_pair_potential(tables=...)` writes `.tabpot` files and DAT references. RMC_POT interpolates the tables in `NB-TYPE = TABULATED` mode. Use `partials=` for existing tables. The SHIK paper validates oxide glasses and melts. [SHIK paper, Eqs. (1)–(3) and Tables 1–2](https://doi.org/10.1063/1.5079663) |
| **Pretrained AENET** | `set_aenet_potential()` references an external model. This requires trained files and an AENET-enabled RMC_POT executable. [AENET paper](https://doi.org/10.1016/j.commatsci.2015.11.047) |

Starting in v0.1.17, use `ThomasPotential.make_bonds_from_cfg()` to build and inspect the bond list from a CFG. When the distance intervals cannot support a complete list, the method reports the number of selected bonds and the indices of atoms missing bonds.

The bundled potential examples use free-format DAT sections for periodic calculations.

| Bundled example | Direct DAT editing | Python setup |
| --- | --- | --- |
| Pretrained AENET | In `[ AENET ]`, add one `IND_ANN-FILE_TYPE-NAME = 1 Si.nn Si` entry per atom type. `SIGMA = 1.0`, `AENET-STEP = 1`, and `WRITE-ATOMIC-ENERGY = 1` set the example weight, reevaluation interval, and per-atom energy output. Omitting `CUTOFF-AENET` uses the model's cutoff. | `set_aenet_potential(potentials=[(1, "Si.nn", "Si"), (2, "O.nn", "O")], sigma=1.0, aenet_step=1, write_atomic_energy=True)`. Match the CFG type order and use an AENET-enabled executable. [DAT and Python examples](docs/en/tutorial/constraints.md#aenet-dat) |
| SHIK external pair tables | In `[ NBPOT ]`, set `NB-TYPE = TABULATED`, `CUTOFF-TAB = 10`, and one `IND_SIGMA_FILE` per pair with its index, weight, and table filename. Use `FNC-TYPE = NONE`. | Generate distance–eV tables with `ShikPotential(atom_counts).make_potential()` and register them with `set_pair_potential(tables=..., cutoff=10.0, energy_scale=1.0, sigma=...)`. Use `partials=` for existing tables. [SHIK setup](docs/en/potentials.md#shik-zeolite) |
| Thomas TOP and LJ | Use `[ GENERAL ] FNC-TYPE = NONE` and `[ BPOT ]` with the matching `.top` file. In `[ NBPOT ]` set `NB-TYPE = LJ`, `NGR-TYPES`, `CUTOFF-VDW_COUL`, `LJ-SIG-AMEAN`, `LJ-EPS-GMEAN`, and the weights. | Use `ThomasPotential.from_cfg()` or `from_file()`, then `make_potential()` and `topology.write()`. Set the DAT with `set_fnc_switch(4)` and `set_lj_potential(**lj_settings)`. [Thomas setup](docs/en/potentials.md#thomas-zeolite) |

Disable the bundled AENET example when selecting SHIK or Thomas. Match SHIK table units to the weight and use the chosen Thomas model's TOP type order and bond exclusions.

The bundled SHIK example explicitly sets `energy_scale=1.0` and `cutoff=shik.cutoff` (10 Å). Use `prefer_existing=False` for a new calculation and `True` to continue using saved DAT settings and tables. See [potential selection and setup](docs/en/potentials.md) for the Linux v2023.1 threshold affecting old kJ-per-pair tables, the Thomas topology and weight setup, and the limits of external tables.

This allows calculation conditions to be assembled or changed by higher-level scripts instead of manually rewriting `.dat` files for each RMC run.

#### FNC and Topology

`RmcPotDatFnc` handles creating, reading, editing, validating, and writing FNC data. Distance ranges for each constraint type, neighbors of each atom, and atom pairs can be manipulated from Python.

`RmcPotDatTop` provides functionality for constructing and editing RMC_POT topology from Python. It handles molecules, atoms, bonds, angles, dihedrals, exclusions, virtual sites, and other data, and can validate topology.

| Operation | Fixed DAT | Free DAT | Python |
| --- | --- | --- | --- |
| Distance FNC | FNC switch `3`, on line 23 in the standard one-XRD layout without extra constraints. | `[ GENERAL ] FNC-TYPE = MOVE_IN` | `set_fnc_switch(3)` uses pair definitions and distance ranges in `sample.fnc`. |
| TOP bonds and angles | FNC switch `4`. Use an executable built with the required options. | `[ GENERAL ] FNC-TYPE = NONE` and `[ BPOT ]` | `set_fnc_switch(4)` with `sample.top` or the applicable topology input. |
| Edit only FNC distance ranges | Change the type-specific `rmin` and `rmax` in the matching `.fnc` header. | Same `.fnc` format. | `set_fnc_distance_ranges({1: (1.20, 1.80)})` updates the type-1 distances [Å], preserves pair assignments, and saves the `.fnc`. |

Prepare the matching input when switching between distance FNC and TOP. Set TOP equilibrium bond lengths in the topology. [Direct FNC and TOP setup](docs/en/tutorial/input_editing.md#fnc-top-settings)

#### Calculation Results and Analysis

Output files can also be read independently of the RMC_POT execution functionality.

- `RmcPotLog`: Reads RMC_POT logs and obtains generated / tried / accepted counts, χ², Rw, RMC blocks / loops, and other information. It also handles collecting and backing up calculation results.
- `RmcPotHst`: Reads `.hst` histories, retrieves acceptance and χ² histories, and determines convergence.
- `RmcPotFit`: Reads `.fit` files and obtains calculated and experimental F(Q), background, and corresponding S(Q).
- `RmcPotPpcf`: Reads `.ppcf` files and obtains partial pair distribution functions `g_ij(r)`.

### Basic Example: Configuring an RMC_POT `.dat` File

Prepare `sample.cfg` with Si and O in that type order and put `sample.xsq` in the same run directory. This example uses at least 588 X-ray data points, with `S(Q)` in column 2 and partial scattering weights in CFG type order in the right-hand columns.

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(
    cfg_name="sample",
    auto_write=False,
    use_free_format=True,
)

rmc_dat.init(
    use_free_format=True,
    prefer_existing=False,
)

rmc_dat.set_comment("SiO2 sample", auto_write=False)
rmc_dat.set_element_info(["Si", "O"], auto_write=False)  # Free format only.
rmc_dat.set_density(0.0665715652, auto_write=False)
rmc_dat.set_cutoffs([2.40, 1.25, 2.10], auto_write=False)
rmc_dat.set_maximum_moves([0.01, 0.01], auto_write=False)
rmc_dat.set_r_spacing(0.025, auto_write=False)
rmc_dat.set_time_and_save(15, 1, auto_write=False)
rmc_dat.set_data_flags([0, 0, 1, 0], auto_write=False)
rmc_dat.set_exp_filename("sample.xsq", auto_write=False)
rmc_dat.set_exp_range(1, 588, auto_write=False)
rmc_dat.set_scale_factor(1.0, auto_write=False)  # Subtract 1 from S(Q) in column 2.
rmc_dat.set_sigma_factor(0.05, auto_write=False)
rmc_dat.write()
```

This example generates a fresh `sample.dat`. To open a saved file, call `rmc_dat.init()` on a new editor. The file supplies its format and values. Config supplies defaults when generating a new DAT. An explicit format passed to `init()` that conflicts with the existing file raises an error.

For a new fixed DAT, call `init(use_free_format=False, prefer_existing=False)` and omit `set_element_info()`. `prefer_existing=False` backs up an existing DAT as `.dat.bak_init`. Use `rmc_dat.is_free_format` to check the selected format and `write()` to save edits. `CONTINUE_NUMBERED_INIT` is a Python setting that controls whether RMC–DFT reuses a numbered init on the next run.

### Editing DAT files directly

The fixed-format line positions below refer to the bundled one-XRD input. Changing the number of experimental or constraint records moves subsequent lines. For free format, begin the DAT with `#003` and place the entries in the indicated sections.

The commented FeSiB, Li₃PO₄, SiO₂, zeolite, and LiSPC examples supply sample-specific values to the same operations. When switching samples, update the title, number density, type and pair order, maximum moves, measurement file, and point range together.

| Setting | Fixed DAT | Free DAT | Python |
| --- | --- | --- | --- |
| Title and atom types | Title on line 1. No chemical-symbol record. | `[ GENERAL ] TITLE` and `CHEMICAL-SYMBOLS = Si O` | `set_comment("SiO2 sample")` and, in free format, `set_element_info(["Si", "O"])`. Follow the CFG type order. |
| Number density [atoms/Å³] | Line 2 | `[ GENERAL ] NDENS` | `set_density(0.0665715652)` |
| Cutoffs and maximum displacements [Å] | Upper-triangle pair cutoffs on line 3, maximum displacements in type order on line 4 | `[ GENERAL ] CUT-OFF` and `MAX-MOVES` | `set_cutoffs([2.40, 1.25, 2.10])` for Si–Si, Si–O, O–O. `set_maximum_moves([0.01, 0.01])` for Si, O. |
| Radial bin width, shift, and xmax | Lines 5, 24, and 25 | `[ GENERAL ] R-SPACING`, `BIN-SHIFT`, `XMAX-FACTOR` | `set_r_spacing(0.025)`, `set_initial_bin_shift(0)`, `set_xmax_used(1.0)`. The bin width is in Å. See below for the non-periodic values. |
| Moves away from cutoff violations | `.true.` or `.false.` on line 6 | `[ GENERAL ] MOVEOUT = 1` or `0` | `set_moveout_option(True)` allows moves away from a too-close pair. |
| Run time and save interval [min] | `15 1` on line 9 | `[ GENERAL ] RUN-TIME = 15`, `SAVE-TIME = 1` | `set_time_and_save(15, 1)` |
| Dataset types | `0 0 1 0` on line 10 (GR, ND, XRD, EXAFS counts), followed by the dataset records | One `[ EXP ]` per dataset, using `TYPE = XRD` or the corresponding type | `set_data_flags([0, 0, 1, 0])` edits only the count record in fixed format. It retains the first dataset per selected type in free format. |
| Measurement file and point range | Lines 11 and 12 in the standard one-XRD layout | `[ EXP ] DATAFILE`, `POINT-RANGE` | `set_exp_filename("sample.xsq")`, `set_exp_range(1, 588)`. Point indices are one-based and inclusive. |
| Subtraction constant and residual weight | Constant on line 13, sigma on line 14 | `[ EXP ] CONST-SUBTRACT`, `SIGMA` | `set_scale_factor(1.0)` subtracts a constant. `set_sigma_factor(0.05)` controls the dataset's residual contribution. |
| Atoms moved in one move | `1` on line 26 | Ordinary single-atom moves need no entry. Custom moves use `[ CUSTMOVE ] NMOVED-ATOMS`. | `set_num_atoms_per_move(1)` leaves a standard free-format DAT without a custom-move block. |
| History buffer and save multiplier | Lines 27 and 28 | `[ GENERAL ] HST_BUFFSIZE`, `HST-STEP-FACTOR` | `set_history_buffer_size(200)`, `set_display_update_interval(1)`. The factor is relative to `SAVE-TIME`. |
| Swapping unlike atoms | Line 32 has the fraction and flags in unlike-pair order. With two types, `0.1 1` specifies a 10% swap fraction. | `[ SWAP ] FRACT = 0.1` and `PAIRS = ALL`. Remove the section to disable swaps. | `set_swap_settings(0.0, 0)` disables swaps. Use `set_swap_settings(0.1, 1)` in free format. The fixed setter casts the fraction to an integer. Edit a fixed DAT for fractional rates and individual pair flags. |

See [basic settings and complete DAT examples](docs/en/tutorial/input_editing.md) for precedence between Config and explicit settings and for editing multiple datasets, and [history and move examples](docs/en/tutorial/input_editing.md#history-swap-settings) for history and swaps.

To enter the one-XRD example directly, put the count and experiment block on lines 10 through 18 of a fixed DAT. Include the run settings on the first nine lines and the constraint and history records from line 19 onward.

```text
0 0 1 0 ! GR, ND, XRD, EXAFS counts
sample.xsq
1 588
1.0     ! Constant to subtract from observations
0.05    ! SIGMA
.false. ! Amplitude renormalization
.true.  ! Constant background
.false. ! Linear background
.false. ! Quadratic background
```

In a free DAT, write the same dataset in `[ EXP ]`.

```text
[ EXP ]
TYPE = XRD
DATAFILE = sample.xsq
POINT-RANGE = 1 588
READ-COEFFS = 1
CONST-SUBTRACT = 1.0
SIGMA = 0.05
RENORM = 0
POLY-BACK-FLAGS = 1 0 0 0
```

To edit an existing one-XRD DAT in Python, open it with `rmc_dat.init()` and call `set_exp_filename("sample.xsq")`, `set_exp_range(1, 588)`, and `set_sigma_factor(0.05)`.

The [DAT editing guide](docs/en/tutorial/input_editing.md) covers experimental inputs, FNC, topology, constraints, and potentials with their Python equivalents.

### Partial scattering weights in X-ray data files

`set_exp_filename()` preserves the original row and column order and the DAT point range by default. Use `set_exp_range(1, 588)` to select the points used by RMC_POT. The `set_exp_filename()` option `columns=(1, 2, 5, 4, 3)` specifies the output column order. `set_xray_weights(weight_columns=(3, 2, 1))` reverses only the three weight columns of the current file. Column changes are written to a separate file.

`Q, observation, w11, w12, w22` is the layout for two atom types. The right-hand columns combine the partial structure factors at each Q. `SIGMA` controls the residual contribution of the dataset. List the weights in upper-triangle CFG type order, using six weights for three atom types.

- **Fixed DAT.** Set the XRD count and provide the experimental filename in the X-ray block. RMC_POT reads the right-hand columns. For `S(Q)` in column 2, put `1.0` on the third line of the X-ray block to subtract it in a standard build.
- **Free DAT.** Put `TYPE = XRD`, `DATAFILE`, and `READ-COEFFS = 1` in the target `[ EXP ]`. Use `CONST-SUBTRACT = 1.0` for the same shift. With `#003`, omitting `READ-COEFFS` makes RMC_POT calculate the coefficients internally.
- **Python.** Select the file with `rmc_dat.set_exp_filename("sample.xsq")`. Call `rmc_dat.set_xray_weights()` to use its right-hand columns as scattering weights. In free format, use `set_calculated_xray_weights(True)` to calculate coefficients in RMC_POT. A later `True` selects calculated coefficients even after `set_xray_weights()` has selected the file coefficients. Fixed format always uses the file weights. [Examples and output checks](docs/en/tutorial/input_editing.md#xray-dat)

### Non-periodic spherical samples

Build RMC_POT v2023.1 on Linux with `make NOPER=0`, then run `rmcp_nop.exe sample`. Number density is `N/(4πR³/3)`, where `N` is the CFG atom count and `R` is the sphere radius. Fixed format requires the density on line 2 and the radius immediately after the thread count. Free format uses matching `NDENS` and `[ NOPER ] SAMPLE-RADIUS` values. RMC_POT recalculates the radius when the specified density and radius disagree.

In Python, prepare an atomic `sample.cfg` and use `set_sphere_radius(25.0, recentre=False)` to write the radius and sphere density together. Use `set_density_from_sphere_radius(25.0)` to recalculate the density alone. See the [non-periodic input guide](docs/en/guide/input.md#noper) for the configuration, histogram parameters, incompatible features, and the zero-dataset launcher limitation.

Periodic calculations use the cell volume. For a non-periodic run, center the sample and use a full box length of `4R` in v2023.1. The radial histogram accounts for shells cut by the sphere surface. For example, a 25 Å radius and a 0.1 Å bin width give 250 bins with no shift. Set xmax to 0.5. On the first run, check the non-periodic banner, effective radius, box size, and bin width in the log. Leave FNC, bonded and nonbonded potentials, and AENET disabled.

For direct editing, write `25.0 0` on the fixed-format radius line, or set `SAMPLE-RADIUS = 25.0` and `RECENTRE-SPHERE = 0` in `[ NOPER ]`. Use `1` for the second value or `RECENTRE-SPHERE` to recenter. Use lines 5, 24, and 25 for the histogram in the standard fixed one-XRD layout, or `R-SPACING = 0.1`, `BIN-SHIFT = 0`, and `XMAX-FACTOR = 0.5` in free format. The Python calls are `set_r_spacing(0.1)`, `set_initial_bin_shift(0)`, and `set_xmax_used(0.5)`. [Fixed layouts and non-periodic details](docs/en/guide/input.md#noper)

### Example: Free-Format Coordination / Qn Constraints

In the free format, structural constraints can be configured directly from Python.

| Constraint | Fixed DAT | Free DAT and Python |
| --- | --- | --- |
| O–Si–O bond-angle distribution | Supply the COS count and `cos θ` bin width, then central type, neighbor types, distance windows, and distribution in the record. | `[ COS ]` sets the center and both neighbors, `DISTRIB-TYPE = GAUSSIAN`, `DISTRIB-DEGREES = 109.47`, `DISTRIB-WIDTH = 0.12`, `DCOSTH = 0.05`, and `SIGMA = 0.01`. `set_angle_constraint()` takes degrees for the angle and `cos θ` units for the width. |
| Si–O coordination | Supply the COORD count and the center, neighbor, distance window, coordination number, fraction, and sigma. | `[ COORD ]` uses `CENT-TYPE`, `NEIGH-TYPE_FROM_TO`, and `COORDNUM_FRACT_SIGMA`. In `set_coord_constraint()`, `(4, 1.0, 0.01)` means four neighbors, fraction 1.0, and sigma 0.01. |
| Si–O–Si Qn / SNC | This SNC example requires free format. | In `[ SNC ]`, set `CTYPE_FTYPE_FROM_TO = 1 2 1.45 1.80`, `STYPE_FROM_TO = 1 1.45 1.80`, and `COORDNUM_FRACT_SIGMA = 4 1.0 0.04`. `set_qn_constraint()` sets the central type, first and second neighbors, and target fraction. |

Edit the COS and COORD records directly for fixed format. In free format, enter distances in Å, fractions from 0 to 1, and Python `index` values starting at zero within each section type. SNC requires an executable with `_ADVANCED_GEOM_CONST`. In the zeolite example, Si and Al can both be second-neighbor candidates. To exclude Al–O–Al, remove Al from the Al-centered second-neighbor list. [Fixed and free angle and coordination examples](docs/en/tutorial/input_editing.md#geometry-dat) · [SNC in DAT and Python](docs/en/tutorial/constraints.md#snc-dat)

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(
    cfg_name="sample",
    use_free_format=True,
)

rmc_dat.init(
    use_free_format=True,
    prefer_existing=False,
)

rmc_dat.set_element_info(["Si", "O"])

rmc_dat.set_angle_constraint(
    central_type=1,
    neighbor1=(2, 1.40, 1.90),
    neighbor2=(2, 1.40, 1.90),
    distribution_type="GAUSSIAN",
    angle_degrees=109.47,
    distribution_width=0.12,
    dcosth=0.05,
    sigma=0.01,
)

rmc_dat.set_coord_constraint(
    central_type=1,
    neighbors=[
        (2, 1.40, 1.90),
    ],
    subconstraints=[
        (4, 1.0, 0.01),
    ],
    index=0,
)

rmc_dat.set_qn_constraint(
    central_type=1,
    first_neighbor_type=2,
    first_neighbor_minimum=1.45,
    first_neighbor_maximum=1.80,
    second_neighbors=[
        (1, 1.45, 1.80),
    ],
    coordination_number=4,
    fraction=1.0,
    sigma=0.04,
    index=0,
)
```

Multiple coordination constraints and Qn constraints can also be specified for systems containing multiple atomic species.

### Example: Using It from an RMC Workflow

A higher-level workflow can retain RMC configuration and execution objects, read output, and determine subsequent processing.

```python
from rmc_util import RmcPot, RmcPotDat, RmcPotHst, RmcPotLog

rmc_dat = RmcPotDat(
    cfg_name="sample",
    use_free_format=True,
)
rmc_dat.init(prefer_existing=True)

rmc_log = RmcPotLog(cfg_name="sample")

rmc = RmcPot(
    rmc_dat=rmc_dat,
    rmc_log=rmc_log,
    cfg_name="sample",
)

if not rmc.preprocess():
    raise RuntimeError("RMC_POT input validation failed.")

if not rmc.check_fnc_cutoff_consistency(cfg_name="sample"):
    raise RuntimeError("FNC and cutoff settings are inconsistent.")

try:
    run_ok = rmc.run()
finally:
    rmc.postprocess(
        cfg_name="sample",
    )

if not run_ok:
    raise RuntimeError("RMC_POT execution failed.")

hst = RmcPotHst(cfg_name="sample")
loop = hst.detect_convergence(
    rel_tol=1.0e-2,
    acc_tol=1.0e-3,
    min_consecutive=2,
)
```

This approach allows RMC_POT to be treated not only as an independent calculation but also as one stage of a larger computational workflow. For example, in RMC-DFT, it can be used to change RMC conditions, execute RMC_POT, check convergence, archive results, and pass the resulting structure to the DFT stage.

`rmc_util` itself does not provide DFT calculations; it handles the RMC_POT side required by such workflows.

### Main Modules

| Area | Module | Description |
|---|---|---|
| RMC execution | `rmc_pot` | RMC_POT preprocessing, execution, validation, and postprocessing |
| Common DAT | `rmc_pot_dat` | Abstracts fixed/free differences and handles common RMC conditions through one API |
| Fixed-format DAT | `rmc_pot_dat_fixed` | Reads and writes fixed-format RMC_POT parameters |
| Free-format DAT | `rmc_pot_dat_free` | Reads and writes free-format parameters, structural constraints, and potential settings |
| FNC | `rmc_pot_dat_fnc` | Creates, edits, and validates FNC |
| topology | `rmc_pot_dat_top` | Creates, edits, and validates topology / ITP-format data |
| RMC log | `rmc_pot_log` | Analyzes RMC logs and collects and backs up results |
| history | `rmc_pot_hst` | Analyzes `.hst` and determines convergence |
| fit | `rmc_pot_fit` | Reads `.fit` and obtains F(Q) / S(Q) |
| PPCF | `rmc_pot_ppcf` | Reads partial pair distribution functions |

Structural conversion and auxiliary functionality, including CFG / POSCAR conversion, are included in `rmc_util.util`.

### Documentation

- [Documentation Home](https://ohara-lab-su.github.io/rmc_util/en/)
- [RMC Method and RMC_POT](https://ohara-lab-su.github.io/rmc_util/en/guide/overview.html)
- [Input Files](https://ohara-lab-su.github.io/rmc_util/en/guide/input.html)
- [Structural Constraints](https://ohara-lab-su.github.io/rmc_util/en/guide/constraints.html)
- [Output and Analysis](https://ohara-lab-su.github.io/rmc_util/en/guide/output.html)
- [Detailed File Formats](https://ohara-lab-su.github.io/rmc_util/en/reference/index.html)
- [API Reference](https://ohara-lab-su.github.io/rmc_util/en/api/index.html)

To build the documentation as HTML locally, run:

```bash
docs/build.sh
```

HTML is output to `docs/_build/html/`.

### Source Code

The source code and development history are published on [GitHub](https://github.com/ohara-lab-su/rmc_util).

### References

Orsolya Gereben, *RMC_POT user guide for version 2023.1* (2023).

#### Running RMC

Use `rmc_util install` to deploy the bundled files, edit `config.yml` and `rmc_init.py` for the calculation, and then execute in the same working directory.

```bash
rmc_util install
python rmc.py
```

`rmc.py` only executes `rmc_util.runners.run_rmc` and does not duplicate the execution processing. This assumes that the runner is executable as `__main__`.

`run_rmc()` requires `config` as an argument and receives the objects needed for execution, including `rmc_dat`, from the caller. In `scripts/rmc.py`, `Config("config.yml")`, `RmcPotLog`, and `RmcPotDat` are created; after configuring conditions using `rmc_init.py`, it calls `run_rmc(config=..., rmc_log=..., rmc_dat=..., rmc_pot=None, auto_converge=False, postprocess=True, msg=None, logger=...)`. The runner does not retain the old standalone script's `if __name__ == "__main__":` block.

If this software is useful as a reference for research or contributes to research results, we would appreciate an acknowledgment of “Ohara Lab, Shimane University” in publications or other research outputs.
