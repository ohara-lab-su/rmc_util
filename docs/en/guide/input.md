# Input Files

RMC_POT input consists of an atomic configuration, run parameters, experimental datasets, and, when required, structural constraints and potentials. RMC_UTIL is a Python library for reading, writing, and editing some of these files. Distinguish the **input specification of the RMC_POT executable** from the **RMC_UTIL API**.

## File roles

| File | Role | Related RMC_UTIL API |
| --- | --- | --- |
| `*.cfg` | Initial configuration, atom-type counts, simulation cell | `RmcPot`, `util.cfg2poscar`, `util.poscar2cfg` |
| `*.dat` | Run parameters, experimental datasets, constraints, output controls | `RmcPotDat`, `RmcPotDatFixed`, `RmcPotDatFree` |
| Experimental data files | Measured diffraction or EXAFS data and required coefficients | Referenced from `*.dat` |
| `*.fnc` | Fixed-neighbour relationships and allowed distances | `RmcPotDatFnc` |
| `*.top` | Molecular topology and interactions | `RmcPotDatTop` |
| `*.tabpot` | Distance–energy table referenced by free-format `[ NBPOT ]` | `RmcPotDatFree.set_pair_potential()` |

For syntax, headers, and column definitions, see [Detailed RMC_POT Input Files](../reference/rmcpot_input_explained.md), corresponding to sections II.C–II.I of the RMC_POT user guide 2023.1.

## Initial configuration `*.cfg`

According to section II.D, a text `*.cfg` file has a header specifying the total atom count, number of atom types, half-box length, and counts for each type. Coordinates then follow **grouped by atom type**. Each coordinate is reduced to the interval −1 to +1; distances and the half-box length are in Å. Do not confuse these coordinates with Cartesian coordinates in POSCAR.

The order of atom types determines the order of partial correlations. For three types, this is `1-1, 1-2, 1-3, 2-2, 2-3, 3-3`. Partial cutoffs and scattering coefficients in `*.dat` must use the corresponding order.

## Two `*.dat` formats

RMC_POT supports the original **fixed format** and a **free format** based on sections and keywords. The fixed format depends on line and field positions. Free-format input is identified by `#002` or `#003` at the beginning of the file and uses sections such as `[ GENERAL ]` and `[ EXP ]` with `KEY = VALUE` entries. The version marker is not merely a comment.

The default handling of X-ray scattering coefficients differs between `#002` and `#003`. According to section II.C, `#002` defaults to reading coefficients from files, whereas `#003` defaults to calculating them when chemical symbols are supplied. Check consistency with experimental data when using `READ-COEFFS`.

The `RmcPotDatFree` implementation supports template keywords such as `NDENS`, `CUT-OFF`, `MAX-MOVES`, `R-SPACING`, `RUN-TIME`, `SAVE-TIME`, `TYPE`, `DATAFILE`, `POINT-RANGE`, and `SIGMA`. **Template values are not universal recommendations**; they must be selected for the sample, atom types, and experimental range.

(noper)=
## NOPER

RMC_POT v2023.1 supports non-periodic spherical samples. Run `make NOPER=0` in `Source/` of the Linux distribution, then use `rmcp_nop.exe sample`. Run `make clean` first when switching build options in the same directory. For the Python launcher, select the non-periodic executable as `rmc_bin` in `config.yml`. Check for `_NO_PERIODIC option is ON` and for the intended radius in the startup log.

Periodic input uses the box volume to determine number density. For a non-periodic sphere, use the CFG atom count divided by the sphere volume, `N / (4πR³/3)`. In both DAT formats, RMC_POT v2023.1 recalculates the radius from the density if the two disagree. When free-format input omits both `NDENS` and `HALFBOX`, the executable derives the density using half the CFG half-box length as the sphere radius. For v2023.1, center the initial sphere in a CFG with full box length `4R`.

The following example uses a radius of 25 Å, 5,389 atoms, and a bin width of 0.1 Å. Zero shift gives 250 radial bins. Non-periodic histogram normalization accounts for shells cut by the sphere surface.

### Differences from periodic calculations

| Check | Periodic cell | Non-periodic sphere |
| --- | --- | --- |
| Configuration and boundary | Opposite faces of the periodic cell are connected | Prepare coordinates around a sphere center. In v2023.1, a trial position outside the sphere is mapped inside on the opposite side |
| Number density | Atom count divided by cell volume | Atom count divided by sphere volume. An inconsistent input density changes the effective starting radius |
| Radial histogram | Uses the cell and the chosen histogram settings | Corrects the shell volume near the surface and uses `xmax = 0.5` |

Place the sphere center at the origin of the reduced CFG coordinates. Use `RECENTRE-SPHERE = 1` to ask the executable to center the initial configuration. The executable can rescale initial coordinates when atoms lie outside the sphere. This mode models a spherical sample and does not preserve an arbitrary isolated shape.

