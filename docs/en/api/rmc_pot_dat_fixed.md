# `rmc_util.rmc_pot_dat_fixed`

Fixed-format DAT input handling.

Source: `src/rmc_util/rmc_pot_dat_fixed.py`. Source line numbers refer to `v0.3.0`.

The fixed-format DAT editor addresses parameters by physical line number. It preserves `!` comments when modifying a value. The `RmcPotDat` wrapper provides a common interface for fixed-format and free-format DAT files. Use its dedicated setters to edit calculation settings.

Physical line numbers below assume the one-XRD template without extra
constraints or potential. For counts `g, n, x, e` of GR, ND, XRD and EXAFS
on line 10, the angle count is on line `11 + 6g + 9n + 8x + 10e` without
cubic backgrounds. For each dataset with a cubic background, add four lines
for GR or one for ND or XRD. Later constraints and settings shift accordingly.

## Fixed-format example

```python
from rmc_util.rmc_pot_dat_fixed import RmcPotDatFixed

dat = RmcPotDatFixed(cfg_name="sample", auto_write=False)
if dat.load():
    density = dat.get_density()
    dat.set_density(0.0915)
    dat.write()
```

`cfg_name` is the basename without the `.dat` extension. `load()` returns `False` when the file is absent. With `auto_write=False`, modifications remain in memory until `write()` is called. Check the target file before running an example that modifies existing input.

## Class `RmcPotDatFixed`

Defined at line 69.

The default `auto_write=True` saves changes immediately. With `False`, call `write()` to save changes, including a newly initialized file. Saving reloads the written DAT into the same editor.

Enabling PuReMD through `set_puremd_potential()` warns and leaves a fixed-format DAT unchanged. Select free format for PuReMD inputs. [Setup and reconstruction](../puremd.md)

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

`set_puremd_qeq_failure()` emits a warning on fixed-format DAT files and
leaves the file unchanged. {ref}`QEq warning settings <puremd-qeq-failure-en>`

`set_puremd_charge_model(model, *, auto_write=None)` warns and leaves
fixed-format DAT unchanged. {ref}`Charge-model setup <puremd-charge-model-en>`

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

In supported standard fixed DATs, `set_pair_potential()` registers
arbitrary pair tables in the records for potential number `10`. Use
`set_tabulated_shik_potential(atom_counts=..., sigma=...)` to generate
and register SHIK tables. Enabling `set_lammps_shik_potential()` on
a fixed DAT emits a warning and preserves its settings.
[External tables and SHIK examples](../potentials.md)

### `__init__(self, config: Optional[Config]=None, logger: Optional[XLogger]=None, *, cfg_name: Optional[str]=None, auto_write: bool=True, prefer_existing: bool=False) -> None`

Defined at line 84.

Read the saved contents of an existing fixed DAT. Only a new DAT uses
the initial `config` values to populate its template. Edits stay in this DAT.
The getters for density, r spacing, moveout, experiment counts, filename,
point range, σ and moved atom count report missing values without substituting
initial settings.

`cfg_name` is the path without `.dat` and defaults to `config.cfg_name`.
`logger` receives messages. With `auto_write=True`, save new inputs and edits
immediately. `prefer_existing` controls the check of existing settings and
referenced files when registering pair tables.

### `set_cfg_name(self, cfg_name: str) -> None`

Defined at line 177.

Pass the new base name without `.dat`. Further reads and writes use this name.
The edited data and the initial `Config` settings stay unchanged.

### `create_dat_file(self, basename: str) -> bool`

Defined at line 185.

Writes a default fixed-format DAT template to `<basename>.dat`; returns `False` if the file already exists.

### `load(self) -> bool`

Defined at line 260.

Reads `<cfg_name>.dat` into memory, preserving `!` comments. Returns `False` if the file does not exist. Decoding uses UTF-8, then CP1252 if needed.

### `write(self, out_name: Optional[str]=None) -> None`

Defined at line 292.

Writes the current DAT lines as UTF-8. The optional `out_name` is a basename without `.dat`.

### `set_element_info(self, element_info: Sequence[str], *, auto_write: Optional[bool]=None) -> bool`

Defined at line 450.

Fixed-format DAT has no field for `CHEMICAL-SYMBOLS`. This compatibility
method logs a warning, returns `False` and leaves the file unchanged, even
with automatic writing enabled. Use free format to store element symbols.

### `get_comment(self) -> str`

Defined at line 466.

