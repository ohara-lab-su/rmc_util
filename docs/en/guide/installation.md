# Installation and Calculation Directory Setup

## Python package and calculation executable

The Python distribution is named `rmc-util`; its import package is `rmc_util`.

```bash
pip install rmc-util
```

To install from a source checkout, run `pip install .` at the repository root. RMC_UTIL is a Python library for preparing RMC_POT inputs, running calculations, and analyzing results. **This command does not install the RMC_POT calculation executable.** The RMC_POT executable, experimental data, and initial atomic configuration must be prepared separately.

<a id="python36-setup"></a>

### Deploy templates on Python 3.6

From the source tree root, use your Python 3.6 environment to run:

```bash
python setup.py install
```

The resulting `rmc_util` command finds templates in the environment's
`share/rmc_util/scripts` without importing the Python package. Run the template
commands from your calculation directory. Use Python 3.10 or later for the
Python API and the deployed calculation and analysis scripts.

### Additional files for ReaxFF

The 0.2.1 wheel installs bilingual documentation, `example/test_reaxff_worker.py` and the patch and SHA-256 checksums under `share/rmc_util/reproduction/xreac/`. The documents and example are relative to `share/rmc_util/`, or to the unpacked source root for an sdist. These files are separate from the templates copied by `rmc_util install`. Follow the [xreac installation and recovery instructions](../xreac.md) to supply xreac 0.10.0 and the parameter file. To evaluate trials, run `make AGC=0` in the patched copy and set `rmc_bin` to `rmcp_xreac_agc.exe`. The table below describes the upstream build.

(rmc-pot-build-options)=

## RMC_POT compile options

Unpack the Linux distribution sources for RMC_POT v2023.1 and run the appropriate command in its `Source/` directory. The executable names below apply when each option is specified on its own.

| Calculation | Linux build command | Enabled macro | Executable |
| --- | --- | --- | --- |
| Non-periodic spherical sample | `make NOPER=0` | `_NO_PERIODIC` | `rmcp_nop.exe` |
| Qn / SNC (second-neighbor coordination constraint) | `make AGC=0` | `_ADVANCED_GEOM_CONST` | `rmcp_agc.exe` |
| Pretrained AENET | `make AENET=0` | `_AENET` | `rmcp_ann.exe` |

In the supplied Makefile, passing an option with `=0` enables the feature. When changing options in the same `Source/` directory, run `make clean` first to remove the previous object files. To use the bundled launcher, set `rmc_bin` in `config.yml` to the path of the resulting executable.

