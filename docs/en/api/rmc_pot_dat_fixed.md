# `rmc_util.rmc_pot_dat_fixed`

Fixed-format DAT input handling.

Source: `src/rmc_util/rmc_pot_dat_fixed.py`.

The fixed-format DAT reader and writer addresses parameters by physical line number. It preserves `!` comments when modifying a value. The `RmcPotDat` wrapper provides a common interface for fixed-format and free-format DAT files; use `RmcPotDatFixed` directly when line-level access is required.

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

Defined at line 68.

The default `auto_write=True` saves changes immediately. With `False`, call `write()` to save changes, including a newly initialized file. Saving reloads the written DAT into the same editor.

Enabling PuReMD through `set_puremd_potential()` warns and leaves a fixed-format DAT unchanged. Select free format for PuReMD inputs. [Setup and reconstruction](../puremd.md)

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

`set_puremd_qeq_failure()` emits a warning on fixed-format DAT files and
leaves the file unchanged. {ref}`QEq warning settings <puremd-qeq-failure-en>`

`set_puremd_charge_model(model, *, auto_write=None)` warns and leaves
fixed-format DAT unchanged. {ref}`Charge-model setup <puremd-charge-model-en>`

For supported standard fixed-format DATs, `set_pair_potential()` handles potential number `10` and its positional table records. [Supported layouts and examples](../potentials.md)

### `__init__(self, config: Optional[Config]=None, logger: Optional[XLogger]=None, *, cfg_name: Optional[str]=None, auto_write: bool=True) -> None`

Defined at line 83.

Creates a fixed-format DAT editor. `cfg_name` is the basename without `.dat`; `auto_write` controls immediate saving by setters.

### `set_cfg_name(self, cfg_name: str) -> None`

Defined at line 171.

Changes the input/output basename and the associated configuration.

### `create_dat_file(self, basename: str) -> bool`

Defined at line 180.

Writes a default fixed-format DAT template to `<basename>.dat`; returns `False` if the file already exists.

### `load(self) -> bool`

Defined at line 247.

Reads `<cfg_name>.dat` into memory, preserving `!` comments. Returns `False` if the file does not exist. Decoding uses UTF-8, then CP1252 if needed.

### `write(self, out_name: Optional[str]=None) -> None`

Defined at line 283.

Writes the current DAT lines as UTF-8. The optional `out_name` is a basename without `.dat`.

### `get_line(self, line_no_1based: int) -> str`

Defined at line 303.

Returns the value field of the specified one-based physical line, without its comment.

### `insert_line(self, line_no_1based: int, value: Union[str, int, float, Sequence[Union[int, float]], bool], *, comment: str='', auto_write: Optional[bool]=None) -> None`

Defined at line 347.

Inserts a value at a specified one-based physical line, with an optional comment.

### `remove_line(self, line_no_1based: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 371.

Deletes the specified one-based physical line.

### `set_element_info(self, element_info: Sequence[str], *, auto_write: Optional[bool]=None) -> bool`

Defined at line 436.

Updates the element information in the fixed-format input.

### `get_comment(self) -> str`

Defined at line 452.

Returns the first whitespace-delimited word of the title on line 1.

### `set_comment(self, comment: str, *, auto_write: Optional[bool]=None) -> None`

Defined at line 463.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_density(self) -> float`

Defined at line 474.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_density(self, rho: Union[int, float], *, auto_write: Optional[bool]=None) -> None`

