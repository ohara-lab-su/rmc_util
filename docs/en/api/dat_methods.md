# DAT methods by task

The bundled `rmc.py` passes an editor to
`run_rmc_init(config=config, rmc_dat=rmc_dat, logger=logger)` in `rmc_init.py`.
Pass `logger` by keyword. Initialize the supplied `RmcPotDat`, set cutoffs and
moves in CFG type order, configure the data and constraints, then save.
`RmcPotDat` selects the editor that writes fixed records or free sections.
See the [complete CCl₄ and Ar examples](../tutorial/dat_cases.md).

## Initialization and saving

| Task | Call | Result |
| --- | --- | --- |
| New fixed DAT | `init(use_free_format=False, prefer_existing=False)` | Starts with the positional records the format requires |
| New free DAT | `init(use_free_format=True, prefer_existing=False)` | Starts with default sections and Config values |
| Minimal free DAT | `init(use_free_format=True, prefer_existing=False, use_template=False)` | Writes explicitly set items. Check which values the executable can infer |
| Edit an existing DAT | `init(prefer_existing=True)` | Reads the format and settings. An explicit conflicting format raises an error |
| Save once | Set `auto_write: false` in Config, finish with `write()` | Saves after all inputs have been set |

Starting fresh with an existing DAT copies it to `*.dat.bak_init` at
initialization. Calling `init()` again on the same initialized object retains
its current state. This matters when a coupled runner loads the next numbered
init in the same process. Existing DAT values take priority when loading.
Explicit setters take priority over the Config defaults for new input.
Save TOP, ITP and FNC through their respective objects.

The bundled script selects fixed format for new files. A standalone
`RmcPotDat` defaults to free format when no file exists and no format is
selected. Calling `is_free_format()` triggers initialization on
first use, so call `init()` first to select a format. Even with
`auto_write=False`, the DAT backup, edits to FNC distances and the separate
file produced by reordering columns are written at the time of the operation.

## Cell, moves, stopping and output

| Task | Methods | Arguments and effects |
| --- | --- | --- |
| Number density | `set_density(value)` | Å⁻³. For a periodic cell, divide the atom count by the cell volume |
| Closest approaches | `set_cutoffs(values)` | Å, upper-triangular pairs in CFG type order |
| Maximum moves | `set_maximum_moves(values)` | Å, one distance per type in CFG order. `get_maximum_moves()` reads the first two in fixed format (fewer than two raises an error) and all values in free format |
| Radial bins | `set_r_spacing(value)` | Å. Use `set_exp_r_spacing()` for a dataset-specific width |
| Move-out | `set_moveout_option(enabled)`, `set_moveout_fraction(fraction)` | Enable priority moves in either format. Set the selection fraction in free format |
| Configuration collection | `set_num_config_to_collect(count)`, `set_collection_step_factor(factor)` | Selects the count and spacing relative to saves |
| Time and saving | `set_run_time(minutes)` or `set_time_and_save(minutes, save_minutes)` | Minutes. Use the first call for free input that omits the save interval |
| Stop after generated moves | `set_last_gen(last_gen, save_time=...)` | Counts generated candidates. The last stopping condition set takes effect |
| Progress and history | `set_print_interval()`, `set_history_buffer_size()`, `set_display_update_interval()` | Trial interval, buffer rows and save-count multiplier |
| Range and parallelism | `set_xmax_used()`, `set_max_atoms_per_cell()`, `set_thread_count()` | Box half-length multiplier, atoms per search cell, OpenMP threads |
| Nonlinear fit (free format) | `set_nonlinear_fit(damping=..., damping_factor=..., failure_limit=..., max_iterations=..., tolerance=...)` | Damping, update factor, failure and iteration limits, tolerance |
| Corrections and output (free format) | `set_spectral_update_intervals(exafs_shift=..., iq_background=..., axs_shift=...)`, `set_output_options(...)` | Update intervals in trials. Select logs, EXAFS coefficients, legacy output and partial-PCF averaging separately |
| Swaps | `set_swap_settings(0.1, 1)` | Request 10% swap trials in a two-type system. Pair selection depends on the format |

`set_time_and_save(60, 0.5)` sets a 60-minute limit and a 30-second save interval.
In both formats `get_time_and_save()` converts the interval to whole minutes and
returns `(60.0, 0)`. A later `set_run_time()` writes back this integer in fixed
format and retains `SAVE-TIME` in free format. Set both values together to keep
a fractional interval in fixed format.

