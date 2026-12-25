# Integrate Packmol, VASP and RMC–DFT

| Package | Responsibility | Output used here |
| --- | --- | --- |
| `packmol-util` | Pack atoms and molecules at a specified composition and density | POSCAR and optional FNC |
| `rmc-util` | Configure DAT and constraints, run RMC_POT and analyze results | CFG, log, HST, fit and partial PCF |
| `vasp-util` | Prepare and run VASP and process its results | INCAR, KPOINTS, POTCAR and VASP CONTCAR |
| `rmc-dft` | Transfer structures, alternate stages, number steps and restart | `logNN_rmc`, `logNN_dft` and the next structure |

## Packmol to CFG and FNC

The PO₄ example from the Packmol utility manual is extended here through CFG
conversion. Supply the Packmol executable. Use a separate working directory
if a POSCAR already exists, since `build()` writes fixed names POSCAR and
POSCAR.vasp. The resulting FNC is indexed in POSCAR atom order.

```python
#!/usr/bin/env python
from x_logger import XLogger

from packmol_util.builder import AmorphousBuilder
from packmol_util.model import (
    write_single_atom_xyz,
    write_tetrahedral_unit_xyz,
    make_tetrahedral_unit_fnc_pairs,
)

from rmc_dft.util.poscar2cfg import poscar2cfg

logger = XLogger(log_level="info", logger_name="packmol_to_rmc")
write_single_atom_xyz("Li.xyz", "Li")
write_tetrahedral_unit_xyz(
    filename="PO4.xyz",
    center_element="P",
    vertex_element="O",
    center_vertex_distance=1.54,
    vertex_vertex_distance=2.515,
)

builder = AmorphousBuilder(
    symbols=["Li", "P", "O"],
    ratios=[3, 1, 4],
    total_atom_count=512,
    minimum_separation=1.5,
    number_density=0.09119,
)
builder.add_template("Li.xyz", 3 * builder.multiplier)
builder.add_template(
    "PO4.xyz",
    builder.multiplier,
    packing_radii={"P": 0.25, "O": 1.05},
    fnc_pairs_in_template=make_tetrahedral_unit_fnc_pairs(),
    fnc_distance_ranges={1: (1.45, 1.65), 2: (2.40, 2.65)},
    fnc_output_constraint_types=[1, 2],
)
builder.build("Li3PO4")
if not poscar2cfg("Li3PO4", poscar_name="POSCAR", logger=logger):
    raise RuntimeError("POSCAR to CFG conversion failed")
```

The four P–O pairs use type 1 and six O–O pairs use type 2. Both local
site numbers and FNC atom numbers start at 1. Select consecutive FNC types
starting at 1. `packing_radii` controls exclusion during packing.
`fnc_distance_ranges` sets distance limits during RMC. Place `Li3PO4.cfg`,
`Li3PO4.fnc` and the scattering data in the RMC directory. Match the
structure name and type order in `config.yml` and use `set_fnc_switch(1)`
in the init. Set the RMC density, cutoffs and scattering coefficients for
your structure and dataset.

## Use an RMC CFG in VASP

Convert the final `Li3PO4.cfg` to a named Direct-format `Li3PO4.vasp`.
Passing `element_info` writes the element line. Place that file as `POSCAR`
in the VASP run directory. The following code prepares INCAR, KPOINTS and
POTCAR using the public classes from the VASP utility manual. Point the POTCAR
builder to the potential files available in your environment.

