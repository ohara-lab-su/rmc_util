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

(classical-potential-options)=
## Selecting an RMC_POT potential

| Route | RMC_POT and `rmc_util` support |
| --- | --- |
| **Built-in classical terms** | `[ BPOT ]` and TOP/ITP specify harmonic bonds and angles and periodic, harmonic, or Ryckaert–Bellemans dihedrals. `[ NBPOT ] / NB-TYPE = LJ` evaluates Lennard–Jones and Coulomb interactions with exclusions and 1–4 options. Use `RmcPotDatTop`, `set_fnc_switch(4)`, and `set_lj_potential()` in Python. [RMC_POT paper](https://doi.org/10.1002/jcc.23058) · [Official manual I.Q.1.1–1.2](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf) |
| **Published parameters mapped to standard terms** | The [Thomas example](#thomas-zeolite) maps published coefficients and verified bonds to TOP and standard LJ and Coulomb inputs. Use it to relax a framework with known connectivity. |
| **Custom finite-range radial pair tables** | `[ NBPOT ] / NB-TYPE = TABULATED` reads equally spaced distance–energy values. The [SHIK example](#shik-zeolite) includes a generator. Register existing files with `set_pair_potential(partials=...)`, or computed values with `tables=`. Other pair interactions can use the same format if their energy depends only on the pair type and distance. |
| **Pretrained AENET** | `set_aenet_potential()` prepares `[ AENET ]` input. Train the model externally and use an AENET-enabled executable for evaluation. This input route is mutually exclusive with the classical potential routes. [Artrith and Urban (2016)](https://doi.org/10.1016/j.commatsci.2015.11.047) |

`set_lj_potential()` writes input that mixes the LJ distance and well-depth parameters by atom type. RMC_POT also reads explicit pair coefficients through `LJ-C6-EACH` and `LJ-CPOW-EACH`. Those keys are outside this method's argument list. [v2023.1 source, `RunParams.cpp` lines 6628–6632](https://www.szfki.hu/~nphys/rmc%2B%2B/downloads.html)

Standard LJ and external tables are separate `NB-TYPE` choices. In v2023.1, tabulation does not apply bonded-neighbor exclusions, so the `rmc_util` table API rejects combined use with `[ BPOT ]`. A single radial pair table cannot represent three-body angles, polarization, reactive bond order, or periodic electrostatic summation. Check any mapping to the built-in bonded terms against the original force field term by term, including units. [Official manual I.Q.1.3 and II.I](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)

(shik-zeolite)=
## Classical SHIK potential (free format)

**Choose SHIK for oxide glasses or melts when no bond list is prescribed.** SHIK combines distance-dependent Buckingham and short-range repulsion terms with Wolf electrostatics. The bundled generator covers the four-element Na–Si–Al–O system. Crystalline zeolite frameworks and their pores require separate validation. [SHIK paper](https://doi.org/10.1063/1.5079663)

The bundled `rmc_init.py` includes an external-table example in its classical-potential section. Start with the existing initial structure and calculation settings. Match `CHEMICAL-SYMBOLS` in the free-format `.dat` file to the species order in the `.cfg` file (Si, Al, O, Na here). Use an atomic system with `FNC-TYPE = NONE` and remove any `[ BPOT ]` or `[ AENET ]` sections. When editing the bundled template, also comment out the SiO₂ AENET setup call.

```python
from rmc_util.potential_shik import ShikPotential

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

{ref}`Free-format DAT API <tabulated-pair-potential>`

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

(thomas-zeolite)=
## Classical Thomas force field (free format)

**Choose Thomas to relax tetrahedra and bridging angles with known periodic connectivity.** Thomas et al. used a flexible framework with bonds, angles, and Urey–Bradley terms, plus LJ and Coulomb interactions. They compared the composition dependence of the FAU lattice parameter against experiment using MD. The lattice comparison includes high-silica FAU. Other topologies and their pore openings require independent validation. The force field requires a bond list, which limits its use for discovering new connectivity. [Thomas, Nag, Yadav, Uniyal, Uma, and Subramanian (2020), Section 2 and Table 3](https://doi.org/10.1016/j.micromeso.2020.110119)

`potential_thomas.ThomasPotential` uses the harmonic bonds and angles of Eq. (1), the LJ and Coulomb form of Eq. (2), and the oxygen typing and composition rules of Eqs. (3)–(4) and Tables 1–2. The oxygen charge is −0.750 e for Si–O–Si or −0.925 e for Si–O–Al, and Na has charge +1.00 e. The class checks fourfold T coordination, two framework neighbors per oxygen, absence of Al–O–Al, and equal Na and Al counts. The two oxygen types are distinct in TOP and share the same elemental scattering type in CFG. The force constants account for RMC_POT's harmonic factor of one-half and the TOP distance unit of nm. [Thomas equations and tables](https://doi.org/10.1016/j.micromeso.2020.110119)

Select the Thomas section of the bundled `rmc_init.py`. Initialize a new free-format DAT and use the Thomas example on its own. Supply `thomas_network.json` with an `elements` array in CFG atom order and a `bonds` array of verified periodic T–O pairs using one-based indices. Specify the potential weight as `thomas_potential_sigma` in `config.yml`.

```python
from rmc_util.potential_thomas import ThomasPotential

potential = ThomasPotential.from_file("thomas_network.json")
topology, lj_settings = potential.make_potential(
    config.cfg_name,
    cutoff=12.0,
    exclusions=2,
    sigma=config.thomas_potential_sigma,
)
topology.write()
rmc_dat.set_fnc_switch(4)
rmc_dat.set_lj_potential(**lj_settings)
```

`make_potential()` prepares the TOP and LJ settings in memory. Save the TOP explicitly with `write()`. The preparation refuses an existing TOP with the same name. The example uses a 12 Å cutoff, excludes 1–2 and 1–3 pairs, and selects Lorentz–Berthelot mixing for the initial comparison. The paper does not specify all nonbonded settings needed for exact reproduction, and the v2023.1 angle reader has no Urey–Bradley distance term. The example omits that term. Full force-field equivalence and an actual Thomas RMC run remain unverified. [Free-format DAT API](../api/rmc_pot_dat_free.md) · [Official manual](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)