In fixed format, `set_moveout_fraction()`, `set_nonlinear_fit()`,
`set_spectral_update_intervals()`, `set_output_options()` and
`set_r_switch_power()` issue a warning and return `False` without changing the DAT.

To allow only pair 1–2 among three types, use
`set_swap_settings(0.1, pairs=[1, 0, 0])` for fixed-format flags in 1–2,
1–3, 2–3 order. In free format, use `set_swap_settings(0.1, 1, pairs=[(1, 2)])`.
The fixed-format `get_swap_settings()` returns `(0, 1)` here. It converts the
stored fraction to an integer and reads only the first flag. Free format
returns the fraction and enabled state, `(0.1, 1)`.

## Experimental datasets

`get_data_flags()` returns counts in GR, ND, XRD, EXAFS order.
`set_data_flags()` accepts 0 or 1 per type. To replace the template's single
XRD with one ND dataset, call `set_data_flags([0, 1, 0, 0], partial_coeffs=[...])`,
then `set_exp_filename(path)`, set the range and call `set_sigma_factor()`.

- Fixed format inserts a coefficient line for this conversion. Clearing all
  counts is supported for empty input or a single XRD dataset. Setting counts
  alone cannot create arbitrary experiment records.
- Free format keeps the first entry per selected type or creates a section
  containing `TYPE`. It drops the rest. All zeros clear every `[ EXP ]`.
- The public API has no general operation to append a dataset while retaining
  all existing ones. For multiple datasets, open a DAT with the required
  records and edit filenames or ranges without reselecting the types.

| Setting | Fixed | Free |
| --- | --- | --- |
| Points | `set_exp_range(start, end, exp_index=i)` uses inclusive, one-based points | Same point selection. ND and XRD also accept Q (Å⁻¹) via `set_exp_q_range()` |
| `exp_index` | Count all datasets from zero in GR, ND, XRD, EXAFS order | Count all `[ EXP ]` sections from zero in file order |
| `xrd_index` | Count only XRD datasets from zero | Same |
| Radial bin width and R-factor | Use the point and weight lines of the selected record | Select the section with `exp_index` |
| Background correction | Update terms available for the selected dataset | Update `POLY-BACK-FLAGS` in the selected section |
| `set_partial_coeffs(coefficients, exp_index=i)` | GR or ND | GR or ND |

Omitting `exp_index` selects the first dataset. A DAT with zero datasets has
no record to edit. With EXAFS first in a fixed DAT, filename and point edits
address lines 13 and 15, preserving the bins and k exponent on lines 11–12.
In a free DAT, `set_exp_range()` replaces the experimental-axis limits with
`POINT-RANGE` and preserves EXAFS radial `R-RANGE` and `R-POINT-RANGE`.

Sigma modes `normal`, `master` and `scalable` specify a fixed weight, the
reference dataset and automatic scaling, respectively. Use
`set_amplitude_scaling()` and `set_constant_background()` to enable fitting.
`set_scale_factor()` specifies a constant to subtract from the data first.
For external X-ray weights, call `set_exp_filename()` before
`set_xray_weights()`. For a run without experimental data, set
`set_data_flags([0, 0, 0, 0])` and use `auto_converge=False` for a standalone
run that does not use experimental curves or chi-square to decide when to stop.

### Switch a new DAT from one XRD dataset to one ND dataset

Use this excerpt in `rmc_init.py` after initializing a new fixed or free DAT
and setting the cell and moves. For two CFG atom types, the partial
coefficients follow the pair order 1–1, 1–2, 2–2. Adjust the coefficients,
data file, point range and weight to match the sample and measurement.

```python
rmc_dat.set_data_flags(
    [0, 1, 0, 0],
    partial_coeffs=[0.25, 0.50, 0.25],
)
rmc_dat.set_exp_filename("sample.sq")
rmc_dat.set_exp_range(1, 60)
rmc_dat.set_sigma_factor(0.02)
rmc_dat.write()
```

### Edit an existing DAT with both ND and EXAFS

Open a DAT with one ND dataset followed by one EXAFS dataset.
`get_data_flags()` returns `(0, 1, 0, 1)`. Skip `set_data_flags()`.

In **both formats**, select the ND points and change the EXAFS filename as
shown below. The EXAFS bins and absorber remain unchanged. In fixed format,
if `sample.chik` exists, its header also updates the total point count.

```python
rmc_dat.set_exp_range(1, 60, exp_index=0)
rmc_dat.set_exp_filename("sample.chik", exp_index=1)
rmc_dat.write()
```

In **free format**, the following calls change the ND range to
Q = 0.55–9.15 Å⁻¹ and update only the filename for the second dataset, EXAFS.
Check that the existing k range, absorber type and backscattering file still
match the new EXAFS data.

