# `rmc_util.rmc_pot_ppcf`

Source: `src/rmc_util/rmc_pot_ppcf.py`. Source line numbers refer to `v0.3.0`.

## Class `RmcPotPpcf`

The source contains no class-level explanatory docstring.

### `__init__(self, cfg_name: Optional[str]=None, config: Optional[Config]=None, logger: Optional[XLogger]=None)`

Args:
    cfg_name (str):
    config (Config):
    logger (XLogger):

### `load(self)`

No docstring is defined for this method.

### `get_r(self)`

No docstring is defined for this method.

### `get_gij(self)`

No docstring is defined for this method.

### `get_single(self, index: int)`

Return one partial g_ij(r) selected by its zero-based index.

### `get_labels(self)`

No docstring is defined for this method.


## Methods


### Methods of `RmcPotPpcf`

| Method | Definition line | Description (start of docstring) |
|---|---:|---|
| `__init__()` | 17 | Args: |
| `load()` | 42 | No description in source |
| `get_r()` | 85 | No description in source |
| `get_gij()` | 88 | No description in source |
| `get_single()` | 91 | Return one partial g_ij(r) selected by its zero-based index. |
| `get_labels()` | 97 | No description in source |

## Argument and Return-Type List Based on Source Code


### `RmcPotPpcf.__init__`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `cfg_name` | `Optional[str]` |
| `config` | `Optional[Config]` |
| `logger` | `Optional[XLogger]` |

Return type annotation: `Not specified`. Definition: `rmc_pot_ppcf.py:17`.

### `RmcPotPpcf.load`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |

Return type annotation: `None`. Definition: `rmc_pot_ppcf.py:42`.

### `RmcPotPpcf.get_r`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |

Return type annotation: `np.ndarray`. Definition: `rmc_pot_ppcf.py:85`.

### `RmcPotPpcf.get_gij`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |

Return type annotation: `np.ndarray`. Definition: `rmc_pot_ppcf.py:88`.

### `RmcPotPpcf.get_single`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `index` | `int` |

Return type annotation: `np.ndarray`. Definition: `rmc_pot_ppcf.py:91`.

### `RmcPotPpcf.get_labels`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |

Return type annotation: `List[str]`. Definition: `rmc_pot_ppcf.py:97`.
