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
| `*.tabpot` | Distance–energy table referenced by fixed potential number `10` or free-format TABULATED `[ NBPOT ]` | `RmcPotDat.set_pair_potential()`. To generate and register SHIK tables, use `set_tabulated_shik_potential()`. |

For syntax, headers, and column definitions, see [Detailed RMC_POT Input Files](../reference/rmcpot_input_explained.md), corresponding to sections II.C–II.I of the RMC_POT user guide 2023.1.

## Initial configuration `*.cfg`

According to section II.D, a text `*.cfg` file has a header specifying the total atom count, number of atom types, half-box length, and counts for each type. Coordinates then follow **grouped by atom type**. Each coordinate is reduced to the interval −1 to +1; distances and the half-box length are in Å. Do not confuse these coordinates with Cartesian coordinates in POSCAR.

The order of atom types determines the order of partial correlations. For three types, this is `1-1, 1-2, 1-3, 2-2, 2-3, 3-3`. Partial cutoffs and scattering coefficients in `*.dat` must use the corresponding order.

## Two `*.dat` formats

RMC_POT supports the original **fixed format** and a **free format** based on sections and keywords. The fixed format depends on line and field positions. Free-format input is identified by `#002` or `#003` at the beginning of the file and uses sections such as `[ GENERAL ]` and `[ EXP ]` with `KEY = VALUE` entries. The version marker is not merely a comment.

The default handling of X-ray scattering coefficients differs between `#002` and `#003`. According to section II.C, `#002` defaults to reading coefficients from files, whereas `#003` defaults to calculating them when chemical symbols are supplied. Check consistency with experimental data when using `READ-COEFFS`.

The `RmcPotDatFree` implementation supports template keywords such as `NDENS`, `CUT-OFF`, `MAX-MOVES`, `R-SPACING`, `RUN-TIME`, `SAVE-TIME`, `TYPE`, `DATAFILE`, `POINT-RANGE`, and `SIGMA`. Choose template values for the sample, atom types and experimental range.

The bundled `rmc_init.py` selects fixed format for a new input. A standalone
`RmcPotDat` creates a free-format file if no format is specified. Opening an
existing DAT with `init()` keeps its format and values. Setters supporting
`auto_write` save immediately by default. With `auto_write=False`, call
`write()` at the end. Editing FNC distances and reordering experimental columns
write files separately from the DAT. See {ref}`DAT saving and call order <rmc-dat-save-order>`
for dataset and constraint indices and the order of operations.

(noper)=
## NOPER