For zero bin shift, choose an integer `R / Δr`. With a fractional bin shift, match it to the fractional part of `R / Δr`. The executable can adjust the bin width when these values disagree. Equation E31 in the manual includes the bin width, while v2023.1 sets the full box length to `4R`. For the first run, check the effective radius, box size, bin width, and any changes to the configuration in the log. Verify the non-periodic startup banner and normal termination separately.

### DAT settings

**Direct free-format editing.** Apply these entries to the corresponding sections of an existing `#003` DAT. Set experimental input and atom types for the actual sample.

```text
[ GENERAL ]
NDENS = 0.082337855
R-SPACING = 0.1
BIN-SHIFT = 0
XMAX-FACTOR = 0.5
FNC-TYPE = NONE

[ NOPER ]
SAMPLE-RADIUS = 25.0
RECENTRE-SPHERE = 0
```

**Direct fixed-format editing.** Write the density on physical line 2 and bin width on line 5. Set the bin shift to 0 and xmax to 0.5. Add `25.0 0` immediately after the thread count. Use 1 as the second value to center the initial configuration.

| Setting | Official zero-dataset example | Bundled one-XRD template |
| --- | --- | --- |
| Bin shift | Line 16 | Line 24 |
| xmax | Line 17 | Line 25 |
| Thread count | Line 25 | Line 33 |
| Radius and centering | Line 26 | Line 34 |

Changing experiment or constraint records can move these lines. Item 83 in the manual identifies the radius record. The current Python launcher requires an experimental file, so run the RMC_POT executable directly with the fixed-format zero-dataset example.

**Python setup.** Add these calls to the standard fresh template workflow along with the species, cutoffs, moves, and experimental settings for the sample. Prepare `sample.cfg` as an atomic CFG v3 file.

```python
from rmc_util import RmcPotDat

dat = RmcPotDat(cfg_name="sample", auto_write=False)
dat.init(use_free_format=True, prefer_existing=False)  # False for fixed format
dat.set_r_spacing(0.1, auto_write=False)
dat.set_initial_bin_shift(0, auto_write=False)
dat.set_xmax_used(0.5, auto_write=False)
dat.set_sphere_radius(25.0, recentre=False, auto_write=False)
dat.write()
```

`set_sphere_radius()` writes the radius and matching density. Use `set_density_from_sphere_radius()` to update the density alone. Fixed-format radius placement supports the zero-dataset and standard one-XRD layouts without additional constraint records. When editing the official zero-dataset input, use its physical lines for bin shift and xmax. The existing fixed-format setters for these two fields address lines 24 and 25.

Leave FNC, bonded and nonbonded potentials, and AENET disabled for a non-periodic calculation. The bundled free-format `rmc_init.py` sets AENET in its default example, so comment out that call when using the non-periodic example. The current Python API does not check non-periodic settings against an existing periodic DAT or verify the executable's build options. Prepare a fresh non-periodic DAT when switching from periodic input. See sections I.R, II.C, III.A.3, and Appendix 1 of the manual.

## Experimental data and units

RMC_POT supports neutron, X-ray, and electron diffraction, EXAFS, and partial or total pair-distribution data. Their data types, abscissae, scattering coefficients, and normalization conventions differ. Check the units in section I.B and the experimental-file specifications in section II.E.

When fitting multiple datasets, each `SIGMA` affects its contribution to the objective function. Distinguish experimental uncertainties from computational weighting; do not copy the same value indiscriminately.

In free format, normally use a separate `[ EXP ]` section per dataset, with a `TYPE` such as `GR`, `ND`, `XRD`, or `EXAFS`. `POINT-RANGE` uses one-based, inclusive point indices. EXAFS requires a coefficient file in addition to the measurement file. In fixed format, match each dataset count to the corresponding records as described in section II.C. Check experimental file columns in section II.E. [One-XRD DAT and Python examples](../tutorial/input_editing.md)

The right-hand columns of an X-ray F(Q) file can supply partial scattering weights at each Q. Fixed format reads these columns, and free format can use `READ-COEFFS = 1`. `set_exp_filename()` selects the file and column order. `set_exp_range()` sets the points used in the fit. `set_xray_weights()` configures use of the weight columns. {ref}`Fixed, free, and Python examples with output checks <xray-weights>`

## Consistency checks before loading

1. Verify total atom count, number of types, and counts per type in `*.cfg`.
2. Verify that density or cell dimensions in `*.dat` agree with the geometry in `*.cfg`.
3. Match atom-type order to partial cutoffs, move amplitudes, and scattering coefficients.
4. Match experimental data type, selected range, and coefficient reading/calculation mode.
5. When using `*.fnc` or `*.top`, verify atom indices, molecular mapping, and units. In particular, distinguish nm in GROMACS topologies from Å in RMC.

**References**: RMC_POT user guide 2023.1, I.A–I.B, II.C–II.I. For Python implementation, see the [API reference](../api/index.md).
