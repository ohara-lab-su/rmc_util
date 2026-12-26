# Classical potentials

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/rmc_util/en/potentials.html)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/rmc_util/ja/potentials.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/en/potentials.html)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

RMC_POT can evaluate classical force fields through built-in bonded and nonbonded terms or through external tables for distance-dependent pair energies. This page explains the free-format DAT settings, the examples in the bundled `rmc_init.py`, and the validation available for each method.

(classical-potential-options)=
## Selecting an RMC_POT potential

| Route | RMC_POT and `rmc_util` support |
| --- | --- |
| **Built-in classical terms** | `[ BPOT ]` and TOP/ITP specify harmonic bonds and angles and periodic, harmonic, or Ryckaert–Bellemans dihedrals. `[ NBPOT ] / NB-TYPE = LJ` evaluates Lennard–Jones and Coulomb interactions with exclusions and 1–4 options. Use `RmcPotDatTop`, `set_fnc_switch(4)`, and `set_lj_potential()` in Python. [RMC_POT paper](https://doi.org/10.1002/jcc.23058) · [Official manual I.Q.1.1–1.2](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf) |
| **Published parameters mapped to standard terms** | The {ref}`Thomas example <thomas-zeolite>` supplies published coefficients to the standard LJ and Coulomb terms under `NB-TYPE = LJ` and to the harmonic bonds and angles under `[ BPOT ]`. RMC_POT uses the bonds specified in TOP during trial moves. |
| **Custom finite-range radial pair tables** | Use `set_pair_potential(partials=...)` for existing tables and `tables=` for computed points. {ref}`External pair tables <external-pair-tables>` |
| **Tabulated SHIK** | `set_tabulated_shik_potential()` generates SHIK pair tables and registers them in fixed- or free-format DATs. {ref}`Tabulated SHIK <shik-zeolite>` |
| **LAMMPS SHIK** | `set_lammps_shik_potential()` assigns the force-field file in a free DAT. Use the matching RMC_POT executable. {ref}`LAMMPS SHIK <lammps-shik>` |
| **Pretrained AENET** | `set_aenet_potential()` prepares `[ AENET ]` input. Train the model externally and use an AENET-enabled executable for evaluation. This input route is mutually exclusive with the classical potential routes. [Artrith and Urban (2016)](https://doi.org/10.1016/j.commatsci.2015.11.047) · {ref}`ANN input example <ann-input>` |
| **ReaxFF / xreac** | Single-point evaluation runs in Python alone. Trial evaluation uses the rmc_util-compatible build of RMC_POT to call the persistent `rmc_util` worker. [xreac selection, implementation and reproduction](xreac.md) |
| **ReaxFF / PuReMD** | The compatible RMC_POT build calls PuReMD directly when selected in the DAT. {ref}`Input and launch example <reaxff-puremd>` |
| **ReaxFF / LAMMPS** | The compatible RMC_POT build uses LAMMPS. {ref}`Input and launch example <reaxff-lammps>` |

## Built-in bonded terms, Lennard–Jones, and Coulomb

Supply bonds, angles, dihedrals, and charges in TOP/ITP and use `rmc_dat.set_fnc_switch(4)` to select `[ BPOT ]`. The `rmc_dat.set_lj_potential(...)` call writes `NB-TYPE = LJ`, per-type LJ parameters, cutoffs, and weights under `[ NBPOT ]`. Order the LJ parameters by the first appearance of each type in the TOP `[ atoms ]` section. Set bonded-neighbor exclusions in TOP and 1–4 scales in the DAT LJ settings. [TOP API](api/rmc_pot_dat_top.md) · [Free-format DAT API](api/rmc_pot_dat_free.md)

`set_lj_potential()` writes input that mixes the LJ distance and well-depth parameters by atom type. RMC_POT also reads explicit pair coefficients through `LJ-C6-EACH` and `LJ-CPOW-EACH`. Those keys are outside this method's argument list. [v2023.1 source, `RunParams.cpp` lines 6628–6632](https://www.szfki.hu/~nphys/rmc%2B%2B/downloads.html)

(external-pair-tables)=
## External radial pair tables

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`set_pair_potential()` registers energy tables that depend on the element
pair and distance. Supported standard fixed DATs use potential number `10`.
Free DATs use `[ NBPOT ] / NB-TYPE = TABULATED`.

The table starts with the number of points and a comment line, followed by two columns for distance [Å] and energy. Distances must increase at equal intervals.

- Pass points computed in Python to `tables=` by element pair. Supply energies in eV and specify `energy_scale` and its matching `sigma`. The `rmc_util` API saves the tables and writes their DAT references.
- To use existing tables, pass a sequence of `(index, filename, sigma, sigma_mode)` to `partials=`. One-based pair indices follow the element order in `CHEMICAL-SYMBOLS`. This route uses the supplied table values. Check the `IND_SIGMA_FILE` entries in the DAT file for the referenced tables.

{ref}`Arguments and file format <tabulated-pair-potential>`

Standard LJ and external tables are separate `NB-TYPE` choices. In v2023.1, tabulation does not apply bonded-neighbor exclusions, so the `rmc_util` table API rejects combined use with `[ BPOT ]`. A single radial pair table cannot represent three-body angles, polarization, reactive bond order, or periodic electrostatic summation. Check any mapping to the built-in bonded terms against the original force field term by term, including units. [Official manual I.Q.1.3 and II.I](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)

<a name="shik-zeolite"></a>

(shik-zeolite)=
## Classical SHIK potential (fixed and free format)

**Choose SHIK for oxide glasses or melts when no bond list is prescribed.** SHIK combines distance-dependent Buckingham and short-range repulsion terms with Wolf electrostatics. The bundled generator covers the four-element Na–Si–Al–O system. Crystalline zeolite frameworks and their pores require separate validation. [SHIK paper](https://doi.org/10.1063/1.5079663)

Select the `set_tabulated_shik_potential()` example in the classical
potential section of the bundled `rmc_init.py`. In free format, match
`CHEMICAL-SYMBOLS` to the CFG type order (Si, Al, O, Na in the example).
Use an atomic system with `FNC-TYPE = NONE` and remove any `[ BPOT ]` or
`[ AENET ]` sections. Leave the SiO₂ AENET call disabled.

**Direct editing of free-format DAT.** Place the tables in the run directory and register them as shown below. An `IND_SIGMA_FILE` record contains the partial pair index, a weight on the scale of the table, and the filename. This excerpt shows only Si–Si (pair 1). The bundled four-type example references all ten tables in the order `11, 12, 13, 14, 22, 23, 24, 33, 34, 44`.

```text
[ NBPOT ]
NB-TYPE = TABULATED
CUTOFF-TAB = 10
TEMPERATURE = 298
IND_SIGMA_FILE = 1 0.237009665774 Si-Si.tabpot
```

```python
# Set atom_counts to the atom counts by element in the CFG.
rmc_dat.set_tabulated_shik_potential(
    atom_counts=atom_counts,
    energy_scale=1.0,
    sigma=0.237009665774,
)
```

Supply the atom counts from the CFG. The SHIK method obtains the oxygen
partial charge from charge neutrality and evaluates the published equations
at each distance [Å] for ten element pairs. It writes the `.tabpot` files and
sets the table references and cutoff in the DAT. With `energy_scale=1.0`,
the second column contains energies in eV.

{ref}`SHIK DAT API <shik-dat-methods>`

### New and continued calculations

For a new calculation, use `prefer_existing=False`. Select free format with
`use_free_format=True` or fixed format with `False`. If `CHEMICAL-SYMBOLS`
is unset in a free DAT, the setter uses `element_info` in `config.yml` for
the CFG type order and table references. To continue with the saved DAT
and tables as-is, open the DAT with `init()` and omit the SHIK setter.

### SHIK in fixed-format DAT

`set_tabulated_shik_potential()` writes the same SHIK tables for both
formats. The fixed DAT stores potential number `10`, cutoff [Å],
temperature [K], and table count, followed by a filename, one-based pair
index, and weight for each table. Match the CFG type order in `element_info`
in `config.yml`. The Python editor supports the standard fixed layout with
one XRD dataset or none, with no preceding constraint records or FNC.
Use the standard executable that does not require a common-neighbor
record. Select free format when using SNC.

### SHIK tables and cutoffs

Section 2.1 of the original paper truncates the short-range term at 8 Å
and the Wolf electrostatic term at 10 Å. The SHIK setter writes a 10 Å
DAT cutoff to match the table endpoint. The free-format key is
`CUTOFF-TAB`. Setting the DAT cutoff alone to 8 Å drops the Wolf
contribution from 8 to 10 Å. For a range beyond 10 Å, regenerate the
external tables with the cutoff in Eq. (2) and specify the same distance
in the DAT. `XMAX-FACTOR` controls the scattering distance range.
[Original SHIK paper](https://doi.org/10.1063/1.5079663)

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

When table values are multiplied by `c`, multiplying `sigma` by
`sqrt(c)` preserves `U / sigma²` apart from the threshold routing above.
The equivalents of the original `sigma=3.0e-12` are `energy_scale=1.0`
and `sigma=0.237009665774` for eV, or `energy_scale=96.4853321233`
and `sigma=2.32807359935` for kJ/mol. The completed run used the eV pair.
For tabulated SHIK, pass `energy_scale` and `sigma` to
`set_tabulated_shik_potential()`. The energy scale applies to the second
column of the table. Set experimental `SIGMA` in `[ EXP ]` independently.

#### Verification of the acceptance test

The per-pair potential terms in `.hst` stayed constant for `04_shik_kj_per_pair`, and the potential test rejected 0 / 7,678,050 moves. With the eV tables in `05_shik_ev`, the potential terms varied and the potential test rejected 463,984 / 8,045,241 moves (5.77%).

### SHIK parameters and use in MD

- **Parameters used here.** S. Sundararaman, L. Huang, S. Ispas and W. Kob, *New interaction potentials for alkali and alkaline-earth aluminosilicate glasses*, J. Chem. Phys. **150**, 154505 (2019). The implementation uses the short-range term from Eq. (1), the Wolf-type electrostatic term from Eq. (2), the oxygen charge condition from Eq. (3), and the Na–Si–Al–O parameters in Tables 1 and 2. Following the text after Table 2, Na–Al and Si–Al use the electrostatic term alone. The paper tests melts and glasses by MD in LAMMPS. [Original paper DOI](https://doi.org/10.1063/1.5079663)
- **Inherited parameters and electrostatics.** The Si charge and Si–Si, Si–O, and O–O short-range parameters come from the same authors' 2018 oxide-glass force field. Eq. (2) in the 2019 paper cites Wolf's truncation method and its application to silica by Carré and colleagues. [Sundararaman et al. (2018)](https://doi.org/10.1063/1.5023707) · [Wolf et al. (1999)](https://doi.org/10.1063/1.478738) · [Carré et al. (2007)](https://doi.org/10.1063/1.2777136)
- **SHIK in MD.** The authors publish a LAMMPS input for sodium silicate glass. F. Lodesani and colleagues independently benchmarked SHIK for Na/K aluminosilicate glasses and reported limitations in reproducing the experimental resistivity trend with mixed alkalis. [Authors' LAMMPS example](https://github.com/compmatscirpi/SHIK-potential) · [Lodesani et al. (2020)](https://doi.org/10.1038/s41598-020-59875-7)

The papers and bundled examples reviewed here did not yield a peer-reviewed application that supplied SHIK as external tables in RMC_POT TABULATED mode.

<a name="lammps-shik"></a>

(lammps-shik)=
## LAMMPS SHIK (free format)

Use a periodic system with a free DAT and select `rmcp_lammps_shik_agc.exe`
as `rmc_bin` in `config.yml`. Set `CHEMICAL-SYMBOLS` in CFG type order
and disable swap moves and other potentials. `shik.field` is a LAMMPS
`real`-unit file referenced from the calculation's working directory.
Specify short-range and Coulomb cutoffs [Å], fixed charges [e] per
element, and coefficients for each pair. The charges must sum to 0 e for
the CFG composition. The square of `sigma` has the total-energy unit
[kcal/mol]. The program checks that the force-field file exists before
starting RMC_POT.

- Use `cutoffs SHORT COULOMB` for the short-range and Coulomb cutoffs.
- Use one `charge ELEMENT Q` record per element.
- Use one `pair ELEMENT1 ELEMENT2 A B C D GAMMA_SHORT GAMMA_COULOMB`
  record per pair, including like-element pairs. Convert the coefficients
  to `real` units. Comments start with `#`.

```python
rmc_dat.set_lammps_shik_potential(force_field="shik.field", sigma=1.0)
```

Use `set_lammps_shik_debug()` to enable `LAMMPS_SHIK_TRIAL` output.
To switch an existing free DAT, open it with `init()` first.

- To switch from tables to LAMMPS SHIK, check the current references and
  pass `replace_tabulated=True` to `set_lammps_shik_potential()`.
  The DAT drops the references. The table files remain available.
- To switch from LAMMPS SHIK to tables, call
  `set_tabulated_shik_potential()` to generate and register tables.
  This removes the LAMMPS SHIK settings from the DAT.

Select the matching `rmc_bin` after switching. The DAT retains other
settings, including experimental datasets and constraints.

<a name="thomas-zeolite"></a>

(thomas-zeolite)=
(thomas-zeolite)=
## Classical Thomas force field (free format)

**The Thomas setup supplies published parameters to the built-in RMC_POT equations.** The nonbonded mode is `[ NBPOT ] / NB-TYPE = LJ`. The DAT supplies the LJ parameters and TOP supplies the atom types and charges. RMC_POT uses these to calculate LJ and Coulomb energies from pair distances. The `[ BPOT ]` section and TOP specify which atoms use the harmonic bond and angle terms. The Thomas setup uses the same built-in routines. The {ref}`SHIK setup <shik-zeolite>` evaluates the energy at each tabulation distance during input preparation and supplies the resulting `.tabpot` files to `NB-TYPE = TABULATED`.

Thomas et al. used a flexible framework with bonds, angles, and Urey–Bradley terms, plus LJ and Coulomb interactions. They compared the composition dependence of the FAU lattice parameter against experiment using MD. The lattice comparison includes high-silica FAU. Other topologies and their pore openings require independent validation. RMC_POT uses the same bonded atom pairs from TOP throughout the run. [Thomas, Nag, Yadav, Uniyal, Uma, and Subramanian (2020), Section 2 and Table 3](https://doi.org/10.1016/j.micromeso.2020.110119)

`potential_thomas.ThomasPotential` uses the harmonic bonds and angles of Eq. (1), the LJ and Coulomb form of Eq. (2), and the oxygen typing and composition rules of Eqs. (3)–(4) and Tables 1–2. The oxygen charge is −0.750 e for Si–O–Si or −0.925 e for Si–O–Al, and Na has charge +1.00 e. The class checks fourfold T coordination, two framework neighbors per oxygen, absence of Al–O–Al, and equal Na and Al counts. The two oxygen types are distinct in TOP and share the same elemental scattering type in CFG. The force constants account for RMC_POT's harmonic factor of one-half and the TOP distance unit of nm. [Thomas equations and tables](https://doi.org/10.1016/j.micromeso.2020.110119)

### Define the bond list from a CFG

Added in v0.1.17, `ThomasPotential.make_bonds_from_cfg()` reads an atomic CFG v3 directly and finds Si–O and Al–O candidates within the specified minimum-image distance intervals. It selects four bonds per T, two per O, and at most one Al neighbor per O. Of the complete assignments, it selects one that minimizes the sum of the harmonic bond penalties for deviations from Thomas's equilibrium distances. This criterion assigns bonds using distances. Angle and nonbonded energies and agreement with scattering data are outside this selection. Several assignments can have the same cost.

The method returns the elements in CFG order and one-based `(T, O)` atom pairs. If the given intervals cannot support a complete assignment, it reports the number of selected bonds and the indices of atoms with too few assigned bonds. The intervals select eligible bond pairs for input preparation. The RMC coordination-number constraint is configured separately.

If verified bonds are available, pass them directly to `ThomasPotential(elements, bonds)`, or put the arrays in `thomas_network.json` and read them with `from_file()`. Use the element order and atom indices of the CFG used for the run.

### Use the bundled rmc_init.py

The `from_cfg()` call below reads the CFG, selects the bond list, and assigns oxygen types and charges. Select the Thomas section in the bundled example and initialize a fresh free-format DAT. Specify `thomas_potential_sigma` in `config.yml`. The example distance intervals are for bond selection. Set the nonbonded cutoff separately using `cutoff=12.0`.

```python
from rmc_util.potential_thomas import ThomasPotential
from rmc_util.util.zeolite import ZeoliteCutoffs

potential = ThomasPotential.from_cfg(
    f"{config.cfg_name}.cfg",
    config.element_info,
    cutoffs=ZeoliteCutoffs(si_o=(1.40, 1.90), al_o=(1.55, 2.10)),
)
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

`make_potential()` prepares the TOP and LJ settings in memory. Save the TOP explicitly with `write()`. The preparation refuses an existing TOP with the same name. The example uses a 12 Å cutoff, excludes 1–2 and 1–3 pairs, and selects Lorentz–Berthelot mixing for the initial comparison. The paper does not specify all nonbonded settings needed for exact reproduction, and the v2023.1 angle reader has no Urey–Bradley distance term. The example omits that term. Full force-field equivalence and an actual Thomas RMC run remain unverified. [Free-format DAT API](api/rmc_pot_dat_free.md) · [Official manual](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)

**Direct DAT editing.** Prepare `sample.top` for `sample.cfg` and set `FNC-TYPE = NONE` in `[ GENERAL ]`. The example below assumes the TOP contains all five force-field types in the order `Si, Al, O_Si, O_Al, Na`. `LJ-SIG-AMEAN` uses arithmetic mixing of distance parameters [Å], while `LJ-EPS-GMEAN` uses geometric mixing of well depths [kJ/mol]. `SIGMA-OVERALLPOT` is the combined bonded and nonbonded weight. Choose its value for the calculation. `1.0` is illustrative.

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

Specify bonds, angles, charges, and the exclusion depth in the TOP. If the TOP uses a subset of the force-field types, match `NGR-TYPES` and both LJ rows to the count and order of the types present.

## Configure ReaxFF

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

(reaxff-puremd)=
### ReaxFF with PuReMD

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

{ref}`Charge models and force-field requirements <puremd-charge-model-en>` · [PuReMD implementation and reconstruction](puremd.md)

(reaxff-lammps)=
### ReaxFF with LAMMPS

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

(reaxff-standalone)=
## Single-point ReaxFF evaluation with xreac

Single-point evaluation runs in Python alone. Trial evaluation uses the rmc_util-compatible build of RMC_POT to call the persistent `rmc_util` worker. [xreac selection, implementation and reproduction](xreac.md)

`ReaxffPotential` evaluates the total energy and partial charges of a periodic configuration using a supplied standard ReaxFF parameter file. Install xreac v0.10.0 in the Python environment using the [upstream instructions](https://github.com/hsulab/xreac#install).

```python
from rmc_util.potential_reaxff import ReaxffPotential

potential = ReaxffPotential(force_field_path)
energy, charges = potential.evaluate_cfg(
    cfg_path,
    element_info,
    total_charge=0.0,
)
```

`element_info` lists the elements in atomic CFG v3 type order. For direct input, use `evaluate(symbols, positions, cell, total_charge=...)`. Supply one element label per coordinate row, Cartesian positions and the full cell in Å, with lattice vectors as rows. The result contains the total energy in kcal/mol and per-atom partial charges in e.

This integration relies on internal APIs of unmodified xreac v0.10.0. Other versions are rejected at initialization. Both direct evaluation and the worker rebuild periodic neighbors for each configuration, solve QEq through `EnergyModel.components()`, and sum the energy components. They skip reverse differentiation for forces.

For each σ, π, and ππ term, `rmc_util` evaluates powers and exponentials only for pairs with positive atomic radii at both ends for that term. This prevents overflow in inactive terms while retaining the other contributions of the same pair and its nonbonded interactions. The evaluator checks that the energy and charges are finite and that the total charge agrees within 1×10⁻⁸ e. [ReaxFF paper](https://doi.org/10.1021/jp004368u) · [Charge equilibration paper](https://doi.org/10.1021/j100161a070)

RMC_POT v2023.1 reads radial pair tables through `TABULATED` and calls the AENET atomic-energy API through `[ AENET ]`. ReaxFF bond orders and charges also depend on the surrounding configuration. The compatible build evaluates the initial configuration once and sends all trial coordinates after each successful distance check. The worker returns a whole-cell energy. C++ subtracts the last accepted value. [RMC_POT manual, I.Q.1.3 and I.Q.2](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)

(reaxff-worker)=
### Persistent worker protocol

The rmc_util-compatible executable starts `python -X utf8 -m rmc_util.runners.reaxff_worker` itself. No manual startup is needed. The parent sends one JSON object per line on stdin and reads one reply per line from stdout. The example shows the input format.

```text
{"force_field_path":"/path/to/ffield","symbols":["Si","O"],"cell":[[20,0,0],[0,20,0],[0,0,20]],"total_charge":0.0}
{"positions":[[1.0,1.0,1.0],[2.6,1.0,1.0]]}
```

1. The first line supplies the parameter-file path, **one element label per atom**, a 3×3 cell in Å, and the total charge in e. The cell must be right-handed, with one lattice vector per row. The worker loads the parameter file once and replies with `{"status": "ready"}`.
2. Each subsequent line supplies the full Cartesian coordinates in Å for one configuration. Coordinate rows follow the atom count and order established during initialization. The reply field `energy_kcal_mol` contains the total energy of the input cell.
3. Close stdin for a normal exit. Invalid input or an evaluation failure yields an `{"error": "message"}` reply and exit code 1. Diagnostics use stderr.

The parent computes `ΔU` and handles trial acceptance and rejection. Stock RMC_POT v2023.1 has no connection to the worker.
