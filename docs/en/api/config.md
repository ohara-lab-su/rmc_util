# `rmc_util.config`

Source: `src/rmc_util/config.py`

## Class `Config`

No class docstring is defined.

### `__init__(self, yaml_path: Optional[str]=None, *, logger: Optional[XLogger]=XLogger())`

Args:
    yaml_path (str):
    logger (XLogger):

### `load_yaml(cls, yaml_path=None)`

No docstring is defined for this method.


<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

### `resolve_plot_cfg_name(cls, result_suffix: str) -> str`

Looks for the required output in the current working directory and returns
the calculation name. It prefers the matching `aaa.*` output. See the
[installation guide](../guide/installation.md) for the full selection order.

## Methods


### Methods of `Config`

| Method | Definition line | Description (beginning of docstring) |
|---|---:|---|
| `resolve_plot_cfg_name()` | 91 | Selects the calculation name for plotting. |
| `__init__()` | 132 | Args: |
| `load_yaml()` | 151 | No description in source |

## Arguments and Return Values

Arguments and return values without type annotations are marked “Not specified.” This does not imply that a function returns `None`.

### `Config.__init__`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `yaml_path` | `Optional[str]` |
| `logger` | `Optional[XLogger]` |

Return type annotation: `Not specified`. Definition location: `config.py:132`.

### `Config.load_yaml`

| Argument | Type annotation |
|---|---|
| `cls` | `Not specified` |
| `yaml_path` | `Not specified` |

Return type annotation: `Not specified`. Definition location: `config.py:151`.
