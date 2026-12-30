# Software Architecture and Responsibilities

(rmc-dft-design)=

## RMC–DFT goals and design

RMC–DFT starts by using RMC to search for atomic configurations consistent with diffraction or other experimental data, then using DFT energies and forces to relax those structures. The broader goal is to bring machine-learned potentials and classical molecular dynamics (MD) into the same workflow so that structures can be refined against experimental data and evaluated by energy. `rmc_util` was split out to provide RMC_POT input, execution, and output handling within that workflow.

| Package | Current responsibility |
|---|---|
| `rmc_dft` | Alternating RMC_POT and VASP, transferring structures, and restarting calculations |
| `rmc_util` | Preparing RMC_POT input, configuring constraints and potentials, launching runs, analyzing results, and reading and writing CFG files |
| `vasp_util` | Preparing VASP input, launching runs, and processing output. Extracted from RMC–DFT and distributed as a standalone Python package. [PyPI](https://pypi.org/project/vasp-util/) |

In the coupled workflow, the CFG updated by RMC_POT is converted to POSCAR for VASP. The relaxed structure is converted back to CFG for the next RMC run. `rmc_util` provides the same API for this stage and for standalone RMC_POT calculations.

The RMC stage can use classical potentials through built-in bonded and nonbonded terms or external pair tables, with SHIK and Thomas input examples. It can also load a pretrained AENET model, which an AENET-enabled RMC_POT executable evaluates during the run. Using a classical potential during RMC and integrating classical MD as a separate stage serve different purposes. The DFT stage currently centers on VASP relaxation. Extending that stage, training potentials, and coupling the MD stage are areas for future development. [Potential setup for the RMC stage](../potentials.md)

`rmc_util` reads atomic CFG files for standalone RMC use. CFG-to-VASP conversion is in `rmc_util.util.cfg2poscar`, where the original routine reads the CFG, converts half-cell vectors and centered coordinates, and writes VASP output in one function. Converting from POSCAR to CFG requires `rmc_dft`. `vasp_util.VaspPoscar` handles Direct and Cartesian input in POSCAR or CONTCAR and supplies fractional coordinates. Standalone RMC_POT execution and RMC result archiving are available from `rmc_util`. When using RMC-DFT, the workflow assigns the archive number and passes the structure to the next step.

## `rmc_util` architecture

| Layer | Modules | Responsibility |
|---|---|---|
| Initial settings | [Config](../api/config.md) | Defaults and values read from the specified YAML file |
| Calculation parameters | `rmc_pot_dat.py` | Common API for fixed-format and free-format `.dat` files |
| Format-specific input | `rmc_pot_dat_fixed.py`, `rmc_pot_dat_free.py` | Reading and writing each `.dat` format |
| Additional input | `rmc_pot_dat_fnc.py`, `rmc_pot_dat_top.py`, `rmc_pot_snc.py` | FNC, topology, and structural-constraint operations |
| Execution | `rmc_pot.py`, `runners/run_rmc.py` | Pre-run checks, RMC_POT invocation, result processing, and iterative execution |
| Output analysis | `rmc_pot_log.py`, `rmc_pot_hst.py`, `rmc_pot_fit.py`, `rmc_pot_ppcf.py` | Log, history, fit, and partial-correlation data |
| Plot selection | [resolve_plot_cfg_name](../api/util_resolve_plot_cfg_name.md) | Match output and DAT names when the calculation name is omitted |
| File conversion | `util/` | CFG, POSCAR, topology conversion, and supporting operations |
| Distributed files | `install.py`, `scripts/rmc.py`, `scripts/rmc_init.py`, `scripts/config.yml` | Deployment of working files and calculation startup |

## Separation of the calculation directory and the package

`rmc_util install` deploys the `rmc.py` launcher, the editable calculation settings in `rmc_init.py`, and the startup configuration in `config.yml`, along with the `plot_*.py` scripts for plotting results and the structure converters `cfg2poscar.py`, `cif2poscar.py`, and `poscar2cfg.py`. The execution implementation resides in the installed `rmc_util.runners.run_rmc` module. Updating the package does not automatically modify previously deployed files.

## `.dat` formats and initialization

Constructing `RmcPotDat` alone does not read a `.dat` file. Use `init(prefer_existing=True)` to prioritize an existing file; for new files, select the format using `use_free_format`. Distinguish the format of an existing file from the format requested for a new file.

## Related pages

[Basic usage](software.md) / [Tutorial](../tutorial/index.md) / [API reference](../api/index.md)
