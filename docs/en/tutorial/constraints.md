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

The bundled `rmc_init.py` includes an external-table example in its classical-potential section. Start with the existing initial structure and calculation settings. Match `CHEMICAL-SYMBOLS` in the free-format `.dat` file to the species order in the `.cfg` file (Si, Al, O, Na here). Use an atomic system with `FNC-TYPE = NONE` and remove any `[ BPOT ]` or `[ AENET ]` sections. When editing the bundled template, also comment out the SiO₂ AENET setup call.

```python
from rmc_util.potential import ShikPotential

# Set atom_counts to the atom counts by element in the CFG.
shik = ShikPotential(atom_counts)
rmc_dat.set_pair_potential(
    tables=shik.make_potential(),
    cutoff=shik.cutoff,
    energy_scale=1.0,
    sigma=0.237009665774,
)
```

Supply the atom counts from the `.cfg` composition. `ShikPotential` obtains the oxygen partial charge from charge neutrality. `make_potential()` evaluates the published equations to generate ten pair tables of distance [Å] and energy [eV]. `set_pair_potential()` writes `.tabpot` files and configures `NB-TYPE = TABULATED`, the cutoff, and the file references in `[ NBPOT ]`. This trial explicitly sets `energy_scale=1.0` to write eV values in the second column.

