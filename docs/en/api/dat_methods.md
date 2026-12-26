# DAT methods by task

The launcher passes a `RmcPotDat` to `run_rmc_init(config, rmc_dat, logger)`
in your `rmc_init.py`. The selected implementation handles fixed or free
serialization. For a new file, select the format, initialize the input, then set
atom types, experimental data and constraints before saving. See the [complete CCl₄ and Ar examples](../tutorial/dat_cases.md).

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

## Cell, moves, stopping and output

| Task | Methods | Arguments and effects |
| --- | --- | --- |
| Number density | `set_density(value)` | Å⁻³. For a periodic cell, divide the atom count by the cell volume |
| Closest approaches | `set_cutoffs(values)` | Å, upper-triangular pairs in CFG type order |
| Maximum moves | `set_maximum_moves(values)` | Å, one distance per type in CFG order |
| Radial bins | `set_r_spacing(value)` | Å. Use `set_exp_r_spacing()` for a dataset-specific width |
| Move-out | `set_moveout_option(enabled)`, `set_moveout_fraction(fraction)` | Controls the priority for atoms that are too close and the selection fraction |
| Configuration collection | `set_num_config_to_collect(count)`, `set_collection_step_factor(factor)` | Selects the count and spacing relative to saves |
| Time and saving | `set_run_time(minutes)` or `set_time_and_save(minutes, save_minutes)` | Minutes. Use the first call for free input that omits the save interval |
| Stop after generated moves | `set_last_gen(count, save_time=...)` | Counts generated candidates. The last stopping condition set takes effect |
| Progress and history | `set_print_interval()`, `set_history_buffer_size()`, `set_display_update_interval()` | Trial interval, buffer rows and save-count multiplier |
| Range and parallelism | `set_xmax_used()`, `set_max_atoms_per_cell()`, `set_thread_count()` | Box half-length multiplier, atoms per search cell, OpenMP threads |
| Nonlinear fit | `set_nonlinear_fit(damping=..., damping_factor=..., failure_limit=..., max_iterations=..., tolerance=...)` | Damping, update factor, failure and iteration limits, tolerance |
| Corrections and output | `set_spectral_update_intervals(exafs_shift=..., iq_background=..., axs_shift=...)`, `set_output_options(...)` | Update intervals in trials. Select logs, EXAFS coefficients, legacy output and partial-PCF averaging separately |
| Swap moves | `set_swap_settings(fraction, pairs=...)` | Sets the trial fraction and allowed pairs. The fixed example uses a 0/1 sequence in pair order |

## Experimental datasets

The order in `set_data_flags()` is GR, ND, XRD, EXAFS. For one new ND dataset,
use `set_data_flags([0, 1, 0, 0], partial_coeffs=[...])`, then
`set_exp_filename(path)`, a range and `set_sigma_factor()`. In free format,
`set_data_flags()` keeps only the first dataset per selected type. Use
`add_experiment()` to append records while preserving existing datasets.

| Setting | Fixed | Free |
| --- | --- | --- |
| Range | `set_exp_range(start, end)`, inclusive, 1-based data points | `set_exp_q_range(start, end, exp_index=0)` and other physical ranges. Q is in Å⁻¹ |
| Append | `add_experiment("ND", path, sigma, point_range=(1, 60), partial_coefficients=[...])` | `add_experiment("ND", path, sigma, q_range=(0.55, 9.15), partial_coefficients=[...])` |
| Indexing | Inserts in GR, ND, XRD, EXAFS order | EXP append order. The returned index and `exp_index` start at zero |
| Radial width and R-factor | Width for one ND. R-factor for one ND or XRD | Select the dataset with `exp_index` |
| Background terms | Constant, linear and quadratic for ND/XRD | Up to four terms through `background_terms` |
| Coefficients | GR/ND additions require partial coefficients | Supply `partial_coefficients` or XRD coefficient columns |