```python
#!/usr/bin/env python
from x_logger import XLogger

from rmc_util.util.cfg2poscar import cfg2poscar
from vasp_util import Config, VaspIncar, VaspKpoints, VaspPotcarBuilder

ELEMENTS = ["Li", "P", "O"]
POTENTIAL_DIRECTORY = "/path/to/potpaw_PBE.64"

logger = XLogger(log_level="info", logger_name="rmc_to_vasp")
if not cfg2poscar("Li3PO4", element_info=ELEMENTS, logger=logger):
    raise RuntimeError("CFG to VASP conversion failed")

config = Config()
incar = VaspIncar(config=config, logger=logger, auto_write=False)
incar.init()
incar.set_tag("IBRION", 2)
incar.set_tag("NSW", 100)
incar.set_tag("ISIF", 2)
incar.write()

kpoints = VaspKpoints(config=config, logger=logger, auto_write=False)
kpoints.set_mode("Monkhorst-Pack")
kpoints.set_grid(1, 1, 1)
kpoints.set_shift(0, 0, 0)
kpoints.write()

potcar = VaspPotcarBuilder(POTENTIAL_DIRECTORY, logger=logger)
if not potcar.build(ELEMENTS, poscar_name="POTCAR"):
    raise RuntimeError("POTCAR creation failed")
```

Here `ISIF=2` relaxes the ions at a fixed cell. Converge the energy cutoff,
spin settings, thresholds and k-point sampling for your system. To convert
the resulting CONTCAR back to CFG once, use
`rmc_dft.util.poscar2cfg.poscar2cfg("Li3PO4_relaxed", poscar_name="CONTCAR")`.
Keep species, counts and coordinate blocks in corresponding order.

## Alternate RMC and VASP

Run `rmc_dft install run` to place the launch templates. A fresh run needs
a VASP5-format `POSCAR0`, experimental data, INCAR, KPOINTS, POTCAR and any
constraints. The following keys illustrate the main settings to edit in the
shipped `config.yml`. Use its MPI or job sections to configure execution.

```yaml
cfg_name: Li3PO4
element_info: [Li, P, O]
rmc_exp_filename: Li3PO4.sq
rmc_bin: /path/to/rmcp.exe
dft_bin: /path/to/vasp_std
max_rmc_dft_loop: 3
auto_write: false
```

Set the RMC conditions in the working directory's `rmc_init.py`. For the
first DAT, follow the [worked inputs](../tutorial/dat_cases.md). For a
later partial update of an existing DAT, use `init(prefer_existing=True)`
and the relevant setter. To adjust the VASP stage in Python, place the
following `rmc_vasp_init.py`. Prepare POTCAR in the element order above.

```python
#!/usr/bin/env python
from vasp_util import VaspIncar, VaspKpoints

CONTINUE_NUMBERED_INIT = False


def run_vasp_init(config, *, vasp_incar=None, vasp_kpoints=None, logger=None):
    """Configure the VASP relaxation stage for this calculation."""
    if vasp_incar is None:
        vasp_incar = VaspIncar(config=config, logger=logger, auto_write=False)
    vasp_incar.init()
    vasp_incar.set_tag("IBRION", 2)
    vasp_incar.set_tag("NSW", 100)
    vasp_incar.set_tag("ISIF", 2)
    vasp_incar.write()

    if vasp_kpoints is None:
        vasp_kpoints = VaspKpoints(config=config, logger=logger, auto_write=False)
    vasp_kpoints.set_mode("Monkhorst-Pack")
    vasp_kpoints.set_grid(1, 1, 1)
    vasp_kpoints.set_shift(0, 0, 0)
    vasp_kpoints.write()
```

```bash
python -m rmc_dft.runners.rmc_vasp_script
```

RMC–DFT passes the RMC CFG to the next VASP POSCAR and converts CONTCAR
to the next RMC CFG. Check the newest `logNN_rmc` or `logNN_dft` and the
working structure before restarting. The runner's existing `restart`
selects the next stage from the latest numbered log. It reads
`rmc_init_N.py` or `rmc_vasp_init_N.py` just before the chosen stage.
`CONTINUE_NUMBERED_INIT=True` applies the numbered init to later stages
of the same kind. The runner does not archive init source automatically.

Numbered init files run in the same process with the existing
`RmcPotDat`. To change formats between calculations, prepare compatible
input and an appropriate executable. For a manual sequence, set the stage
order in `rmc_vasp_script_sequence_dat.py` and run
`python -m rmc_dft.runners.rmc_vasp_script_sequence`.

These examples follow the shipped launchers and each package's public API.
