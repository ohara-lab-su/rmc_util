# Calculation parameters: fixed and free formats

The bundled `rmc.py` passes a `RmcPotDat` object to `run_rmc_init()` in
`rmc_init.py`. Initialize that object, set the sample parameters and save the
DAT. The bundled example uses fixed format and the type order Si, Al, O, Na
for a zeolite. To use the SiO₂ example below, replace the sample settings as a
group. Create the object as shown below when editing outside the launcher.

For a new input, select the format and pass `prefer_existing=False`. If the
DAT exists, `init()` copies it to `.dat.bak_init`. To edit an existing input,
call `init()` on a fresh object and set only the fields to change. An explicit
format in `init()` that conflicts with the file raises `ValueError`.

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(cfg_name="sample", auto_write=False)
rmc_dat.init(use_free_format=False, prefer_existing=False)
rmc_dat.set_comment("comment SiO2")
rmc_dat.set_density(0.0665715652)
rmc_dat.set_cutoffs([2.40, 1.25, 2.10])
rmc_dat.set_maximum_moves([0.01, 0.01])
rmc_dat.set_moveout_option(True)
rmc_dat.set_time_and_save(15, 1)
rmc_dat.set_r_spacing(0.025)
rmc_dat.set_data_flags([0, 0, 1, 0])
rmc_dat.set_exp_filename("sample.xsq")
rmc_dat.set_exp_range(1, 588)
rmc_dat.set_sigma_factor(0.05)
rmc_dat.set_swap_settings(0.0, 0)
rmc_dat.set_num_atoms_per_move(1)
rmc_dat.write()
```

`set_density()` sets number density (Å⁻³), `set_cutoffs()` the minimum pair
distances (Å), `set_maximum_moves()` the maximum displacements per type (Å)
and `set_r_spacing()` the radial bin width (Å). `set_time_and_save(15, 1)`
requests a 15-minute run with one-minute saves. The template already contains
one XRD record. This example uses points 1–588 of `sample.xsq`. Changing the
fixed-format counts alone with `set_data_flags()` creates no new records.
For multiple datasets, use the existing-DAT workflow with the required
records already present. Match the type order, density and measurement range
to your sample.

## Examples for different numbers of atomic species

For $n$ species, `set_cutoffs()` takes $n(n+1)/2$ values; `set_maximum_moves()` takes $n$ values. The following blocks are **independent alternatives**, not settings to apply together.

**SiO₂ (Si, O)**

```python
rmc_dat.set_density(0.0665715652)
rmc_dat.set_cutoffs([2.40, 1.25, 2.10])  # Si-Si, Si-O, O-O
rmc_dat.set_maximum_moves([0.01, 0.01])  # Si, O
```

**Fe–Si–B (Fe, Si, B)**

```python
rmc_dat.set_density(0.0915)
rmc_dat.set_cutoffs([2.2, 1.9, 1.75, 1.8, 1.75, 1.5])
# Fe-Fe, Fe-Si, Fe-B, Si-Si, Si-B, B-B
rmc_dat.set_maximum_moves([0.1, 0.1, 0.1])
```

**Li₃PO₄ (Li, P, O)**

```python
rmc_dat.set_density(0.0772877)
rmc_dat.set_cutoffs([
    1.8,  # Li-Li
    2.0,  # Li-P
    1.7,  # Li-O
    2.5,  # P-P
    1.3,  # P-O
    2.0,  # O-O
])
rmc_dat.set_maximum_moves([0.1, 0.1, 0.1])
```

**Zeolite (Si, Al, O, Na)**

```python
rmc_dat.set_density(0.0570880440)
rmc_dat.set_cutoffs([
    2.10, 2.20, 1.35, 2.20,  # Si-Si, Si-Al, Si-O, Si-Na
    2.20, 1.50, 2.20,        # Al-Al, Al-O, Al-Na
    2.00, 1.90, 2.30,        # O-O, O-Na, Na-Na
])
rmc_dat.set_maximum_moves([0.01, 0.01, 0.01, 0.01])
```

**Li–S–P–C (Li, S, P, C)**

```python
rmc_dat.set_density(0.0453277972)
rmc_dat.set_cutoffs([
    1.80, 1.80, 1.80, 1.70,  # Li-Li, Li-S, Li-P, Li-C
    1.80, 1.75, 1.60,        # S-S, S-P, S-C
    1.80, 1.60, 1.30,        # P-P, P-C, C-C
])
rmc_dat.set_maximum_moves([0.01, 0.01, 0.01, 0.01])
```

## Set bond angles and coordination numbers

Insert the selected examples after initialization and before the final
`rmc_dat.write()`. Both formats support `set_angle_constraint()` and
`set_coord_constraint()`. Atom types start at 1 in CFG order. Each constraint
kind has its own zero-based `index`. Even after adding two angles, the first
coordination constraint has `index=0`. An existing index replaces a record,
the current count appends one and a gap raises an error.

Both formats support the history buffer. Choose free format for chemical
symbols, SNC or AENET. For SiO₂, use the following settings.

```python
rmc_dat.set_history_buffer_size(200)
if rmc_dat.is_free_format():
    rmc_dat.set_element_info(["Si", "O"])
