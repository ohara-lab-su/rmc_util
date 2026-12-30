# `rmc_util.util.cfg2poscar`

Source: `src/rmc_util/util/cfg2poscar.py`. Source line numbers refer to `v0.3.0`.

## `parse_elements(element_info: Optional[Union[str, Sequence[str]]]=None)`

This function has no docstring. Consult the implementation for details of its behavior.

## `make_vasp_elements_line(elements: List[str])`

This function has no docstring. Consult the implementation for details of its behavior.

## `cfg2poscar(cfg_name: str, vasp_name: Optional[str]=None, element_info: Optional[Union[str, Sequence[str]]]=None, logger: Optional[Any]=None)`

Convert RMCPOT cfg format to POSCAR format.
Standalone version without SAE (noLIB).

Args:
    cfg_name (str):
    vasp_name (str):
    element_info (str or Sequence[str]):
    logger (Any):
Returns:
    bool:


## Methods


### Module Function `parse_elements()`

- Definition location: line 47
- Description: No description in the source code.

### Module Function `make_vasp_elements_line()`

- Definition location: line 92
- Description: No description in the source code.

### Module Function `cfg2poscar()`

- Definition location: line 166
- Description: Convert RMCPOT cfg format to POSCAR format.

## Arguments and Return Values Based on the Source Code


### `parse_elements`

| Argument | Type annotation |
|---|---|
| `element_info` | `Optional[Union[str, Sequence[str]]]` |

Return type annotation: `Optional[List[str]]`. Definition location: `cfg2poscar.py:45`.

### `make_vasp_elements_line`

| Argument | Type annotation |
|---|---|
| `elements` | `List[str]` |

Return type annotation: `str`. Definition location: `cfg2poscar.py:100`.

### `cfg2poscar`

| Argument | Type annotation |
|---|---|
| `cfg_name` | `str` |
| `vasp_name` | `Optional[str]` |
| `element_info` | `Optional[Union[str, Sequence[str]]]` |
| `logger` | `Optional[Any]` |

Return type annotation: `bool`. Definition location: `cfg2poscar.py:175`.

(cif2vasp)=

## `rmc_util.util.cif2vasp.cif2vasp(cif_name, vasp_name=None, element_info=None, logger=None, *, sort_elements=False)`

Reads a CIF lattice and atomic positions and writes VASP 5 fractional coordinates with atoms grouped in the requested element order.

- `cif_name` is the input basename or a filename ending in `.cif`.
- `vasp_name` is the output basename or a filename ending in `.vasp`. It defaults to the input directory and basename.
- `element_info` accepts a sequence of symbols, a comma-separated string, or the name of a file listing the element order. By default, each element is ordered by its first appearance in the CIF atom sites. Atom counts and coordinates come from the unit cell expanded using the symmetry operations.
- `sort_elements=True` uses the previous alphabetical order by element symbol. Combining it with `element_info` raises `ValueError`.
- Supply `element_info` or `sort_elements=True` if the order cannot be determined unambiguously from the CIF atom sites. The function raises `ValueError` before writing if a site has occupancy other than 1, if multiple sites share a position, or if the specified elements do not match the structure. Returns `True` after writing.

```python
from rmc_util.util.cif2vasp import cif2vasp

cif2vasp("sample.cif", "aaa.vasp", element_info=["Ni", "Fe", "O"])
```
