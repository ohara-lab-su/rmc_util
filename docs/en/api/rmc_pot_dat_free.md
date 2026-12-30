# `rmc_util.rmc_pot_dat_free`

Free-format DAT input handling.

Source: `src/rmc_util/rmc_pot_dat_free.py`. Source line numbers refer to `v0.3.0`.

This module provides section- and keyword-based access to free-format RMC_POT DAT files.

## Class `RmcPotDatFree`

`RmcPotDatFree` reads and writes free-format RMC_POT `*.dat` files using `[ SECTION ]` and `KEY = VALUE` entries. Use the dedicated getters and setters to edit calculation settings.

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

Defined at line 193.

Loads an existing free-format DAT, preserving its format marker. If the file is absent, applies the Config defaults to an in-memory template. With `auto_write=True`, initialization saves the DAT. With `False`, call `write()` to save it. `prefer_existing` controls whether registering a tabulated pair potential checks saved settings and reference files.

When adding a new COS, COORD, SNC, BVS, or CONC constraint, use the next consecutive index. Existing constraints can be updated by index. To change the element order after registering a tabulated potential, call `clear_pair_potential()` and register the tables again using the new type order.

### `create_dat_file(self, basename: str)`

Create a free-format DAT file with initial settings in `[ GENERAL ]`. The argument is the basename without `.dat`. Returns `True` when a new file is created and `False` when the file already exists; existing files are not overwritten. The initial configuration uses `FNC-TYPE = NONE` and does not create a `[ BPOT ]` section.

### `load(self)`

Read the DAT file selected by `cfg_name`. Returns `True` when the file is loaded and `False` when it does not exist. Raises `ValueError` for an empty file, invalid format marker, or a key/value entry outside a section. Repeated keys are retained as ordered lists, and continuation lines are joined to the preceding value. Physical blocks retain their indices. A dedicated getter for a single-instance tag reads split blocks as one logical section. Each experiment or constraint tag remains a separate entry. Reading stops at `[ END ]`, when present.

### `write(self, out_name: Optional[str]=None)`

Write the current free-format data to `<out_name>.dat`, or to the current `cfg_name` when omitted. The editor reloads the file it wrote. Saving to an alternate basename keeps the existing default destination.

### `initialize_qn_constraints(self, *, auto_write: Optional[bool]=None)`

Compatibility method for older Qn/SNC initialization code. Delegates removal to `clear_qn_constraints()`; new code can call that method directly.

### `set_cfg_name(self, cfg_name: str)`

Use the new base name without `.dat` for subsequent reads and writes.
The edited data and the initial `Config` settings stay unchanged.

### `set_element_info(self, element_info: Sequence[str], *, auto_write: Optional[bool]=None) -> None`

Defined at line 829.

Write `CHEMICAL-SYMBOLS` in CFG atom-type order. Changing the order changes how
numbered atom types are interpreted.

### `get_comment(self) -> str`

Defined at line 964.

Return the sample title (`TITLE`). If unset, return an empty string.

### `set_comment(self, comment: str, *, auto_write: Optional[bool]=None) -> None`

Defined at line 972.

Write the sample title to `TITLE`.

### `get_density(self) -> Union[float, bool]`

Defined at line 989.

Returns the number density in Å⁻³, or `False` if the value is missing or is not numeric.

### `set_density(self, rho: Union[int, float], *, auto_write: Optional[bool]=None) -> None`

Defined at line 1007.

Sets the number density in Å⁻³ and removes competing `HALFBOX` entries and duplicate `NDENS` keys from later `[ GENERAL ]` sections.

### `get_cutoffs(self) -> List[Union[int, float, str]]`

Defined at line 1032.

Returns the minimum allowed distances for atom type pairs in DAT order. Numeric values are returned as numbers and tokens such as `MIN` as strings.

### `set_cutoffs(self, values: Union[str, Sequence[Union[int, float]]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 1055.

Write minimum distances in pair order to `CUT-OFF`. From RMC_POT 2.3, `MIN` or
`MIN-ALL` derives distances from the initial configuration.

### `get_maximum_moves(self) -> List[float]`

Defined at line 1079.

Returns the maximum move distances in Å as a list in atom-type order.

`get_max_moves()` is a deprecated alias for `get_maximum_moves()`.

### `set_maximum_moves(self, values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 1104.

Write `MAX-MOVES` in Å, one maximum displacement per type in CFG order.

### `get_r_spacing(self) -> float`

Defined at line 1120.