Returns the first whitespace-delimited word of the title on line 1.
An absent or empty title raises `IndexError`. Line numbers in the file
start at 1. A setter retains an existing comment and leaves a line without
a comment unannotated.

### `set_comment(self, comment: str, *, auto_write: Optional[bool]=None) -> None`

Defined at line 477.

Set the sample title (line 1).

### `get_density(self) -> float`

Defined at line 487.

Return the atomic number density in atoms per Å³ (line 2).

### `set_density(self, rho: Union[int, float], *, auto_write: Optional[bool]=None) -> None`

Defined at line 506.

Set the atomic number density in atoms per Å³ (line 2).

### `get_cutoffs(self) -> List[Union[int, float]]`

Defined at line 516.

Returns the whitespace-delimited tokens of the cutoff record as strings. Convert them explicitly to use them as numeric distances in Å. The pairs follow RMC type order.

### `set_cutoffs(self, values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 539.

Write minimum allowed distances in atom-pair order. Three atom types require six
pair distances, including like pairs. Use line 3.

### `get_maximum_moves(self) -> Tuple[float, float]`

Defined at line 620.

Returns the first two maximum move distances in Å as a tuple. Raises
`ValueError` if either value is missing or invalid.

`get_max_moves()` is a deprecated alias for `get_maximum_moves()`.

### `set_maximum_moves(self, values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 651.

Write the maximum displacement in Å for each atom type in CFG order. Line 4
preserves the supplied order.

### `get_r_spacing(self) -> float`

Defined at line 678.

Return the radial histogram bin width in Å (line 5).

### `set_r_spacing(self, dr: Union[int, float], *, auto_write: Optional[bool]=None) -> None`

Defined at line 700.

Set the radial histogram bin width in Å (line 5).

### `get_moveout_option(self) -> bool`

Defined at line 712.

Return the option that promotes moves separating pairs closer than the minimum
distance (line 6).

### `set_moveout_option(self, use_moveout: bool, *, auto_write: Optional[bool]=None) -> None`

Defined at line 752.

Set the option that promotes moves separating pairs closer than the minimum
distance (line 6).

### `get_num_config_to_collect(self) -> int`

Defined at line 787.

Return the number of configurations to collect (line 7).

### `set_num_config_to_collect(self, num_config: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 828.

Set the number of configurations to collect (line 7).

### `get_print_interval(self) -> int`

Defined at line 884.

Return the progress reporting interval in steps (line 8).

### `set_print_interval(self, interval_step: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 920.

Set the progress reporting interval in steps (line 8).

### `get_time_and_save(self) -> Tuple[float, int]`

Defined at line 951.

Read the two values on line 9. A nonnegative first value gives the time limit
in minutes. A negative value gives the number of candidates to generate by
its absolute value. The getter converts the save interval in minutes to an
integer, so `60 0.5` reads back as `(60.0, 0)`.

### `set_time_and_save(self, time_limit_min: float, save_interval_step: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 995.

Write the stopping limit and save interval to line 9. Despite its name,
`save_interval_step` is in minutes (RMC_POT v2023.1 manual, II.C, item 9).
`set_time_and_save(60, 0.5)` sets a 60-minute limit and saves every 30 seconds.
The DAT retains the fractional interval. A negative interval raises `ValueError`.

Fixed-format `set_run_time()` writes back the integer interval returned by
`get_time_and_save()`. Specify both values to preserve a fractional interval.
Use `RmcPotDat.set_last_gen()` to stop by candidate count.

### `get_data_flags(self) -> Tuple[int, int, int, int]`

Defined at line 1045.

Return the dataset counts in the order g(r), neutron S(Q), X-ray F(Q), EXAFS χ(k)
(line 10).

### `set_data_flags(self, flags: Sequence[int], *, partial_coeffs: Optional[Sequence[float]]=None, auto_write: Optional[bool]=None) -> Optional[bool]`

Defined at line 1069.

Pass four zeros or ones in GR, ND, XRD, EXAFS order. The sequence
`[0, 0, 1, 0]` selects one XRD. `auto_write=None` follows the editor default.

- To convert one XRD to one ND, pass `[0, 1, 0, 0]` with `partial_coeffs`.
  For a single ND this updates its coefficients. Success returns `True`.
  An unsupported combination issues a warning and returns `False`.
- All zeros remove the eight lines of a single XRD or keep an empty input
  empty. Clearing other layouts raises `ValueError`.
- Counts alone do not create records. Success without coefficients returns `None`.

### Multiple datasets in a fixed DAT