Defined at line 499.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_cutoffs(self) -> List[Union[int, float]]`

Defined at line 510.

Returns the whitespace-delimited tokens of the cutoff record as strings. Convert them explicitly to use them as numeric distances in Å. The pairs follow RMC type order.

### `set_cutoffs(self, values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 533.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_max_moves(self) -> Tuple[float, float]`

Defined at line 616.

Returns the first two maximum displacement values in Å. Raises `ValueError` if there are fewer than two values or either value cannot be converted.

### `set_maximum_moves(self, values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 640.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_r_spacing(self) -> float`

Defined at line 669.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_r_spacing(self, dr: Union[int, float], *, auto_write: Optional[bool]=None) -> None`

Defined at line 697.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_moveout_option(self) -> bool`

Defined at line 708.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_moveout_option(self, use_moveout: bool, *, auto_write: Optional[bool]=None) -> None`

Defined at line 754.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_num_config_to_collect(self) -> int`

Defined at line 790.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_num_config_to_collect(self, num_config: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 831.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_print_interval(self) -> int`

Defined at line 869.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_print_interval(self, interval_step: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 905.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_time_and_save(self) -> Tuple[float, int]`

Defined at line 936.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_time_and_save(self, time_limit_min: float, save_interval_step: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 973.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_data_flags(self) -> Tuple[int, int, int, int]`

Defined at line 1016.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_data_flags(self, flags: Sequence[int], *, auto_write: Optional[bool]=None) -> None`

Defined at line 1057.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_exp_filename(self, *, exp_index: int=0) -> str`

Defined at line 1106.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_exp_filename(self, path: Union[str, Path], *, exp_index: int=0, auto_write: Optional[bool]=None) -> None`

Defined at line 1170.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_exp_range(self) -> Tuple[int, int]`

Defined at line 1226.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_exp_range(self, start: int, end: int, *, exp_index: int=0, auto_write: Optional[bool]=None) -> None`

Defined at line 1272.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_scale_factor(self) -> float`

Defined at line 1310. Return the constant subtracted from the observations, stored on physical line 13 of the standard one-XRD layout.

### `set_scale_factor(self, value: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1314. Set the constant to subtract on physical line 13 of the standard one-XRD layout. In a standard build, set `1.0` for an experimental file with `S(Q)` in column 2, or `0.0` if it already contains `S(Q)-1`. Set `auto_write=True` to save immediately.

### `get_sigma_factor(self) -> float`

Defined at line 1330.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_sigma_factor(self, sigma: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1358.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_amplitude_scaling(self) -> bool`

Returns whether RMC_POT is set to fit an amplitude multiplier for the experimental curve. Uses line 15 in the standard fixed DAT with one XRD dataset.

Compatibility alias: `get_renorm()`.

### `set_amplitude_scaling(self, value: bool, *, auto_write: Optional[bool]=None) -> bool`

Selects whether RMC_POT fits a multiplier for the entire experimental curve. Uses line 15 in the standard fixed DAT with one XRD dataset. Preserves the optional cubic background flag on that line.

Compatibility alias: `set_renorm()`.

### `get_constant_background(self) -> bool`

Returns whether constant background correction is enabled. This setting corresponds to physical line 16 in the standard fixed-format DAT for one XRD dataset.

### `set_constant_background(self, value: bool, *, auto_write: Optional[bool]=None) -> bool`

Enables or disables constant background correction. This setting corresponds to physical line 16 in the standard fixed-format DAT for one XRD dataset.

### `get_linear_background(self) -> bool`

Returns whether linear background correction is enabled. This setting corresponds to physical line 17 in the standard fixed-format DAT for one XRD dataset.

### `set_linear_background(self, value: bool, *, auto_write: Optional[bool]=None) -> bool`

Enables or disables linear background correction. This setting corresponds to physical line 17 in the standard fixed-format DAT for one XRD dataset.

### `get_quadratic_background(self) -> bool`

Returns whether quadratic background correction is enabled. This setting corresponds to physical line 18 in the standard fixed-format DAT for one XRD dataset.

### `set_quadratic_background(self, value: bool, *, auto_write: Optional[bool]=None) -> bool`

Enables or disables quadratic background correction. This setting corresponds to physical line 18 in the standard fixed-format DAT for one XRD dataset.

### `get_angle_constraint_count(self) -> int`

Defined at line 1472.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_angle_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1485.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_coord_constraint_count(self) -> int`

Defined at line 1494.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_coord_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1507.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_avg_coord_constraint_count(self) -> int`

Defined at line 1516.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_avg_coord_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1529.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_potential_flag(self) -> int`

Defined at line 1538.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_potential_flag(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1551.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_fnc_switch(self) -> int`

Defined at line 1560.

Reads the FNC mode number from line 23 in the bundled one-XRD layout. Modes 1–3 use a matching distance-constraint `.fnc` file. Mode 4 uses a flexible-molecule `.top` file.

### `get_fnc_options(self) -> List[str]`

Defined at line 1584.

Returns the whitespace-separated options following the mode number in the FNC record, or an empty list when none are set.

### `set_fnc_switch(self, value: Union[bool, int], *, opt: Optional[Union[str, Sequence[str]]]=None, keep_existing_opt: bool=True, auto_write: Optional[bool]=None) -> None`

Defined at line 1644.

Updates the mode number and options on line 23 in the bundled layout. `False` selects 0 and `True` selects 1. For an integer mode, `opt=None` retains options if `keep_existing_opt=True`. An empty `opt` sequence clears them. See the [mode and option comparison](../guide/constraints.md#fnc-dat-api).

### `get_fnc_distance_ranges(self, fnc_name: Optional[str]=None) -> Dict[int, Tuple[float, float]]`

Defined at line 1739.

Reads the distance-constraint `.fnc` header as a dictionary of one-based constraint type numbers to `(minimum, maximum)` in Å. The DAT mode does not affect which file is read.

### `set_fnc_distance_ranges(self, ranges: Dict[int, Tuple[float, float]], fnc_name: Optional[str]=None) -> None`

Defined at line 1802.

Updates the specified types in the existing `.fnc` header and saves it immediately, independently of DAT autosave. Atom pairs and their type assignments are preserved.

### `get_initial_bin_shift(self) -> int`

Defined at line 1882.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_initial_bin_shift(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1895.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_xmax_used(self) -> float`

Defined at line 1904.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_xmax_used(self, value: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1917.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_num_atoms_per_move(self) -> int`

Defined at line 1926.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_num_atoms_per_move(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1949.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_history_buffer_size(self) -> int`

Defined at line 1959.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_history_buffer_size(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1972.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_display_update_interval(self) -> int`

Defined at line 1981.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_display_update_interval(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1990.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_custom_move_flag(self) -> int`

Defined at line 1999.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_custom_move_flag(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2008.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_load_histogram_flag(self) -> int`

Defined at line 2017.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_load_histogram_flag(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2026.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_max_atoms_per_cell(self) -> int`

Defined at line 2035.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_max_atoms_per_cell(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2044.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_swap_settings(self) -> Tuple[int, int]`

Defined at line 2053.

Returns the swap fraction and the first pair flag. The fraction is converted to an integer and loses its fractional part.

### `set_swap_settings(self, fraction: int, allow_flag: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2066.

Writes the swap fraction as an integer and writes one pair flag. Use direct line editing for fractional values or multiple pair flags.

### `get_thread_count(self) -> int`

Defined at line 2086.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_thread_count(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2095.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_local_invariance(self, line_no_1based: int) -> Tuple[int, List[float], int, List[float]]`

Defined at line 2104.

Reads the fixed-format local invariance record at the specified one-based physical line. Returns `(interval_count, sigma_values, mode, boundaries)`.

### `set_local_invariance(self, line_no_1based: int, sigma_values: Sequence[Union[int, float]], ratios: Sequence[Union[int, float]], *, mode: int=1, auto_write: Optional[bool]=None) -> None`

Defined at line 2129.

Sets the record at the specified one-based physical line. Use mode 0 for one bin-based interval in reduced distance or mode 1 for boundaries expressed as neighbour fractions. Supply at least one more boundary than sigma values.

### `get_non_periodic(self, line_no_1based: int) -> Tuple[float, bool]`

Defined at line 2166.

Reads `(sample_radius_in_Å, recentre)` from the specified one-based physical line. Omission of the flag yields `False`.

### `set_non_periodic(self, line_no_1based: int, sample_radius: Union[int, float], *, recentre: bool=False, auto_write: Optional[bool]=None) -> None`

Defined at line 2191.

Updates the specified physical line with a positive finite radius in Å and the recentering flag. Use `RmcPotDat.set_sphere_radius()` to set both radius and number density through the shared API.

### `get_vibrational_amplitudes(self, line_no_1based: int) -> List[float]`

Defined at line 2285.

Reads the Gaussian widths in Å in atom type order from the specified physical line.

### `set_vibrational_amplitudes(self, line_no_1based: int, sigma_values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 2302.

Writes the Gaussian widths in Å in atom type order to the specified physical line. Running with these settings requires an `_VIBR_AMP` build.

## `main() -> None`

Defined at line 2345.

Refer to the implementation for detailed semantics, side effects, and return values.