Sigma modes `normal`, `master` and `scalable` specify a fixed weight, the
reference dataset and automatic scaling, respectively. Use
`set_amplitude_scaling()` and `set_constant_background()` to enable fitting.
`set_scale_factor()` specifies a constant to subtract from the data first.
For external X-ray weights, call `set_exp_filename()` before
`set_xray_weights()`. For a run without experimental data, set
`set_data_flags([0, 0, 0, 0])` and use `auto_converge=False` for a standalone
run that does not use experimental curves or chi-square to decide when to stop.

### Fit ND and EXAFS together

Use these excerpts after initializing a new DAT and setting the cell and
moves. Replace the filenames, bins or axis ranges, partial coefficients,
and absorber type to match the processed data and CFG type order.

In **fixed format**, start with an empty experiment list. Set the data-point
range, fit-point range and distance-histogram bins independently.

```python
rmc_dat.set_data_flags([0, 0, 0, 0])
rmc_dat.add_experiment(
    "ND", "sample.sq", 0.02, point_range=(1, 60),
    partial_coefficients=[0.25, 0.50, 0.25],
)
rmc_dat.add_experiment(
    "EXAFS", "sample.chik", 0.03, point_range=(1, 80),
    histogram_bin_range=(1, 120), chik_power=2, fit_point_range=(10, 70),
    absorber_type=1, backscatter_file="sample.backscatter",
)
rmc_dat.write()
```

In **free format**, select the same data using physical Q and k ranges (Å⁻¹).
ND and EXAFS each get a separate EXP section. To retain existing EXP sections,
omit `set_data_flags()`.

```python
rmc_dat.set_data_flags([0, 0, 0, 0])
rmc_dat.add_experiment(
    "ND", "sample.sq", 0.02, q_range=(0.55, 9.15),
    partial_coefficients=[0.25, 0.50, 0.25],
)
rmc_dat.add_experiment(
    "EXAFS", "sample.chik", 0.03, k_range=(3.0, 12.0),
    chik_power=2, absorber_type=1, backscatter_file="sample.backscatter",
)
rmc_dat.write()
```

## Constraints and potentials

| Task | API |
| --- | --- |
| Distance FNC | `set_fnc_switch(1)` and a matching FNC. Use `RmcPotDatFnc.initialize()`, `set_distance_ranges()`, `add_template_instances()`, and `write()` |
| Topology | Prepare TOP and ITP when selecting mode 4. Use `RmcPotDatTop.add_include()`, `begin_molecule_type()`, `add_atom()`, `set_system()`, and `set_molecules()` |
| Angles | `set_angle_constraint()` and `set_angle_bin_width()`. Supply central and neighbor types and distance ranges |
| Coordination | `set_coord_constraint()` for individual coordination. `add_average_coord_constraint()` for averages. The fixed average uses one neighbor type |
| Molecular moves | Free: `set_custom_move(move_type, parameters)`. Fixed: `set_custom_move_flag()` with a matching CUS file |
| Local invariance | `set_local_invariance(mode, intervals)`. In free format, `None` omits the mode key and selects the executable's distance-based default. A supporting build is required |
| LJ | `set_lj_potential(ngr_types=..., lj_sigma=..., lj_epsilon=..., cutoff_vdw=...)`. Sigma and cutoff in Å; epsilon in kJ/mol |
| Flexible-molecule bonded terms | `set_bonded_potential(topology_defines)`. Supply the names used by conditional definitions in TOP |
| External pair tables | Use `set_pair_potential(partials=...)` for existing tables or `tables=` for computed points. Supported in standard fixed and free DATs. |
| Tabulated SHIK | `set_tabulated_shik_potential(atom_counts=..., sigma=...)` generates and registers SHIK tables in fixed and free DATs. |
| LAMMPS SHIK | `set_lammps_shik_potential(force_field=..., sigma=...)` requires a free DAT and the matching executable. |
| Learned potentials and ReaxFF | See [potentials](../potentials.md) and [PuReMD](../puremd.md) for the corresponding executable and input |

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
For fixed input, use `coul_sigma=0` to disable Coulomb. Check the output DAT
for options that the selected format reports as unsupported.

See the [API index](index.md) for precise defaults. Sphinx lists the
delegated methods under `RmcPotDatFixed` and `RmcPotDatFree`.