Records follow GR, ND, XRD and EXAFS order and occupy 6, 9, 8 and 10 lines
per dataset, respectively. For one ND and one EXAFS dataset, the first
four values on line 10 are `0 1 0 1`. ND occupies lines 11–19 and EXAFS
lines 20–29. Changing only the counts shifts the expected starting point
of the constraints without moving the records.

### `get_exp_filename(self, *, exp_index: int=0) -> str`

Defined at line 1213.

Return the filename for `exp_index`. Count all records from zero, defaulting
to the first. A missing record raises `ValueError`. Use the same index for
points, weight, amplitude and background. EXAFS accepts a constant background.
Constant subtraction and linear or quadratic background setters for EXAFS
warn and return `False` without changing the record.

### `set_exp_filename(self, path: Union[str, Path], *, exp_index: int=0, auto_write: Optional[bool]=None) -> None`

Defined at line 1252.

Set the selected filename. With EXAFS first, line 13 changes and lines 11–12
retain the bin range and k exponent. If the file exists, its point count
updates line 14 in the existing `N` or `1 N` layout. Otherwise the total stays unchanged.

### `get_exp_range(self, *, exp_index: int=0) -> Tuple[int, int]`

Defined at line 1317.

Return the selected dataset's inclusive first and last points, numbered from one.

### `set_exp_range(self, start: int, end: int, *, exp_index: int=0, auto_write: Optional[bool]=None) -> None`

Defined at line 1332.

Set inclusive one-based points for the selected record, preserving the radial
bin width and total point count. With EXAFS first, the point range is on line 15.

### `get_scale_factor(self, *, exp_index: int=0) -> Union[float, bool]`

Defined at line 1459. Return the selected subtraction constant, or `False` for EXAFS.

### `set_scale_factor(self, value: float, *, exp_index: int=0, auto_write: Optional[bool]=None) -> Optional[bool]`

Defined at line 1466. Set the constant to subtract on physical line 13 of the standard one-XRD layout. In a standard build, set `1.0` for an experimental file with `S(Q)` in column 2, or `0.0` if it already contains `S(Q)-1`. Set `auto_write=True` to save immediately.

### `get_sigma_factor(self, *, exp_index: int=0) -> float`

Defined at line 1480.

Read the weight σ of the selected dataset. The R-factor flag is separate.
A missing σ field raises `ValueError`.

### `set_sigma_factor(self, sigma: float, *, sigma_mode: str='normal', exp_index: int=0, auto_write: Optional[bool]=None) -> Optional[bool]`

Defined at line 1515.

Update σ without changing the R-factor flag. `sigma_mode="normal"` stores
the supplied value. `"master"` marks the reference dataset on line 10 using
one-based numbering. `"scalable"` stores a negative weight.

### `get_amplitude_scaling(self, *, exp_index: int=0) -> bool`

Returns whether RMC_POT is set to fit an amplitude multiplier for the experimental curve. Uses line 15 in the standard fixed DAT with one XRD dataset.

Compatibility alias: `get_renorm()`.

### `set_amplitude_scaling(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Selects whether RMC_POT fits a multiplier for the entire experimental curve. Uses line 15 in the standard fixed DAT with one XRD dataset. Preserves the optional cubic background flag on that line.

Compatibility alias: `set_renorm()`.

### `get_constant_background(self, *, exp_index: int=0) -> bool`

Returns whether constant background correction is enabled. This setting corresponds to physical line 16 in the standard fixed-format DAT for one XRD dataset.

### `set_constant_background(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Enables or disables constant background correction. This setting corresponds to physical line 16 in the standard fixed-format DAT for one XRD dataset.

### `get_linear_background(self, *, exp_index: int=0) -> bool`

Returns whether linear background correction is enabled. This setting corresponds to physical line 17 in the standard fixed-format DAT for one XRD dataset.

### `set_linear_background(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Enables or disables linear background correction. This setting corresponds to physical line 17 in the standard fixed-format DAT for one XRD dataset.

### `get_quadratic_background(self, *, exp_index: int=0) -> bool`

Returns whether quadratic background correction is enabled. This setting corresponds to physical line 18 in the standard fixed-format DAT for one XRD dataset.

### `set_quadratic_background(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Enables or disables quadratic background correction. This setting corresponds to physical line 18 in the standard fixed-format DAT for one XRD dataset.

### `get_angle_constraint_count(self)`

Defined at line 1730.

Return the number of bond-angle distribution constraints.

### `set_angle_constraint_count(self, value, *, auto_write=None)`

Defined at line 1734.

