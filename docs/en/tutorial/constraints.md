# Checking structural constraints

For bond angles and first-shell coordination, compare the
[fixed and free DAT examples with Python](input_editing.md#geometry-dat).
For connectivity, see [switching between distance FNC and TOP](input_editing.md#fnc-top-settings).

Prepare any FNC/topology files required by the structural model. The `RmcPot.check_fnc_cutoff_consistency()` method checks FNC minimum distances against DAT hard-sphere cutoffs using the actual atom-index pairs in the FNC file and atom-type blocks in the CFG file. It does not assume a fixed mapping from constraint-type numbers to element pairs.

See the [RmcPot API](../api/rmc_pot.md) and the [input format reference](../reference/rmcpot_input_explained.md).

(snc-dat)=

## SNC / Qn: network connectivity

Use a free-format DAT and the Qn / SNC executable from the [build guide](../guide/installation.md#rmc-pot-build-options). The following is the Q4 section corresponding to the bundled SiO₂ example. For Q5 and Q3, add separate `[ SNC ]` sections with `5 0.002 0.04` and `3 0.004 0.04`, respectively, as `COORDNUM_FRACT_SIGMA`.

```text
[ SNC ]
CTYPE_FTYPE_FROM_TO = 1 2 1.45 1.80
STYPE_FROM_TO = 1 1.45 1.80
COORDNUM_FRACT_SIGMA = 4 0.994 0.04
```

The first record specifies the central type, first-neighbor type, and minimum and maximum distances [Å]. `STYPE_FROM_TO` gives the type and distance window for a second-neighbor candidate. Use one record per type when both Si and Al are candidates.

Unlike a first-shell coordination constraint, SNC evaluates central–first-neighbor–second-neighbor connectivity. `coordination_number` is the number of first neighbors satisfying the connectivity condition; `fraction` is the target fraction (0–1) of central atoms. Each `index` identifies a separate `[ SNC ]` section.

The SiO₂ and zeolite examples are independent. Prepare a CFG and free-format
DAT for each sample. Only the specified SNC index is replaced if it exists.
To replace the entire set, call `rmc_dat.initialize_qn_constraints()` before
the first `set_qn_constraint()`.

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(cfg_name="sample", auto_write=False)
rmc_dat.init(use_free_format=True)
rmc_dat.set_element_info(["Si", "O"])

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
rmc_dat.write()
```

Use a separate input with the type order Si, Al, O, Na for the zeolite.
O is type 3.

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(cfg_name="zeolite", auto_write=False)
rmc_dat.init(use_free_format=True)
rmc_dat.set_element_info(["Si", "Al", "O", "Na"])

# Si-O-(Si/Al) and Al-O-(Si/Al) in the zeolite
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
rmc_dat.write()
```

To exclude Al–O–Al connectivity from the second-neighbor candidates, use `second_neighbors=[(1, 1.40, 1.90)]` for the Al-centered SNC. This selects allowed second-neighbor species; it does not fix individual atom indices as FNC does. See RMC_POT manual I.O.2 and free-format `[ SNC ]`.

(aenet-dat)=

(ann-input)=
## ANN potential (free format)

Use a separate Si, O input for this example. Open its free-format DAT and apply
the settings before saving.
The following free DAT matches the Python call below. The one-based type indices follow `CHEMICAL-SYMBOLS` and the CFG type order. Omitting `CUTOFF-AENET` uses the trained model's cutoff. This section is available in free format.

```text
[ AENET ]
IND_ANN-FILE_TYPE-NAME = 1 Si.nn Si
IND_ANN-FILE_TYPE-NAME = 2 O.nn O
WRITE-ATOMIC-ENERGY = 1
AENET-STEP = 1
SIGMA = 1.0
```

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
rmc_dat.write()
```

Place `Si.nn` and `O.nn` in the run directory. RMC_POT must be built with AENET support. `sigma` weights the ANN energy contribution; it is not directly the experimental measurement uncertainty. See the ANN-potential section I.Q.2 of the manual.

<a id="classical-potential-options"></a>
<a id="shik-zeolite"></a>
<a id="thomas-zeolite"></a>

## Classical potentials

See [Classical potentials](../potentials.md) for the built-in terms and external tables. The bundled `rmc_init.py` examples are documented under {ref}`SHIK <shik-zeolite>` and {ref}`Thomas <thomas-zeolite>`.
