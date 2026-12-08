# rmc_util

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/ohara-lab-su/rmc_util/blob/main/README.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://github.com/ohara-lab-su/rmc_util/blob/main/README.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

`rmc_util` is an **open-source library for preparing RMC_POT input, running calculations, and analyzing results from Python**. While using the existing RMC_POT calculation engine, it enables programmatic automation of input conditions, editing structural constraints, iterative calculations, and convergence evaluation.

Its scope extends from handling `.dat`, FNC, and topology files to analyzing `.log`, `.hst`, `.fit`, and `.ppcf` files. It can be used both for research employing RMC_POT alone and for computational workflows such as RMC-DFT. The package was originally separated from `RMC_DFT`.

**For generating initial structures, the separately published [`packmol_util`](https://github.com/ohara-lab-su/packmol_util) can also be used.** In addition to generating amorphous structures from composition, density, and atom count, it supports generating FNC files for RMC_POT. Both packages can be used independently.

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

The bundled SHIK example explicitly sets `energy_scale=1.0` and `cutoff=shik.cutoff` (10 Å). Use `prefer_existing=False` for a new calculation and `True` to continue using saved DAT settings and tables. See [potential selection and setup](docs/en/potentials.md) for the Linux v2023.1 threshold affecting old kJ-per-pair tables, the Thomas topology and weight setup, and the limits of external tables.

This allows calculation conditions to be assembled or changed by higher-level scripts instead of manually rewriting `.dat` files for each RMC run.

#### FNC and Topology

`RmcPotDatFnc` handles creating, reading, editing, validating, and writing FNC data. Distance ranges for each constraint type, neighbors of each atom, and atom pairs can be manipulated from Python.

`RmcPotDatTop` provides functionality for constructing and editing RMC_POT topology from Python. It handles molecules, atoms, bonds, angles, dihedrals, exclusions, virtual sites, and other data, and can validate topology.

#### Calculation Results and Analysis

Output files can also be read independently of the RMC_POT execution functionality.

- `RmcPotLog`: Reads RMC_POT logs and obtains generated / tried / accepted counts, χ², Rw, RMC blocks / loops, and other information. It also handles collecting and backing up calculation results.
- `RmcPotHst`: Reads `.hst` histories, retrieves acceptance and χ² histories, and determines convergence.
- `RmcPotFit`: Reads `.fit` files and obtains calculated and experimental F(Q), background, and corresponding S(Q).
- `RmcPotPpcf`: Reads `.ppcf` files and obtains partial pair distribution functions `g_ij(r)`.

### Basic Example: Configuring an RMC_POT `.dat` File

`RmcPotDat` can defer initialization until necessary, but it can also be initialized explicitly with `init()`.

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
rmc_dat.set_density(0.0665715652, auto_write=False)
rmc_dat.set_cutoffs([1.9, 1.1, 1.9], auto_write=False)
rmc_dat.set_maximum_moves([0.01, 0.01], auto_write=False)
rmc_dat.set_r_spacing(0.025, auto_write=False)
rmc_dat.write()
```

This example generates a fresh `sample.dat`. To open a saved file, call `rmc_dat.init()` on a new editor. The file supplies its format and values. Config supplies defaults when generating a new DAT. An explicit format passed to `init()` that conflicts with the existing file raises an error.

### Editing DAT files directly

The fixed-format line positions below refer to the bundled one-XRD input. Changing the number of experimental or constraint records moves subsequent lines. For free format, begin the DAT with `#003` and place the entries in the indicated sections.

| Setting | Fixed DAT | Free DAT | Python |
| --- | --- | --- | --- |
| Number density | Line 2 | `[ GENERAL ] NDENS` | `set_density()` |
| Cutoffs and maximum moves | Lines 3 and 4 | `CUT-OFF` and `MAX-MOVES` | `set_cutoffs()` and `set_maximum_moves()` |
| Radial bin width, run and save times | Lines 5 and 9 | `R-SPACING`, `RUN-TIME`, and `SAVE-TIME` | `set_r_spacing()` and `set_time_and_save()` |
| Experimental data | Counts `0 0 1 0` on line 10, then file, range, and weight records from line 11 onward | `TYPE = XRD`, `DATAFILE`, `POINT-RANGE`, and `SIGMA` in `[ EXP ]` | `set_exp_filename()`, `set_exp_range()`, and `set_sigma_factor()` |
| Distance FNC and topology | FNC switches 3 and 4 | `FNC-TYPE = MOVE_IN` and `[ BPOT ]` | `set_fnc_switch(3)` and `set_fnc_switch(4)` |

For one XRD dataset, set the count, file name, and point range on lines 10 through 12 of a fixed DAT. The records for corrections and the dataset weight follow.

```text
0 0 1 0
sample.xsq
1 588
```

In a free DAT, write the same dataset in `[ EXP ]`.

```text
[ EXP ]
TYPE = XRD
DATAFILE = sample.xsq
POINT-RANGE = 1 588
SIGMA = 0.05
```

To edit an existing one-XRD DAT in Python, open it with `rmc_dat.init()` and call `set_exp_filename("sample.xsq")`, `set_exp_range(1, 588)`, and `set_sigma_factor(0.05)`.

The [DAT editing guide](docs/en/tutorial/input_editing.md) covers experimental inputs, FNC, topology, constraints, and potentials with their Python equivalents.

### Non-periodic spherical samples

Build RMC_POT v2023.1 on Linux with `make NOPER=0`, then run `rmcp_nop.exe sample`. Number density is `N/(4πR³/3)`, where `N` is the CFG atom count and `R` is the sphere radius. Fixed format requires the density on line 2 and the radius immediately after the thread count. Free format uses matching `NDENS` and `[ NOPER ] SAMPLE-RADIUS` values. RMC_POT recalculates the radius when the specified density and radius disagree.

In Python, prepare an atomic `sample.cfg` and use `set_sphere_radius(25.0, recentre=False)` to write the radius and sphere density together. Use `set_density_from_sphere_radius(25.0)` to recalculate the density alone. See the [non-periodic input guide](docs/en/guide/input.md#noper) for the configuration, histogram parameters, incompatible features, and the zero-dataset launcher limitation.

Periodic calculations use the cell volume. For a non-periodic run, center the sample and use a full box length of `4R` in v2023.1. The radial histogram accounts for shells cut by the sphere surface. For example, a 25 Å radius and a 0.1 Å bin width give 250 bins with no shift. Set xmax to 0.5. On the first run, check the non-periodic banner, effective radius, box size, and bin width in the log. Leave FNC, bonded and nonbonded potentials, and AENET disabled.

### Example: Free-Format Coordination / Qn Constraints

In the free format, structural constraints can be configured directly from Python.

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
