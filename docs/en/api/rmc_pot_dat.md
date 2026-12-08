# `rmc_util.rmc_pot_dat`

Source: `src/rmc_util/rmc_pot_dat.py`

## Class `RmcPotDat`

A transparent wrapper class that handles fixed-format and free-format RmcPotDat through a unified interface.

### `__init__(self, config: Optional[Config]=None, logger: Optional[XLogger]=None, *, cfg_name: Optional[str]=None, auto_write: bool=True, use_free_format: Optional[bool]=None)`

Creates an RmcPotDat wrapper.

Args:
    config: Config instance.
    logger: XLogger instance.
    cfg_name: Filename excluding the *.dat extension.
    auto_write: Automatic save flag.
    use_free_format: Default format used when creating a new *.dat file.
        True selects free format, False selects fixed format, and None defaults to free format.

Notes:
    The constructor does not read or create a *.dat file.
    Actual initialization is performed by init().

### `set_free_format(self, use_free_format: bool)`

Sets the format to use when creating a new ``*.dat`` file.

Before initialization, updates the stored format setting. After initialization, it does not
change the format of the current ``*.dat`` file, but logs the format actually in use.

### `set_cfg_name(self, cfg_name: str)`

Changes the configuration name used for reading and writing.

Before initialization, changes only the name held by the wrapper. After initialization,
propagates the same name to the internal implementation.

### `init(self, *, use_free_format: Optional[bool]=None, prefer_existing: bool=True)`

Reads a *.dat file or creates a new one from the initial values of the respective format class.

Args:
    use_free_format: Explicit format. Raises ValueError if it conflicts with the existing DAT.
        None uses the existing format or the default for a new DAT.
    prefer_existing: Set False for a new calculation. It backs up any existing
        file to .bak_init and recreates it using the selected format's defaults.
        True prioritizes an existing DAT. A tabulated-potential continuation
        requires the saved settings and referenced tables.

Opening an existing DAT preserves its values. Config supplies defaults when creating a new file.

### `set_sphere_radius(sphere_radius_angstrom, *, recentre=False, auto_write=None)`

Set the radius in Å and the initial centering option, and write the sphere density calculated from the atom count in the atomic CFG v3 file. Use this operation for either DAT format. Automatic fixed-format placement supports zero datasets and the standard one-XRD layout without additional constraint records.

### `set_density_from_sphere_radius(sphere_radius_angstrom, *, auto_write=None)`

Write only the number density calculated from the supplied radius. Both methods use the editor's save default when `auto_write=None`. {ref}`Non-periodic input guide <noper>`

### `is_free_format(self)`

Returns whether the currently used underlying implementation is free-format.

If not initialized, lazily reads an existing ``*.dat`` file or creates an initial file
before determining the format.

## `main()`

Usage example that selects free-format DAT and writes basic settings.

Notes:
    If ``sample_dat.dat`` does not exist, creates a default free-format DAT file.
    SNC-related operations are delegated to ``RmcPotDatFree`` as before.


## Methods


### Methods of `RmcPotDat`

| Method | Definition line | Description (beginning of docstring) |
|---|---:|---|
| `__init__()` | 25 | Creates an RmcPotDat wrapper. |
| `set_free_format()` | 55 | Sets the format to use when creating a new \`\`*.dat\`\` file. |
| `set_cfg_name()` | 71 | Changes the configuration name used for reading and writing. |
| `init()` | 82 | Reads a *.dat file or creates a new one from the initial values of the respective format class. |
| `is_free_format()` | 155 | Returns whether the currently used underlying implementation is free-format. |

### Module Function `main()`

- Definition line: 181
- Description: Usage example that selects free-format DAT and writes basic settings.

## Argument and Return Type List Based on Source Code


### `RmcPotDat.__init__`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `config` | `Optional[Config]` |
| `logger` | `Optional[XLogger]` |
| `cfg_name` | `Optional[str]` |
| `auto_write` | `bool` |
| `use_free_format` | `Optional[bool]` |

Return type annotation: `None`. Definition: `rmc_pot_dat.py:25`.

### `RmcPotDat.set_free_format`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `use_free_format` | `bool` |

Return type annotation: `None`. Definition: `rmc_pot_dat.py:55`.

### `RmcPotDat.set_cfg_name`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `cfg_name` | `str` |

Return type annotation: `None`. Definition: `rmc_pot_dat.py:71`.

### `RmcPotDat.init`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `use_free_format` | `Optional[bool]` |
| `prefer_existing` | `bool` |

Return type annotation: `None`. Definition: `rmc_pot_dat.py:82`.

### `RmcPotDat.is_free_format`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |

Return type annotation: `bool`. Definition: `rmc_pot_dat.py:155`.

### `main`

| Argument | Type annotation |
|---|---|
| (None) | — |

Return type annotation: `None`. Definition: `rmc_pot_dat.py:181`.