Replaces the count header alone. Use `set_angle_constraint()` for complete angle records.

### `set_angle_constraint(self, central_type, neighbor1, neighbor2, *, distribution_type='GAUSSIAN', angle_degrees=None, distribution_width=None, dcosth=None, sigma, sigma_mode='normal', index=0, auto_write=None)`

Supply a one-based `central_type` and `neighbor1` and `neighbor2` as
`(type, minimum, maximum)` with distances in Å. Supply `sigma`. An existing
zero-based `index` replaces an angle. The current count appends one. Gaps
raise `ValueError`. All angles share `dcosth`, so a conflicting width raises
an error. Use `set_angle_bin_width(width)` to change only the common width.

Registering an angle, coordination or average coordination constraint returns
a zero-based index. With `sigma_mode="master"` these calls warn and return `False`.

### `get_coord_constraint_count(self)`

Defined at line 1790.

Return the number of coordination constraints.

### `set_coord_constraint_count(self, value, *, auto_write=None)`

Defined at line 1794.

Replaces only the count header, clearing any neighbor and subconstraint
counts on it. Use the following method to set complete records.

### `set_coord_constraint(self, central_type, neighbors, subconstraints, *, index=0, sigma_mode='normal', write_cnc_detail=False, auto_write=None)`

Supply neighbor types and distances in `neighbors` and target counts,
fractions and σ values in `subconstraints`. Coordination uses a separate
zero-based `index`. Existing indices replace records and the current count
appends one. The editor updates the count, neighbor and subconstraint counts
and record together. `write_cnc_detail=True` issues a warning and returns
`False` without changing the settings.

### `get_avg_coord_constraint_count(self)`

Defined at line 1837.

Return the number of average coordination constraints.

### `set_avg_coord_constraint_count(self, value, *, auto_write=None)`

Defined at line 1841.

Update only the count header. Append a complete record with
`add_average_coord_constraint(central_type, neighbors, coordination_number, sigma)`.
Fixed format accepts one neighbor type. Other counts issue a warning and return `False`.

### Separate weights with `set_lj_potential()`