```

### Bond angles: SiO₂ and zeolite

Choose the example for your sample. Fixed format shares `dcosth` across all
angles. The zeolite uses different distribution widths for O–Si–O and O–Al–O
and a common bin width.

```python
# SiO2: 1=Si, 2=O; O-Si-O
rmc_dat.set_angle_constraint(
    central_type=1,
    neighbor1=(2, 1.40, 1.90),
    neighbor2=(2, 1.40, 1.90),
    distribution_type="GAUSSIAN",
    angle_degrees=109.47,
    distribution_width=0.12,  # width in cos(theta) space
    dcosth=0.05,
    sigma=0.01,
    index=0,
)
```

```python
# Zeolite: 1=Si, 2=Al, 3=O, 4=Na
rmc_dat.set_angle_constraint(
    central_type=1,
    neighbor1=(3, 1.40, 1.90),
    neighbor2=(3, 1.40, 1.90),
    distribution_type="GAUSSIAN",
    angle_degrees=109.47,
    distribution_width=0.12,
    dcosth=0.05,
    sigma=0.03,
    index=0,
)
rmc_dat.set_angle_constraint(
    central_type=2,
    neighbor1=(3, 1.55, 2.10),
    neighbor2=(3, 1.55, 2.10),
    distribution_type="GAUSSIAN",
    angle_degrees=109.47,
    distribution_width=0.15,
    dcosth=0.05,
    sigma=0.03,
    index=1,
)
```

### Coordination: one or multiple neighbor species

Each entry in `neighbors` gives `(type, rmin, rmax)`. Each entry in
`subconstraints` gives `(coordination number, target fraction, sigma)`.
For SiO₂, use two targets in one constraint for fourfold and fivefold Si with
the same neighbor shell. For the zeolite, list both Si and Al in one neighbor
list to constrain their combined count around O.

```python
# SiO2: Si-O coordination distribution
rmc_dat.set_coord_constraint(
    central_type=1,
    neighbors=[(2, 1.40, 1.90)],
    subconstraints=[
        (4, 0.998, 0.003),
        (5, 0.002, 0.012),
    ],
    index=0,
)
```

```python
# Zeolite: total O coordination by Si + Al = 2
rmc_dat.set_coord_constraint(
    central_type=3,
    neighbors=[
        (1, 1.40, 1.90),  # Si
        (2, 1.55, 2.10),  # Al
    ],
    subconstraints=[(2, 1.0, 0.01)],
    index=0,
)
```

## FNC and molecular topology

FNC uses **fixed neighbor relations identified by atom indices** in an existing `.fnc` file. `set_fnc_switch(3)` selects the FNC `MOVE_IN` mode; `set_fnc_switch(4)` selects topology mode. **These modes are alternatives, not simultaneous settings.** In free-format topology mode, `[ BPOT ]` is used while `FNC-TYPE` itself becomes `NONE`.

```python
# Update the distances in the existing sample.fnc.
rmc_dat.set_fnc_switch(3)
rmc_dat.set_fnc_distance_ranges({
    1: (1.20, 1.80),  # existing FNC constraint type 1
})
```

```python
# Use sample.top in a separate calculation.
rmc_dat.set_fnc_switch(4)
```

Choose one of these examples. In free format, call `rmc_dat.set_fnc_switch(0)`
to remove `[ BPOT ]` before switching from TOP back to distance FNC. Changes to
`.fnc` are immediate even with `auto_write=False`. Save the DAT at the end
with `rmc_dat.write()`.

`set_fnc_distance_ranges()` does not rebuild atom pairs or constraint types in `.fnc`; it only updates distance bounds for existing types. See the RMC_POT manual sections I.N, I.Q, and II for FNC, topology, and potential syntax, and the [FNC API](../api/rmc_pot_dat_fnc.md) and [TOP API](../api/rmc_pot_dat_top.md).

## Integration with the run scripts

`rmc.py` creates `Config("config.yml")`, `RmcPotLog`, and `RmcPotDat`, calls `run_rmc_init(config=config, rmc_dat=rmc_dat, logger=logger)` to edit calculation parameters, and then calls `run_rmc()`. The settings on this page can be placed in `run_rmc_init()` in `rmc_init.py`. Select the relevant blocks for the material and constraint method.

Relevant RMC_POT manual sections are I.C (cutoffs), I.K (angles), I.L (coordination), I.N (FNC), I.O.2 (SNC/Qn), I.Q (potentials), and II.C (`.dat` formats). The shared RMC_UTIL API is described in [RmcPotDat](../api/rmc_pot_dat.md).
