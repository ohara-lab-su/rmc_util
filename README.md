# rmc_util

[![en](https://img.shields.io/badge/lang-en-red.svg)](./README.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](./README.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

`rmc_util` is the **Python package that provides the RMC_POT stage of the integrated RMC–DFT workflow**. It was split out of `rmc_dft`. When `rmc_dft` alternates RMC_POT and VASP, `rmc_util` prepares inputs, sets structural constraints, runs RMC_POT, analyzes results, and converts between CFG and POSCAR for structure transfer. The same API and scripts also support standalone RMC_POT calculations.

RMC–DFT aims to build atomic structures consistent with experimental data and improve and evaluate them using DFT relaxation based on energies and forces, machine-learned potentials, and classical molecular dynamics (MD). The current coupled workflow centers on alternating RMC_POT and VASP. The RMC stage supports configuring classical potentials and pretrained AENET models. Extending the DFT stage, training potentials, and integrating classical MD into the coupled workflow are areas for future development. [Goals and package architecture](docs/en/guide/architecture.md#rmc-dft-design)

The coupled workflow is distributed as `rmc_dft`, and the VASP tools extracted from it are distributed separately as `vasp_util`. [rmc_dft on PyPI](https://pypi.org/project/rmc-dft/) · [vasp_util on PyPI](https://pypi.org/project/vasp-util/) · [Ohara Lab software](https://ohara-lab-su.github.io/)

**For generating initial structures, the separately published [`packmol_util`](https://github.com/ohara-lab-su/packmol_util) can also be used.** In addition to generating amorphous structures from composition, density, and atom count, it supports generating FNC files for RMC_POT. Both packages can be used independently.

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

**v0.2.12** Select PuReMD charge models through free-format DAT and Python.
[PuReMD and LAMMPS examples](#select-a-built-in-reaxff-evaluator) · [Changelog](CHANGELOG.md#v0212-2026-12-24)

**v0.2.8** Set a generated-move limit in either DAT format with
`RmcPotDat.set_last_gen()`. [Changelog](CHANGELOG.md#v028)

**v0.2.7 bug fix** Argument-free plotting can match a DAT file to its output
when the `aaa` output is absent and `config.yml` is empty.
[Changelog](CHANGELOG.md#v027)

**v0.2.6 bug fix** Restores the default overlay of calculated and normalized
experimental S(Q) in `plot_fit.py`. [Changelog](CHANGELOG.md#v026)

**v0.2.5** `rmc_util install list` shows deployment commands, and
`plot_fit.py` lets you select a dataset and column. [Changelog](CHANGELOG.md#v025)

**v0.2.4** Choose how a compatible RMC_POT executable responds to a PuReMD
QEq warning. [PuReMD setup](docs/en/puremd.md) · [Changelog](CHANGELOG.md#v024)

**v0.2.1** `rmc_util` now includes a periodic ReaxFF evaluator and persistent worker using xreac 0.10.0. We modified RMC_POT++ v2023.1 in C++ to create an rmc_util-compatible build that evaluates whole-cell energies during RMC trials. [xreac selection, implementation and reproduction](README_xreac.md) · [CHANGELOG](CHANGELOG.md#v021)

**v0.2.0** reworks execution and structure transfer after the package split, covering both standalone RMC execution and archiving and the RMC stage within RMC-DFT. [Changelog](CHANGELOG.md#v020)

**v0.1.28** makes immediate and deferred DAT saving consistent across both formats. [Changelog](CHANGELOG.md#v0128)

**v0.1.27** changes the default CIF-to-POSCAR element order to the order each element first appears in the CIF atom sites. Use `--sort` to reproduce the previous alphabetical order. [Changelog](CHANGELOG.md#v0127)

### Installation

With Python 3.10 or later, install the package published on PyPI using the following command.

```bash
pip install rmc-util
```

The project name on PyPI is `rmc-util`, whereas the package name used from Python is `rmc_util`.

```python
from rmc_util import RmcPot, RmcPotDat, RmcPotHst
```

See the [setup guide](https://ohara-lab-su.github.io/rmc_util/en/guide/installation.html)
for source installation and template deployment on Python 3.6.

Starting with 0.2.1, the regular distribution installs bilingual READMEs, changelogs, Pages sources, the [worker test](example/test_reaxff_worker.py), the [RMC_POT v2023.1 integration patch](reproduction/xreac/rmc_pot-2023.1.patch) and SHA-256 checksums under `share/rmc_util/`. [Section 2 of the xreac guide](README_xreac.md) covers file discovery, recovery and building. Supply upstream RMC_POT, xreac 0.10.0 and the force field separately.

<a id="python36-setup"></a>

[Deploy templates on Python 3.6](https://ohara-lab-su.github.io/rmc_util/en/guide/installation.html#python36-setup)

<a id="rmc-pot-build-options"></a>

### RMC_POT compile options

Unpack the RMC_POT v2023.1 Linux sources and run the appropriate command in `Source/`. The executable names below apply when each option is specified on its own. In the supplied Makefile, passing the option with `=0` enables it. Run `make clean` before rebuilding in the same `Source/` directory with different options.

| Calculation | Build command | Executable | Startup check |
| --- | --- | --- | --- |
| Non-periodic spherical sample | `make NOPER=0` | `rmcp_nop.exe` | `_NO_PERIODIC option is ON` |
| Qn / SNC (second-neighbor coordination constraint) | `make AGC=0` | `rmcp_agc.exe` | `_ADVANCED_GEOM_CONST option is ON` |
| Pretrained AENET | `make AENET=0` | `rmcp_ann.exe` | `AENET option is ON` |

The supplied AENET build links `libaenet.a`, `liblbfgsb.a`, the Fortran runtime, and BLAS. Set `LIB_AENET` to match the library paths in your environment. The v2023.1 AENET build requires `[ AENET ]`. Select a binary built without AENET for runs with no potential, SHIK, or Thomas.

**With the bundled launcher**, use one of the following settings in the working directory's `config.yml`. Replace `/path/to/Source/` with your build directory.

```yaml
rmc_bin: "/path/to/Source/rmcp_nop.exe"  # Non-periodic
# rmc_bin: "/path/to/Source/rmcp_agc.exe"  # Qn / SNC
```

**To run RMC_POT directly**, open the calculation directory containing `sample.cfg` and `sample.dat` and pass the basename `sample` to the appropriate executable.

```bash
/path/to/Source/rmcp_nop.exe sample  # Non-periodic
# /path/to/Source/rmcp_agc.exe sample  # Qn / SNC
```

Non-periodic input can use fixed or free DAT format. Qn / SNC requires `[ SNC ]` in a free DAT. See the input examples in this README. [Build details](docs/en/guide/installation.md#rmc-pot-build-options)

### Installing the Launcher and Configuration Files

`rmc_util install`, `rmc_util install all`, and `rmc_util install script` all deploy `rmc.py`, `rmc_init.py`, `config.yml`, four plotting scripts, and three structure conversion scripts to the current directory.

```bash
rmc_util install
rmc_util install list
rmc_util install plot_fit.py
rmc_util install cif2poscar
rmc_util install config
```

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`rmc_util install list` shows each file’s deployment command and purpose.
The existing `rmc_util list` shows the same table.
For an individual file, the `.py` and `.yml` extensions are optional. For example, `plot_fit` and `plot_fit.py` select the same file, as do `config` and `config.yml`.

On POSIX systems, copied `.py` files are executable. Existing files with the same names are skipped. To explicitly overwrite them, run:

```bash
rmc_util install --force
```

Set the executable and experimental data in `config.yml` and edit calculation parameters in `rmc_init.py`. Updating the package does not automatically update deployed files. Once the inputs are ready, run `python rmc.py` in the same working directory.

### Convert structure files

```bash
python cif2poscar.py sample.cif aaa Ni,Fe,O  # sample.cif → aaa.vasp
python poscar2cfg.py aaa.vasp aaa          # aaa.vasp → aaa.cfg
python cfg2poscar.py aaa Ni,Fe,O           # aaa.cfg → aaa.vasp and POSCAR
```

`rmc_util` reads atomic CFG files for standalone RMC use. The CFG-to-VASP script calls `rmc_util.util.cfg2poscar` directly. The reverse conversion uses `rmc_dft`. In CFG-to-VASP conversion, the original routine reads the CFG, converts the half-cell vectors and centered coordinates, and writes VASP output in one function. For POSCAR input, `vasp_util.VaspPoscar` reads Direct or Cartesian coordinates and supplies fractional coordinates to the CFG writer.

By default, `cif2poscar.py` groups coordinates in the order each element first appears in the CIF atom sites. Use `python cif2poscar.py --sort sample.cif aaa` for the previous alphabetical order. Specify the order as shown above to match a VASP POTCAR or RMC CFG type order. CIF conversion stops if a site has an occupancy other than 1 or if multiple sites share a position. It reports site occupancy information and atom counts by element on conversion. CFG conversion writes a named `.vasp` file and copies it to `POSCAR`. [Conversion command arguments](docs/en/guide/installation.md#structure-conversion)

### Separation of Execution Processing and Calculation Conditions

The RMC execution system separates **execution processing maintained by the package** from **parameters edited for each calculation**. The execution logic remains in the package, while working directories contain the launcher and calculation settings.

- `src/rmc_util/runners/run_rmc.py`: RMC execution processing maintained within the package. It is not copied into individual working directories.
- `scripts/rmc.py`: The launcher prepares the configuration and log, calls `run_rmc_init()`, and passes `config`, `rmc_log`, and `rmc_dat` to the runner.
- `scripts/rmc_init.py` is the editable calculation-parameter template. `rmc.py` applies its settings and passes them to the package runner.
- `scripts/config.yml` is the configuration template that `rmc.py` reads at startup.
- `src/rmc_util/install.py` copies the bundled files into the working directory.
- `next_log_dir_name()` in `find_next_log_index.py`: Searches existing log directories each time to determine the next name. Numbering **starts at 0**, and there is no centrally managed counter. This naming convention associates calculation conditions and execution scripts with their saved results.

The repository-root `scripts/` directory holds editable files for distribution and has a different role from `runners/` inside the Python package. Changes to the runner take effect when the package is updated.

The standalone `rmc.py` launcher uses `rmc_util.runners.run_rmc` and numbers automatic archives from the `logN_rmc` history. The `rmc_dft` runner manages shared numbering and structure transfer for coupled calculations. Both paths launch the solver through `RmcPot.run()`.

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

For stock features, Python prepares the inputs and RMC_POT evaluates the energies during trial moves. Select an input in the bundled `rmc_init.py` according to the calculation.

SHIK uses distance-dependent pair tables without a fixed bond list. Thomas preserves known framework connectivity using harmonic TOP bonds and angles and built-in LJ and Coulomb terms. The bundled Thomas example omits the Urey–Bradley term. Use `ThomasPotential.make_bonds_from_cfg()` to inspect the bond list and identify atoms missing their required bonds. [SHIK paper](https://doi.org/10.1063/1.5079663) · [Thomas paper](https://doi.org/10.1016/j.micromeso.2020.110119) · [AENET paper](https://doi.org/10.1016/j.commatsci.2015.11.047)

For xreac, single-point evaluation runs in Python. The xreac build of RMC_POT calls the persistent `rmc_util` worker during trials. [xreac selection, implementation and reproduction](README_xreac.md)

`ReaxffPotential` uses unmodified xreac v0.10.0 to evaluate the total energy and partial charges for an atomic CFG or periodic coordinates and a parameter file. It excludes inactive bond-order terms before exponentiation and skips force evaluation. The compatible build sends all trial coordinates to the worker after distance checks and updates its reference only upon final acceptance. [ReaxFF usage](docs/en/potentials.md#reaxff-standalone)

Run `make AGC=0` in `v2023.1_xreac_server/Source`. Set `rmc_bin` to the absolute path of `rmcp_xreac_agc.exe` and set `RMC_XREAC_FFIELD` and `RMC_XREAC_SIGMA`. It starts `python -X utf8 -m rmc_util.runners.reaxff_worker` automatically. [Persistent worker protocol](docs/en/potentials.md#reaxff-worker)

### Select a built-in ReaxFF evaluator

PuReMD and LAMMPS use separate executables. Both require a neutral
periodic cubic cell, fixed atom counts and types, and disabled swaps.
Match `CHEMICAL-SYMBOLS` to the CFG type order. Relative force-field
paths are based on the calculation directory. The unit of the square
of the weight σ is kcal/mol. When generating input with Python,
call `rmc_dat.init(use_free_format=True, prefer_existing=False)` and
`rmc_dat.set_element_info(config.element_info)` first for either edition.
Set the sample's experimental data, constraints, distances, and stop
condition, save the DAT, and run `python rmc.py`. Select one evaluator
for each calculation.

#### ReaxFF with PuReMD

Set `rmc_bin` in `config.yml` to the absolute path to
`rmcp_puremd_agc.exe`. This is an excerpt from the `[GENERAL]` section
of a `#003` free-format DAT.

```text
PUREMD-REAXFF = 1
PUREMD-REAXFF-FILE = ffield
PUREMD-REAXFF-SIGMA = 0.10
PUREMD-REAXFF-TOTAL-CHARGE = 0
PUREMD-REAXFF-CHARGE-MODEL = QEQ
PUREMD-REAXFF-QEQ-FAILURE = STOP
PUREMD-REAXFF-DEBUG = 1
```

To generate the settings in Python, add these calls inside
`run_rmc_init()` in `rmc_init.py`.

```python
rmc_dat.set_puremd_potential(force_field="ffield", sigma=0.10, total_charge=0.0)
rmc_dat.set_puremd_charge_model("QEQ")
rmc_dat.set_puremd_qeq_failure("STOP")
rmc_dat.set_puremd_debug(True)
```

Match the force field to `QEQ` (default), `EE`, or `ACKS2`. Model
selection requires `rmc-util` 0.2.12 and the [PuReMD edition of RMC_POT v0.1.1](https://github.com/ohara-lab-su/rmcpot_relaxFF/releases/tag/v0.1.1)
or later. The iteration-limit response is `STOP`, `RETRY` once, or
`CONTINUE`. The evaluator's debug setting emits `PUREMD_TRIAL`.
RMC_POT accepts the aliases written by the existing API, including
`USE-PUREMD` and `PUREMD-FILE`.

#### ReaxFF with LAMMPS

Point `rmc_bin` to the absolute path to `rmcp_lammps_agc.exe`.
Set these keys in the `[GENERAL]` section of the free-format DAT.

```text
LAMMPS-REAXFF = 1
LAMMPS-REAXFF-FILE = ffield
LAMMPS-REAXFF-SIGMA = 0.10
LAMMPS-REAXFF-DEBUG = 1
```

Use these Python calls with `rmc-util` 0.2.11 or later.

```python
rmc_dat.set_lammps_potential(force_field="ffield", sigma=0.10)
rmc_dat.set_lammps_debug(True)
```

The LAMMPS edition of RMC_POT uses zero total charge and
`qeq/reaxff`. It stops if the iteration counts cannot rule out
reaching the limit. Trial diagnostics are labeled `LAMMPS_TRIAL`.

[Classical-potential setup guide](docs/en/potentials.md#configure-reaxff) · [PuReMD implementation and reconstruction](docs/en/puremd.md)

### Pair tables and pretrained potentials

SHIK uses `set_pair_potential()` in both formats. Fixed format writes potential number `10` and the positional table records. The section names below refer to free format.

| Bundled example | Direct DAT editing | Python setup |
| --- | --- | --- |
| Pretrained AENET | In `[ AENET ]`, add one `IND_ANN-FILE_TYPE-NAME = 1 Si.nn Si` entry per atom type. `SIGMA = 1.0`, `AENET-STEP = 1`, and `WRITE-ATOMIC-ENERGY = 1` set the example weight, reevaluation interval, and per-atom energy output. Omitting `CUTOFF-AENET` uses the model's cutoff. | `set_aenet_potential(potentials=[(1, "Si.nn", "Si"), (2, "O.nn", "O")], sigma=1.0, aenet_step=1, write_atomic_energy=True)`. Match the CFG type order and use an AENET-enabled executable. [DAT and Python examples](docs/en/tutorial/constraints.md#aenet-dat) |
| SHIK external pair tables | In `[ NBPOT ]`, set `NB-TYPE = TABULATED`, `CUTOFF-TAB = 10`, and one `IND_SIGMA_FILE` per pair with its index, weight, and table filename. Use `FNC-TYPE = NONE`. | Generate distance–eV tables with `ShikPotential(atom_counts).make_potential()` and register them with `set_pair_potential(tables=..., cutoff=10.0, energy_scale=1.0, sigma=...)`. Use `partials=` for existing tables. [SHIK setup](docs/en/potentials.md#shik-zeolite) |
| Thomas TOP and LJ | Use `[ GENERAL ] FNC-TYPE = NONE` and `[ BPOT ]` with the matching `.top` file. In `[ NBPOT ]` set `NB-TYPE = LJ`, `NGR-TYPES`, `CUTOFF-VDW_COUL`, `LJ-SIG-AMEAN`, `LJ-EPS-GMEAN`, and the weights. | Use `ThomasPotential.from_cfg()` or `from_file()`, then `make_potential()` and `topology.write()`. Set the DAT with `set_fnc_switch(4)` and `set_lj_potential(**lj_settings)`. [Thomas setup](docs/en/potentials.md#thomas-zeolite) |

Select the matching block for SHIK or Thomas. Use free format for the Thomas Python example. These examples run without AENET. Match SHIK table units to the weight and use the chosen Thomas model's TOP type order and bond exclusions.

The bundled SHIK example explicitly sets `energy_scale=1.0` and `cutoff=shik.cutoff` (10 Å). Use `prefer_existing=False` for a new calculation and `True` to continue using saved DAT settings and tables. See [potential selection and setup](docs/en/potentials.md) for the Linux v2023.1 threshold affecting old kJ-per-pair tables, the Thomas topology and weight setup, and the limits of external tables.

This allows calculation conditions to be assembled or changed by higher-level scripts instead of manually rewriting `.dat` files for each RMC run.

**Bundled classical-potential examples.** Use a fresh DAT with `prefer_existing=False`. Select the DAT format for SHIK and use free format for the Thomas Python example. Match the CFG type order. Fixed-format SHIK uses `config.element_info`. Free-format SHIK uses `set_element_info()` or `config.element_info`. Thomas also uses `config.element_info`. Use the atom counts in the actual CFG for SHIK.

```python
from rmc_util.potential_shik import ShikPotential

shik = ShikPotential({"Si": 488, "Al": 12, "O": 1000, "Na": 12})
rmc_dat.set_pair_potential(
    tables=shik.make_potential(),
    cutoff=shik.cutoff,
    energy_scale=1.0,
    sigma=0.237009665774,
)
```

For hand-edited SHIK tables, write the point count on line 1, a comment on line 2, then evenly spaced distances [Å] and energies [eV]. For example, `IND_SIGMA_FILE = 1 0.237009665774 Si-Si.tabpot` selects the first pair. With four atom types, register all ten pairs in order `11, 12, 13, 14, 22, 23, 24, 33, 34, 44`.

When enabling the Thomas example, set the chosen `thomas_potential_sigma` in `config.yml`. The example selects bond candidates from the CFG and saves a new TOP with the same basename. To use verified bonds, replace the constructor call with `ThomasPotential.from_file("thomas_network.json")`. In that JSON, `elements` lists elements in CFG atom order and `bonds` lists pairs of one-based atom indices.

```python
from rmc_util.potential_thomas import ThomasPotential
from rmc_util.util.zeolite import ZeoliteCutoffs

thomas = ThomasPotential.from_cfg(
    f"{config.cfg_name}.cfg",
    config.element_info,
    cutoffs=ZeoliteCutoffs(si_o=(1.40, 1.90), al_o=(1.55, 2.10)),
)
topology, lj_settings = thomas.make_potential(
    config.cfg_name,
    cutoff=12.0,
    exclusions=2,
    sigma=config.thomas_potential_sigma,
)
topology.write()
rmc_dat.set_fnc_switch(4)
rmc_dat.set_lj_potential(**lj_settings)
```

For direct editing, specify bonds, angles, charges, and exclusions in the TOP file matching the CFG. Enable TOP with `[ BPOT ]` in the free DAT. The LJ example below assumes the TOP force-field types occur in the order `Si, Al, O_Si, O_Al, Na`. The four elemental types in the CFG use two distinct oxygen types in the force field. Replace the example `SIGMA-OVERALLPOT = 1.0` with the chosen weight.

```text
[ BPOT ]

[ NBPOT ]
NB-TYPE = LJ
NGR-TYPES = 5
CUTOFF-VDW_COUL = 12 12
LJ-SIG-AMEAN = 3.92 3.92 3.15 3.15 2.43
LJ-EPS-GMEAN = 2.51 2.72 0.64 0.64 0.67
SIGMA-OVERALLPOT = 1.0
LJ-POW = 12
1-4-SCALE-VDW_COUL = 1 1
```

#### FNC and Topology

`RmcPotDatFnc` handles creating, reading, editing, validating, and writing FNC data. Distance ranges for each constraint type, neighbors of each atom, and atom pairs can be manipulated from Python.

`RmcPotDatTop` provides functionality for constructing and editing RMC_POT topology from Python. It handles molecules, atoms, bonds, angles, dihedrals, exclusions, virtual sites, and other data, and can validate topology.

| Operation | Fixed DAT | Free DAT | Python |
| --- | --- | --- | --- |
| Distance FNC | FNC switch `3`, on line 23 in the standard one-XRD layout without extra constraints. | `[ GENERAL ] FNC-TYPE = MOVE_IN` | `set_fnc_switch(3)` uses pair definitions and distance ranges in `sample.fnc`. |
| TOP bonds and angles | FNC switch `4`. Use an executable built with the required options. | `[ GENERAL ] FNC-TYPE = NONE` and `[ BPOT ]` | `set_fnc_switch(4)` with `sample.top` or the applicable topology input. |
| Edit only FNC distance ranges | Change the type-specific `rmin` and `rmax` in the matching `.fnc` header. | Same `.fnc` format. | `set_fnc_distance_ranges({1: (1.20, 1.80)})` updates the type-1 distances [Å], preserves pair assignments, and saves the `.fnc`. |
| Disable FNC and TOP | Set the FNC switch to `0` | Use `FNC-TYPE = NONE` and omit `[ BPOT ]` | This is the template default. Use `set_fnc_switch(0)` to clear an existing distance FNC or TOP selection. |

To switch from TOP (mode 4) to distance FNC (modes 1–3) in free format, first call `set_fnc_switch(False)` to remove `[ BPOT ]`. `set_fnc_distance_ranges()` writes to the existing `.fnc` file regardless of the DAT autosave setting. [Options in both formats](docs/en/guide/constraints.md#fnc-dat-api)

To edit distance ranges by hand in `sample.fnc`, put the type count and the type-ordered lower and upper bounds [Å] on the three lines following `No. of possible rmin-rmax pairs:`. With only type 1, those lines are `1`, `1.20`, and `1.80`. To switch to TOP, prepare `sample.top` and set equilibrium bond lengths there. [Direct FNC and TOP setup](docs/en/tutorial/input_editing.md#fnc-top-settings)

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
)

rmc_dat.init(
    use_free_format=False,  # Fixed format.
    prefer_existing=False,
)

rmc_dat.set_comment("SiO2 sample")
rmc_dat.set_density(0.0665715652)
rmc_dat.set_cutoffs([2.40, 1.25, 2.10])
rmc_dat.set_maximum_moves([0.01, 0.01])
rmc_dat.set_r_spacing(0.025)
rmc_dat.set_time_and_save(15, 1)
rmc_dat.set_data_flags([0, 0, 1, 0])
rmc_dat.set_exp_filename("sample.xsq")
rmc_dat.set_exp_range(1, 588)
rmc_dat.set_xray_weights()
rmc_dat.set_scale_factor(1.0)  # Subtract 1 from S(Q) in column 2.
rmc_dat.set_sigma_factor(0.05)
rmc_dat.write()
```

This example uses `auto_write=False` and creates `sample.dat` with the final `write()`. With the default `auto_write=True`, setters that support immediate saving write and reload the DAT as they run, so a final `write()` is unnecessary. Use `write()` after deferred edits or free-format edits through `add()`. To open a saved file, call `rmc_dat.init()` on a new editor. The file supplies its format and values. Config supplies defaults when generating a new DAT. An explicit format passed to `init()` that conflicts with the existing file raises an error.

When a feature requires free format, set `use_free_format=True` and use `set_element_info()` to specify the CFG type order. `prefer_existing=False` backs up an existing DAT as `.dat.bak_init`. Use `rmc_dat.is_free_format` to check the selected format. `CONTINUE_NUMBERED_INIT` is a Python setting that controls whether RMC–DFT reuses a numbered init on the next run.

Edit existing `EXP` and `COORD` entries by index. Independent edits can be reordered. Prepare the target `EXP` for a new dataset, and select its file before validating or registering external weights. The last coefficient-mode setter takes effect for a given X-ray dataset. Clear AENET before switching to LJ. [DAT saving and call order](docs/en/api/rmc_pot_dat.md#dat-save-order)

### Editing DAT files directly

The fixed-format line positions below refer to the bundled one-XRD input. Changing the number of experimental or constraint records moves subsequent lines. For free format, begin the DAT with `#003` and place the entries in the indicated sections.

Select the relevant calls in the bundled `rmc_init.py`. When switching between FeSiB, Li₃PO₄, SiO₂, zeolite, and LiSPC, replace the title, number density, pair-ordered cutoffs, type-ordered move limits, data file, and point range together. If several calls set the same field, the last call replaces that value. In free format, also specify the chemical symbols in CFG type order.

| Example to use | What to change in `rmc_init.py` |
| --- | --- |
| Create or reuse a DAT | For a new DAT, use `init(use_free_format=..., prefer_existing=False)`. To reuse a DAT, enable the opening `init()` and `return True` example. Place any setters between them. If using `auto_write=False`, also place `write()` there. |
| X-ray file with weights | Set `set_exp_filename()` and `set_exp_range()` together. Use `set_xray_weights()` for file coefficients or `set_calculated_xray_weights(True)` for RMC_POT calculation in free format. Use the X-ray table to choose subtraction and background settings. |
| Non-periodic | Disable the periodic `set_density()` and `set_r_spacing(0.025)` calls and enable the non-periodic radius, bin width, shift, and xmax examples. Disable FNC, TOP, and potentials. |
| Distance FNC or TOP | Choose `set_fnc_switch(3)` or `set_fnc_switch(4)`. The `set_fnc_distance_ranges()` example applies to the distance FNC input. |
| SHIK | Enable the SHIK block in fixed or free format. |
| AENET, Thomas, or PuReMD | Select free format and enable the chosen block. |
| Angle, coordination, or Qn / SNC | Select the free-format calls and use different `index` values for distinct constraints of the same kind. For fixed-format angle or coordination constraints, edit the records shown below directly. |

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

#### Fixed DAT, free DAT, and Python mapping

This example uses all 1,065 points in `Ni3Fe1_08W.xsq` for one XRD dataset. In a standard build, use a subtraction constant of `1.0` when the second column is `S(Q)`, or `0.0` when it is already `S(Q)-1`.

| Operation | Fixed DAT | Free DAT | Python `RmcPotDat` |
| --- | --- | --- | --- |
| Select data and points | Put `0 0 1 0` on the dataset count line. Start the XRD block with `Ni3Fe1_08W.xsq` and `1 1065` | In `[ EXP ]`, set `TYPE = XRD`, `DATAFILE = Ni3Fe1_08W.xsq`, and `POINT-RANGE = 1 1065` | For a prepared XRD block, call `dat.set_exp_filename("Ni3Fe1_08W.xsq")` and `dat.set_exp_range(1, 1065)` |
| Use the file's right-hand columns | Always reads these columns | Set `READ-COEFFS = 1` in the XRD block | `dat.set_xray_weights()`. In free format, `dat.set_calculated_xray_weights(False)` also switches back to file weights |
| Have RMC_POT calculate coefficients | Fixed format uses file weights | Set `READ-COEFFS = 0` in the XRD block and put `CHEMICAL-SYMBOLS = Ni Fe` in CFG type order under `[ GENERAL ]` | In free format, call `dat.set_element_info(["Ni", "Fe"])` and `dat.set_calculated_xray_weights(True)`. This also switches from previously selected file weights |
| Set the subtraction constant and residual weight | Put `1.0` on line 3 of the XRD block and `0.01` on line 4 as an example σ | Set `CONST-SUBTRACT = 1.0` and `SIGMA = 0.01` in the XRD block | `dat.set_scale_factor(1.0)` and `dat.set_sigma_factor(0.01)` |
| Disable amplitude renormalization and background correction | Set lines 5 through 8 of the XRD block to `.false.` | Set `RENORM = 0` and `POLY-BACK-FLAGS = 0 0 0 0` in the XRD block | `dat.set_amplitude_scaling(False)`, `dat.set_constant_background(False)`, `dat.set_linear_background(False)`, and `dat.set_quadratic_background(False)` |

These four settings correspond to physical lines 15–18 in the standard fixed DAT with one XRD dataset. The numbered getters and setters for these four settings were removed in v0.1.23. [Old and new method names](docs/en/api/rmc_pot_dat.md#xray-fit-corrections)

When `READ-COEFFS` is omitted, `#002` uses file weights and `#003` uses coefficients calculated by RMC_POT. Calling the calculation switch in fixed format logs a warning. To reorder columns by hand, save a separate copy of the experimental file and reference that copy in the DAT. [Complete fixed and free XRD blocks and Python examples](docs/en/tutorial/input_editing.md#xray-dat)

### Non-periodic spherical samples

Use the non-periodic executable from the [compile options](#rmc-pot-build-options) section. Leave FNC, bonded and nonbonded potentials, and AENET disabled. Leave `set_aenet_potential()` commented out in the bundled `rmc_init.py`. Check the effective radius, box dimensions, and bin width at startup.

#### Radius and number-density calculation examples

These examples use `N = 5389` atoms, a bin width of `Δr = 0.1 Å`, zero bin shift, and no recentering. The sphere is centered at the origin. The listed farthest distances are measured after RMC_POT sets the box length to four times the effective radius and before it scales the coordinates.

| Case | Input and initial configuration | Effective values and behavior in RMC_POT v2023.1 |
| --- | --- | --- |
| A. Radius omitted | Omit the radius record or `SAMPLE-RADIUS` | Both formats require a radius. RMC_POT does not determine a bounding sphere from the atomic coordinates. |
| B. Only density omitted | Free format with a 25 Å radius and a 100 Å full CFG box length. Omit both `NDENS` and `HALFBOX` | RMC_POT calculates number density using one quarter of the CFG box length. The effective radius is 25 Å and the number density is 0.082337855 Å⁻³. |
| C. Matching radius and density, configuration fits | Radius 25 Å, number density 0.082337855 Å⁻³, farthest atom at 24.997 Å | RMC_POT uses the input radius and density. At this distance it applies no coordinate scaling. |
| D. Specified density conflicts with radius | Radius 25 Å, number density 0.09119 Å⁻³ | RMC_POT uses the specified density, giving an effective radius of about 24.163367 Å. It sets the box length from that radius before checking the coordinates. |
| E. An atom lies outside the specified sphere | Radius 25 Å, number density 0.082337855 Å⁻³, farthest atom at 28 Å | RMC_POT keeps the radius, density, and atom count and uniformly shrinks the coordinates until the farthest atom is at 24.995 Å. |
| F. The configuration fits well inside the sphere | Radius 25 Å, number density 0.082337855 Å⁻³, farthest atom at 20 Å | RMC_POT keeps the radius, density, and atom count and uniformly expands the coordinates until the farthest atom is at 24.995 Å. |

Sphere number density is `N/(4πR³/3)`, and the radius implied by a specified density is `(3N/(4πρ))^(1/3)`. The target in cases E and F is `R − Δr/20 = 24.995 Å`.

#### Radius and density in fixed DAT, free DAT, and Python

In this table, the fixed DAT radius record follows the thread count. In free DAT, `NDENS` and `HALFBOX` belong in `[ GENERAL ]`. To edit an existing DAT in Python, open it with `dat.init()` and apply the relevant setters. If using `auto_write=False`, finish with `dat.write()`.

| Case | Fixed DAT | Free DAT | Python `RmcPotDat` |
| --- | --- | --- | --- |
| A. Radius omitted | The radius record is required | `SAMPLE-RADIUS` is required for non-periodic input | Supply the radius in Å to `set_sphere_radius()` |
| B. Density omitted | Number density on physical line 2 is required. For the 25 Å example, enter `0.082337855` | Keep `SAMPLE-RADIUS = 25.0` and remove both `NDENS` and `HALFBOX` | For density derived from the CFG box length, edit the free DAT directly and open it with `dat.init()`. `set_sphere_radius(25.0)` writes an explicit density |
| C, E, F. Match density to radius | Put `0.082337855` on physical line 2 and `25.0 0` on the radius record | Set `NDENS = 0.082337855` and put `SAMPLE-RADIUS = 25.0` and `RECENTRE-SPHERE = 0` in `[ NOPER ]` | `dat.set_sphere_radius(25.0, recentre=False)`. These three cases differ in their CFG coordinates |
| D. Specified density changes effective radius | Put `0.09119` on physical line 2 and `25.0 0` on the radius record | Set `NDENS = 0.09119` and put `SAMPLE-RADIUS = 25.0` in `[ NOPER ]` | Call `dat.set_sphere_radius(25.0)` then `dat.set_density(0.09119)` to demonstrate the result of replacing the density |
| Update density only | Update physical line 2 and keep the radius record | Update `NDENS` and keep `SAMPLE-RADIUS` | If the radius is already 25 Å, use `dat.set_density_from_sphere_radius(25.0)` |

To enable recentering, use 1 as the second value on the fixed radius record, `RECENTRE-SPHERE = 1` in free DAT, or `recentre=True` in Python. At a radius of 25 Å, zero shift and a 0.1 Å bin width give 250 bins. Set xmax to 0.5. Use physical lines 5, 24, and 25 in the standard fixed one-XRD layout, or `R-SPACING = 0.1`, `BIN-SHIFT = 0`, and `XMAX-FACTOR = 0.5` in free DAT. In Python use `set_r_spacing(0.1)`, `set_initial_bin_shift(0)`, and `set_xmax_used(0.5)`. See Pages for detailed CFG setup and fixed layouts with zero or one XRD dataset. [Calculation examples](docs/en/guide/input.md#noper-calculation) · [DAT and Python examples](docs/en/guide/input.md#noper-dat-python)

### Example: Free-Format Coordination / Qn Constraints

In the free format, structural constraints can be configured directly from Python.

Edit the COS and COORD records directly for fixed format. In free format, enter distances in Å, fractions from 0 to 1, and Python `index` values starting at zero within each section type. For SNC, use the Qn / SNC executable from the [compile options](#rmc-pot-build-options) section. In the zeolite example, Si and Al can both be second-neighbor candidates. To exclude Al–O–Al, remove Al from the Al-centered second-neighbor list. [Fixed and free angle and coordination examples](docs/en/tutorial/input_editing.md#geometry-dat) · [SNC in DAT and Python](docs/en/tutorial/constraints.md#snc-dat)

**Fixed DAT.** In the bundled one-XRD layout, replace the COS, COORD, and average coordination count records immediately after the XRD block with the following five records. They set the COS count and bin width, the angle distribution, the COORD count and its neighbor and subconstraint counts, the fourfold coordination record, and the average coordination count. Leave the potential and FNC records after this block. Edit subsequent records at their actual positions after adding constraints. SNC requires free format.

```text
1 0.05
1 1 2 2 1.40 1.40 1.90 1.90 109.47 0.12 0.01
1 1 1
1 2 1.40 1.90 4 1.0 0.01
0
```

**Free DAT.** The same angle and first-shell coordination examples use `[ COS ]` and `[ COORD ]`. Include `[ SNC ]` only when using the second-neighbor constraint.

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

[ SNC ]
CTYPE_FTYPE_FROM_TO = 1 2 1.45 1.80
STYPE_FROM_TO = 1 1.45 1.80
COORDNUM_FRACT_SIGMA = 4 1.0 0.04
```

**Python.** The example below configures all three constraints. Enable the calls needed for the calculation. To use the bundled SiO₂ Q5, Q4, and Q3 distribution, replace the single Q4 call with `(coordination number, fraction, σ) = (5, 0.002, 0.04), (4, 0.994, 0.04), (3, 0.004, 0.04)` at indices 0, 1, and 2. In a hand-edited DAT, write three separate `[ SNC ]` blocks with the corresponding `COORDNUM_FRACT_SIGMA` values.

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
    use_free_format=False,  # For new input. Existing DAT files keep their format.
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

This example shows the RMC operations available to a coupled workflow. In the alternating RMC–DFT workflow, `rmc_dft` passes the RMC structure to VASP and feeds the VASP-relaxed structure into the next RMC run. [Goals and package architecture](docs/en/guide/architecture.md#rmc-dft-design)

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

If this software is useful as a reference for research or contributes to research results, we would appreciate an acknowledgment of “Ohara Lab, Shimane University” in publications or other research outputs.

## Standalone runs and continuation

`rmc.py` calls `rmc_init.py` at each launch. To continue, use the existing CFG and select reuse explicitly in the init file if needed for the DAT. Standalone calculations leave their outputs in the working directory. To archive, call `RmcPot.postprocess(log_dir=...)` or enable `postprocess=True` in the launcher.

With archiving enabled and no explicit destination, the standalone runner numbers the archive from existing `logN_rmc` directories. After Ctrl+C it waits for the solver to stop before archiving. Shared numbering and placement of the next `POSCAR` in an RMC–VASP run belong to `rmc_dft`.

[Standalone run and continuation guide](docs/en/guide/workflow.md)