Use the non-periodic executable from the [build guide](installation.md#rmc-pot-build-options) for spherical samples. To run it directly, use `rmcp_nop.exe sample`.

(noper-calculation)=

### Radius and number-density calculation examples

These examples use `N = 5389` atoms, a bin width of `Δr = 0.1 Å`, zero bin shift, and no recentering. The sphere is centered at the origin. The listed farthest distances are measured after RMC_POT sets the box length to four times the effective radius and before it scales the coordinates.

| Case | Input and initial configuration | Effective values and behavior in RMC_POT v2023.1 |
| --- | --- | --- |
| A. Radius omitted | Omit the radius record or `SAMPLE-RADIUS` | Both formats require a radius. RMC_POT does not determine a bounding sphere from the atomic coordinates. |
| B. Only density omitted | Free format with a 25 Å radius and a 100 Å full CFG box length. Omit both `NDENS` and `HALFBOX` | RMC_POT calculates number density using one quarter of the CFG box length. The effective radius is 25 Å and the number density is 0.082337855 Å⁻³. |
| C. Matching radius and density, configuration fits | Radius 25 Å, number density 0.082337855 Å⁻³, farthest atom at 24.997 Å | RMC_POT uses the input radius and density. At this distance it applies no coordinate scaling. |
| D. Specified density conflicts with radius | Radius 25 Å, number density 0.09119 Å⁻³ | RMC_POT uses the specified density, giving an effective radius of about 24.163367 Å. It sets the box length from that radius before checking the coordinates. |
| E. An atom lies outside the specified sphere | Radius 25 Å, number density 0.082337855 Å⁻³, farthest atom at 28 Å | RMC_POT keeps the radius, density, and atom count and uniformly shrinks the coordinates until the farthest atom is at 24.995 Å. |
| F. The configuration fits well inside the sphere | Radius 25 Å, number density 0.082337855 Å⁻³, farthest atom at 20 Å | RMC_POT keeps the radius, density, and atom count and uniformly expands the coordinates until the farthest atom is at 24.995 Å. |

Sphere number density is `N/(4πR³/3)`. If that value differs from the input density `ρ` by more than `5 × 10⁻⁷ Å⁻³`, RMC_POT replaces the radius with `(3N/(4πρ))^(1/3)` (case D). Case B derives density from the CFG box dimensions. The target for startup coordinate scaling is `R − Δr/20` (cases E and F).

### Differences from periodic calculations

| Check | Periodic cell | Non-periodic sphere |
| --- | --- | --- |
| Configuration and boundary | Opposite faces of the periodic cell are connected | Prepare coordinates around a sphere center. In v2023.1, a trial position outside the sphere is mapped inside on the opposite side |
| Number density | Atom count divided by cell volume | Atom count divided by sphere volume. An inconsistent input density changes the effective starting radius |
| Radial histogram | Uses the cell and the chosen histogram settings | Corrects the shell volume near the surface and uses `xmax = 0.5` |

The sphere is centered at `(0, 0, 0)` in reduced CFG coordinates. With `RECENTRE-SPHERE = 1`, RMC_POT translates the coordinates along each axis whose mean is offset by more than one quarter of the bin width. It then uniformly shrinks the coordinates if any atom lies outside the sphere, keeping the radius and atom count fixed. It can also uniformly expand the coordinates if the farthest atom lies inside `R − Δr/20` by more than the numerical tolerance. Rescaling places the farthest atom at `R − Δr/20`. To preserve the initial geometry as closely as possible, check the box dimensions, center, and distance to the farthest atom.

For zero bin shift, choose an integer `R / Δr`. With a fractional bin shift, match it to the fractional part of `R / Δr`. The executable can adjust the bin width when these values disagree. For example, a 25 Å radius and a 0.1 Å bin width with zero shift give 250 bins. Equation E31 in the manual includes the bin width. In v2023.1, the full box length is set to `4R`. CFG coordinates are expressed in units of the half-box length, so a change in box size affects interatomic distances in Å before coordinate scaling. For the first run, check the effective radius, box size, bin width, and any changes to the configuration in the log. Verify the non-periodic startup banner and normal termination separately.

(noper-dat-python)=

### Radius and density in fixed DAT, free DAT, and Python

In this table, the fixed DAT radius record follows the thread count. In free DAT, `NDENS` and `HALFBOX` belong in `[ GENERAL ]`. To edit an existing DAT in Python, open it with `dat.init()` and apply the relevant setters. If using `auto_write=False`, finish with `dat.write()`.

| Case | Fixed DAT | Free DAT | Python `RmcPotDat` |
| --- | --- | --- | --- |
| A. Radius omitted | The radius record is required | `SAMPLE-RADIUS` is required for non-periodic input | Supply the radius in Å to `set_sphere_radius()` |
| B. Density omitted | Number density on physical line 2 is required. For the 25 Å example, enter `0.082337855` | Keep `SAMPLE-RADIUS = 25.0` and remove both `NDENS` and `HALFBOX` | For density derived from the CFG box length, edit the free DAT directly and open it with `dat.init()`. `set_sphere_radius(25.0)` writes an explicit density |
| C, E, F. Match density to radius | Put `0.082337855` on physical line 2 and `25.0 0` on the radius record | Set `NDENS = 0.082337855` and put `SAMPLE-RADIUS = 25.0` and `RECENTRE-SPHERE = 0` in `[ NOPER ]` | `dat.set_sphere_radius(25.0, recentre=False)`. These three cases differ in their CFG coordinates |
| D. Specified density changes effective radius | Put `0.09119` on physical line 2 and `25.0 0` on the radius record | Set `NDENS = 0.09119` and put `SAMPLE-RADIUS = 25.0` in `[ NOPER ]` | Call `dat.set_sphere_radius(25.0)` then `dat.set_density(0.09119)` to demonstrate the result of replacing the density |
| Update density only | Update physical line 2 and keep the radius record | Update `NDENS` and keep `SAMPLE-RADIUS` | If the radius is already 25 Å, use `dat.set_density_from_sphere_radius(25.0)` |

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

The line numbers depend on the dataset and constraint counts. Item 83 in the
manual identifies the radius field. The bundled `rmc.py` also accepts zero
datasets. In `rmc_init.py`, open an existing zero-dataset input or remove the
single XRD record from a new template with `set_data_flags([0, 0, 0, 0])`.
With no datasets, `RmcPot` skips the experimental file check. With the bundled
`auto_converge=False`, the runner returns after a successful run without
testing convergence against experimental χ² values.

**Python setup.** Add these calls to the standard fresh template workflow along with the species, cutoffs, moves, and experimental settings for the sample. Prepare `sample.cfg` as an atomic CFG v3 file.

```python
from rmc_util import RmcPotDat

dat = RmcPotDat(cfg_name="sample", auto_write=False)
dat.init(use_free_format=False, prefer_existing=False)
dat.set_r_spacing(0.1, auto_write=False)
dat.set_initial_bin_shift(0, auto_write=False)
dat.set_xmax_used(0.5, auto_write=False)
dat.set_sphere_radius(25.0, recentre=False, auto_write=False)
dat.write()
```

`set_sphere_radius()` writes the radius and matching density. Use
`set_density_from_sphere_radius()` to update only the density. Automatic
radius placement in fixed format supports the zero-dataset and standard
one-XRD layouts without extra constraint records. For the two layouts above,
`set_initial_bin_shift()` and `set_xmax_used()` locate lines 16 and 17 or
24 and 25, respectively, using the dataset counts.

Leave FNC, bonded and nonbonded potentials, and AENET disabled for a non-periodic calculation. Leave the AENET call commented out in the bundled `rmc_init.py`. The current Python API does not check non-periodic settings against an existing periodic DAT or verify the executable's build options. Prepare a fresh non-periodic DAT when switching from periodic input. See sections I.R, II.C, III.A.3, and Appendix 1 of the manual.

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