Return the radial histogram bin width in Å (`R-SPACING`). If unset, return 0.0.

### `set_r_spacing(self, dr: Union[int, float], *, auto_write: Optional[bool]=None) -> None`

Defined at line 1132.

Set the radial histogram bin width in Å (`R-SPACING`).

### `get_moveout_option(self) -> bool`

Defined at line 1145.

Return the option that promotes moves separating pairs closer than the minimum
distance (`MOVEOUT`). If unset, return False.

### `set_moveout_option(self, use_moveout: bool, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1157.

Set the option that promotes moves separating pairs closer than the minimum
distance (`MOVEOUT`).

### `get_num_config_to_collect(self) -> int`

Defined at line 1170.

Return the number of configurations to collect (`COLL-NUMBER`). If unset, return
0.

### `set_num_config_to_collect(self, num_config: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1179.

Set the number of configurations to collect (`COLL-NUMBER`).

### `get_print_interval(self) -> int`

Defined at line 1214.

Return the progress reporting interval in steps (`PRINT-STEP`).

### `set_print_interval(self, interval_step: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1223.

Set the progress reporting interval in steps (`PRINT-STEP`).

### `get_time_and_save(self) -> Tuple[float, int]`

Defined at line 1236.

Return `RUN-TIME` and `SAVE-TIME` in minutes. In the absence of `RUN-TIME`,
the first value is the negative of the `LAST-GEN` candidate count, or zero if
both are missing. The interval is converted to an integer. Both `SAVE-TIME = 0.5`
and a missing interval give a second value of `0`.

### `set_time_and_save(self, time_limit_min: float, save_interval_step: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 1250.

A nonnegative first argument sets `RUN-TIME` in minutes. A negative one sets
`LAST-GEN` to its absolute value rounded to the nearest integer, with halves
rounded up. The other stopping condition and `LAST-ACC` are removed.
`save_interval_step` sets `SAVE-TIME` in minutes. To change only the time limit
and leave the interval untouched, use `set_run_time()`.

### `get_data_flags(self) -> Tuple[int, int, int, int]`

Defined at line 1302.

Return the dataset counts in the order g(r), neutron S(Q), X-ray F(Q), EXAFS χ(k).

### `set_data_flags(self, flags: Sequence[int], *, partial_coeffs: Optional[Sequence[float]]=None, auto_write: Optional[bool]=None) -> bool`

Defined at line 1310.

Keep one `[ EXP ]` per enabled type. Reuse the first matching record or create one
with only `TYPE`. Disabled types and duplicates are removed. Fill in new records
before running. Use `partial_coeffs` only with `[0, 1, 0, 0]` (one neutron dataset).
Other flag combinations with coefficients return `False` without changing the sections.

To retain multiple datasets of the same type, skip this method and address
existing `[ EXP ]` sections by `exp_index`. EXAFS has no constant subtraction
or linear or quadratic background. The corresponding setters warn and
return `False` without changing the input.

### `get_exp_filename(self, *, exp_index: int=0)`

Defined at line 1490.

Returns the filename from the selected zero-based `[ EXP ]` section, or `False` when the filename is absent or empty.

### `set_exp_filename(self, path: Union[str, Path], *, exp_index: int=0, auto_write: Optional[bool]=None)`

Defined at line 1522.

Updates `DATAFILE` in the selected zero-based `[ EXP ]` section. Returns `False` for a missing or empty section.

### `get_exp_range(self, *, exp_index: int=0) -> Union[Tuple[int, int], bool]`

Defined at line 1592.

Returns the one-based inclusive `(start, end)` point numbers from the selected `[ EXP ]` section, or `False` if `POINT-RANGE` is absent or invalid.

### `set_exp_range(self, start: int, end: int, *, exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Defined at line 1621.

Set inclusive one-based points for the selected section. This replaces
experimental-axis limits with `POINT-RANGE` and preserves EXAFS radial
`R-RANGE` and `R-POINT-RANGE`.

### `get_scale_factor(self, *, exp_index: int=0) -> Union[float, bool]`

Defined at line 1813.

Return the constant subtracted from the selected experimental dataset
(`CONST-SUBTRACT`).

### `set_scale_factor(self, value: float, *, exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Defined at line 1834.

Set the constant subtracted from the selected experimental dataset
(`CONST-SUBTRACT`).

### `get_sigma_factor(self, *, exp_index: int=0) -> Union[float, bool]`

Defined at line 1863.