```python
rmc_dat.set_exp_q_range(0.55, 9.15, exp_index=0)
rmc_dat.set_exp_filename("sample.chik", exp_index=1)
rmc_dat.write()
```

## Constraints and potentials

| Task | API |
| --- | --- |
| Distance FNC | `set_fnc_switch(1)` and a matching FNC. Use `RmcPotDatFnc.initialize()`, `set_distance_ranges()`, `add_template_instances()`, and `write()` |
| Topology | Prepare TOP and ITP when selecting mode 4. Use `RmcPotDatTop.add_include()`, `begin_molecule_type()`, `add_atom()`, `set_system()`, and `set_molecules()` |
| Angles | Use `set_angle_constraint()` with center, neighbors and distances in either format. Fixed format shares `dcosth` across angles and alone supports `set_angle_bin_width()` |
| Coordination | `set_coord_constraint()` for individual coordination. `add_average_coord_constraint()` for averages. The fixed average uses one neighbor type |
| Molecular moves | Free: `set_custom_move(nmoved_atoms, custom_lines)`. Fixed: `set_custom_move_flag(value)` with a matching CUS file |
| Local invariance | Use a supporting build. Fixed format takes `set_local_invariance(line_no_1based, sigma_values, ratios, mode=1)`. Free format takes `set_local_invariance(mode, intervals)`. Passing `mode=None` omits the key for the distance-based default |
| LJ | `set_lj_potential(ngr_types=..., lj_sigma=..., lj_epsilon=..., cutoff_vdw=...)`. Sigma and cutoff in Å; epsilon in kJ/mol |
| Flexible-molecule bonded terms | `set_bonded_potential(topology_defines)`. Supply the names used by conditional definitions in TOP |
| External pair tables | Use `set_pair_potential(partials=...)` for existing tables or `tables=` for computed points. Supported in standard fixed and free DATs. |
| Tabulated SHIK | `set_tabulated_shik_potential(atom_counts=..., sigma=...)` generates and registers SHIK tables in fixed and free DATs. |
| LAMMPS SHIK | `set_lammps_shik_potential(force_field=..., sigma=...)` requires a free DAT and the matching executable. |
| Learned potentials and ReaxFF | See [potentials](../potentials.md) and [PuReMD](../puremd.md) for the corresponding executable and input |

Angle and coordination indices each start at zero. An existing `index` replaces
the record and the current count appends one. Fixed-format angle, coordination
and mean coordination calls reject `sigma_mode="master"`. Coordination also
rejects `write_cnc_detail=True`. These options issue a warning and return
`False` without changing the DAT. Success returns an index, including `0`.
Second-neighbor SNC / Qn requires free format and a supporting build.

(shik-dat-methods)=
### External pair tables and SHIK settings

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`set_pair_potential()` supplies arbitrary pair-table files or computed
points to RMC_POT. For tabulated SHIK, pass CFG atom counts to
`set_tabulated_shik_potential()`. For LAMMPS SHIK, pass the force-field
file to `set_lammps_shik_potential()`. Enabling LAMMPS SHIK in fixed
format emits a warning. [External tables and SHIK examples](../potentials.md)

Open an existing free DAT with `init()` before editing. Pass
`replace_tabulated=True` when switching from tables to LAMMPS SHIK.
To switch back, call `set_tabulated_shik_potential()`. With
`auto_write=False`, call `write()` to save the DAT.
{ref}`Executable selection and switching <lammps-shik>`

### LJ weights and Coulomb terms

LJ `vdw_sigma` is a weight, while `lj_sigma` is a model parameter.
In free format `write_defaults=False` omits optional entries that match
executable defaults, and `use_coulomb=False` omits the Coulomb weight.
In free format, specifying `coul_sigma` or `overall_sigma` with
`use_coulomb=False` raises `ValueError`.

Fixed format uses separate weights. Pass `coul_sigma=0` for zero Coulomb
weight. With `use_coulomb=False` or a value for `overall_sigma` or
`chi_lowlimit_ratio`, the fixed editor warns and returns `False` without
changing the DAT. Success returns `True` in fixed format and `None` in free
format. The [fixed Ar example](../tutorial/dat_cases.md#ar-lj-fixed) uses
separate weights. The [Thomas example](../potentials.md#thomas-zeolite)
uses free format because `make_potential()` supplies a shared `overall_sigma`.

See the [API index](index.md) for precise defaults. Sphinx lists the
delegated methods under `RmcPotDatFixed` and `RmcPotDatFree`.
