# `rmc_util.rmc_pot_dat_fnc`

FNC constraint input handling.

Source: `src/rmc_util/rmc_pot_dat_fnc.py`. Source line numbers refer to `v0.3.0`.

Fixed and free DAT use the same distance FNC file. This API edits the ranges and neighbour lists used in modes 1–3. Select the DAT mode with the shared `RmcPotDat.set_fnc_switch()` method. [DAT setup](../guide/constraints.md#fnc-dat-api)

## Class `FncNeighbour`

Represents one neighboring atom recorded in an FNC file.

Attributes:
    atom_index: One-based RMC index of the neighboring atom.
    constraint_type: One-based constraint type number referring to the distance-range table.

## Class `RmcPotDatFnc`

An independent class for creating and editing RMC_POT `*.fnc` files.

Low-level methods operate directly on one-based RMC atom indices in the final structure. Template methods explicitly expand mappings from local atom numbers to RMC indices; they do not infer bonds from element names or interatomic distances.

### `__init__(self, name: str, *, atom_count: Optional[int]=None, auto_write: bool=True, logger: Optional[XLogger]=None) -> None`

Defined at line 42.

Opens an existing FNC file or prepares a new one. The `name` path may omit `.fnc`. An existing file supplies its own atom count. For a new file, `atom_count` initializes the atom list and `auto_write` controls whether it is saved immediately.

### `path` property

Defined at line 94.

Returns the input/output path chosen at construction.

### `initialize(self, atom_count: int, *, title: Optional[str]=None, auto_write: Optional[bool]=None) -> None`

Defined at line 102.

Resets the distance ranges and creates an empty neighbour list for every one-based RMC atom index up to `atom_count`. Omit `title` to retain the current title.

### `load(self) -> None`

Defined at line 134.

Loads the title, distance ranges, atom count, and neighbour records, then validates references and reciprocal entries. Raises `FileNotFoundError` if the file is absent and `ValueError` for invalid records.

### `write(self, out_name: Optional[str]=None) -> None`

Defined at line 218.

Validates the state and writes all atoms in index order, including atoms with zero neighbours. Omit `out_name` to use the current input/output path.

### `set_title(self, title: str, *, auto_write: Optional[bool]=None) -> None`

Defined at line 281.

Sets the first line of the FNC file.

### `get_title(self) -> str`

Defined at line 291.

Returns the first-line title.

### `get_atom_count(self) -> int`

Defined at line 299.

Returns the total number of atoms, including atoms with no constraints. An editor that has not been initialized or loaded returns 0.

### `set_distance_range(self, constraint_type: int, rmin: float, rmax: float, *, auto_write: Optional[bool]=None) -> None`

Defined at line 307.

Sets one constraint type’s lower and upper distances in Å. The upper bound must exceed the lower bound. Add new one-based type numbers consecutively.

### `set_distance_ranges(self, ranges: Union[Mapping[int, Tuple[float, float]], Sequence[Tuple[float, float]]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 339.

Replaces the entire distance-range table. Supply a mapping from consecutive one-based type numbers to `(rmin, rmax)` in Å, or a sequence of ranges in type order. Existing neighbour entries are retained.

### `get_distance_ranges(self) -> Dict[int, Tuple[float, float]]`

Defined at line 376.

Returns a copy of the mapping from one-based constraint types to `(rmin, rmax)` in Å.

### `set_atom_neighbours(self, atom_index: int, neighbours: Iterable[Union[FncNeighbour, Tuple[int, int]]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 384.

Replaces the list for one RMC atom using `FncNeighbour` values or `(neighbour_index, constraint_type)` pairs. Reciprocal entries on other atoms must be updated separately before saving.

### `get_atom_neighbours(self, atom_index: int) -> List[FncNeighbour]`

Defined at line 418.

Returns a copy of the neighbour list for the given one-based RMC atom index, or an empty list if the atom has no neighbours.

### `add_neighbour(self, atom_index: int, neighbour_index: int, constraint_type: int, *, reciprocal: bool=False, auto_write: Optional[bool]=None) -> None`

Defined at line 433.

Adds a directed neighbour entry using an existing constraint type. Pass `reciprocal=True` to add the reverse entry. Use `auto_write=False` when building reciprocal entries in separate calls.

### `add_pair(self, atom_index1: int, atom_index2: int, constraint_type: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 468.

Adds both directions of one RMC atom pair using the specified constraint type.

### `add_pairs(self, pairs: Iterable[Tuple[int, int, int]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 495.

Adds both directions for each `(atom1, atom2, constraint_type)` tuple and saves once after the batch if requested. Entries added before an invalid pair remain in memory.

### `remove_pair(self, atom_index1: int, atom_index2: int, *, reciprocal: bool=True, auto_write: Optional[bool]=None) -> None`

Defined at line 517.

Removes the entry for `atom_index2` from `atom_index1`. By default it also removes the reverse entry.

### `clear_atom_neighbours(self, atom_index: int, *, reciprocal: bool=True, auto_write: Optional[bool]=None) -> None`

Defined at line 543.

Removes the specified atom’s entire neighbour list. By default it also removes the corresponding reverse entries.

### `add_template_instance(self, local_pairs: Iterable[Tuple[int, int, int]], local_to_rmc: Mapping[int, int], *, auto_write: Optional[bool]=None) -> None`

Defined at line 576.

Expands one list of local atom pairs using the supplied mapping from local atom numbers to one-based RMC atom indices. Each pair is registered in both directions.

### `add_template_instances(self, local_pairs: Iterable[Tuple[int, int, int]], instances: Iterable[Mapping[int, int]], *, auto_write: Optional[bool]=None) -> None`

Defined at line 604.

Applies the same local pair definitions to all supplied local-to-RMC mappings, then saves once if requested.

### `add_group_complete_graph(self, atom_indices: Sequence[int], constraint_type: int, *, auto_write: Optional[bool]=None) -> None`

Defined at line 626.

Registers both directions of every pair in the explicit atom group using one constraint type.

### `validate(self, *, require_reciprocal: bool=True) -> None`

Defined at line 654.

Checks atom records, consecutive constraint types, valid references, and duplicate entries. By default each directed entry must have a reverse entry with the same type. Raises `ValueError` if validation fails.

### `as_pairs(self, *, unique: bool=True) -> List[Tuple[int, int, int]]`

Defined at line 690.

Returns `(source_atom_index, neighbour_index, constraint_type)` tuples. With `unique=True`, entries whose source index exceeds the neighbour index are omitted.

## `main() -> None`

Defined at line 797.



