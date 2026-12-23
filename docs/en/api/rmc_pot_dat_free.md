# `rmc_util.rmc_pot_dat_free`

Free-format DAT input handling.

Source: `src/rmc_util/rmc_pot_dat_free.py`.

This module provides section- and keyword-based access to free-format RMC_POT DAT files.

## Class `RmcPotDatFree`

`RmcPotDatFree` reads and writes free-format RMC_POT `*.dat` files using `[ SECTION ]` and `KEY = VALUE` entries. Settings can be changed through the standard getters and setters or through the free-format-specific `get()` and `add()` operations.

Direct key edits are in memory until `write()` is called. The getters describe what this class returns for missing keys. At calculation time, absent DAT keys use the defaults of the RMC_POT version being run.

See the [build guide](../guide/installation.md#rmc-pot-build-options) for the executable that supports advanced geometric constraints.

`set_puremd_potential(enabled=True, *, force_field=None, sigma=None, total_charge=0.0, auto_write=None)` writes the `[GENERAL]` parameters read by the C++ build. Supply the force field in an external file. Total charge is 0 e and σ² is in kcal/mol. [Setup and reconstruction](../puremd.md)

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

`set_puremd_qeq_failure(policy, *, auto_write=None)` writes
`PUREMD-QEQ-FAILURE` under `[GENERAL]`. The compatible executable applies
the selected response. {ref}`QEq warning settings <puremd-qeq-failure-en>`

`set_puremd_charge_model(model, *, auto_write=None)` sets one
`PUREMD-REAXFF-CHARGE-MODEL` value in `[GENERAL]`. It accepts `QEQ`,
`EE`, and `ACKS2` and raises `ValueError` for other names.
`auto_write=None` follows the instance's save setting.

{ref}`Charge-model setup <puremd-charge-model-en>`

### `__init__(self, config: Optional[Config]=None, logger: Optional[XLogger]=None, *, cfg_name: Optional[str]=None, auto_write: bool=True, version: str='#003', prefer_existing: bool=False)`

Defined at line 79.

Loads an existing free-format DAT, preserving its format marker. If the file is absent, applies the Config defaults to an in-memory template. With `auto_write=True`, initialization saves the DAT. With `False`, call `write()` to save it. `prefer_existing` controls whether registering a tabulated pair potential checks saved settings and reference files.

When adding a new COS, COORD, SNC, BVS, or CONC constraint, use the next consecutive index. Existing constraints can be updated by index. To change the element order after registering a tabulated potential, call `clear_pair_potential()` and register the tables again using the new type order.

### `create_dat_file(self, basename: str)`

Create a free-format DAT file with initial settings in `[ GENERAL ]`. The argument is the basename without `.dat`. Returns `True` when a new file is created and `False` when the file already exists; existing files are not overwritten. The initial configuration uses `FNC-TYPE = NONE` and does not create a `[ BPOT ]` section.

### `load(self)`

Read the DAT file selected by `cfg_name`. Returns `True` when the file is loaded and `False` when it does not exist. Raises `ValueError` for an empty file, invalid format marker, or a key/value entry outside a section. Repeated keys are retained as ordered lists, and continuation lines are joined to the preceding value. Physical blocks retain their indices. A dedicated getter for a single-instance tag reads split blocks as one logical section. Each experiment or constraint tag remains a separate entry. Reading stops at `[ END ]`, when present.

### `write(self, out_name: Optional[str]=None)`

Write the current free-format data to `<out_name>.dat`, or to the current `cfg_name` when omitted. The editor reloads the file it wrote. Saving to an alternate basename keeps the existing default destination.

### `add(self, section: str, key: str, value: Any, index: int=0)`

Defined at line 539.

Appends a value in the specified zero-based occurrence of the section, creating sections as needed. Call `write()` to save low-level edits.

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

Defined at line 739.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_comment(self) -> str`

Defined at line 862.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_comment(self, comment: str, *, auto_write: Optional[bool]=None) -> None`

Defined at line 870.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_density(self) -> Union[float, bool]`

Defined at line 888.

Returns the number density in Å⁻³, or `False` if the value is missing or is not numeric.

### `set_density(self, rho: Union[int, float], *, auto_write: Optional[bool]=None) -> None`

Defined at line 906.

Sets the number density in Å⁻³ and removes competing `HALFBOX` entries and duplicate `NDENS` keys from later `[ GENERAL ]` sections.

### `get_cutoffs(self) -> List[Union[int, float, str]]`

Defined at line 932.

Returns the minimum allowed distances for atom type pairs in DAT order. Numeric values are returned as numbers and tokens such as `MIN` as strings.

### `set_cutoffs(self, values: Union[str, Sequence[Union[int, float]]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 955.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_max_moves(self) -> List[float]`

Defined at line 980.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_maximum_moves(self, values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 995.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_r_spacing(self) -> float`

Defined at line 1013.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_r_spacing(self, dr: Union[int, float], *, auto_write: Optional[bool]=None) -> None`

Defined at line 1025.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_moveout_option(self) -> bool`

Defined at line 1039.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_moveout_option(self, use_moveout: bool, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1051.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_num_config_to_collect(self) -> int`

Defined at line 1065.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_num_config_to_collect(self, num_config: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1074.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_print_interval(self) -> int`

Defined at line 1087.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_print_interval(self, interval_step: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1096.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_time_and_save(self) -> Tuple[float, int]`

Defined at line 1109.

Returns `(run_time, save_interval)` in minutes. The save interval is converted to an integer. An unset value is returned as zero.

### `set_time_and_save(self, time_limit_min: float, save_interval_step: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1120.

Sets `RUN-TIME` and `SAVE-TIME` in minutes. The name `save_interval_step` is retained for compatibility.

### `get_data_flags(self) -> Tuple[int, int, int, int]`

Defined at line 1143.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_data_flags(self, flags: Sequence[int], *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1151.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_exp_filename(self, *, exp_index: int=0)`

Defined at line 1228.

Returns the filename from the selected zero-based `[ EXP ]` section, or `False` when the filename is absent or empty.

### `set_exp_filename(self, path: Union[str, Path], *, exp_index: int=0, auto_write: Optional[bool]=None)`

Defined at line 1260.

Updates `DATAFILE` in the selected zero-based `[ EXP ]` section. Returns `False` for a missing or empty section.

### `get_exp_range(self) -> Union[Tuple[int, int], bool]`

Defined at line 1331.

Returns the one-based inclusive `(start, end)` point numbers from the first `[ EXP ]` section, or `False` if `POINT-RANGE` is absent or invalid.

### `set_exp_range(self, start: int, end: int, *, exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Defined at line 1360.

Sets the inclusive one-based point numbers in the selected zero-based `[ EXP ]` section and removes alternative ranges (`G-RANGE`, `K-RANGE`, `Q-RANGE`, and `R-RANGE`). Returns `False` if the point numbers or target section are invalid.

### `get_scale_factor(self) -> Union[float, bool]`

Defined at line 1400.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_scale_factor(self, value: float, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1419.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_sigma_factor(self) -> Union[float, bool]`

Defined at line 1440.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_sigma_factor(self, sigma: float, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1458.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_amplitude_scaling(self) -> bool`

Returns whether RMC_POT is set to fit an amplitude multiplier for the experimental curve. Uses the first experiment section’s `RENORM` key.

Compatibility alias: `get_renorm()`.

### `set_amplitude_scaling(self, value: bool, *, auto_write: Optional[bool]=None) -> bool`

Selects whether RMC_POT fits a multiplier for the entire experimental curve. Uses the first experiment section’s `RENORM` key.

Compatibility alias: `set_renorm()`.

### `get_constant_background(self) -> bool`

Reads the first `POLY-BACK-FLAGS` value of the first `[ EXP ]` section for fitting the additive constant background term.

### `set_constant_background(self, value: bool, *, auto_write: Optional[bool]=None) -> bool`

Updates the first `POLY-BACK-FLAGS` value of the first `[ EXP ]` section for fitting the additive constant background term.

### `get_linear_background(self) -> bool`

Reads the second `POLY-BACK-FLAGS` value of the first `[ EXP ]` section for fitting the additive linear background term.

### `set_linear_background(self, value: bool, *, auto_write: Optional[bool]=None) -> bool`

Updates the second `POLY-BACK-FLAGS` value of the first `[ EXP ]` section for fitting the additive linear background term.

### `get_quadratic_background(self) -> bool`

Reads the third `POLY-BACK-FLAGS` value of the first `[ EXP ]` section for fitting the additive quadratic background term.

### `set_quadratic_background(self, value: bool, *, auto_write: Optional[bool]=None) -> bool`

Updates the third `POLY-BACK-FLAGS` value of the first `[ EXP ]` section for fitting the additive quadratic background term.

### `get_angle_constraint_count(self) -> int`

Defined at line 1653.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_angle_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1661.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_coord_constraint_count(self) -> int`

Defined at line 1696.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_coord_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1704.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_avg_coord_constraint_count(self) -> int`

Defined at line 1739.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_avg_coord_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1747.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_potential_flag(self) -> int`

Defined at line 1784.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_potential_flag(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 1796.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_fnc_switch(self) -> int`

Defined at line 1834.

Returns 4 if `[ BPOT ]` is present. Otherwise returns 0–3 for `NONE`, `NORMAL`, `ADJUST`, and `MOVE_IN`. Reads the legacy `MOVE-IN` spelling as mode 3.

### `get_fnc_options(self) -> List[str]`

Defined at line 1866.

In mode 4, returns one item per `COMP-OPTION` value in `[ BPOT ]`. In other modes, returns the tokens following the mode in `FNC-TYPE`.

### `set_fnc_switch(self, value: Union[bool, int], *, opt: Optional[Union[str, Sequence[str]]]=None, keep_existing_opt: bool=True, auto_write: Optional[bool]=None) -> None`

Defined at line 1943.

Sets the FNC or topology mode. Mode 4 creates `[ BPOT ]` and sets `FNC-TYPE=NONE`. To switch from mode 4 to modes 1–3, first clear it with `set_fnc_switch(False)`. In mode 4, passing empty options preserves existing `COMP-OPTION` values. See the [mode and option comparison](../guide/constraints.md#fnc-dat-api).

### `validate_mode_configuration(self, *, check_input_files: bool=False) -> None`

Defined at line 2030.

Checks FNC, topology, and AENET settings for conflicts. With `check_input_files=True`, checks that the required matching `.fnc` or `.top` path exists.

### `get_fnc_distance_ranges(self, fnc_name: Optional[str]=None) -> Dict[int, Tuple[float, float]]`

Defined at line 2136.

Reads the distance-constraint `.fnc` header as a dictionary of one-based constraint type numbers to `(minimum, maximum)` in Å. The DAT mode does not affect which file is read.

### `set_fnc_distance_ranges(self, ranges: Dict[int, Tuple[float, float]], fnc_name: Optional[str]=None) -> None`

Defined at line 2199.

Updates the specified types in the existing `.fnc` header and saves it immediately, independently of DAT autosave. Atom pairs and their type assignments are preserved.

### `get_initial_bin_shift(self) -> int`

Defined at line 2279.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_initial_bin_shift(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2288.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_xmax_used(self) -> float`

Defined at line 2301.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_xmax_used(self, value: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2310.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_num_atoms_per_move(self) -> int`

Defined at line 2321.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_num_atoms_per_move(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 2330.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_history_buffer_size(self) -> int`

Defined at line 2361.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_history_buffer_size(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2370.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_display_update_interval(self) -> int`

Defined at line 2383.

Returns `HST-STEP-FACTOR`, the number of saves between history buffer updates. Returns 1 when the key is unset.

### `set_display_update_interval(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2392.

Sets `HST-STEP-FACTOR` as a multiple of the `SAVE-TIME` interval.

### `get_custom_move_flag(self) -> int`

Defined at line 2405.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_custom_move_flag(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 2415.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_load_histogram_flag(self) -> int`

Defined at line 2452.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_load_histogram_flag(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2461.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_max_atoms_per_cell(self) -> int`

Defined at line 2474.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_max_atoms_per_cell(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 2483.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_swap_settings(self) -> Tuple[float, int]`

Defined at line 2506.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_swap_settings(self, fraction: float, allow_flag: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2518.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_thread_count(self) -> int`

Defined at line 2549.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_thread_count(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2558.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_angle_constraints(self) -> List[Dict[str, Any]]`

Defined at line 2708.

Returns a dictionary for each `[ COS ]` section, including the central type, two neighbour ranges in Å, distribution settings, and sigma.

### `set_angle_constraint(self, central_type: int, neighbor1: Tuple[int, Union[int, float], Union[int, float]], neighbor2: Tuple[int, Union[int, float], Union[int, float]], *, distribution_type: str='GAUSSIAN', angle_degrees: Optional[Union[int, float]]=None, distribution_width: Optional[Union[int, float]]=None, dcosth: Optional[Union[int, float]]=None, sigma: Union[int, float], sigma_mode: str='normal', index: int=0, auto_write: Optional[bool]=None) -> int`

Defined at line 2830.

Sets or replaces a zero-based `[ COS ]` section. Use degrees for the target angle and the uniform half-width. For `GAUSSIAN` and `ABSENT`, specify the width in cosine space. For a distribution file, omit both angle and width. `dcosth` sets the bin width in cosine space.

### `remove_angle_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2969.

Refer to the implementation for detailed semantics, side effects, and return values.

### `clear_angle_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 2989.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_coord_constraints(self) -> List[Dict[str, Any]]`

Defined at line 3006.

Refer to the implementation for detailed semantics, side effects, and return values.

### `add_coord_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], subconstraints: Sequence[Tuple[int, Union[int, float], Union[int, float]]], *, sigma_mode: str='normal', write_cnc_detail: bool=False, auto_write: Optional[bool]=None) -> int`

Defined at line 3096.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_coord_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], subconstraints: Sequence[Tuple[int, Union[int, float], Union[int, float]]], *, index: int=0, sigma_mode: str='normal', write_cnc_detail: bool=False, auto_write: Optional[bool]=None) -> int`

Defined at line 3137.

Refer to the implementation for detailed semantics, side effects, and return values.

### `remove_coord_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3243.

Refer to the implementation for detailed semantics, side effects, and return values.

### `clear_coord_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3263.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_qn_constraints(self) -> List[Dict[str, Any]]`

Defined at line 3280.

Refer to the implementation for detailed semantics, side effects, and return values.

### `remove_qn_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3381.

Refer to the implementation for detailed semantics, side effects, and return values.

### `add_qn_constraint(self, central_type: int, first_neighbor_type: int, first_neighbor_minimum: Union[int, float], first_neighbor_maximum: Union[int, float], second_neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float], *, sigma_mode: str='normal', auto_write: Optional[bool]=None) -> int`

Defined at line 3401.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_qn_constraint(self, central_type: int, first_neighbor_type: int, first_neighbor_minimum: Union[int, float], first_neighbor_maximum: Union[int, float], second_neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float], *, index: int=0, sigma_mode: str='normal', auto_write: Optional[bool]=None) -> int`

Defined at line 3454.

Refer to the implementation for detailed semantics, side effects, and return values.

### `clear_qn_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3584.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_bvs_constraints(self) -> List[Dict[str, Any]]`

Defined at line 3599.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_bvs_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Optional[Union[int, float]], Optional[Union[int, float]], Optional[int]]], valence: Union[int, float], sigma: Union[int, float], *, central_charge: Optional[int]=None, sigma_mode: str='normal', index: int=0, auto_write: Optional[bool]=None) -> int`

Defined at line 3696.

Refer to the implementation for detailed semantics, side effects, and return values.

### `remove_bvs_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3839.

Refer to the implementation for detailed semantics, side effects, and return values.

### `clear_bvs_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3858.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_pair_potential_settings(self) -> Optional[Dict[str, Any]]`

Defined at line 3870.

Refer to the implementation for detailed semantics, side effects, and return values.

(tabulated-pair-potential)=
### `set_pair_potential(self, partials: Optional[Sequence[Tuple[int, str, Union[int, float, str], str]]]=None, *, tables: Optional[Mapping[Tuple[str, str], Sequence[Tuple[float, float]]]]=None, sigma: Optional[float]=None, energy_scale: Optional[float]=None, cutoff: Optional[Union[int, float]]=None, temperature: Union[int, float]=298.0, auto_write: Optional[bool]=None) -> None`

Defined at line 3945.

Registers existing tables through `partials` or writes computed tables through `tables` with explicit `sigma` and `energy_scale`. `auto_write` controls DAT saving. With `prefer_existing=True`, the saved settings and referenced files are checked and reused. [Tabulated potential setup](../potentials.md#shik-zeolite)

### `clear_pair_potential(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 4249.

Refer to the implementation for detailed semantics, side effects, and return values.

### `write_pair_potential_file(cls, filename: Union[str, Path], points: Sequence[Tuple[Union[int, float], Union[int, float]]], *, comment: str='') -> None`

Write equally spaced distances in Å and potential energies. The first line is the point count, the second is the comment, and subsequent lines are `r U(r)`. Supply the energies on the intended numerical scale. The values are written without conversion.

### `get_cos_constraints(self) -> List[Dict[str, Any]]`

Defined at line 4322.

Return angle (COS) constraints. This is an alias of `get_angle_constraints()` and returns the same list of constraint dictionaries.

### `set_cos_constraint(self, *args: Any, **kwargs: Any) -> int`

Defined at line 4329.

Add or update a COS angle constraint. This is an alias of `set_angle_constraint()`; positional and keyword arguments are forwarded unchanged, and the integer result is returned.

### `get_snc_constraints(self) -> List[Dict[str, Any]]`

Defined at line 4344.

Return SNC (Qn) constraints using `get_qn_constraints()`. This alias preserves the underlying list-of-dictionaries representation.

### `set_snc_constraint(self, *args: Any, **kwargs: Any) -> int`

Defined at line 4351.

Set an SNC (Qn) constraint by forwarding all arguments to `set_qn_constraint()`. The return value is the integer returned by the underlying method.

### `get_lj_potential(self) -> Optional[Dict[str, Any]]`

Defined at line 4366.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_lj_potential(self, ngr_types: int, lj_sigma: Sequence[Union[int, float]], lj_epsilon: Sequence[Union[int, float]], *, cutoff_vdw: Union[int, float]=1.0, cutoff_coul: Optional[Union[int, float]]=None, vdw_sigma: Union[int, float, str]=1.0, coul_sigma: Optional[Union[int, float, str]]=None, lj_power: int=12, scale_14_vdw: Union[int, float]=1.0, scale_14_coul: Optional[Union[int, float]]=None, chi_lowlimit_ratio: Optional[Union[int, float]]=None, sigma_mixing: str="geometric", overall_sigma: Optional[Union[int, float, str]]=None, auto_write: Optional[bool]=None) -> None`

Defined at line 4385.

Refer to the implementation for detailed semantics, side effects, and return values.

`sigma_mixing="arithmetic"` writes `LJ-SIG-AMEAN` and uses geometric epsilon mixing. The default `"geometric"` writes `LJ-SIG-GMEAN`. `overall_sigma` writes `SIGMA-OVERALLPOT`, a shared weight for the bonded and nonbonded terms. Use either the shared weight or individual van der Waals and Coulomb weights.

`set_lj_potential()` writes input that mixes the LJ distance and well-depth parameters by atom type. RMC_POT also reads explicit pair coefficients through `LJ-C6-EACH` and `LJ-CPOW-EACH`. Those keys are outside this method's argument list.

### `get_custom_move(self) -> Optional[Dict[str, Any]]`

Defined at line 4482.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_custom_move(self, nmoved_atoms: int, custom_lines: Sequence[Union[str, int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 4497.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_local_invariance(self) -> Optional[Dict[str, Any]]`

Defined at line 4529.

Returns a dictionary with the mode, radial bin width, interval entries, and final boundary. Each interval entry is a DAT key and its unparsed value. Returns `None` when absent.

### `set_local_invariance(self, mode: str, intervals: Sequence[Tuple[Union[int, float], Union[int, float, str], str]], *, r_spacing: Optional[Union[int, float]]=None, end: Optional[Union[int, float]]=None, auto_write: Optional[bool]=None) -> None`

Defined at line 4556.

Replaces `[ LOCINV ]`. Use one interval with reduced-distance boundaries for `BIN-BASED`, or neighbour fractions for `DISTANCE-BASED`. Running with these settings requires an `_LOCAL_INV` build.

### `get_non_periodic(self) -> Optional[Tuple[float, bool]]`

Defined at line 4610.

Returns `(sample_radius_in_Å, recentre)` from `[ NOPER ]`, or `None` if the section is missing.

### `set_non_periodic(self, sample_radius: Union[int, float], *, recentre: bool=False, auto_write: Optional[bool]=None) -> None`

Defined at line 4628.

Replaces `[ NOPER ]` with the sphere radius in Å and recentering flag. Running with these settings requires an `_NO_PERIODIC` build. Use `RmcPotDat.set_sphere_radius()` to set the associated number density.

### `get_vibrational_amplitudes(self) -> List[float]`

Defined at line 4660.

Returns the Gaussian widths in Å in atom type order, or an empty list when unset.

### `set_vibrational_amplitudes(self, sigma_values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 4678.

Replaces `[ VIBRAMP ]` with the Gaussian widths in Å in atom type order. Running with these settings requires an `_VIBR_AMP` build.

### `get_common_neighbor_constraints(self) -> List[Dict[str, Any]]`

Defined at line 4704.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_common_neighbor_constraint(self, index: int, primary_type1: int, primary_type2: int, primary_minimum: Union[int, float], primary_maximum: Union[int, float], secondary: Sequence[Tuple[int, Union[int, float], Union[int, float], Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float, str], *, sigma_mode: str='normal', auto_write: Optional[bool]=None) -> None`

Defined at line 4719.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_ann_potential_settings(self) -> Optional[Dict[str, Any]]`

Defined at line 4783.

Refer to the implementation for detailed semantics, side effects, and return values.

### `set_ann_potential(self, *args: Any, **kwargs: Any) -> None`

Defined at line 4790.

Refer to the implementation for detailed semantics, side effects, and return values.

### `get_aenet_settings(self) -> Optional[Dict[str, Any]]`

Defined at line 4814.

Read the `[ AENET ]` section. Return `None` if the section is absent, otherwise a dictionary containing the atom-type potential files, sigma mode, cutoff, atomic-energy output option, and evaluation interval. Each `IND_ANN-FILE_TYPE-NAME` entry contains `atom_type filename [type_name]`. The section must occur only once and must specify exactly one of `SIGMA`, `SIGMA-MASTER`, or `SIGMA-SCALABLE`; malformed or missing mandatory entries raise `ValueError`.

### `set_aenet_potential(self, potentials: Sequence[Tuple[int, str, Optional[str]]], sigma: Union[int, float], *, sigma_mode: str='normal', cutoff: Optional[Union[int, float]]=None, write_atomic_energy: bool=False, aenet_step: int=5, auto_write: Optional[bool]=None) -> None`

Defined at line 4900.

Create or replace the `[ AENET ]` section for the supplied `(atom_type, filename, type_name)` tuples. `type_name=None` omits the explicit type name, allowing RMC_POT to derive it from `[ GENERAL ]` / `CHEMICAL-SYMBOLS`. `sigma_mode` selects `normal`, `master`, or `scalable`; `cutoff=None` uses the cutoff stored in the potential file. `write_atomic_energy` enables per-atom energy output to `*.en`, and `aenet_step` sets the evaluation interval (default 5). The method validates section compatibility, requires at least one potential, positive sigma and cutoff values, and `aenet_step >= 1`; invalid settings raise `ValueError`. `auto_write` controls whether the edited DAT is saved immediately.

### `add_aenet_potential_file(self, atom_type: int, filename: str, type_name: Optional[str]=None, *, auto_write: Optional[bool]=None) -> None`

Defined at line 5007.

Append one atom-type potential-file entry to an existing `[ AENET ]` section. Atom-type indices are 1-based and must be unique. `type_name=None` omits the optional type-name field. Raises `ValueError` if AENET is not configured, the type already exists, or the filename is invalid. `auto_write` controls saving.

### `remove_aenet_potential_file(self, atom_type: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 5069.

Remove the potential-file entry for the specified 1-based atom type. Raises `ValueError` if `[ AENET ]` is absent, the type does not exist, or removal would leave the mandatory potential-file list empty. `auto_write` controls saving.

### `clear_aenet_potential(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 5125.

Remove the complete `[ AENET ]` section and its ANN-potential settings. `auto_write` controls whether the change is saved immediately.

## `main() -> None`

Defined at line 5139.

Refer to the implementation for detailed semantics, side effects, and return values.
