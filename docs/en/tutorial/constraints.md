# Checking structural constraints

Prepare any FNC/topology files required by the structural model. The `RmcPot.check_fnc_cutoff_consistency()` method checks FNC minimum distances against DAT hard-sphere cutoffs using the actual atom-index pairs in the FNC file and atom-type blocks in the CFG file. It does not assume a fixed mapping from constraint-type numbers to element pairs.

See the [RmcPot API](../api/rmc_pot.md) and the [input format reference](../reference/rmcpot_input_explained.md).

## SNC / Qn: network connectivity

Unlike a first-shell coordination constraint, SNC evaluates central–first-neighbor–second-neighbor connectivity. `coordination_number` is the number of first neighbors satisfying the connectivity condition; `fraction` is the target fraction (0–1) of central atoms. Each `index` identifies a separate `[ SNC ]` section.

```python
# SiO2: 1=Si, 2=O. Separate SNC sections for Q5 / Q4 / Q3
for index, coordination_number, fraction in [
    (0, 5, 0.002),
    (1, 4, 0.994),
    (2, 3, 0.004),
]:
    rmc_dat.set_qn_constraint(
        central_type=1,
        first_neighbor_type=2,
        first_neighbor_minimum=1.45,
        first_neighbor_maximum=1.80,
        second_neighbors=[(1, 1.45, 1.80)],
        coordination_number=coordination_number,
        fraction=fraction,
        sigma=0.04,
        index=index,
    )
```

```python
# Zeolite: Si-O-(Si/Al) and Al-O-(Si/Al)
rmc_dat.set_qn_constraint(
    central_type=1,
    first_neighbor_type=3,
    first_neighbor_minimum=1.40,
    first_neighbor_maximum=1.90,
    second_neighbors=[(1, 1.40, 1.90), (2, 1.55, 2.10)],
    coordination_number=4,
    fraction=1.0,
    sigma=0.03,
    index=0,
)
rmc_dat.set_qn_constraint(
    central_type=2,
    first_neighbor_type=3,
    first_neighbor_minimum=1.55,
    first_neighbor_maximum=2.10,
    second_neighbors=[(1, 1.40, 1.90), (2, 1.55, 2.10)],
    coordination_number=4,
    fraction=1.0,
    sigma=0.03,
    index=1,
)
```

To exclude Al–O–Al connectivity from the second-neighbor candidates, use `second_neighbors=[(1, 1.40, 1.90)]` for the Al-centered SNC. This selects allowed second-neighbor species; it does not fix individual atom indices as FNC does. See RMC_POT manual I.O.2 and free-format `[ SNC ]`.

## ANN potential (free format)

```python
rmc_dat.set_aenet_potential(
    potentials=[
        (1, "Si.nn", "Si"),
        (2, "O.nn", "O"),
    ],
    sigma=1.0,
    aenet_step=1,
    write_atomic_energy=True,
)
```

Place `Si.nn` and `O.nn` in the run directory. RMC_POT must be built with AENET support. `sigma` weights the ANN energy contribution; it is not directly the experimental measurement uncertainty. See the ANN-potential section I.Q.2 of the manual.

(shik-zeolite)=
## Classical SHIK potential (free format)

The bundled `rmc_init.py` includes a sodium-zeolite example in its classical-potential section. Start with the existing initial structure and calculation settings. Match `CHEMICAL-SYMBOLS` in the free-format `.dat` file to the species order in the `.cfg` file (Si, Al, O, Na here). Use an atomic system with `FNC-TYPE = NONE` and remove any `[ BPOT ]` or `[ AENET ]` sections. When editing the bundled template, also comment out the SiO₂ AENET setup call.

```python
from rmc_util.potential import ShikPotential

shik = ShikPotential({"Si": 488, "Al": 12, "O": 1000, "Na": 12})
rmc_dat.set_pair_potential(
    tables=shik.tabulate(),
    cutoff=shik.cutoff,
    sigma=3.0e-12,
)
```

Supply the atom counts from the `.cfg` composition. `ShikPotential` obtains the oxygen partial charge from charge neutrality and generates ten pair tables of distance [Å] and energy [eV]. `set_pair_potential()` writes `.tabpot` files and configures `NB-TYPE = TABULATED`, the cutoff, and the file references in `[ NBPOT ]`. The default table energy unit for RMC_POT Linux v2023.1 is kJ per atom pair.

`sigma=3.0e-12` is the initial value for this trial. It weights the potential term for all pairs in `[ NBPOT ]`. Set the experimental `SIGMA` in `[ EXP ]` independently. In an existing calculation directory, keep the current settings and copy the classical-potential example from the bundled template.

[Free-format DAT API](../api/rmc_pot_dat_free.md#tabulated-pair-potential) · [SHIK paper](https://doi.org/10.1063/1.5079663)
