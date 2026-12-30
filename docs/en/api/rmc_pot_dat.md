# `rmc_util.rmc_pot_dat`

See [DAT methods by task](dat_methods.md) for formats, arguments and call order.


Source: `src/rmc_util/rmc_pot_dat.py`

## Class `RmcPotDat`

A transparent wrapper class that handles fixed-format and free-format RmcPotDat through a unified interface.

### `__init__(self, config: Optional[Config]=None, logger: Optional[XLogger]=None, *, cfg_name: Optional[str]=None, auto_write: bool=True, use_free_format: Optional[bool]=None)`

Creates an RmcPotDat wrapper.

Args:
    config: Config instance.
    logger: XLogger instance.
    cfg_name: Filename excluding the *.dat extension.
    auto_write: Saves the DAT after each setter by default (True). A setter uses
        this setting when its own auto_write argument is omitted. With False,
        call write() to save the DAT, including a newly initialized one.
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

### `init(self, *, use_free_format: Optional[bool]=None, prefer_existing: bool=True, use_template: bool=True)`

Reads a *.dat file or creates a new one from the initial values of the respective format class.

Args:
    use_free_format: Explicit format. Raises ValueError if it conflicts with the existing DAT.
        None uses the existing format or the default for a new DAT.
    use_template: Populate a new free DAT with default sections and values.
        Set it to False to supply the needed settings explicitly.
    prefer_existing: Set False for a new calculation. It backs up any existing
        file to .bak_init and recreates it using the selected format's defaults.
        True prioritizes an existing DAT. Calling set_pair_potential() on
        an existing DAT checks the saved settings and referenced tables.
        Use the dedicated SHIK setters to switch modes in a free-format DAT.

Opening an existing DAT preserves its values. Config supplies defaults when creating a new file.

<a id="dat-save-order"></a>

(rmc-dat-save-order)=
### DAT saving and call order

With the default `auto_write=True`, setters that support immediate saving write the change and reload the DAT into the same editor. A sequence of immediately saved edits needs no final `write()`. To change only the run and save times in an existing `sample.dat`:

```python
from rmc_util import RmcPotDat

dat = RmcPotDat(cfg_name="sample", auto_write=True)
dat.init()
dat.set_time_and_save(15, 1)
```

Call `write()` after edits deferred with `auto_write=False`. A setter uses the editor's setting when its argument is omitted. An explicit `True` or `False` applies to that call.

| Operation | Call-order requirements |
| --- | --- |
| Edit existing `EXP` or `COORD` entries by index | Independent changes to different indices can be reordered. Use the next consecutive index when adding a constraint. |
| Select an experimental file, point range, and external weights | Prepare the target `EXP` first. The filename and point range can be set independently for an existing dataset. Without a path argument, `set_xray_weights()` validates and uses the right-hand columns of the file already selected. |
| Switch between calculated and file-supplied coefficients | Both setters update `READ-COEFFS` for that X-ray dataset. The last setting takes effect. For calculated coefficients, set `CHEMICAL-SYMBOLS` in CFG type order. |
| Switch from AENET to LJ | Call `clear_aenet_potential()` before `set_lj_potential()`. |
| Switch from BPOT to distance FNC | Clear BPOT with `set_fnc_switch(0)` before selecting a distance FNC mode. |
| Set element order for a tabulated potential | Establish the CFG type order before registration. To change it after registration, call `clear_pair_potential()` and register the tables again. |
| Set non-periodic radius and density | `set_sphere_radius()` sets both radius and density. If supplying the density separately, call `set_density()` afterward. |

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

### `set_last_gen(last_gen, *, save_time=None, auto_write=None)`

Stop after a specified number of generated moves, including moves rejected
by distance or other checks. Free-format DAT uses `LAST-GEN`. Fixed-format
DAT uses a negative value on line 9. `save_time` is the save interval in
minutes. Omit it to retain the current interval.

In either format, `set_time_and_save(-1000, 0.05)` stops after 1,000
generated moves, and `set_time_and_save(2, 0.05)` stops after two minutes.
The last stopping condition set takes effect.

### `set_exp_filename(path, *, columns=None, point_range=None, exp_index=0, auto_write=None)`

`columns` lists one-based column numbers in output order. Omitting `columns` preserves the original columns. Use `set_exp_range(first, last)` for the one-based, inclusive point range. Column changes are written to a separate file. The legacy `point_range` argument remains available. Use `set_exp_range()` for routine point-range settings.

### `set_xray_weights(path=None, *, weight_columns=None, number_of_types=None, xrd_index=0, sum_tolerance=1e-5, auto_write=None)`

`weight_columns` lists the weight columns in output order, with one referring to column 3 of the current file. Q and the measurement column are preserved. `number_of_types` sets the type count to validate. `sum_tolerance` is the absolute tolerance for the weights to sum to one at each point. The v0.1.19 calling form that takes a filename remains supported.

### `set_calculated_xray_weights(cal=False, *, xrd_index=0, auto_write=None)`

`True` selects calculation in RMC_POT. `False` (the default) selects the coefficient columns in the experimental file. Fixed-format calls warn and preserve the existing setting. Use `set_xray_weights()` to validate or select file columns. A later `True` selects calculated coefficients even after `set_xray_weights()` has selected the file coefficients.

<a id="xray-fit-corrections"></a>

### Fitting X-ray amplitude scaling and background terms

Fixed and free format use the same getters and setters. Pass `True` to enable a setting or `False` to disable it. If you specify `auto_write=False`, call `write()` after editing.

