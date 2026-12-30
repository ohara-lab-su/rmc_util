# `rmc_util.util.zeolite`

Zeolite structure utilities.

Source: `src/rmc_util/util/zeolite.py`. Source line numbers refer to `v0.3.0`.

Use Si and Al as framework T sites. The distance cutoffs determine the T–O network used for coordination, connectivity and ring analysis.

## Class `ZeoliteCutoffs`

Defined at line 47.

Si–O and Al–O neighbour ranges in Å determine which atoms count as bonded. The
defaults reflect the RMC constraints. They do not define physically permissible
bond lengths for all zeolites.

### `range_for_t(self, symbol: str) -> BondRange`

Defined at line 59.

Return the Si–O or Al–O range for `Si` or `Al`. Other symbols raise `ValueError`.

## Class `ZeoliteRmcConfig`

Defined at line 69.

`source` identifies the DAT or initialization script. `element_info` lists
elements in RMC type order, starting at type 1. The Si→O and Al→O coordination
ranges supply the bond cutoffs.

## `load_zeolite_rmc_config_from_dat(path: Union[str, Path]) -> ZeoliteRmcConfig`

Defined at line 136.

Read `CHEMICAL-SYMBOLS` from `[ GENERAL ]` and `CENT-TYPE` and
`NEIGH-TYPE_FROM_TO` from free-format `[ COORD ]` records. Missing element or
neighbour information raises `ValueError`.

## `load_zeolite_rmc_config_from_init(path: Union[str, Path]) -> ZeoliteRmcConfig`

Defined at line 255.

Parse active `set_element_info()` and `set_coord_constraint()` calls in
`rmc_init*.py` with the Python syntax tree. This reads literal settings without
running the script or its side effects.

## `rmc_config_to_cutoffs(config: ZeoliteRmcConfig) -> ZeoliteCutoffs`

Defined at line 326.

Return `ZeoliteCutoffs` with the Si–O and Al–O ranges from the RMC coordination
constraints.

## `find_rmc_parameter_source(directory: Union[str, Path]='.') -> Optional[Path]`

Defined at line 339.

Prefer `aaa.dat`, then the first remaining DAT in filename order, then
`rmc_init.py` and finally other `rmc_init*.py` files. Return `None` if no source
is available.

## `load_zeolite_rmc_config(source: Union[str, Path]) -> ZeoliteRmcConfig`

Defined at line 372.

Select the DAT reader or Python syntax-tree reader by filename extension.

## Class `ZeoliteCriteria`

Defined at line 391.

These thresholds screen intermediate RMC structures. Inspect the continuous
measures alongside the classification. The thresholds have no official IZA status.

## Class `PeriodicEdge`

Defined at line 409.

An undirected edge in a periodic graph. The integer lattice vector `shift` locates
the image of `node_v` relative to the cell of `node_u`.

## `validate_framework_elements(structure: Structure) -> None`

Defined at line 448.

Raise `ValueError` unless the structure contains oxygen and at least one of Si or
Al. Extra species such as Na and H are allowed.

## `build_to_bonds(structure: Structure, cutoffs: ZeoliteCutoffs=ZeoliteCutoffs()) -> List[PeriodicEdge]`

Defined at line 483.

Apply the distance cutoffs and return periodic edges with T (Si or Al) as `node_u`
and oxygen as `node_v`.

## `coordination_distributions(structure: Structure, edges: Sequence[PeriodicEdge]) -> Dict[str, object]`

Defined at line 543.

Count O neighbours for each Si and Al and T neighbours for each O. Return the
coordination distributions.

## `bond_length_statistics(structure: Structure, edges: Sequence[PeriodicEdge]) -> Dict[str, object]`

Defined at line 659.

Summarize Si–O and Al–O distances separately in Å, using the periodic images
specified by the edges.

## `angle_statistics(structure: Structure, edges: Sequence[PeriodicEdge]) -> Dict[str, object]`

Defined at line 686.

Calculate the distributions of O–T–O angles within tetrahedra and T–O–T angles
across oxygen bridges, in degrees.

## `periodic_network_statistics(structure: Structure, edges: Sequence[PeriodicEdge]) -> Dict[str, object]`

Defined at line 763.

Find connected components of the T–O framework. For each spanning tree, edges
outside the tree give lattice translations. Rank three indicates connectivity in
three independent lattice directions.

## `build_tt_graph(structure: Structure, edges: Sequence[PeriodicEdge]) -> Dict[int, Set[int]]`

Defined at line 844.

Connect every pair of T atoms sharing an oxygen. The resulting finite quotient
graph uses atom indices and loses the distinction between periodic images. Ring
counts on this graph differ from IZA primitive rings and vertex symbols.

## `shortest_ring_statistics(structure: Structure, edges: Sequence[PeriodicEdge], max_ring_size: int=16) -> Dict[str, object]`

Defined at line 913.

Remove each T–T edge in turn and search for the shortest alternative path between
its endpoints. The path and edge form a candidate ring up to `max_ring_size`.
Rings with the same set of atoms count once.

## `loewenstein_statistics(structure: Structure, edges: Sequence[PeriodicEdge]) -> Dict[str, object]`

Defined at line 967.

Return the fraction of T–O–T pairs across bridging oxygens that form Al–O–Al
links.

## `framework_density(structure: Structure) -> float`

Defined at line 1010.

Return the number of framework T atoms per 1,000 Å³.

## `evaluate_zeolite_like(coordination: Mapping[str, object], network: Mapping[str, object], criteria: ZeoliteCriteria=ZeoliteCriteria()) -> Dict[str, object]`

Defined at line 1016.

Apply the selected screening thresholds to the coordination and periodic
connectivity statistics.

## `analyze_zeolite(structure: Structure, *, cutoffs: ZeoliteCutoffs=ZeoliteCutoffs(), criteria: ZeoliteCriteria=ZeoliteCriteria(), max_ring_size: int=16, calculate_rings: bool=True) -> Dict[str, object]`

Defined at line 1048.

Analyze a pymatgen `Structure` and return the results in a dictionary. `cutoffs`
define bonds and `criteria` govern screening. Set `calculate_rings=False` to skip
the ring search or limit its size with `max_ring_size`.