Use `vdw_sigma` and `coul_sigma` as in the [fixed Ar example](../tutorial/dat_cases.md#ar-lj-fixed).
Set `coul_sigma=0` for zero Coulomb weight. Passing `use_coulomb=False` or a
value for `overall_sigma` or `chi_lowlimit_ratio` produces a warning and
returns `False` without changing the DAT. An incompatible existing potential or
weight mode also returns `False`. Successful updates return `True`.

### `get_potential_flag(self) -> int`

Defined at line 2332.

Return the potential selection number. Zero disables the potential.

### `set_potential_flag(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2350.

Set the potential selection number. Zero disables the potential.

### `get_fnc_switch(self) -> int`

Defined at line 2367.

Reads the FNC mode number from line 23 in the bundled one-XRD layout. Modes 1–3 use a matching distance-constraint `.fnc` file. Mode 4 uses a flexible-molecule `.top` file.

### `get_fnc_options(self) -> List[str]`

Defined at line 2391.

Returns the whitespace-separated options following the mode number in the FNC record, or an empty list when none are set.

### `set_fnc_switch(self, value: Union[bool, int], *, opt: Optional[Union[str, Sequence[str]]]=None, keep_existing_opt: bool=True, auto_write: Optional[bool]=None) -> None`

Defined at line 2457.

Updates the mode number and options on line 23 in the bundled layout. `False` selects 0 and `True` selects 1. For an integer mode, `opt=None` retains options if `keep_existing_opt=True`. An empty `opt` sequence clears them. See the [mode and option comparison](../guide/constraints.md#fnc-dat-api).
The editor locates the switch after the datasets, constraints and supported
potential records. A tabulated potential (flag 10) requires mode 0. Other
modes raise `ValueError`.

### `get_fnc_distance_ranges(self, fnc_name: Optional[str]=None) -> Dict[int, Tuple[float, float]]`

Defined at line 2556.

Reads the distance-constraint `.fnc` header as a dictionary of one-based constraint type numbers to `(minimum, maximum)` in Å. The DAT mode does not affect which file is read.

### `set_fnc_distance_ranges(self, ranges: Dict[int, Tuple[float, float]], fnc_name: Optional[str]=None) -> None`

Defined at line 2623.

Updates the specified types in the existing `.fnc` header and saves it immediately, independently of DAT autosave. Atom pairs and their type assignments are preserved.

### `get_initial_bin_shift(self) -> int`

Defined at line 2707.

Return the initial histogram bin shift. Zero leaves the origin unchanged.

### `set_initial_bin_shift(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2720.

Set the initial histogram bin shift. Zero leaves the origin unchanged.

### `get_xmax_used(self) -> float`

Defined at line 2731.

Return the scale factor for the maximum histogram distance.

### `set_xmax_used(self, value: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2744.

Set the scale factor for the maximum histogram distance.

### `get_num_atoms_per_move(self) -> int`

Defined at line 2757.

Return the number of atoms displaced in one trial.

### `set_num_atoms_per_move(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2774.

Set the number of atoms displaced in one trial.

### `get_history_buffer_size(self) -> int`

Defined at line 2785.

Return the number of history entries held in the buffer.

### `set_history_buffer_size(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2798.

Set the number of history entries held in the buffer.

### `get_display_update_interval(self) -> int`

Defined at line 2809.

Return the number of display updates between history buffer operations.

### `set_display_update_interval(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2818.

Set the number of display updates between history buffer operations.

### `get_custom_move_flag(self) -> int`

Defined at line 2829.

Return the custom move flag.

### `set_custom_move_flag(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2838.

Set the custom move flag.

### `get_load_histogram_flag(self) -> int`

Defined at line 2849.

Return the flag for reloading a saved histogram.

### `set_load_histogram_flag(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2858.

Set the flag for reloading a saved histogram.

### `get_max_atoms_per_cell(self) -> int`

Defined at line 2869.

Return the maximum atom count per grid cell.

### `set_max_atoms_per_cell(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2878.

Set the maximum atom count per grid cell.

### `get_swap_settings(self) -> Tuple[int, int]`

Defined at line 2889.

Returns the swap fraction and the first pair flag. The fraction is converted to an integer and loses its fractional part.

### `set_swap_settings(self, fraction, allow_flag=None, *, pairs=None, auto_write=None)`

Defined at line 2902.

Write the fraction from 0 to 1 with its fractional part. Use
`set_swap_settings(0.1, 1)` for two types or
`set_swap_settings(0.1, pairs=[1, 0, 0])` for only pair 1–2 among three types.
`pairs` lists 0/1 flags in unlike-pair order and takes precedence over
`allow_flag`. Omitting `pairs` requires `allow_flag`.

### `get_thread_count(self) -> int`

Defined at line 2935.

Return the thread count for the calculation.

### `set_thread_count(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2944.

Set the thread count for the calculation.

### `get_local_invariance(self, line_no_1based: int) -> Tuple[int, List[float], int, List[float]]`

Defined at line 2955.

Reads the fixed-format local invariance record at the specified one-based physical line. Returns `(interval_count, sigma_values, mode, boundaries)`.

### `set_local_invariance(self, line_no_1based: int, sigma_values: Sequence[Union[int, float]], ratios: Sequence[Union[int, float]], *, mode: int=1, auto_write: Optional[bool]=None) -> None`

Defined at line 2984.

Sets the record at the specified one-based physical line. Use mode 0 for one bin-based interval in reduced distance or mode 1 for boundaries expressed as neighbour fractions. Supply at least one more boundary than sigma values.

### `get_non_periodic(self, line_no_1based: int) -> Tuple[float, bool]`

Defined at line 3028.

Reads `(sample_radius_in_Å, recentre)` from the specified one-based physical line. Omission of the flag yields `False`.

### `set_non_periodic(self, line_no_1based: int, sample_radius: Union[int, float], *, recentre: bool=False, auto_write: Optional[bool]=None) -> None`

Defined at line 3055.

Updates the specified physical line with a positive finite radius in Å and the recentering flag. Use `RmcPotDat.set_sphere_radius()` to set both radius and number density through the shared API.

### `get_vibrational_amplitudes(self, line_no_1based: int) -> List[float]`

Defined at line 3156.

Reads the Gaussian widths in Å in atom type order from the specified physical line.

### `set_vibrational_amplitudes(self, line_no_1based: Union[int, Sequence[Union[int, float]]], sigma_values: Optional[Sequence[Union[int, float]]]=None, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3176.

Writes the Gaussian widths in Å in atom type order to the specified physical line. Running with these settings requires an `_VIBR_AMP` build.
Alternatively pass the sequence of widths as the sole positional argument.
The editor places it after the thread count and any recognized radius or
local-invariance record. An ambiguous location raises `ValueError`.

## `main() -> None`

Defined at line 3221.

Write the basic fixed-format example to `sample_fixed.dat`.
