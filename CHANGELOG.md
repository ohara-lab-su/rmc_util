# Changelog

[![en](https://img.shields.io/badge/lang-en-red.svg)](./CHANGELOG.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](./CHANGELOG.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

## v0.3.6 (2026-12-31)

In v0.3.5, fixed-format DAT editing was limited to the first dataset and
format detection reverted to a property. This patch restores the v0.3.0
library, bundled scripts, examples, tests and documentation in both languages.
Only the version numbers and changelogs differ from v0.3.0. Earlier releases
remain available.

- **Editing DAT files.** Select an existing dataset with `exp_index` in either
  format. When EXAFS comes first in a fixed-format file, changing the filename
  and point range preserves the bin range and k exponent. In free format,
  changing the point range preserves the radial range.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- **Upgrading from v0.3.5.** Call `dat.is_free_format()` with parentheses.
  `add_experiment()` is no longer public. For plotting, use `resolve_plot_cfg_name()`
  from `rmc_util.util.resolve_plot_cfg_name`. Previously installed scripts are
  not updated automatically. See the [migration guide](docs/en/guide/compatibility.md).
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

### Local development before release (2026-12-31)

After the v0.3.5 release, we restored the local code, bundled scripts, examples,
tests and guides to v0.3.0. In this development version, check the DAT format
with `dat.is_free_format()`. In the published v0.3.5 package, read the
`dat.is_free_format` property.

The version in `pyproject.toml` and `setup.py` also reverted to `0.3.0`.
The distributions published through v0.3.5 remain unchanged. At that point,
the next release had no assigned version.

## v0.3.5 (2026-12-31)

We [restored the earlier implementation](https://github.com/ohara-lab-su/rmc_util/pull/111)
after finding numerous critical bugs in the changes made since December 30.

- Reverted the changes released in v0.2.22, v0.3.0, v0.3.1, v0.3.3 and v0.3.4.
  The library, bundled scripts, examples and bilingual documentation match the
  v0.2.21 series on the public branch at 01:29 JST on December 30, 2026.
  This includes the documentation and docstring corrections made after the
  v0.2.21 release. Previously published distributions remain available.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Read the DAT format as `dat.is_free_format` again. Remove the parentheses
  if your script calls the method introduced in v0.3.0 and used through v0.3.4.
  Use `Config.resolve_plot_cfg_name(".fit")` to find the calculation name for FIT plots.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.3.4 (2026-12-31)

This patch reverses the changes in v0.3.1 and the development version v0.3.2
to restore v0.3.0 behavior. It retains the library and bundled scripts
restored in v0.3.3.

- **Reversal of v0.3.1.** The bundled `rmc_init.py` checks the DAT format using
  either the `is_free_format()` method or the `is_free_format` property
  provided by older libraries.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- **Reversal of v0.3.2.** When given only `config`, `RmcPotHst` uses the supplied
  `config.cfg_name` without reloading `config.yaml` from the working directory.
  `Config.load_yaml()` treats an empty YAML file as having no settings.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.3.3 (2026-12-31)

- Restored the library and bundled scripts from v0.3.0. To determine the DAT
  format, the bundled `rmc_init.py` calls `is_free_format()` in v0.3.0 and later
  and reads the `is_free_format` property in older versions.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.3.2 (2026-12-31) — unreleased

We reverted the changes below [before releasing v0.3.3](https://github.com/ohara-lab-su/rmc_util/pull/109).
The HST calculation name and empty YAML files are handled as in v0.3.0.

- When only `config` is passed to `RmcPotHst`, read the calculation name
  from `config.yaml` in the working directory, as in v0.2.21.
  `Config.load_yaml()` again raises `AttributeError` on an empty YAML file.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.3.1 (2026-12-30)

- The distributed `rmc_init.py` checks the DAT format with
  `rmc_dat.is_free_format()`. This example requires library version v0.3.0 or later.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.4.0 (2026-12-30) — unreleased, withdrawn

We [withdrew this proposal](https://github.com/ohara-lab-su/rmc_util/pull/107)
and restored v0.3.0. The format check in the bundled example subsequently
shipped in [v0.3.1](https://github.com/ohara-lab-su/rmc_util/pull/108).

- The distributed `rmc_init.py` calls `RmcPotDat.is_free_format()` to identify
  the DAT format. This script requires `rmc-util` 0.3.0 or later.
  The fixed, free and auto-detected cases each matched v0.2.21 byte for byte
  after creation and after editing, under both immediate and deferred saving.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.3.0 (2026-12-30)

- Select existing datasets with the same `exp_index` argument in fixed and
  free DAT files. Edit the filename, point range, weight, amplitude and
  background for each dataset. Fixed-format edits account for record lengths
  and extra background terms, preserving the bin range and k exponent even
  when EXAFS comes first. Free-format EXAFS point edits retain the radial range.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Call `dat.is_free_format()` with parentheses in existing scripts. `Config`
  keeps the initial settings. Use `get_cfg_name()` to read the active name
  after changing it. Plot selection moved from `Config.resolve_plot_cfg_name()`
  to the function of the same name in `rmc_util.util.resolve_plot_cfg_name`.
  The former `add_experiment()` is now internal. Open a DAT containing the
  required records to edit multiple datasets.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Simplified branching and iteration across file handling, potentials,
  execution and distributed scripts. For all three format selections and both
  save modes, the example produced byte-identical DAT files to v0.2.21 after
  creation and again after editing. Regression tests also cover conversion of
  all three FIT columns to structure factors. Optimizer results were not compared.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Updated the English and Japanese guides and API descriptions for input
  preparation, editing, execution and analysis. See the
  [migration and comparison guide](https://github.com/ohara-lab-su/rmc_util/blob/v0.3.0/docs/en/guide/compatibility.md) for script
  changes, differences in behavior and reproducible checks.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.22 (2026-12-30)

- Made branches and loops easier to follow when editing DAT, FNC and TOP
  files, reading calculation results, converting structures and configuring
  force fields. The public API and file formats are unchanged. Existing
  calculation scripts need no changes.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Expanded the fixed- and free-format DAT editing examples in both guides.
  The guides explain how to select one of several experiments in a free-format
  DAT and read coordination number distributions from SNC files.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- After publishing v0.2.22 on PyPI, we reverted its changes and restored the
  code and documentation to their state immediately before the release.
  The original v0.2.22 distribution remains available on PyPI.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

We [reverted](https://github.com/ohara-lab-su/rmc_util/pull/105) the
[release changes](https://github.com/ohara-lab-su/rmc_util/pull/104) on the same day,
restored the development version number to v0.2.21 and deleted the GitHub
release and tag for v0.2.22.

## v0.2.21 (2026-12-26)

- The English and Japanese documentation now has entry points for
  standalone calculations, result analysis, and coupled RMC–DFT.
  The first-run guide shows how to match CFG and DAT filenames and reuse
  a saved DAT. Sphinx renders force-field signatures and docstrings from
  the implementation for each supported DAT format.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.20 (2026-12-25)

- Document the SHIK equations and parameter sources, the external pair
  tables generated for RMC_POT, and direct evaluation by LAMMPS
  `shik/wolf`. The READMEs and `ShikPotential` documentation explain the
  shared equations for matching force fields and how cutoff treatment and
  table interpolation can affect the energies.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.19 (2026-12-25)

- Generate and register SHIK pair tables in fixed or free DATs with
  `set_tabulated_shik_potential()`. Use `set_lammps_shik_potential()` in a
  free DAT for the LAMMPS SHIK build of RMC_POT. `set_pair_potential()`
  remains available for arbitrary external pair tables.
  [Setup examples](docs/en/potentials.md#shik-zeolite)
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Switch between tabulated and LAMMPS SHIK in an existing free DAT.
  A missing LAMMPS SHIK force-field file stops the run before RMC_POT
  starts. [Switching instructions](docs/en/potentials.md#lammps-shik)
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Register external pair tables immediately after creating a free DAT
  with `init()`. When adding a table with a master or scalable weight,
  the editor supplies the `m` or `s` prefix that RMC_POT reads.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.18 (2026-12-25)

- Expanded the dedicated API for fixed-format constraints, maximum moves and
  Lennard-Jones parameters, and for adding experimental datasets in both DAT
  formats.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Free-format DAT files can start without a template. Runs without experimental
  datasets or automatic convergence skip reading experimental history.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Reorganized the English and Japanese manuals with nine examples from CCl₄ and
  Ar inputs, a DAT API guide, and Packmol, VASP, and RMC–DFT walkthroughs. The
  Pages build installs the package so Sphinx can generate the API reference from
  source.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.17 (2026-12-24)

- Read maximum move distances with `get_maximum_moves()` in either DAT
  format. `get_max_moves()` remains available as a deprecated alias.
  Fixed format returns the first two values as a tuple. Free format
  returns all values in atom-type order as a list.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Fixed-format line operations `get_line()`, `insert_line()`, and
  `remove_line()` are now internal, as are the free-format key and section
  operations `get()`, `get_all()`, `add()`, `remove()`, `add_section()`,
  `remove_section()`, `initialize_sections()`, and `section_count()`.
  Use the dedicated `RmcPotDat` methods to edit calculation settings from Python.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.16 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.15 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.2.14 (2026-12-24)

- POSCAR-to-CFG conversion requires VASP5 with an element-symbol line.
  The command explains the input requirement when given a VASP4 file.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- Report invalid paths, element counts, coordinate modes, and dependency
  issues in the structure conversion commands.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- Install `rmc-dft>=0.8.0` for POSCAR-to-CFG conversion as a standard dependency.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.13 (2026-12-24)

- Bugfix.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.12 (2026-12-24)

- Add `RmcPotDat.set_puremd_charge_model()` for `QEQ`, `EE`, and
  `ACKS2` in free-format DAT. Fixed-format input warns and stays
  unchanged. Use the PuReMD edition of RMC_POT v0.1.1 or later.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- Document PuReMD and LAMMPS in the classical-potential guide with
  DAT and Python examples, charge models, and iteration-limit behavior.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.11 (2026-12-24)

- Support LAMMPS ReaxFF DAT settings through `set_lammps_potential()` and
  `set_lammps_debug()`. Recognize current and legacy ReaxFF keys when checking
  evaluator conflicts.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.10 (2026-12-22)

- Launch distributed Python scripts, including `cfg2poscar.py`, with
  the Python selected by `python`.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- Convert a CFG basename or filename with `cfg2poscar.py`, with an optional
  element order. Passing one `.vasp` file to `poscar2cfg.py` writes a `.cfg`
  with the same basename.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.9 (2026-12-22)

- Exposed the installed distribution version through the package
  `__version__` and `version.py`'s `version()`. Manage the version in
  pyproject.toml.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.8

- `RmcPotDat.set_last_gen()` sets the generated-move limit in fixed and free
  DAT formats. `set_time_and_save()` accepts negative limits as generated
  move counts in both formats. The last stopping condition set takes effect.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.7

- Fixed argument-free plotting so it keeps looking for the calculation
  name when the `aaa` output is missing and `config.yml` is empty. If the
  configuration cannot select an output, a DAT file with matching output
  can identify the calculation. Redeploy older scripts in the calculation
  directory after updating the package.
  [Deployment and updates](docs/en/guide/installation.md)
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.6

- Fixed a regression in v0.2.5 that made `plot_fit.py` plot only the second
  column by default. Restored the overlay of calculated and normalized
  experimental S(Q), its legend, and saving to `<calculation>_sq.png`.
  Explicit column and dataset selection remains available.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- Preserved the `aaa` preference when a plotting script is run without a
  calculation name. When the required `aaa.*` file is missing, the script
  looks for a match in the configuration and existing outputs. An explicit
  name selects its own output.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.5

- `rmc_util install list` shows a deployment command and purpose for each
  bundled file. The existing `rmc_util list` displays the same table.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- `RmcPotFit` reads each .fit dataset with its column headings and exposes
  columns through `get_column()`. `plot_fit.py` defaults to the first
  dataset’s second column. Use `--column` and `--dataset` to select data.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## PuReMD reconstruction materials

- The optional GitHub reconstruction keeps the upstream RMC_POT version
  banner at `2023.1` and reports PuReMD integration patch `2` separately.
  [Reconstruction and setup](docs/en/puremd.md)
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.4

- Added `RmcPotDat.set_puremd_qeq_failure()` for free-format DAT files. A
  compatible RMC_POT build can continue, retry the same
  configuration once, or stop on a PuReMD QEq iteration-limit warning.
  Fixed-format DAT emits a warning and remains unchanged.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- Updated the optional Linux v2023.1 reconstruction files and SHA-256
  manifests for the compatible C++ build. These files are for users
  starting from the original source archive. [PuReMD guide](docs/en/puremd.md)
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->
- The standard wheel and source distribution use the declared Python
  requirement of 3.10 or newer. The direct Python 3.6 template installer
  remains available from the source tree.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.2.3

- Use `RmcPotDat.set_puremd_debug()` to control per-trial PuReMD output in
  free-format DAT files. It writes `PUREMD-DEBUG` in `[ GENERAL ]` and removes
  the development key `PUREMD-TRACE`. Enabling the option on a fixed-format DAT
  emits a warning. A compatible RMC_POT executable is required.
- Added the PuReMD and Python/xreac reconstruction patches, SHA-256 manifests,
  PuReMD build files, and bilingual instructions to the public source tree.
  [PuReMD reconstruction and debug output](docs/en/puremd.md)

## v0.2.2

### ReaxFF with the PuReMD build of RMC_POT

- RMC_POT++ v2023.1 calls the PuReMD C API directly from C++ in the same process. After the distance checks, PuReMD evaluates ReaxFF and QEq from all trial coordinates. RMC_POT uses the whole-cell ΔU [kcal/mol] in its potential test and updates the reference U only on final acceptance. The v0.2.1 Python/xreac route uses a separate executable that calls the existing worker.
- In `rmc_init.py`, `rmc_util` writes the parameter path, weight, and total charge to a free-format DAT through `set_puremd_potential(force_field=..., sigma=..., total_charge=0.0)`. Set `rmc_bin` in `config.yml` and use the existing `rmc.py` launcher. Omit `USE-PUREMD` or set it to `0` to use conventional potential selection.
- PuReMD implements ReaxFF based on van Duin et al., Eqs. (1)–(5), and charge equilibration from Rappé and Goddard. The RMC additions supply the whole-cell energy and apply the potential test with exponent −ΔU/(2σ²), where σ² has units of kcal/mol. [ReaxFF](https://doi.org/10.1021/jp004368u) · [QEq](https://doi.org/10.1021/j100161a070) · [PuReMD](https://doi.org/10.1137/100808599)
- The distribution includes the C++ and build-system patch, SHA-256 manifests, PuReMD environment and build scripts, bilingual reconstruction instructions, and an input example. Short runs with an earlier executable verified that rejection preserves the reference U. Verification of the current DAT route covers writing and reloading input and building and linking on HPC. [Implementation, build, and verification](docs/en/puremd.md)

### DAT API and existing potentials

- Use `set_pair_potential()` for SHIK and other pair tables in free-format and supported standard fixed-format DATs. Fixed format uses the potential-number-`10` block. [Fixed-format requirements](docs/en/potentials.md#shik-zeolite)
- Made the free-format `set()` and fixed-format `set_line()` internal. Use setting-specific `set_*()` methods.
- Import `ShikPotential` from `rmc_util.potential_shik`. Removed the legacy `rmc_util.potential` re-export.

## v0.2.1

### ReaxFF evaluator and RMC_POT integration with rmc_util

Version 0.2.1 adds a ReaxFF evaluator and a persistent worker to `rmc_util`. We also modified the C++ sources of RMC_POT++ v2023.1 to call this evaluator during RMC trials. We refer to the resulting executable as the **rmc_util-compatible build of RMC_POT**.

- We reviewed [van Duin et al. on bond order and corrections](https://doi.org/10.1021/jp004368u) and [Zhang et al. Eq. (1) and supplementary S3](https://doi.org/10.1063/5.0194486). External parameters, periodic images and inspectable direct-solve charges motivated the choice of xreac 0.10.0.
- **C++ changes.** `XreacWorker.h` and `XreacWorker.cpp` implement worker communication. The `Makefile` builds the new client. After distance checks, `RMC_POT.cpp` sends all trial coordinates from memory. It uses the whole-cell energy difference ΔU relative to the last accepted configuration in the first test, with exponent −ΔU/(2σ_U²). The reference changes only on final acceptance.
- **Upgrading from v0.2.0.** Standard RMC defaults are unchanged. Install xreac 0.10.0 separately for ReaxFF. For RMC trial evaluation, build the compatible executable and set `rmc_bin` in `config.yml` to its path. Use the working `rmc_init.py` to write a fresh free-format DAT with symbols in CFG type order. Supply parameters and weights through `RMC_XREAC_*`.
- **Verification.** The worker passed A→B→A and the integrated run completed normally. Individual rejection reasons and material accuracy remain unverified. [Selection, equations, C++ changes and build instructions](README_xreac.md)

- **Distribution and recovery.** The wheel and sdist now include bilingual READMEs, changelogs, xreac guides, Pages sources, the worker test, a patch covering four C++ build and source files, and SHA-256 checksums. The [recovery instructions](README_xreac.md) verify the original and patched files. The ten run templates are unchanged.
- Corrected the `ReaxffPotential` docstring references to the bond-order corrections (Eqs. 3a–3f) and bond energy (Eq. 5) of van Duin et al. This documentation change leaves the energy calculation unchanged.

- ReaxFF evaluation with unmodified xreac v0.10.0 now excludes inactive bond-order terms before exponentiation to prevent overflow. It solves QEq for each configuration and skips force calculation. [Evaluation method](docs/en/potentials.md#reaxff-standalone)
- Added a persistent xreac worker. It loads the parameters and periodic cell at startup and returns the total energy for each configuration over JSON on standard input and output. [Worker protocol](docs/en/potentials.md#reaxff-worker)

## v0.2.0

### Why this release

After RMC_POT was split out of `rmc_dft`, `RmcPot.postprocess()` still produced a VASP structure. Even a standalone run performed a conversion meant for the coupled workflow, tying native result archiving to the transfer of a structure to VASP. The legacy POSCAR-to-CFG path also treated Cartesian coordinates as fractional coordinates, which could produce a CFG that RMC_POT could not read.

**Version 0.2.0 is the RMC-side minor release in a large rework of execution, archiving, and structure transfer across all three packages.** RMC input, execution, archiving, and standalone CFG reading are owned by `rmc_util`. Structure transfer between RMC and VASP moved to `rmc_dft`.

### Structure conversion carried forward

`rmc_util` reads atomic CFG files for standalone RMC use. CFG-to-VASP conversion is in `rmc_util.util.cfg2poscar`, where the original routine reads the CFG, converts half-cell vectors and centered coordinates, and writes VASP output in one function. Converting from POSCAR to CFG requires `rmc_dft`. `vasp_util.VaspPoscar` handles Direct and Cartesian input in POSCAR or CONTCAR and supplies fractional coordinates. Standalone RMC_POT execution and RMC result archiving are available from `rmc_util`. When using RMC-DFT, the workflow assigns the archive number and passes the structure to the next step.

### Changes and compatibility

- Removed `RmcPot.cfg2poscar()`. Call `rmc_util.util.cfg2poscar.cfg2poscar()` and place the working `POSCAR` explicitly after successful conversion where needed.
- Automatic standalone RMC archiving uses the `logN_rmc` history. The shared RMC and DFT sequence is managed by `rmc_dft`.
- POSCAR-to-CFG conversion uses `poscar2cfg(cfg_name=..., poscar_name=...)`. The old public name `convert_to_cfg` was removed. The existing `contcar2cfg()` and `vasp2cfg()` entry points select the input file and use the same converter.
- `RmcPot.postprocess()` collects and archives the existing RMC logs and calculation files. Standalone postprocessing no longer creates a `.vasp` file automatically. The legacy entry points for explicit conversion remain available and require `rmc_dft` when called.
- CFG atom-type order, coordinate formula, and output layout are preserved. In the coupled POSCAR-to-CFG path, `vasp_util` supplies fractional coordinates and `rmc_dft` uses the established coordinate conversion and CFG output format.
- Standalone runners archive only when explicitly requested. For coupled runs, `rmc_dft` assigns the shared sequence number and passes the archive destination as `log_dir_rmc`. An interrupted RMC run waits for the solver to finish writing its files before archiving at the assigned destination. A solver that has not exited after ten seconds is stopped before archiving.
- Restored standalone launcher examples for preparing an initial CFG and specifying an archive destination. [Calculation workflow](docs/en/guide/workflow.md)

### Migrating from v0.1.28

- Standalone launches leave results in the working directory by default. Set `postprocess=True` to archive results, and specify `log_dir_rmc` if needed. The automatic archive name counts RMC logs only. To produce a named VASP structure in a standalone workflow, call CFG-to-VASP conversion explicitly.
- The previous synchronous launcher could start archiving after Ctrl+C while the solver was still writing its CFG. This version waits for the solver to stop before archiving. The `rmc_dft` runner prepares the next POSCAR in coupled runs and determines the restart stage.
- Local checks covered standalone archiving, shared numbering and init selection, and VASP restart after a mock subprocess wrote its CFG in response to SIGINT. These checks did not run the production solvers or PBS.

## v0.1.28

- The bundled `rmc_init.py` generates fixed-format X-ray input for `SQ_AO40.txt` by default. The Ni₃Fe₁ example with file-supplied weights uses fixed format, and the internal-weight example uses free format.
- Fixed- and free-format setters save changes immediately by default and reload the written DAT. A sequence of setters using `auto_write=True` needs no final `write()`. With `False`, call `write()` once after editing, including when creating a new DAT. [DAT saving and call order](docs/en/api/rmc_pot_dat.md#dat-save-order)
- Dedicated getters for single-instance tags in the free format read split blocks as one logical section. Physical indices, distinct experiments and constraints, and repeated keys are preserved. It detects skipped constraint indices, AENET conflicts, and changes to element order after registering a tabulated potential. [Free-format DAT API](docs/en/api/rmc_pot_dat_free.md)
- Existing experiments and constraints can be edited by index. The last coefficient-mode setter takes effect for a given X-ray dataset. Select the experimental file before registering external weights, and clear AENET before switching to LJ. [DAT saving and call order](docs/en/api/rmc_pot_dat.md#dat-save-order)

## v0.1.27

- **Changed the default element order.** CIF-to-POSCAR conversion now writes element symbols, counts, and coordinate blocks in the order each element first appears in the CIF atom sites when no order is specified. [CIF conversion API](docs/en/api/util_cfg2poscar.md#cif2vasp)
- To reproduce the previous alphabetical order for existing analyses, use `cif2poscar.py --sort` or `cif2vasp(..., sort_elements=True)`. An explicit element order is still supported. If the CIF does not establish a unique order, conversion stops before writing and asks for an order. [Structure conversion commands](docs/en/guide/installation.md#structure-conversion)
- Clarified that CFG type order follows the source POSCAR element blocks and that the initialization script generates a new DAT using that same type order. [Structure conversion commands](docs/en/guide/installation.md#structure-conversion)

## v0.1.26

- Added the shared `get_amplitude_scaling()` and `set_amplitude_scaling()` names for fitting a single multiplier for the experimental curve. The `get_renorm()` and `set_renorm()` names remain available.
- In the standard fixed DAT with one XRD dataset, the amplitude scaling getter also accepts `1` as an enabled flag. The setter preserves the cubic background flag on the same line.
- The Japanese and English guides and the Ni₃Fe₁ initialization examples explain the difference between the amplitude multiplier and the additive constant, linear, and quadratic background terms. [Amplitude scaling and background terms](docs/en/api/rmc_pot_dat.md#xray-fit-corrections)

## v0.1.25

- **Clarified the free-format DAT API.** The reference now documents zero-based experiment indices and one-based data point numbers, the units of save intervals and bond-angle distribution widths, and return values and exceptions for missing settings. [Free-format DAT API](docs/en/api/rmc_pot_dat_free.md)
- **Aligned the FNC documentation for fixed and free DAT.** It covers the shared methods, switching between distance FNC and TOP, handling additional options, and where updates to distance ranges are saved. The FNC file reference also explains atom numbering, constraint types, and reciprocal pair entries. API signatures and input file behavior are unchanged. [FNC setup](docs/en/guide/constraints.md#fnc-dat-api) · [FNC file API](docs/en/api/rmc_pot_dat_fnc.md)
- The README and Pages describe the role of `rmc_util` in standalone runs and coupled RMC–DFT calculations, alongside the responsibilities of `rmc_dft` and `vasp_util`. [RMC–DFT goals and design](docs/en/guide/architecture.md#rmc-dft-design)
- Added a commented example selecting the non-periodic executable `rmcp_nop.exe` in the bundled configuration. [Compile options](README.md#rmc-pot-build-options)

## v0.1.24

- Bundled three commands for CIF-to-VASP, CFG-to-POSCAR, and POSCAR-to-CFG conversion. On POSIX, `rmc_util install` adds execute permissions to every Python script it copies. [Conversion commands](docs/en/guide/installation.md#structure-conversion)
- CIF conversion accepts filenames with their extensions and rejects partial occupancy or multiple atom sites at the same position before writing output. Successful validation logs the occupancy information and atom counts by element in output order. Older pymatgen versions use their default fractional-coordinate rounding.
- Direct setup on Python 3.6 now generates its standalone command from the same installer source as the standard distribution. Both blocking and non-blocking RMC_POT launches use the text-mode option supported by Python 3.6.
- Removed the dependency on `math.isqrt` when inferring the number of external X-ray weight columns. Updated type annotations in SHIK, Thomas, and the fixed DAT implementation to forms Python 3.6 can evaluate. The standard pip distribution requires Python 3.10 or later.
- Added non-periodic Ni₃Fe₁ LDH initialization examples under `example/` in the source tree. One uses the R20 model and lets RMC_POT calculate the scattering weights. The other reads external weights.

## v0.1.23

- **API change.** Fixed and free DAT now use the same getter and setter names for X-ray amplitude renormalization and constant, linear, and quadratic background correction. Removed the numbered methods for these four settings, which correspond to physical lines 15–18 in the standard fixed DAT with one XRD dataset. [Migration table](docs/en/api/rmc_pot_dat.md#xray-fit-corrections)
- Updated the English and Japanese README and Pages examples for fixed DAT, free DAT, and Python. In-memory checks covered getters, setters, DAT output, and preservation of the free-format cubic background term for fixed format and free `#002` and `#003`.

## v0.1.22

- **Added direct setup for Python 3.6.** `python3.6 setup.py install` installs seven templates and a standalone `rmc_util` command that does not import the package. Listing, bulk and individual deployment, skipping existing files, and overwriting with `--force` work as before. [Setup instructions](README.md#python36-setup)
- The CLI searches the data directory when `importlib.metadata` is unavailable. Updated annotations in the CLI, CFG reader, and zeolite analysis to use forms that Python 3.6 can evaluate. Standard pip distributions and the calculation API target Python 3.10 or later.

## v0.1.21

- Added a dedicated Linux build section for RMC_POT v2023.1 covering `NOPER=0` for non-periodic calculations, `AGC=0` for Qn / SNC, and `AENET=0` for ANN potentials. It includes executable names, startup messages, and the `rmc_bin` setting. [Compile options](README.md#rmc-pot-build-options)
- Mapped the bundled `rmc_init.py` examples, including commented calls, to fixed DAT, free DAT, and Python in the README. Added fixed-format angle and coordination records and setup examples for FNC, TOP, AENET, SHIK, and Thomas.
- Replaced older README copies and repeated code examples in Pages with links to the current README and task guides.
- **Corrected the X-ray setup examples.** The Python example explicitly disables amplitude renormalization and background correction to match the hand-edited DAT. The bundled `rmc_init.py` shows the equivalent calls, and the fixed-format method descriptions identify the corresponding records. [Fixed and free DAT and Python examples](docs/en/tutorial/input_editing.md#xray-dat)
- **Clarified non-periodic radius and number density.** Six calculation examples cover the required radius, when density sets the effective radius, and initial coordinate expansion and contraction. A separate section maps fixed DAT, free DAT, and Python settings. The bundled `rmc_init.py` shows the call order for overriding density explicitly. [Calculation examples](docs/en/guide/input.md#noper-calculation) · [Input mapping](docs/en/guide/input.md#noper-dat-python)
- **Validation scope.** Checked 17 non-periodic cases and 17 X-ray weight cases. DAT serialization was checked in memory for fixed format and free `#002` and `#003`. Coordinate scaling was checked against the RMC_POT v2023.1 source and equations. RMC_POT was not rerun.

## v0.1.20

- **Added experimental-data column selection and reordering.** The new `columns=` argument to `set_exp_filename()` selects which columns to write and in what order. When called without a filename, `set_xray_weights()` validates the file already referenced by the DAT. Use `weight_columns=` to select and reorder that file's coefficient columns. Column changes are saved to a separate file. The v0.1.19 calling form with a filename remains supported.
- **Switch X-ray partial scattering weights in free format.** `set_calculated_xray_weights(True)` selects coefficients calculated by RMC_POT even after the file weights have been selected. `set_calculated_xray_weights(False)` selects the file's right-hand columns and is the default when the argument is omitted. Fixed-format DAT files use the right-hand columns. Calling the switch in fixed format logs a warning and preserves the existing setting.
- The bundled `rmc_init.py` and bilingual documentation show how to edit fixed and free DAT files directly and how to select columns and coefficient modes in Python. [X-ray setup examples](docs/en/tutorial/input_editing.md#xray-dat)
- **Validation scope.** In-memory Python checks used all 1,065 experimental points to verify column reordering and preservation of the original file in both formats. They also covered mode switching in free `#002` and `#003`, independent updates of multiple XRD datasets, and the warning and preservation of settings in fixed format. RMC_POT was not rerun.

## v0.1.19

- **Register X-ray partial scattering weights.** `RmcPotDat.set_xray_weights()` uses the supplied atom-type count to validate point counts, columns, and normalization in an experimental file with Q-dependent coefficients. In fixed format it sets the filename when X-ray is the first experimental block. In free format it sets the filename and `READ-COEFFS = 1` on the chosen XRD dataset. The experimental file is preserved. [X-ray input examples](docs/en/tutorial/input_editing.md)
- **Added examples for weighted data.** The bundled `rmc_init.py` and bilingual documentation cover direct fixed- and free-format DAT editing, the Python API, subtraction constants, sigma, partial weights, and comparison of `.expt`, `.pfq`, and `.fit` output.
- Added bilingual README mappings between fixed DAT, free DAT, and Python for the bundled `rmc_init.py` settings, including commented examples. They cover periodic and non-periodic inputs, experimental data, swaps and history, FNC and TOP, geometric constraints, and potentials.
- Free-format `set_fnc_switch(3)` writes `FNC-TYPE = MOVE_IN`, the spelling accepted by v2023.1. The Python reader also accepts the previous `MOVE-IN` spelling.
- **Validation scope.** Python checks used all 1,065 points of an experimental file to verify registration in fixed format and free `#002` and `#003`, independent updates of multiple XRD datasets, and rejection of invalid input. RMC_POT was not rerun for this change.

## v0.1.18

- **Prepare DAT files for non-periodic spherical samples.** The shared fixed- and free-format `set_sphere_radius()` calculates the sphere density from the specified radius and the total atom count in an atomic CFG v3 file. It saves the radius and density together. Use `set_density_from_sphere_radius()` to update the density alone. [Non-periodic input guide](docs/en/guide/input.md#noper)
- **Preserve existing DAT values.** Opening a DAT no longer applies Config defaults. Passing a format to `init()` that conflicts with the existing DAT raises `ValueError`. Config defaults apply to newly generated DAT files.
- **Updated input examples.** The bundled `rmc_init.py` shows how to generate fixed or free format and reuse a DAT. The Japanese and English README and Pages cover direct edits and Python.
- **Validation scope.** Input generation and editing were checked in Python. Execution with RMC_POT remains unverified. The bundled launcher's experimental-file check rejects fixed-format DAT files with zero datasets.

## v0.1.17

- **Build a periodic Thomas bond list from CFG.** `ThomasPotential.make_bonds_from_cfg()` reads an atomic CFG v3 file and the element order. Within the specified Si–O and Al–O distance intervals, it selects four bonds per T, two per O, and at most one Al neighbor per O. It uses NetworkX minimum-cost maximum flow and ranks complete assignments by the harmonic bond term from Eq. (1) and Table 1 of the original paper. If there is no complete assignment, it retains the distance intervals and reports the number of selected bonds and the indices of atoms missing bonds. [Thomas et al.](https://doi.org/10.1016/j.micromeso.2020.110119)
- **Updated the bundled Thomas example in `rmc_init.py`.** `ThomasPotential.from_cfg()` creates the bond list and assigns oxygen types and charges using Eqs. (3)–(4) and Table 2. A verified bond list can still be supplied through `from_file()` or the constructor. The CFG lattice and coordinate reader is shared with `cfg2poscar()`. [Thomas setup](docs/en/potentials.md#thomas-zeolite)
- **Documented potentials in dedicated sections.** The Japanese and English README and Pages explain the built-in RMC_POT bonded and nonbonded terms, external radial tables, SHIK, and Thomas. They distinguish the bond-selection distance intervals, RMC coordination constraints, and potential weights. [Classical potentials](docs/en/potentials.md)
- **Validation scope.** Checked periodic-boundary bonds, selection among competing candidates, diagnostics for incomplete assignments, and in-memory preparation of TOP and LJ settings. Thomas RMC runs and physical-property validation remain untested.

## v0.1.16

- **Added input preparation for the Thomas force field.** For an established sodium aluminosilicate framework, `ThomasPotential` takes the elements in CFG order and a verified list of periodic T–O bonds. It assigns bridging-oxygen types and charges and assembles harmonic bonds and angles. The existing TOP writer and the standard RMC_POT LJ and Coulomb evaluator allow geometry relaxation with fixed connectivity. The implementation uses the bond and angle terms of Eq. (1), the nonbonded form of Eq. (2), the oxygen typing of Eqs. (3)–(4), and Tables 1–2 of Thomas, Nag, Yadav, Uniyal, Uma, and Subramanian, *A new empirical potential for zeolite with variable Si/Al ratio: Simulations vs. experiments*, *Microporous and Mesoporous Materials* **300**, 110119 (2020). It accounts for the harmonic factor of one-half and the distance units in RMC_POT. The example is an approximation that omits Urey–Bradley terms and specifies Lorentz–Berthelot mixing, exclusions, and cutoffs. [Thomas et al.](https://doi.org/10.1016/j.micromeso.2020.110119)
- **Gave SHIK an explicit module name.** `rmc_util.potential_shik.ShikPotential` generates Na–Si–Al–O distance tables from Eqs. (1)–(3) and Tables 1–2 of Sundararaman, Huang, Ispas, and Kob, *New interaction potentials for alkali and alkaline-earth aluminosilicate glasses*, *J. Chem. Phys.* **150**, 154505 (2019). The Buckingham short-range term, short-range repulsion, and Wolf electrostatics support oxide glass and melt models without a prescribed bond list. Equations, parameters, external table output, legacy imports, and the `tabulate()` alias are preserved. [SHIK paper](https://doi.org/10.1063/1.5079663)
- **Reused the existing input classes.** Free-format `set_lj_potential()` can now select arithmetic mixing for the LJ distance parameter and `SIGMA-OVERALLPOT` for a shared bonded and nonbonded weight. Geometric mixing and separate weights remain the defaults. The bundled `rmc_init.py` offers both Thomas and SHIK examples. The documentation identifies standard bonded and nonbonded terms, external radial tables, and pretrained AENET model input. [RMC_POT paper](https://doi.org/10.1002/jcc.23058) · [Selection and setup](docs/en/potentials.md)
- **Validation scope.** Input preparation for both force fields was checked in memory. A Thomas RMC run and its physical results remain unverified.

## v0.1.15

- Renamed the SHIK potential generation method to `ShikPotential.make_potential()`. It evaluates the published equations to produce distance–energy tables in eV. The old `tabulate()` name remains an alias for the same implementation.
- The bundled `rmc_init.py` explicitly sets `prefer_existing=False` for new calculations. When `CHEMICAL-SYMBOLS` is unset in a fresh DAT, the species order in `config.yml` under `element_info` is used to generate the key and pair-table references.
- Continued calculations that specify a tabulated potential (`prefer_existing=True`) use the saved `[ NBPOT ]` settings and referenced tables. Missing or mismatched settings and missing or empty table files cause an error.
- In RMC_POT Linux v2023.1, trial contributions from the old kJ-per-atom-pair tables that fall below the `1e-10` threshold do not reach the array used for the acceptance test. The threshold is applied before `U / sigma²` is evaluated, so changing `sigma` alone cannot correct the old tables. [SHIK input and source references](docs/en/potentials.md#shik-zeolite)

## v0.1.14

- Fixed automatic energy conversion when registering computed tables in free-format DAT. The SHIK values written in kJ per pair by v0.1.13 fell below the internal threshold for trial updates in RMC_POT Linux v2023.1, so energy changes did not reach the potential acceptance test. Specify `energy_scale` with `tables=` and choose `sigma` for the output scale. The bundled `rmc_init.py` writes eV tables with `energy_scale=1.0` and uses `sigma=0.237009665774`. Use `partials=` to refer to existing tables.
- Verified that the eV table affected the potential acceptance test in the completed `05_chik_ev` run. The classical potentials page records the source locations, the caveat for `E/kT`, and references for the force field and RMC_POT. [SHIK input and bug report](docs/en/potentials.md#shik-zeolite)

## v0.1.13

- Added `ShikPotential` to derive the oxygen partial charge from Na–Si–Al–O atom counts and generate SHIK pair-potential tables.
- Added `tables` to the free-format DAT method `set_pair_potential()`. It assigns pair indices in `CHEMICAL-SYMBOLS` order, converts eV to kJ per atom pair by default, and writes `.tabpot` files and their `[ NBPOT ]` references. The existing `partials` argument still accepts references to existing tables.
- Added a free-format SHIK input example for a sodium zeolite to the bundled `rmc_init.py`.
- Fixed the bundled `rmc_init.py` import of the unused `vasp_util` package. The template uses the RMC `Config` for standalone RMC runs.

## v0.1.12

- Bundled the result plotting scripts `plot_fit.py`, `plot_hst.py`, `plot_ppcf.py`, and `plot_ppcf2.py`.
- Added `rmc_util list` to display available files and their descriptions in aligned columns, and `rmc_util install <filename>` to deploy one file. The `.py` and `.yml` extensions are optional.
- Added `rmc_util install all` and `rmc_util install script` as aliases for deploying all files with `rmc_util install`.

## v0.1.11

- Bundled `scripts/config.yml` so `rmc_util install` copies the launcher configuration alongside `rmc.py` and `rmc_init.py`. An existing `config.yml` is skipped by default and overwritten with `--force`.

## v0.1.10

### Bug fixes

- Fixed a circular import triggered by `rmc_util install`: `rmc_pot_log.py` incorrectly imported `Config` from `rmc_dft.config` instead of `rmc_util.config`. This restores the intended one-way dependency from `rmc_dft` to `rmc_util`.
- Fixed executable permissions for the installed `rmc.py` launcher on Linux and macOS. The installer now sets execute permission when copying the script on POSIX systems.
- Kept package initialization based on explicit static imports; no dynamic `__getattr__` or lazy-import workaround was introduced.


- Corrected the runner separation: removed legacy standalone initialization from `runners/run_rmc.py`; `scripts/rmc.py` initializes configuration and calls the runner with explicit arguments.

## v0.1.6
- Added `scripts/rmc.py` as a thin launcher for `rmc_util.runners.run_rmc`, installed alongside editable `rmc_init.py` via `rmc_util install`. The runner implementation is not copied.


### Separation of runners and editable calculation parameters

- Moved the RMC execution workflow to package-managed `rmc_util.runners.run_rmc`, separating execution logic from user-editable initialization parameters.
- `rmc_init.py` remains the editable per-calculation script, installed into the working directory using `rmc_util install`; it calls the packaged runner.
- Updated the packaged script list to include **only** `scripts/rmc_init.py`. `rmc.py` is no longer copied to each working directory.
- Added the log-directory naming/backup helper for standalone RMC runs and combined workflows. Log numbering starts at 0 and the next directory name is determined from existing directories, without a centralized counter.
- Retained the existing `install.py` implementation and CLI (`rmc_util install [--force]`); existing files are skipped unless `--force` is supplied.
- This structure aligns with `vasp_util` and lets `rmc_dft` orchestrate the independently maintained runners, reducing duplicated scripts and version drift.

## v0.1.5

- Renamed `install_scripts.py` to `install.py` and changed the CLI entry point from `rmc_util-install` to `rmc_util`.
- Added `rmc_util install` to copy bundled, editable example scripts into the current directory.
- Added `rmc_util install --force` to overwrite existing files; without `--force`, existing files are skipped.
- Kept the existing bundled-script discovery and copying behavior.

Usage:

```bash
rmc_util install
rmc_util install --force
```

## v0.1.0

### DAT free/fixed format support expansion

Extended `.dat` handling for both free and fixed formats in accordance with the RMC_POT manual and reference samples.
The existing implementation model is preserved: free-format files are handled through their section/key structure, while
fixed-format files remain based on physical line positions.

### Free format

- Added read/write support for Lennard-Jones non-bonded potential settings in `[ NBPOT ]`.
- Added read/write support for `NMOVED-ATOMS` and multiple `CUSTOM-LINE` entries in `[ CUSTMOVE ]`.
- Added support for local invariance settings in `[ LOCINV ]`:
    - `LOC-MODE`
    - `LOC-R-SPACING`
    - `LOC-INT-FROM_SIGMA`
    - `LOC-INT-FROM_SIGMA-MASTER`
    - `LOC-INT-FROM_SIGMA-SCALABLE`
    - `LOC-INT-TO`
- Added support for non-periodic boundary-condition settings in `[ NOPER ]`:
    - `SAMPLE-RADIUS`
    - `RECENTRE-SPHERE`
- Added read/write support for `GAUSSIAN-SIGMA` in `[ VIBRAMP ]`.
- Added read/write support for the `[ CONC ]` advanced geometric constraint.
- Reused the existing free-format section/key handling; no new generic parser or unnecessary abstraction layer was
  introduced.

### Fixed format

- Preserved the existing physical-line-based handling of the fixed format.
- Added read/write support for the local invariance line used when `_LOCAL_INV` is enabled.
- Added read/write support for spherical-sample settings used when `_NO_PERIODIC` is enabled.
- Added read/write support for vibrational amplitudes used when `_VIBR_AMP` is enabled.
- Added insertion and removal of explicitly specified physical lines so optional fixed-format records can be handled
  without replacing the existing fixed-format model.
- Fixed-format positions are not determined from comments. Parsing does not depend on comment text or wording.
- Added a CP1252 fallback when an existing fixed-format file cannot be decoded as UTF-8.

### Scope

This update extends `.dat` handling required by the RMC_POT manual and reference samples, including Ar potential, CCl4
atomic/molecular cases, local invariance, flexible molecules, non-periodic calculations, vibrational amplitudes, and
advanced geometric constraints.

## v0.0.5 - 2026-10-12

- Updated the README with clearer installation instructions and descriptions of the current `rmc_util` functionality and
  usage.
- Documented handling of RMC_POT fixed and free formats through the common `RmcPotDat` API.
- Added an example of using `rmc_util` to handle RMC_POT from higher-level workflows such as RMC-DFT.

## v0.0.0 — 2026-10-07

### Initial release

- Extracted the RMC-related functionality from `rmc_dft` v0.6.13 into a standalone Python package named `rmc_util`.
- Included modules for working with RMC_POT input, configuration, and output data.
- Included RMC_POT file-conversion and analysis utilities.
- Prepared README files and documentation for RMC workflows.

**Origin:** This release was separated from `rmc_dft` **v0.6.13**.