[Free-format DAT API](../api/rmc_pot_dat_free.md#tabulated-pair-potential)

### New and continued calculations

For a new calculation, call `rmc_dat.init(use_free_format=True, prefer_existing=False)`. The init script generates a fresh DAT, and `set_pair_potential(tables=...)` writes the tables. If `CHEMICAL-SYMBOLS` is unset, the species order from the CFG, as declared by `element_info` in `config.yml`, gives the DAT key and the pair references. The name `tabulate()` remains an alias for existing scripts.

Set `prefer_existing=True` for a continuation using saved DAT settings and tables. The requested potential must match the saved `[ NBPOT ]` settings, and all referenced files must be present. Missing or mismatched settings and missing or empty table files cause an error. The continuation does not regenerate any missing table.

### SHIK tables and cutoffs

Section 2.1 of the original paper truncates the short-range term at 8 Å and the Wolf electrostatic term at 10 Å. In the bundled example, `cutoff=shik.cutoff` writes `CUTOFF-TAB = 10` to match the last distance in the SHIK tables. Setting the DAT cutoff alone to 8 Å discards the tabulated Wolf contribution from 8 to 10 Å. With the existing tables, a setting above 10 Å still leaves the range limited to 10 Å. To change the Wolf interaction range, regenerate the tables using the new cutoff in Eq. (2) and use the same distance for `CUTOFF-TAB`. The scattering calculation uses `XMAX-FACTOR` for its distance range. [Original SHIK paper](https://doi.org/10.1063/1.5079663)

### External tables and the acceptance test in RMC_POT

- **Classical force fields in RMC_POT.** Page 2287 of O. Gereben and L. Pusztai's code paper gives the potential acceptance equation. The paper reports a refinement of liquid dimethyl trisulfide with OPLS-AA bonded and nonbonded terms. A follow-up investigates liquid bis(methylthio)methane and diethyl sulfide with EncadS and OPLS-AA. [RMC_POT paper (2012)](https://doi.org/10.1002/jcc.23058) · [Liquid-molecule applications (2013)](https://doi.org/10.1088/0953-8984/25/45/454201)
- **External numerical tables in RMC_POT.** Manual section I.Q.1.3 explains how to use distance–energy tables and gives an example of tabulated energy evaluation for bis(methylthio)methane. Section II.I describes the file format. The official Linux v2023.1 validation archive includes an Ar case using the built-in LJ potential. No runnable TABULATED case or trial history was found in that archive. [Manual](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf#page=28) · [Official validation examples](https://www.szfki.hu/~nphys/rmc%2B%2B/test_run_RMC_POT_lin_2023.1.tar.gz)

#### Bug in the v0.1.13 table conversion

In v0.1.13, `set_pair_potential(tables=...)` automatically converted eV to kJ per atom pair (1 eV = `1.602176634e-22` kJ). The resulting SHIK values at the distances evaluated during the run were below an internal threshold in RMC_POT Linux v2023.1. The executable loaded the tables and printed initial energies, but the values used in the potential acceptance test stayed constant during the trial moves. The `sigma` weight is applied when the main array is evaluated as `U / sigma²`. Changing `sigma` alone cannot recover the trial energy differences that were routed to a separate array before this step.

| Linux v2023.1 source | Observed behavior |
| --- | --- |
| `Source/FNC_POT.cpp:2757–2759, 2813–2821` | Reads the second column without energy conversion and interpolates linearly in distance. |
| `Source/HistoSet.cpp:2053–2059, 3502–3525` and `Source/units.h:74–75` | Accumulates initial energies in the main array. During trial updates, contributions with absolute values below `1e-10` go into a separate array. |
| `Source/RMC_POT.cpp:2322–2342, 2363–2383`, `Source/FNC_POT.cpp:3613–3627` and `Source/ChiSquared.cpp:3453–3460` | Calls the trial-time merge into the main array in the LJ branch. The TABULATED test in this example uses the main energy array. The potential score sums `U / sigma²` across pair types, and uphill moves normally use `exp(-Δχ²pot / 2)`, with early rejection for large increases. |
| `Source/RunParams.cpp:2445`, `Source/History.cpp:1308` and `Source/units.h:11` | The `E/kT` output treats the second column as kJ per atom pair. With eV or kJ/mol tables, the printed value cannot be interpreted as physical `E/kT`. |

The input-generation fix requires an explicit `energy_scale` and its matching `sigma` with `tables=`. When table values are multiplied by `c`, multiplying `sigma` by `sqrt(c)` preserves `U / sigma²` apart from the threshold routing described above. The equivalents of the trial's original `sigma=3.0e-12` are `energy_scale=1.0` and `sigma=0.237009665774` for eV, or `energy_scale=96.4853321233` and `sigma=2.32807359935` for kJ/mol. The completed run tested the eV pair. `energy_scale` is the `rmc_util` argument for writing the second column. RMC_POT receives the table and the potential `sigma`. Set the experimental `SIGMA` in `[ EXP ]` independently.

#### Verification of the acceptance test

The per-pair potential terms in `.hst` stayed constant for `04_shik_kj_per_pair`, and the potential test rejected 0 / 7,678,050 moves. With the eV tables in `05_shik_ev`, the potential terms varied and the potential test rejected 463,984 / 8,045,241 moves (5.77%).

### SHIK parameters and use in MD

- **Parameters used here.** S. Sundararaman, L. Huang, S. Ispas and W. Kob, *New interaction potentials for alkali and alkaline-earth aluminosilicate glasses*, J. Chem. Phys. **150**, 154505 (2019). The implementation uses the short-range term from Eq. (1), the Wolf-type electrostatic term from Eq. (2), the oxygen charge condition from Eq. (3), and the Na–Si–Al–O parameters in Tables 1 and 2. Following the text after Table 2, Na–Al and Si–Al use the electrostatic term alone. The paper tests melts and glasses by MD in LAMMPS. [Original paper DOI](https://doi.org/10.1063/1.5079663)
- **Inherited parameters and electrostatics.** The Si charge and Si–Si, Si–O, and O–O short-range parameters come from the same authors' 2018 oxide-glass force field. Eq. (2) in the 2019 paper cites Wolf's truncation method and its application to silica by Carré and colleagues. [Sundararaman et al. (2018)](https://doi.org/10.1063/1.5023707) · [Wolf et al. (1999)](https://doi.org/10.1063/1.478738) · [Carré et al. (2007)](https://doi.org/10.1063/1.2777136)
- **SHIK in MD.** The authors publish a LAMMPS input for sodium silicate glass. F. Lodesani and colleagues independently benchmarked SHIK for Na/K aluminosilicate glasses and reported limitations in reproducing the experimental resistivity trend with mixed alkalis. [Authors' LAMMPS example](https://github.com/compmatscirpi/SHIK-potential) · [Lodesani et al. (2020)](https://doi.org/10.1038/s41598-020-59875-7)
The papers and bundled examples reviewed here did not yield a peer-reviewed application that supplied SHIK as external tables in RMC_POT TABULATED mode.