For standard X-ray F(Q) fitting, RMC_POT compares $aF_{\mathrm{exp}}(Q)+b+cQ+dQ^2+eQ^3$ with the calculated curve. The amplitude factor $a$ multiplies the entire experimental curve. The background terms are added to it. Each switch selects a coefficient for RMC_POT to fit. See the RMC_POT v2023.1 manual, section I.G, Eq. E13.

| Setting | Fixed DAT physical line | First `[ EXP ]` in free DAT | Names removed in v0.1.23 | Current names |
| --- | --- | --- | --- | --- |
| Amplitude factor $a$ | 15 | `RENORM` | `get_flag_15()` / `set_flag_15()` | `get_amplitude_scaling()` / `set_amplitude_scaling()` |
| Constant background | 16 | First value in `POLY-BACK-FLAGS` | `get_flag_16()` / `set_flag_16()` | `get_constant_background()` / `set_constant_background()` |
| Linear background | 17 | Second value in `POLY-BACK-FLAGS` | `get_flag_17()` / `set_flag_17()` | `get_linear_background()` / `set_linear_background()` |
| Quadratic background | 18 | Third value in `POLY-BACK-FLAGS` | `get_flag_18()` / `set_flag_18()` | `get_quadratic_background()` / `set_quadratic_background()` |

The physical line numbers apply to the standard fixed DAT with one XRD dataset. The names `get_renorm()` and `set_renorm()` remain available as aliases. These setters preserve the cubic background setting. [DAT and Python examples](../tutorial/input_editing.md#xray-dat)

### FNC and topology

Both DAT formats use the same calls. Use `set_fnc_switch(value, *, opt=None, keep_existing_opt=True, auto_write=None)` to set the mode, and `get_fnc_switch()` and `get_fnc_options()` to read the settings. Option syntax and mode transitions depend on the format. [Format-specific behavior](../guide/constraints.md#fnc-dat-api)

`get_fnc_distance_ranges(fnc_name=None)` returns a dictionary mapping one-based constraint type numbers to `(lower, upper)` distances in Å. `set_fnc_distance_ranges(ranges, fnc_name=None)` saves updated ranges for the specified types directly to the same `.fnc` file. Omitting `fnc_name` uses the current configuration basename. Use the [FNC file API](rmc_pot_dat_fnc.md) to add or remove pairs.

### `set_sphere_radius(sphere_radius_angstrom, *, recentre=False, auto_write=None)`

Set the radius in Å and the initial centering option, and write the sphere density calculated from the atom count in the atomic CFG v3 file. RMC_POT checks at startup whether the coordinates fit inside the sphere. Use this operation for either DAT format. Automatic fixed-format placement supports zero datasets and the standard one-XRD layout without additional constraint records.

### `set_density_from_sphere_radius(sphere_radius_angstrom, *, auto_write=None)`

Write only the number density calculated from the supplied radius. If the density and DAT radius differ beyond the tolerance, RMC_POT sets the effective radius from the density at startup. Both methods use the editor's save default when `auto_write=None`. {ref}`Non-periodic input guide <noper>`

### `is_free_format(self)`

Returns whether the currently used underlying implementation is free-format.

If not initialized, lazily reads an existing ``*.dat`` file or creates an initial file
before determining the format.

## `main()`

Writes basic SiO₂ settings. Creates a fixed-format DAT if `sample_dat.dat` is absent and preserves the format of an existing DAT.


## Methods


### Methods of `RmcPotDat`

| Method | Definition line | Description (beginning of docstring) |
|---|---:|---|
| `__init__()` | 48 | Creates an RmcPotDat wrapper. |
| `set_free_format()` | 92 | Sets the format to use when creating a new \`\`*.dat\`\` file. |
| `set_cfg_name()` | 111 | Changes the configuration name used for reading and writing. |
| `init()` | 123 | Reads a *.dat file or creates a new one from the initial values of the respective format class. |
| `set_exp_filename()` | 247 | Selects the experimental file, column order, and point range. |
| `set_xray_weights()` | 308 | Validates and registers an X-ray F(Q) file with partial scattering weights. |
| `is_free_format()` | 676 | Returns whether the currently used underlying implementation is free-format. |

### Module Function `main()`

- Definition line: 707
- Description: Usage example that selects free-format DAT and writes basic settings.

## Argument and Return Type List Based on Source Code


### `RmcPotDat.__init__`

__init__| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `config` | `Optional[Config]` |
| `logger` | `Optional[XLogger]` |
| `cfg_name` | `Optional[str]` |
| `auto_write` | `bool` |
| `use_free_format` | `Optional[bool]` |

Return type annotation: `None`. Definition: `rmc_pot_dat.py:48`.

### `RmcPotDat.set_free_format`

set_free_format| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `use_free_format` | `bool` |

Return type annotation: `None`. Definition: `rmc_pot_dat.py:92`.

### `RmcPotDat.set_cfg_name`

set_cfg_name| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `cfg_name` | `str` |

Return type annotation: `None`. Definition: `rmc_pot_dat.py:111`.

### `RmcPotDat.init`

init| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `use_free_format` | `Optional[bool]` |
| `prefer_existing` | `bool` |

Return type annotation: `None`. Definition: `rmc_pot_dat.py:123`.

### `RmcPotDat.is_free_format`

is_free_format| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |

Return type annotation: `bool`. Definition: `rmc_pot_dat.py:676`.

### `main`

main| Argument | Type annotation |
|---|---|
| (None) | — |

Return type annotation: `None`. Definition: `rmc_pot_dat.py:707`.
