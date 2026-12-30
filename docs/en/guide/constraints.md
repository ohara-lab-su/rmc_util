# Structural Constraints

RMC searches for configurations consistent with experimental data, but scattering data alone may not uniquely determine local structure. RMC_POT supports distance, coordination-number, bond-angle, and fixed-neighbour constraints. Constraints are **not substitutes for experimental data**; they incorporate independent structural information into the objective function or move acceptance.

## Hard-sphere cutoffs

Minimum allowed distances are specified for each pair of atom types to suppress unphysical overlaps. For $n$ atom types, the number of unique partials is $n(n+1)/2$. Cutoffs follow this partial ordering. Select values consistent with the sample chemistry and starting configuration.

## Coordination-number and average-coordination constraints

A coordination-number constraint evaluates how many neighbours of specified types lie within a distance interval around a central atom. It can constrain the fraction of central atoms with a target coordination and can include multiple neighbour types. Section I.L explains how subconstraints can represent different coordination targets and fractions for the same central and neighbour types.

An average-coordination constraint instead restricts the **mean coordination number** across central atoms, not the fraction of individual atoms satisfying a specific count. These represent different structural information and should be selected accordingly (section I.M).

### Specify two coordination numbers for the same shell

In the RMC_POT v2023.1 manual, section II.C, fixed-format items 57–58 and the
free-format `[ COORD ]` example count type 1 neighbors between 2.1 and 2.7 Å
from a type 2 center. The targets are 40% twofold and 60% threefold centers.
Both use the same shell, giving one constraint with two subconstraints.

With this constraint alone, the fixed header gives the counts of constraints,
neighbor types and subconstraints. The record groups the two coordination
numbers, then the two fractions, then the two σ values.

```text
1 1 2
2 1 2.1 2.7 2 3 0.4 0.6 0.00015 0.00025
```

Free format uses one line per target within the same section.

```text
[ COORD ]
CENT-TYPE = 2
NEIGH-TYPE_FROM_TO = 1 2.1 2.7
COORDNUM_FRACT_SIGMA = 2 0.4 0.00015
COORDNUM_FRACT_SIGMA = 3 0.6 0.00025
```

In `rmc_init.py`, use the same call on the initialized `rmc_dat` for either
format. `index=0` replaces the first coordination constraint or creates one
if none exists.

```python
rmc_dat.set_coord_constraint(
    central_type=2,
    neighbors=[(1, 2.1, 2.7)],
    subconstraints=[
        (2, 0.4, 0.00015),
        (3, 0.6, 0.00025),
    ],
    index=0,
)
```

The mean coordination for this distribution is 2.6. Setting only a mean of
2.6 with `add_average_coord_constraint()` leaves the fractions of twofold
and threefold centers undetermined.

## Bond-angle distributions

The bond-angle constraints in section I.K operate on the **$\cos\theta$ distribution** for a central atom and two neighbours. The order in which central and neighbour types are specified matters. Target distributions can be uniform over an interval, Gaussian, exclude an angular region, or be read from an experimental distribution file.

Some parameters specify angles in degrees, while others specify widths in $\cos\theta$ space; identical numerical values do not have identical meanings. When combining positive and exclusion constraints, avoid unintended overlap of their target regions.

## Fixed Neighbour Constraint (FNC)

FNC preserves molecular connectivity by restricting distances between pairs identified by atom indices. The `*.fnc` file records neighbour indices, constraint types, and permitted distance intervals. Section I.N describes modes that require the initial structure to satisfy the limits, adjust the limits to initial distances, or allow moves that improve initially out-of-range distances.

In free-format `*.dat`, `FNC-TYPE` uses `NONE`, `NORMAL`, `ADJUST`, or `MOVE_IN`. If an older Python version saved `MOVE-IN`, call `set_fnc_switch(3)` to write the spelling used by v2023.1. See the [FNC API](../api/rmc_pot_dat_fnc.md) for RMC_UTIL file operations.

(fnc-dat-api)=

### Shared Python API for fixed and free DAT

Use `RmcPotDat.set_fnc_switch()` with either DAT format. Modes 1–3 use the matching distance-constraint `.fnc` file. Mode 4 uses a flexible-molecule `.top` file. `get_fnc_switch()` returns the mode number.

| Operation | Fixed format | Free format |
|---|---|---|
| Switch from mode 4 to modes 1–3 | Set the target mode directly. Pass `keep_existing_opt=False` to discard the old options. | Call `set_fnc_switch(False)` to remove `[ BPOT ]`, then set the target mode. |
| Mode 4 options | Writes `opt` after the mode number. An empty sequence clears the existing options. | A nonempty `opt` updates `COMP-OPTION`. An empty sequence preserves the existing values. |
| `get_fnc_options()` | Returns the whitespace-separated values after the mode number. | In mode 4, returns one item for each `COMP-OPTION` value in the first `[ BPOT ]` section. |

Use `get_fnc_distance_ranges()` and `set_fnc_distance_ranges({1: (1.20, 1.80)})` the same way with either DAT format. Distances are in Å. The setter updates only the specified constraint types and saves the existing `.fnc` immediately. It works independently of the DAT mode. [Direct DAT and FNC editing examples](../tutorial/input_editing.md#fnc-top-settings)

## Advanced geometric constraints and potentials

See manual section I.O for advanced geometric constraints such as common-neighbor constraints and the [build guide](installation.md#rmc-pot-build-options) for the corresponding executable.

Section I.Q also describes GROMACS-like interactions and tabulated nonbonding potentials. These are not equivalent to geometric constraints. In particular, check exclusions and possible double counting of intramolecular interactions.

Use the {ref}`potential selection table <classical-potential-options>` to find the {ref}`SHIK external-table setup <shik-zeolite>` or the {ref}`Thomas TOP and LJ setup <thomas-zeolite>`.

## Configuration and evaluation

Stronger constraints do not necessarily improve agreement with experiment. Evaluate constraint weights, distance intervals, and target fractions separately from the fit to experimental data. See [input-file details](../reference/rmcpot_input_explained.md), [RMC theory](../reference/rmc_theory_explained.md), and [output files](output.md).

**References**: RMC_POT user guide 2023.1, I.K–I.Q, II.C, II.G.
