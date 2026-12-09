# `rmc_util.rmc_pot_dat_free`

Free-format DAT input handling.

Source: `src/rmc_util/rmc_pot_dat_free.py`.

This module provides section- and keyword-based access to free-format RMC_POT DAT files.

## Class `RmcPotDatFree`

`RmcPotDatFree` reads and writes free-format RMC_POT `*.dat` files using `[ SECTION ]` and `KEY = VALUE` entries. Settings can be changed through the standard getters and setters or through the free-format-specific `get()`, `set()`, and `add()` operations.

See the [build guide](../guide/installation.md#rmc-pot-build-options) for the executable that supports advanced geometric constraints.

### `__init__(self, config: Optional[Config]=None, logger: Optional[XLogger]=None, *, cfg_name: Optional[str]=None, auto_write: bool=True, version: str='#003')`

Initialize the free-format input editor.

- `config`: Overall configuration; a new `Config` is used when omitted.
- `logger`: `XLogger` instance; a new logger is created when omitted.
- `cfg_name`: File basename without `.dat`; defaults to `config.cfg_name`.
- `auto_write`: Save the DAT file after each setter by default.
- `version`: Format marker for newly created files, normally `#002` or `#003`.

If `<cfg_name>.dat` already exists, its format marker is preserved. The `version` argument applies when creating a new file. Set `auto_write=False` to apply multiple changes before writing the result.

### `create_dat_file(self, basename: str)`

Create a free-format DAT file with initial settings in `[ GENERAL ]`. The argument is the basename without `.dat`. Returns `True` when a new file is created and `False` when the file already exists; existing files are not overwritten. The initial configuration uses `FNC-TYPE = NONE` and does not create a `[ BPOT ]` section.

### `load(self)`

Read the DAT file selected by `cfg_name`. Returns `True` when the file is loaded and `False` when it does not exist. Raises `ValueError` for an empty file, invalid format marker, or a key/value entry outside a section. Repeated keys are retained as ordered lists; continuation lines are joined to the preceding value.

### `write(self, out_name: Optional[str]=None)`

Write the current free-format data to `<out_name>.dat`, or to the current `cfg_name` when omitted. Section order, key order, and the order of repeated values are preserved.

### `set(self, section: str, key: str, value: Any, index: int=0)`

Replace the value of `key` in the zero-based occurrence `index` of `section`. Missing section occurrences are created as needed. Existing values for the key are replaced.

### `add(self, section: str, key: str, value: Any, index: int=0)`

Append a value to `key` in the selected occurrence of `section`, retaining existing values and their order.

### `get(self, section: str, key: str, index: int=0, default: Optional[str]=None)`

Return the first value for the specified key and section occurrence. Return `default` when the section or key does not exist.

### `get_all(self, section: str, key: str, index: int=0)`

Return all values for the key in insertion order. Return an empty list when no matching entry exists.

### `initialize_sections(self, section: str, *, auto_write: Optional[bool]=None)`

Remove all occurrences of the named section without creating an empty replacement. This is useful before rebuilding repeated `[ SNC ]`, `[ EXP ]`, or `[ COS ]` sections. `auto_write=None` uses the instance-level setting.

### `initialize_qn_constraints(self, *, auto_write: Optional[bool]=None)`

Compatibility method for older Qn/SNC initialization code. Delegates removal to `clear_qn_constraints()`; new code can call that method directly.

### `add_section(self, section: str)`

Append an empty section and return its zero-based occurrence index. This low-level operation does not write the file automatically. For normal constraint definitions, use the corresponding high-level constraint setter.

### `remove_section(self, section: str, index: int=0)`

Remove the selected occurrence of a section. Raises `IndexError` if the specified occurrence does not exist.

### `remove(self, section: str, key: str, index: int=0)`

Remove a key and all its values from the selected section. Does nothing if the section or key does not exist.

### `section_count(self, section: str)`

Return the number of occurrences of the specified section.

### `set_cfg_name(self, cfg_name: str)`

Change the DAT file basename (without `.dat`) and update the corresponding `Config.cfg_name` value.

### `set_element_info(self, element_info: Sequence[str], *, auto_write: Optional[bool]=None) -> None`

Defined at line 734.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_comment(self) -> str`

Defined at line 833.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_comment(self, comment: str, *, auto_write: Optional[bool]=True) -> None`

Defined at line 837.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_density(self) -> Union[float, bool]`

Defined at line 850.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_density(self, rho: Union[int, float], *, auto_write: Optional[bool]=True) -> None`

Defined at line 864.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_cutoffs(self) -> List[Union[int, float, str]]`

Defined at line 877.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_cutoffs(self, values: Union[str, Sequence[Union[int, float]]], *, auto_write: Optional[bool]=True) -> None`

Defined at line 899.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_max_moves(self) -> List[float]`

Defined at line 920.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_maximum_moves(self, values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=True) -> None`

Defined at line 931.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_r_spacing(self) -> float`

Defined at line 944.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_r_spacing(self, dr: Union[int, float], *, auto_write: Optional[bool]=True) -> None`

Defined at line 949.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_moveout_option(self) -> bool`

Defined at line 958.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_moveout_option(self, use_moveout: bool, *, auto_write: Optional[bool]=True) -> None`

Defined at line 963.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_num_config_to_collect(self) -> int`

Defined at line 972.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_num_config_to_collect(self, num_config: int, *, auto_write: Optional[bool]=True) -> None`

Defined at line 977.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_print_interval(self) -> int`

Defined at line 988.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_print_interval(self, interval_step: int, *, auto_write: Optional[bool]=True) -> None`

Defined at line 993.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_time_and_save(self) -> Tuple[float, int]`

Defined at line 1004.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_time_and_save(self, time_limit_min: float, save_interval_step: float, *, auto_write: Optional[bool]=True) -> None`

Defined at line 1010.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_data_flags(self) -> Tuple[int, int, int, int]`

Defined at line 1027.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_data_flags(self, flags: Sequence[int], *, auto_write: Optional[bool]=True) -> bool`

Defined at line 1034.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_exp_filename(*, exp_index=0)`

Return the `DATAFILE` of a selected `[ EXP ]`. The zero-based `exp_index` counts all experimental sections and defaults to the first. Return `False` if the section or filename is missing.

### `set_exp_filename(path, *, exp_index=0, auto_write=None)`

Update the `DATAFILE` of the selected `[ EXP ]`. Use the shared `RmcPotDat.set_exp_filename()` to select columns and `set_exp_range()` to select points.

### `get_exp_range(self) -> Union[Tuple[int, int], bool]`

Defined at line 1133.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_exp_range(self, start: int, end: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1157.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_scale_factor(self) -> Union[float, bool]`

Defined at line 1176.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_scale_factor(self, value: float, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1190.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_sigma_factor(self) -> Union[float, bool]`

Defined at line 1203.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_sigma_factor(self, sigma: float, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1217.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_renorm(self) -> bool`

Returns whether amplitude renormalization is enabled. This setting corresponds to physical line 15 in the standard fixed-format DAT for one XRD dataset.

### `set_renorm(self, value: bool, *, auto_write: Optional[bool]=None) -> bool`

Enables or disables amplitude renormalization. This setting corresponds to physical line 15 in the standard fixed-format DAT for one XRD dataset.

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

Defined at line 1310.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_angle_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1314.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_coord_constraint_count(self) -> int`

Defined at line 1341.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_coord_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1345.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_avg_coord_constraint_count(self) -> int`

Defined at line 1372.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_avg_coord_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1376.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_potential_flag(self) -> int`

Defined at line 1405.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_potential_flag(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1412.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_fnc_switch(self) -> int`

Defined at line 1441.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_fnc_options(self) -> List[str]`

Defined at line 1477.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_fnc_switch(self, value: Union[bool, int], *, opt: Optional[Union[str, Sequence[str]]]=None, keep_existing_opt: bool=True, auto_write: Optional[bool]=None) -> None`

Defined at line 1540.

Refer to the implementation for detailed semantics, side effects, and return values.

### `validate_mode_configuration(self, *, check_input_files: bool=False) -> None`

Defined at line 1620.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_fnc_distance_ranges(self, fnc_name: Optional[str]=None) -> Dict[int, Tuple[float, float]]`

Defined at line 1720.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_fnc_distance_ranges(self, ranges: Dict[int, Tuple[float, float]], fnc_name: Optional[str]=None) -> None`

Defined at line 1771.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_initial_bin_shift(self) -> int`

Defined at line 1842.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_initial_bin_shift(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1847.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_xmax_used(self) -> float`

Defined at line 1855.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_xmax_used(self, value: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1860.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_num_atoms_per_move(self) -> int`

Defined at line 1866.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_num_atoms_per_move(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1878.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_history_buffer_size(self) -> int`

Defined at line 1902.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_history_buffer_size(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1907.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_display_update_interval(self) -> int`

Defined at line 1915.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_display_update_interval(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1920.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_custom_move_flag(self) -> int`

Defined at line 1928.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_custom_move_flag(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1934.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_load_histogram_flag(self) -> int`

Defined at line 1962.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_load_histogram_flag(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1967.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_max_atoms_per_cell(self) -> int`

Defined at line 1975.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_max_atoms_per_cell(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1980.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_swap_settings(self) -> Tuple[float, int]`

Defined at line 1992.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_swap_settings(self, fraction: float, allow_flag: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2005.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_thread_count(self) -> int`

Defined at line 2034.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_thread_count(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2039.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_angle_constraints(self) -> List[Dict[str, Any]]`

Defined at line 2175.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_angle_constraint(self, central_type: int, neighbor1: Tuple[int, Union[int, float], Union[int, float]], neighbor2: Tuple[int, Union[int, float], Union[int, float]], *, distribution_type: str='GAUSSIAN', angle_degrees: Optional[Union[int, float]]=None, distribution_width: Optional[Union[int, float]]=None, dcosth: Optional[Union[int, float]]=None, sigma: Union[int, float], sigma_mode: str='normal', index: int=0, auto_write: Optional[bool]=None) -> int`

Defined at line 2288.

Refer to the implementation for detailed semantics, side effects, and return values.

### `remove_angle_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2421.

Refer to the implementation for detailed semantics, side effects, and return values.

### `clear_angle_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2433.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_coord_constraints(self) -> List[Dict[str, Any]]`

Defined at line 2446.

Refer to the implementation for detailed semantics, side effects, and return values.

### `add_coord_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], subconstraints: Sequence[Tuple[int, Union[int, float], Union[int, float]]], *, sigma_mode: str='normal', write_cnc_detail: bool=False, auto_write: Optional[bool]=None) -> int`

Defined at line 2536.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_coord_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], subconstraints: Sequence[Tuple[int, Union[int, float], Union[int, float]]], *, index: int=0, sigma_mode: str='normal', write_cnc_detail: bool=False, auto_write: Optional[bool]=None) -> int`

Defined at line 2572.

Refer to the implementation for detailed semantics, side effects, and return values.

### `remove_coord_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2686.

Refer to the implementation for detailed semantics, side effects, and return values.

### `clear_coord_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2698.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_qn_constraints(self) -> List[Dict[str, Any]]`

Defined at line 2711.

Refer to the implementation for detailed semantics, side effects, and return values.

### `remove_qn_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2829.

Refer to the implementation for detailed semantics, side effects, and return values.

### `add_qn_constraint(self, central_type: int, first_neighbor_type: int, first_neighbor_minimum: Union[int, float], first_neighbor_maximum: Union[int, float], second_neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float], *, sigma_mode: str='normal', auto_write: Optional[bool]=None) -> int`

Defined at line 2846.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_qn_constraint(self, central_type: int, first_neighbor_type: int, first_neighbor_minimum: Union[int, float], first_neighbor_maximum: Union[int, float], second_neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float], *, index: int=0, sigma_mode: str='normal', auto_write: Optional[bool]=None) -> int`

Defined at line 2890.

Refer to the implementation for detailed semantics, side effects, and return values.

### `clear_qn_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3009.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_bvs_constraints(self) -> List[Dict[str, Any]]`

Defined at line 3024.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_bvs_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Optional[Union[int, float]], Optional[Union[int, float]], Optional[int]]], valence: Union[int, float], sigma: Union[int, float], *, central_charge: Optional[int]=None, sigma_mode: str='normal', index: int=0, auto_write: Optional[bool]=None) -> int`

Defined at line 3115.

Refer to the implementation for detailed semantics, side effects, and return values.

### `remove_bvs_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3258.

Refer to the implementation for detailed semantics, side effects, and return values.

### `clear_bvs_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3269.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_pair_potential_settings(self) -> Optional[Dict[str, Any]]`

Defined at line 3277.

Refer to the implementation for detailed semantics, side effects, and return values.

(tabulated-pair-potential)=
### `set_pair_potential(self, partials: Optional[Sequence[Tuple[int, str, Union[int, float, str], str]]]=None, *, tables: Optional[Mapping[Tuple[str, str], Sequence[Tuple[float, float]]]]=None, sigma: Optional[float]=None, energy_scale: Optional[float]=None, cutoff: Optional[Union[int, float]]=None, temperature: Union[int, float]=298.0, auto_write: Optional[bool]=None) -> None`

Set `NB-TYPE = TABULATED` in the free-format `[ NBPOT ]` section. Use an atomic system with `FNC-TYPE = NONE` and omit the `[ BPOT ]` and `[ AENET ]` sections.

- For `tables`, pass ascending, equally spaced `(distance [Å], energy [eV])` pairs keyed by alphabetically ordered element tuples such as `("O", "Si")`. Pair indices follow the species order in `CHEMICAL-SYMBOLS`. For a fresh DAT with that key unset, use the element order in `config.yml` under `element_info` to generate the key and the table references.
- `sigma` must be a finite positive number. It sets the normal-mode potential weight for all pairs supplied through `tables`.
- `energy_scale` is required with `tables`. It multiplies the eV values before writing the second column. Use `1.0` for eV or `96.4853321233` for kJ/mol. When scaling table values by `c`, multiply `sigma` by `sqrt(c)` to preserve the intended weight. For the old kJ-per-atom-pair tables, changing `sigma` alone cannot restore trial contributions routed away by the threshold before `U / sigma²` is evaluated. With eV or kJ/mol tables, the Linux v2023.1 `E/kT` output has no physical interpretation.
- For `partials`, pass `(partial_index, filename, sigma, sigma_mode)` tuples that refer to existing tables in the executable's input units. Pair indices start at 1. The supported modes are `normal`, `master`, and `scalable`.
- `cutoff` writes `CUTOFF-TAB` in Å under `[ NBPOT ]`. RMC_POT Linux v2023.1 takes the smaller of this setting and each table's final distance and excludes contributions at or beyond that limit. The table values and shifts are used as supplied. See `Source/FNC_POT.cpp:2765` and `Source/HistoSet.cpp:3502–3525`.
- `temperature` in K is used for the `U/kT` display. With `auto_write=False`, the `.tabpot` files are still written next to the DAT file. Call `write()` to save the DAT.

When migrating a `tables=` call from v0.1.13, set the output energy scale and `sigma` together. The bundled eV example was checked in a completed run with RMC_POT Linux v2023.1. The `.tabpot` files are inputs written by `rmc_util`. Their filename suffix is derived from the table contents, so a different output scale can create another file for the same pair. Check `IND_SIGMA_FILE` in the DAT file for the files used by that run.

For a new calculation, generate the DAT with `RmcPotDat.init(prefer_existing=False)`. With `prefer_existing=True`, the requested tabulated potential must match the saved `[ NBPOT ]` settings and use the referenced table files. The run stops if the settings differ or a referenced table is missing or empty.

{ref}`SHIK table input and bug report <shik-zeolite>`

### `clear_pair_potential(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3546.

Refer to the implementation for detailed semantics, side effects, and return values.

### `write_pair_potential_file(cls, filename: Union[str, Path], points: Sequence[Tuple[Union[int, float], Union[int, float]]], *, comment: str='') -> None`

Write equally spaced distances in Å and potential energies. The first line is the point count, the second is the comment, and subsequent lines are `r U(r)`. Supply the energies on the intended numerical scale. The values are written without conversion.

### `get_cos_constraints(self) -> List[Dict[str, Any]]`

Defined at line 3604.

Return angle (COS) constraints. This is an alias of `get_angle_constraints()` and returns the same list of constraint dictionaries.

### `set_cos_constraint(self, *args: Any, **kwargs: Any) -> int`

Defined at line 3608.

Add or update a COS angle constraint. This is an alias of `set_angle_constraint()`; positional and keyword arguments are forwarded unchanged, and the integer result is returned.

### `get_snc_constraints(self) -> List[Dict[str, Any]]`

Defined at line 3612.

Return SNC (Qn) constraints using `get_qn_constraints()`. This alias preserves the underlying list-of-dictionaries representation.

### `set_snc_constraint(self, *args: Any, **kwargs: Any) -> int`

Defined at line 3616.

Set an SNC (Qn) constraint by forwarding all arguments to `set_qn_constraint()`. The return value is the integer returned by the underlying method.

### `get_lj_potential(self) -> Optional[Dict[str, Any]]`

Defined at line 3620.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_lj_potential(self, ngr_types: int, lj_sigma: Sequence[Union[int, float]], lj_epsilon: Sequence[Union[int, float]], *, cutoff_vdw: Union[int, float]=1.0, cutoff_coul: Optional[Union[int, float]]=None, vdw_sigma: Union[int, float, str]=1.0, coul_sigma: Optional[Union[int, float, str]]=None, lj_power: int=12, scale_14_vdw: Union[int, float]=1.0, scale_14_coul: Optional[Union[int, float]]=None, chi_lowlimit_ratio: Optional[Union[int, float]]=None, sigma_mixing: str="geometric", overall_sigma: Optional[Union[int, float, str]]=None, auto_write: Optional[bool]=None) -> None`

Defined at line 3634.

Refer to the implementation for detailed semantics, side effects, and return values.

`sigma_mixing="arithmetic"` writes `LJ-SIG-AMEAN` and uses geometric epsilon mixing. The default `"geometric"` writes `LJ-SIG-GMEAN`. `overall_sigma` writes `SIGMA-OVERALLPOT`, a shared weight for the bonded and nonbonded terms. Use either the shared weight or individual van der Waals and Coulomb weights.

`set_lj_potential()` writes input that mixes the LJ distance and well-depth parameters by atom type. RMC_POT also reads explicit pair coefficients through `LJ-C6-EACH` and `LJ-CPOW-EACH`. Those keys are outside this method's argument list.

### `get_custom_move(self) -> Optional[Dict[str, Any]]`

Defined at line 3692.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_custom_move(self, nmoved_atoms: int, custom_lines: Sequence[Union[str, int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 3702.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_local_invariance(self) -> Optional[Dict[str, Any]]`

Defined at line 3724.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_local_invariance(self, mode: str, intervals: Sequence[Tuple[Union[int, float], Union[int, float, str], str]], *, r_spacing: Optional[Union[int, float]]=None, end: Optional[Union[int, float]]=None, auto_write: Optional[bool]=None) -> None`

Defined at line 3745.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_non_periodic(self) -> Optional[Tuple[float, bool]]`

Defined at line 3784.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_non_periodic(self, sample_radius: Union[int, float], *, recentre: bool=False, auto_write: Optional[bool]=None) -> None`

Defined at line 3794.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_vibrational_amplitudes(self) -> List[float]`

Defined at line 3813.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_vibrational_amplitudes(self, sigma_values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 3823.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_common_neighbor_constraints(self) -> List[Dict[str, Any]]`

Defined at line 3839.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_common_neighbor_constraint(self, index: int, primary_type1: int, primary_type2: int, primary_minimum: Union[int, float], primary_maximum: Union[int, float], secondary: Sequence[Tuple[int, Union[int, float], Union[int, float], Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float, str], *, sigma_mode: str='normal', auto_write: Optional[bool]=None) -> None`

Defined at line 3849.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_ann_potential_settings(self) -> Optional[Dict[str, Any]]`

Defined at line 3897.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_ann_potential(self, *args: Any, **kwargs: Any) -> None`

Defined at line 3901.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_aenet_settings(self) -> Optional[Dict[str, Any]]`

Defined at line 3934.

Read the `[ AENET ]` section. Return `None` if the section is absent, otherwise a dictionary containing the atom-type potential files, sigma mode, cutoff, atomic-energy output option, and evaluation interval. Each `IND_ANN-FILE_TYPE-NAME` entry contains `atom_type filename [type_name]`. The section must occur only once and must specify exactly one of `SIGMA`, `SIGMA-MASTER`, or `SIGMA-SCALABLE`; malformed or missing mandatory entries raise `ValueError`.

### `set_aenet_potential(self, potentials: Sequence[Tuple[int, str, Optional[str]]], sigma: Union[int, float], *, sigma_mode: str='normal', cutoff: Optional[Union[int, float]]=None, write_atomic_energy: bool=False, aenet_step: int=5, auto_write: Optional[bool]=None) -> None`

Defined at line 4022.

Create or replace the `[ AENET ]` section for the supplied `(atom_type, filename, type_name)` tuples. `type_name=None` omits the explicit type name, allowing RMC_POT to derive it from `[ GENERAL ]` / `CHEMICAL-SYMBOLS`. `sigma_mode` selects `normal`, `master`, or `scalable`; `cutoff=None` uses the cutoff stored in the potential file. `write_atomic_energy` enables per-atom energy output to `*.en`, and `aenet_step` sets the evaluation interval (default 5). The method validates section compatibility, requires at least one potential, positive sigma and cutoff values, and `aenet_step >= 1`; invalid settings raise `ValueError`. `auto_write` controls whether the edited DAT is saved immediately.

### `add_aenet_potential_file(self, atom_type: int, filename: str, type_name: Optional[str]=None, *, auto_write: Optional[bool]=None) -> None`

Defined at line 4137.

Append one atom-type potential-file entry to an existing `[ AENET ]` section. Atom-type indices are 1-based and must be unique. `type_name=None` omits the optional type-name field. Raises `ValueError` if AENET is not configured, the type already exists, or the filename is invalid. `auto_write` controls saving.

### `remove_aenet_potential_file(self, atom_type: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 4199.

Remove the potential-file entry for the specified 1-based atom type. Raises `ValueError` if `[ AENET ]` is absent, the type does not exist, or removal would leave the mandatory potential-file list empty. `auto_write` controls saving.

### `clear_aenet_potential(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 4249.

Remove the complete `[ AENET ]` section and its ANN-potential settings. `auto_write` controls whether the change is saved immediately.

## `main() -> None`

Defined at line 4271.

Refer to the implementation for detailed semantics, side effects, and return values.