- **Non-periodic runs.** Check for `_NO_PERIODIC option is ON` at startup. Both fixed and free DAT formats are supported. [Radius and density settings](input.md#noper-calculation)
- **Qn / SNC runs.** Check for `_ADVANCED_GEOM_CONST option is ON` at startup. Use `[ SNC ]` in a free-format DAT or `set_qn_constraint()` in Python. This build also enables common-neighbor and bond-valence sum constraints. [SNC in DAT and Python](../tutorial/constraints.md#snc-dat)
- **AENET runs.** Check for `AENET option is ON` at startup. The supplied Makefile uses `LIB_AENET` to link `libaenet.a`, `liblbfgsb.a`, the Fortran runtime, and BLAS. The v2023.1 AENET build requires `[ AENET ]`. [AENET in DAT and Python](../tutorial/constraints.md#aenet-dat)

## What `rmc_util install` does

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

<a id="structure-conversion"></a>

## Convert structure files

Run the conversion scripts in the directory containing the input files. The examples use a sample with Si followed by O.

| Command | Input and output |
| --- | --- |
| `python cfg2poscar.py sample Si,O` | `sample.cfg` → `sample.vasp` and `POSCAR`. |
| `python cif2poscar.py crystal aaa Si,O` | `crystal.cif` → `aaa.vasp` |
| `python poscar2cfg.py input.vasp model` | `input.vasp` → `model.cfg` |

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`cfg2poscar.py` accepts a CFG basename or a filename ending in `.cfg`.
Omit the element order to write a POSCAR without an element-symbol line.
With a YAML configuration file, it uses the configured CFG name and element
order.

For `cif2poscar.py`, the arguments are the input name, output name, and element
information. The `.cif` and `.vasp` extensions are optional, and the output
basename defaults to the input basename. Element information can be a
comma-separated list or a file containing the element order.

With one `.vasp` argument, `poscar2cfg.py` converts that file to a `.cfg` with
the same basename. With a basename alone, it reads `POSCAR` and uses that
basename for the `.cfg` output. With no arguments, it writes `POSCAR.cfg`.

For POSCAR-to-CFG conversion, use VASP5 with an element-symbol line and Direct
or Cartesian coordinates. The atom-count order becomes the CFG type order.
The standard installation includes the required `rmc-dft` dependency.

By default, elements are ordered by their first appearance in the CIF atom sites. Run `python cif2poscar.py --sort crystal.cif aaa.vasp` for the previous alphabetical order by element symbol. The `--sort` option and an explicit element order are mutually exclusive. Atom counts and coordinates come from the unit cell expanded using the symmetry operations. If the order cannot be determined unambiguously, specify the order of all elements or use `--sort`. `cif2poscar.py` identifies the affected site and stops if an atom site has an occupancy other than 1 or multiple atom sites share the same position. On successful validation, it logs the numbers of sites with occupancy explicitly set to 1 and with occupancy omitted, followed by the atom count for each element in output order.

Change the POSCAR element order during conversion so that symbols, counts, and coordinate blocks move together. Editing only the element-symbol line reassigns elements to the coordinates. `poscar2cfg.py` carries the source POSCAR element-block order into the CFG type order. For a new RMC calculation using that CFG, generate the DAT with the same type order in `rmc_init.py` and set `element_info` in `config.yml` to that order.

Older pymatgen versions may round fractional coordinates using their default tolerance. Versions that support the rounding option read the CIF with rounding disabled.

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`python plot_fit.py aaa` reads `aaa.fit`, overlays calculated and normalized
experimental S(Q), and saves `aaa_sq.png`. This restores the default comparison
plot after v0.2.5 displayed only the second column.
Use `--column 3` or a column heading to plot an individual column, and
`--dataset` to select the table.

When the calculation name is omitted, `plot_*.py` scripts prefer the required
`aaa.*` output. If it is missing, they look for a matching `cfg_name` in
`config.yml`, a single DAT file with matching output, or a single output file,
in that order. An empty `config.yml` allows DAT and output matching to continue.
Specify the calculation name when several candidates remain.
For example, `python plot_fit.py Ar_pot` reads `Ar_pot.fit`.

The scripts use [resolve_plot_cfg_name()](../api/util_resolve_plot_cfg_name.md).
Older copies of `plot_fit.py`, `plot_hst.py`, `plot_ppcf.py` or `plot_ppcf2.py`
that call `Config.resolve_plot_cfg_name()` fail with the updated package when
the name is omitted. Check local edits before replacing the affected scripts.

After updating the package, run `rmc_util install plot_fit.py --force` in the
calculation directory to replace just the old `plot_fit.py`. This overwrites
the existing script.

Before launching a calculation, set the RMC_POT executable, experimental data, and input file basename in `config.yml`, and edit calculation parameters in `rmc_init.py`.

By default, an existing file with the same name is skipped. To overwrite existing files, run:

```bash
rmc_util install --force
```

`--force` works with both bulk and individual installs and overwrites existing files selected for deployment. Updating the Python package does not automatically update files already copied into calculation directories.

## Script discovery and copying

`rmc_util.install.find_installed_scripts()` searches `share/rmc_util/scripts` under the Python installation data directory and the installed distribution's file records. Files with duplicate names are copied only once. An error is raised when no bundled scripts are found.

`rmc_util.install.install_scripts(destination, force=False, script_name=None)` returns the numbers of copied and skipped files. On POSIX systems, it also adds execute permissions to every `.py` file it copies.

## Starting a calculation and separating configuration

```bash
python rmc.py
```

The `rmc.py` launcher reads `config.yml`, prepares the log and input objects, applies calculation settings through `run_rmc_init()` in the working directory's `rmc_init.py`, and calls `rmc_util.runners.run_rmc.run_rmc()`. The package contains the iterative execution logic, while `rmc_init.py` holds system-specific parameters.

Both fixed-format and free-format `.dat` files can be edited using the common `RmcPotDat` methods. See [editing input parameters](../tutorial/configure.md), [structural constraints](../tutorial/constraints.md), and [RMC_POT input formats](../reference/rmcpot_input_explained.md).

## Using the Python API

```python
from pathlib import Path
from rmc_util.install import install_scripts

copied, skipped = install_scripts(Path.cwd(), force=False)
```

This API deploys the scripts and configuration template. See the [installation API](../api/install.md) for details.