Read `SIGMA`, `SIGMA-MASTER` or `SIGMA-SCALABLE` from the selected experiment.
The getter uses the first number of the last entry of the last populated matching
key in iteration order. A missing value or a failed numeric conversion returns `False`.

### `set_sigma_factor(self, sigma: float, *, sigma_mode: str='normal', exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Defined at line 1914.

Set the weight parameter for the selected experiment. `sigma_mode` selects
`SIGMA` (`"normal"`), `SIGMA-MASTER` (`"master"`) or `SIGMA-SCALABLE`
(`"scalable"`). The other two keys are removed. A missing or empty selected
section returns `False`.

### `get_amplitude_scaling(self, *, exp_index: int=0) -> bool`

Returns whether RMC_POT is set to fit an amplitude multiplier for the experimental curve. Uses the selected experiment section’s `RENORM` key.

Compatibility alias: `get_renorm()`.

### `set_amplitude_scaling(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Selects whether RMC_POT fits a multiplier for the entire experimental curve. Uses the selected experiment section’s `RENORM` key.

Compatibility alias: `set_renorm()`.

### `get_constant_background(self, *, exp_index: int=0) -> bool`

Reads the first `POLY-BACK-FLAGS` value of the selected `[ EXP ]` section for fitting the additive constant background term.

### `set_constant_background(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Updates the first `POLY-BACK-FLAGS` value of the selected `[ EXP ]` section for fitting the additive constant background term.

### `get_linear_background(self, *, exp_index: int=0) -> bool`

Reads the second `POLY-BACK-FLAGS` value of the selected `[ EXP ]` section for fitting the additive linear background term.

### `set_linear_background(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Updates the second `POLY-BACK-FLAGS` value of the selected `[ EXP ]` section for fitting the additive linear background term.

### `get_quadratic_background(self, *, exp_index: int=0) -> bool`

Reads the third `POLY-BACK-FLAGS` value of the selected `[ EXP ]` section for fitting the additive quadratic background term.

### `set_quadratic_background(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None) -> bool`

Updates the third `POLY-BACK-FLAGS` value of the selected `[ EXP ]` section for fitting the additive quadratic background term.

### `get_angle_constraint_count(self) -> int`

Defined at line 2148.

Return the number of bond-angle distribution constraints (`COS`).

### `set_angle_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 2166.

Zero removes all `[ COS ]` sections and returns `True`. A positive value only
checks the existing count and returns whether it matches. Negative counts raise
`ValueError`.

### `get_coord_constraint_count(self) -> int`

Defined at line 2199.

Return the number of coordination constraints (`COORD`).

### `set_coord_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 2207.

Zero removes all `[ COORD ]` sections and returns `True`. A positive value only
checks the existing count and returns whether it matches. Negative counts raise
`ValueError`.

### `get_avg_coord_constraint_count(self) -> int`

Defined at line 2240.

Return the number of average coordination constraints (`AVCOORD`).

### `set_avg_coord_constraint_count(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 2248.

Zero removes all `[ AVCOORD ]` sections and returns `True`. A positive value only
checks the existing count and returns whether it matches. Negative counts raise
`ValueError`.

### `get_potential_flag(self) -> int`

Defined at line 2283.

Return 1 if any of `NBPOT`, `BPOT`, `AENET` or `TABPOT` is present, otherwise 0.

### `set_potential_flag(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 2295.

Zero removes `NBPOT`, `BPOT`, `AENET` and `TABPOT`. A positive value checks for
existing settings without creating them. Return `True` after removal or a
successful check and `False` if no matching settings exist. Negative flags raise
`ValueError`.

### `get_fnc_switch(self) -> int`

Defined at line 2329.

Returns 4 if `[ BPOT ]` is present. Otherwise returns 0–3 for `NONE`, `NORMAL`, `ADJUST`, and `MOVE_IN`. Reads the legacy `MOVE-IN` spelling as mode 3.

### `get_fnc_options(self) -> List[str]`

Defined at line 2361.

In mode 4, returns one item per `COMP-OPTION` value in `[ BPOT ]`. In other modes, returns the tokens following the mode in `FNC-TYPE`.

### `set_fnc_switch(self, value: Union[bool, int], *, opt: Optional[Union[str, Sequence[str]]]=None, keep_existing_opt: bool=True, auto_write: Optional[bool]=None) -> None`

Defined at line 2438.

Sets the FNC or topology mode. Mode 4 creates `[ BPOT ]` and sets `FNC-TYPE=NONE`. To switch from mode 4 to modes 1–3, first clear it with `set_fnc_switch(False)`. In mode 4, passing empty options preserves existing `COMP-OPTION` values. See the [mode and option comparison](../guide/constraints.md#fnc-dat-api).

### `validate_mode_configuration(self, *, check_input_files: bool=False) -> None`

Defined at line 2884.

Checks FNC, topology, and AENET settings for conflicts. With `check_input_files=True`, checks that the required matching `.fnc` or `.top` path exists.

### `get_fnc_distance_ranges(self, fnc_name: Optional[str]=None) -> Dict[int, Tuple[float, float]]`

Defined at line 2999.

Reads the distance-constraint `.fnc` header as a dictionary of one-based constraint type numbers to `(minimum, maximum)` in Å. The DAT mode does not affect which file is read.

### `set_fnc_distance_ranges(self, ranges: Dict[int, Tuple[float, float]], fnc_name: Optional[str]=None) -> None`

Defined at line 3066.

Updates the specified types in the existing `.fnc` header and saves it immediately, independently of DAT autosave. Atom pairs and their type assignments are preserved.

### `get_initial_bin_shift(self) -> int`

Defined at line 3150.

Return the initial histogram bin shift. Zero leaves the origin unchanged
(`BIN-SHIFT`).

### `set_initial_bin_shift(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3159.

Set the initial histogram bin shift. Zero leaves the origin unchanged
(`BIN-SHIFT`).

### `get_xmax_used(self) -> float`

Defined at line 3172.

Return the scale factor for the maximum histogram distance (`XMAX-FACTOR`).

### `set_xmax_used(self, value: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3181.

Set the scale factor for the maximum histogram distance (`XMAX-FACTOR`).

### `get_num_atoms_per_move(self) -> int`

Defined at line 3192.

Return the number of atoms displaced in one trial (`CUSTMOVE`).

### `set_num_atoms_per_move(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 3201.

Use at least one atom per trial. For one atom with an absent or empty
`[ CUSTMOVE ]`, the editor remembers the count without adding a section.

### `get_history_buffer_size(self) -> int`

Defined at line 3232.

Return the number of history entries held in the buffer (`HST-BUFFSIZE`).
The reader falls back to the older `HST_BUFFSIZE` spelling, then to zero.
The setter removes the old spelling before writing the new value.

### `set_history_buffer_size(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3242.

Set the number of history entries held in the buffer (`HST-BUFFSIZE`).

### `get_display_update_interval(self) -> int`

Defined at line 3256.

Returns `HST-STEP-FACTOR`, the number of saves between history buffer updates. Returns 1 when the key is unset.

### `set_display_update_interval(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3265.

Sets `HST-STEP-FACTOR` as a multiple of the `SAVE-TIME` interval.

### `get_custom_move_flag(self) -> int`

Defined at line 3278.

Return 1 if `[ CUSTMOVE ]` exists and 0 otherwise.

### `set_custom_move_flag(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 3288.

Zero removes `[ CUSTMOVE ]`. Enabling it again creates the missing section
with the count retained by this DAT editor, defaulting to one.

### `get_load_histogram_flag(self) -> int`

Defined at line 3322.

Return the flag for reloading a saved histogram (`RELOAD`). If unset, return 0.

### `set_load_histogram_flag(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3331.

Set the flag for reloading a saved histogram (`RELOAD`).

### `get_max_atoms_per_cell(self) -> int`

Defined at line 3344.

Return the maximum atom count per grid cell (`ATOMS-IN-GRIDCELL`). If unset,
return 5.

### `set_max_atoms_per_cell(self, value: int, *, auto_write: Optional[bool]=None) -> bool`

Defined at line 3353.

Set the maximum atom count per grid cell (`ATOMS-IN-GRIDCELL`).

### `get_swap_settings(self) -> Tuple[float, int]`

Defined at line 3376.

Return the trial fraction and enable flag. An absent or empty `[ SWAP ]` gives
`(0.0, 0)`.

### `set_swap_settings(self, fraction: float, allow_flag: int, *, pairs: Optional[Sequence[Tuple[int, int]]]=None, auto_write: Optional[bool]=None) -> None`

Defined at line 3388.

Set the fraction of exchange trials from 0 to 1. Omit `pairs` for all type pairs
or use, for example, `pairs=[(1, 2)]` for types 1 and 2 only.
Either `fraction=0` or `allow_flag=0` removes all `[ SWAP ]` sections.

### `get_thread_count(self) -> int`

Defined at line 3434.

Return the thread count for the calculation (`THREADS`). If unset, return 1.

### `set_thread_count(self, value: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3443.

Set the thread count for the calculation (`THREADS`).

### `get_angle_constraints(self) -> List[Dict[str, Any]]`

Defined at line 3593.

Returns a dictionary for each `[ COS ]` section, including the central type, two neighbour ranges in Å, distribution settings, and sigma.

### `set_angle_constraint(self, central_type: int, neighbor1: Tuple[int, Union[int, float], Union[int, float]], neighbor2: Tuple[int, Union[int, float], Union[int, float]], *, distribution_type: Optional[str]='GAUSSIAN', angle_degrees: Optional[Union[int, float]]=None, distribution_width: Optional[Union[int, float]]=None, dcosth: Optional[Union[int, float]]=None, sigma: Union[int, float], sigma_mode: str='normal', index: int=0, auto_write: Optional[bool]=None) -> int`

Defined at line 3715.

Sets or replaces a zero-based `[ COS ]` section. Use degrees for the target angle and the uniform half-width. For `GAUSSIAN` and `ABSENT`, specify the width in cosine space. For a distribution file, omit both angle and width. `dcosth` sets the bin width in cosine space.
With `distribution_type=None`, the editor validates the arguments as Gaussian
and omits `DISTRIB-TYPE`.

### `remove_angle_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3858.

Remove the zero-based `[ COS ]` section at `index`. Later sections move up one
position.

### `clear_angle_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 3878.

Remove every `[ COS ]` constraint from the DAT.

### `get_coord_constraints(self) -> List[Dict[str, Any]]`

Defined at line 3893.

Return `[ COORD ]` records as dictionaries in file order, including the central
type, neighbour ranges and subconstraints.

### `add_coord_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], subconstraints: Sequence[Tuple[int, Union[int, float], Union[int, float]]], *, sigma_mode: str='normal', write_cnc_detail: Optional[bool]=None, auto_write: Optional[bool]=None) -> int`

Defined at line 3983.

Append a `[ COORD ]` constraint and return its index. Earlier constraints keep
their indices. For both addition and replacement, `write_cnc_detail=None`
omits `WRITE-CNC-DETAIL`. Explicit `True` and `False` write 1 and 0.

### `set_coord_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], subconstraints: Sequence[Tuple[int, Union[int, float], Union[int, float]]], *, index: int=0, sigma_mode: str='normal', write_cnc_detail: Optional[bool]=None, auto_write: Optional[bool]=None) -> int`

Defined at line 4024.

Replace the zero-based `[ COORD ]` record or append at the next consecutive index.
Return the index used. Neighbour types and distance bounds define which atoms
contribute to the coordination count.

Use `add_average_coord_constraint()` for a mean coordination number across
the selected neighbours. A mean alone does not specify the fraction of centres
with each coordination number. See [Coordination constraints](../guide/constraints.md).

### `remove_coord_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 4173.

Remove the zero-based `[ COORD ]` section at `index`. Later sections move up one
position.

### `clear_coord_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 4193.

Remove every `[ COORD ]` constraint from the DAT.

### `get_qn_constraints(self) -> List[Dict[str, Any]]`

Defined at line 4208.

Return the second-neighbour constraints in `[ SNC ]` order, including the central
type, first and second neighbours and their distance conditions.
Each dictionary contains `central_type`, `first_neighbor_type`,
`first_neighbor_range` (Å), `second_neighbors`, `coordination_number`,
`fraction`, `sigma` and `sigma_mode`. Each second neighbour has an
`atom_type` and a distance interval from `minimum` to `maximum` in Å.

### `remove_qn_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 4309.

Remove the zero-based `[ SNC ]` section at `index`. Later sections move up one
position.

### `add_qn_constraint(self, central_type: int, first_neighbor_type: int, first_neighbor_minimum: Union[int, float], first_neighbor_maximum: Union[int, float], second_neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float], *, sigma_mode: str='normal', auto_write: Optional[bool]=None) -> int`

Defined at line 4329.

Append a `[ SNC ]` constraint and return its index. Earlier constraints keep their
indices.

### `set_qn_constraint(self, central_type: int, first_neighbor_type: int, first_neighbor_minimum: Union[int, float], first_neighbor_maximum: Union[int, float], second_neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float], *, index: int=0, sigma_mode: str='normal', auto_write: Optional[bool]=None) -> int`

Defined at line 4382.

Set the target fraction of central atoms with the specified number of first
neighbours that each have a qualifying second neighbour. Replace the indexed `[
SNC ]` record or append at the next index. Return its index.

### `clear_qn_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 4513.

Remove every `[ SNC ]` constraint from the DAT.

### `get_bvs_constraints(self) -> List[Dict[str, Any]]`

Defined at line 4528.

Return bond-valence sum constraints in `[ BVS ]` order. Each dictionary describes
the central type and charge, neighbours and constraint settings.

### `set_bvs_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Optional[Union[int, float]], Optional[Union[int, float]], Optional[int]]], valence: Union[int, float], sigma: Union[int, float], *, central_charge: Optional[int]=None, sigma_mode: str='normal', index: int=0, auto_write: Optional[bool]=None) -> int`

Defined at line 4628.

Set the bond-valence sum constraint for the central type and return its section
index. RMC_POT 2023.1 requires `_ADVANCED_GEOM_CONST` support.

### `remove_bvs_constraint(self, index: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 4774.

Remove the zero-based `[ BVS ]` section at `index`. Later sections move up one
position.

### `clear_bvs_constraints(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 4793.

Remove every `[ BVS ]` constraint from the DAT.

### `get_pair_potential_settings(self) -> Optional[Dict[str, Any]]`

Defined at line 4805.

Return `type`, `cutoff`, `temperature` and `partials` for a tabulated `[ NBPOT ]`.
Each partial records a one-based `partial_index`, `filename`, numeric `sigma`,
original `sigma_token`, `sigma_prefix` and `sigma_mode`. Return `None` if absent. Invalid table references raise `ValueError`.

### `set_tabulated_shik_potential(self, *, atom_counts: Mapping[str, int], sigma: float, energy_scale: float = 1.0, auto_write: Optional[bool] = None) -> None`

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

Generate SHIK tables from the Na, Si, Al, and O counts in the CFG and
register them under `[ NBPOT ] / NB-TYPE = TABULATED`. Energies are
computed in eV and multiplied by `energy_scale` when written. All pairs
use the supplied `sigma`. On an existing free DAT, this removes the
LAMMPS SHIK keys.

### `set_lammps_shik_potential(self, enabled: bool = True, *, force_field: Optional[Union[str, Path]] = None, sigma: Optional[float] = None, replace_tabulated: bool = False, auto_write: Optional[bool] = None) -> None`

Enable or disable LAMMPS SHIK in a free DAT. When enabling, omitted
`force_field` and `sigma` use saved values. Use `replace_tabulated=True`
to remove existing TABULATED references when switching.
Use `set_lammps_shik_debug()` to enable trial diagnostics.
{ref}`Force-field file and switching <lammps-shik>`

(tabulated-pair-potential)=
### `set_pair_potential(self, partials: Optional[Sequence[Tuple[int, str, Union[int, float, str], str]]]=None, *, tables: Optional[Mapping[Tuple[str, str], Sequence[Tuple[float, float]]]]=None, sigma: Optional[float]=None, energy_scale: Optional[float]=None, cutoff: Optional[Union[int, float]]=None, temperature: Union[int, float]=298.0, auto_write: Optional[bool]=None) -> None`

Defined at line 4927.

Register arbitrary element-pair and distance-dependent energies under
`[ NBPOT ]`. Use `partials` for existing files, or `tables` with explicit
`sigma` and `energy_scale` to write computed values. For newly registered
references, `sigma_mode` supplies the weight prefix when omitted.
`auto_write` controls DAT saving. With `prefer_existing=True` on an
existing DAT, the editor checks and reuses the saved settings and files.
{ref}`External pair tables <external-pair-tables>`

### `clear_pair_potential(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 5208.

Remove the tabulated nonbonded potential settings. The referenced table files
remain on disk. An absent section requires no change.

### `write_pair_potential_file(cls, filename: Union[str, Path], points: Sequence[Tuple[Union[int, float], Union[int, float]]], *, comment: str='') -> None`

Write equally spaced distances in Å and potential energies. The first line is the point count, the second is the comment, and subsequent lines are `r U(r)`. Supply the energies on the intended numerical scale. The values are written without conversion.

### `get_cos_constraints(self) -> List[Dict[str, Any]]`

Defined at line 5270.

Return angle (COS) constraints. This is an alias of `get_angle_constraints()` and returns the same list of constraint dictionaries.

### `set_cos_constraint(self, *args: Any, **kwargs: Any) -> int`

Defined at line 5277.

Add or update a COS angle constraint. This is an alias of `set_angle_constraint()`; positional and keyword arguments are forwarded unchanged, and the integer result is returned.

### `get_snc_constraints(self) -> List[Dict[str, Any]]`

Defined at line 5292.

Return SNC (Qn) constraints using `get_qn_constraints()`. This alias preserves the underlying list-of-dictionaries representation.

### `set_snc_constraint(self, *args: Any, **kwargs: Any) -> int`

Defined at line 5299.

Set an SNC (Qn) constraint by forwarding all arguments to `set_qn_constraint()`. The return value is the integer returned by the underlying method.

### `get_lj_potential(self) -> Optional[Dict[str, Any]]`

Defined at line 5314.

Return a dictionary mapping each `[ NBPOT ]` key to a list of strings. Return
`None` when the section is absent or `NB-TYPE` differs from `LJ`.

### `set_lj_potential(self, ngr_types: int, lj_sigma: Sequence[Union[int, float]], lj_epsilon: Sequence[Union[int, float]], *, cutoff_vdw: Union[int, float]=1.0, cutoff_coul: Optional[Union[int, float]]=None, vdw_sigma: Union[int, float, str]=1.0, coul_sigma: Optional[Union[int, float, str]]=None, lj_power: int=12, scale_14_vdw: Union[int, float]=1.0, scale_14_coul: Optional[Union[int, float]]=None, chi_lowlimit_ratio: Optional[Union[int, float]]=None, sigma_mixing: str='geometric', overall_sigma: Optional[Union[int, float, str]]=None, use_coulomb: bool=True, write_defaults: bool=True, auto_write: Optional[bool]=None) -> None`

Defined at line 5333.

Replace the existing `[ NBPOT ]` section with `NB-TYPE = LJ` and the supplied
Lennard-Jones and Coulomb parameters.

`sigma_mixing="arithmetic"` writes `LJ-SIG-AMEAN` and uses geometric epsilon mixing. The default `"geometric"` writes `LJ-SIG-GMEAN`. `overall_sigma` writes `SIGMA-OVERALLPOT`, a shared weight for the bonded and nonbonded terms. Use either the shared weight or individual van der Waals and Coulomb weights.

`use_coulomb=False` omits `COUL-SIGMA` and requires both `coul_sigma` and
`overall_sigma` to be `None`. `write_defaults=False` omits optional entries
that match the program defaults.

`set_lj_potential()` writes input that mixes the LJ distance and well-depth parameters by atom type. RMC_POT also reads explicit pair coefficients through `LJ-C6-EACH` and `LJ-CPOW-EACH`. Those keys are outside this method's argument list.

### `get_custom_move(self) -> Optional[Dict[str, Any]]`

Defined at line 5472.

Read the number of atoms per trial and the `CUSTOM-LINE` entries as `nmoved_atoms`
and `custom_lines`.

### `set_custom_move(self, nmoved_atoms: int, custom_lines: Sequence[Union[str, int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 5487.

Replace `[ CUSTMOVE ]`. Set `nmoved_atoms` to at least one and supply the
parameter lines expected by the custom move implementation.

### `get_local_invariance(self) -> Optional[Dict[str, Any]]`

Defined at line 5521.

Returns a dictionary with the mode, radial bin width, interval entries, and final boundary. Each interval entry is a DAT key and its unparsed value. Returns `None` when absent.

### `set_local_invariance(self, mode: Optional[str], intervals: Sequence[Tuple[Union[int, float], Union[int, float, str], str]], *, r_spacing: Optional[Union[int, float]]=None, end: Optional[Union[int, float]]=None, auto_write: Optional[bool]=None) -> None`

Defined at line 5548.

Replaces `[ LOCINV ]`. Use one interval with reduced-distance boundaries for `BIN-BASED`, or neighbour fractions for `DISTANCE-BASED`. Running with these settings requires an `_LOCAL_INV` build.
Passing `mode=None` omits `LOC-MODE` and uses the distance-based interpretation.

### `get_non_periodic(self) -> Optional[Tuple[float, bool]]`

Defined at line 5606.

Returns `(sample_radius_in_Å, recentre)` from `[ NOPER ]`, or `None` if the section is missing.

### `set_non_periodic(self, sample_radius: Union[int, float], *, recentre: bool=False, auto_write: Optional[bool]=None) -> None`

Defined at line 5624.

Replaces `[ NOPER ]` with the sphere radius in Å and recentering flag. Running with these settings requires an `_NO_PERIODIC` build. Use `RmcPotDat.set_sphere_radius()` to set the associated number density.

### `get_vibrational_amplitudes(self) -> List[float]`

Defined at line 5656.

Returns the Gaussian widths in Å in atom type order, or an empty list when unset.

### `set_vibrational_amplitudes(self, sigma_values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 5677.

Replaces `[ VIBRAMP ]` with the Gaussian widths in Å in atom type order. Running with these settings requires an `_VIBR_AMP` build.

### `get_common_neighbor_constraints(self) -> List[Dict[str, Any]]`

Defined at line 5703.

Return a list of `[ CONC ]` dictionaries in file order. Each key maps to a list of
strings. No sections give an empty list.

### `set_common_neighbor_constraint(self, index: int, primary_type1: int, primary_type2: int, primary_minimum: Union[int, float], primary_maximum: Union[int, float], secondary: Sequence[Tuple[int, Union[int, float], Union[int, float], Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float, str], *, sigma_mode: str='normal', auto_write: Optional[bool]=None) -> None`

Defined at line 5718.

Constrain the number of neighbours that meet both distance tests for a pair of
primary atoms in the selected separation range.

### `get_ann_potential_settings(self) -> Optional[Dict[str, Any]]`

Defined at line 5782.

Read trained neural network potential settings through `get_aenet_settings()`,
preserving its return value and exceptions.

### `set_ann_potential(self, *args: Any, **kwargs: Any) -> None`

Defined at line 5789.

Register a trained neural network potential. Positional and keyword arguments pass
directly to `set_aenet_potential()`.

### `get_aenet_settings(self) -> Optional[Dict[str, Any]]`

Defined at line 5815.

Read the `[ AENET ]` section. Return `None` if the section is absent, otherwise a dictionary containing the atom-type potential files, sigma mode, cutoff, atomic-energy output option, and evaluation interval. Each `IND_ANN-FILE_TYPE-NAME` entry contains `atom_type filename [type_name]`. The section must occur only once and must specify exactly one of `SIGMA`, `SIGMA-MASTER`, or `SIGMA-SCALABLE`; malformed or missing mandatory entries raise `ValueError`.

### `set_aenet_potential(self, potentials: Sequence[Tuple[int, str, Optional[str]]], sigma: Union[int, float], *, sigma_mode: str='normal', cutoff: Optional[Union[int, float]]=None, write_atomic_energy: bool=False, aenet_step: int=5, auto_write: Optional[bool]=None) -> None`

Defined at line 5901.

Create or replace the `[ AENET ]` section for the supplied `(atom_type, filename, type_name)` tuples. `type_name=None` omits the explicit type name, allowing RMC_POT to derive it from `[ GENERAL ]` / `CHEMICAL-SYMBOLS`. `sigma_mode` selects `normal`, `master`, or `scalable`; `cutoff=None` uses the cutoff stored in the potential file. `write_atomic_energy` enables per-atom energy output to `*.en`, and `aenet_step` sets the evaluation interval (default 5). The method validates section compatibility, requires at least one potential, positive sigma and cutoff values, and `aenet_step >= 1`; invalid settings raise `ValueError`. `auto_write` controls whether the edited DAT is saved immediately.

### `add_aenet_potential_file(self, atom_type: int, filename: str, type_name: Optional[str]=None, *, auto_write: Optional[bool]=None) -> None`

Defined at line 6006.

Append one atom-type potential-file entry to an existing `[ AENET ]` section. Atom-type indices are 1-based and must be unique. `type_name=None` omits the optional type-name field. Raises `ValueError` if AENET is not configured, the type already exists, or the filename is invalid. `auto_write` controls saving.

### `remove_aenet_potential_file(self, atom_type: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 6068.

Remove the potential-file entry for the specified 1-based atom type. Raises `ValueError` if `[ AENET ]` is absent, the type does not exist, or removal would leave the mandatory potential-file list empty. `auto_write` controls saving.

### `clear_aenet_potential(self, *, auto_write: Optional[bool]=None) -> None`

Defined at line 6124.

Remove the complete `[ AENET ]` section and its ANN-potential settings. `auto_write` controls whether the change is saved immediately.

## `main() -> None`

Defined at line 6146.

Open or create `sample_free.dat` and save the title, number density and first `[
SNC ]` constraint.
