# `rmc_util.rmc_pot`

Source: `src/rmc_util/rmc_pot.py`. Source line numbers refer to `v0.3.0`.

## Class `RmcPot`

`RmcPot` uses a common base name for the DAT and log. It checks the inputs,
runs RMC_POT and can archive the results.

### `__init__(self, *, rmc_log: Optional[RmcPotLog]=None, rmc_dat: Optional[RmcPotDat]=None, config: Optional[Config]=None, cfg_name: Optional[str]=None, use_free_format: bool=False, logger: Optional[XLogger]=None)`

An explicit `cfg_name` sets the calculation name for both the DAT and the log.
If omitted, the name comes from the supplied `rmc_dat`. If neither is supplied,
the initial name comes from `config.cfg_name`.

Args:
    rmc_log: Instance for processing RMC_POT logs
    rmc_dat: Instance for processing RMC_POT DAT files
    config (Config): Initial calculation name and run settings.
    logger (XLogger): All instances share the same XLogger()
    cfg_name (str): Common base name for inputs and outputs.

### `rmc_dat` property

The `rmc_dat` property returns the `RmcPotDat` editor held by this instance.
Access it without parentheses.

### `get_cfg_name(self) -> str`

Return the current base name used for input checks, execution, archiving and HST lookup.

### `set_cfg_name(self, cfg_name: str)`

Update the calculation name for this run, its DAT editor and its log.
The initial `Config.cfg_name` stays unchanged.

### `set_tag(self, tag_name: str, *args)`

Compatibility interface for calling set_xxx methods of RmcPotData.

Args:
    tag_name (str): Tag name (e.g., 'cutoffs', 'potential'）
    *args: set_xxx Arguments passed to

### `get_tag(self, tag_name: str, *args)`

Compatibility interface for calling get_xxx methods of RmcPotData.

Args:
    tag_name (str): Tag name (e.g., 'cutoffs', 'potential'）
    *args: get_xxx Arguments passed to get_xxx (if necessary)

Returns:
    Any: Return value of the corresponding get_xxx method

### `init(self, cfg_name: str)`

This compatibility method accepts `cfg_name` and returns without changing
the structure. For RMC–DFT runs starting with a VASP structure, prepare
the CFG before starting RMC.

### `preprocess(self)`

The working directory must contain a CFG and DAT with the same base name.
When `Config.element_info` is a string, the named file (normally `label.txt`)
must also exist.

If the DAT enables experimental data, the method checks the file returned
by `get_exp_filename()`, for example `fesi04_smbt-rmc.txt`. It skips this
check if all data flags are off. The result is `True` when the required
files exist and `False` if one is missing or the profile name cannot be
read. This check does not convert the initial structure.

### `postprocess(self, log_dir: Optional[str]=None, cfg_name: Optional[str]=None, element_info: Optional[Union[str, Sequence[str]]]=None)`

The method calls `collect_result()` and then `backup_result()`. The defaults
are `Config.rmc_log_dir` for `log_dir` and the current calculation name for
`cfg_name`. The compatibility argument `element_info` has no effect on
archiving. The method returns `True` after both calls complete.

For RMC–DFT, `rmc_dft.runners.run_rmc` passes element information to
`cfg2poscar()` to prepare the next VASP input. This replaces the older
two-step conversion through VASP 4 and VASP 5 formats.

### `check_fnc_cutoff_consistency(self, cfg_name: Optional[str]=None)`

Before running RMC_POT, check consistency between rmin in *.fnc and the hard-sphere cutoff in *.dat.

Rather than fixing a mapping between FNC constraint type numbers and pairs of atomic species, determine the corresponding RMC atom types from the actual atom-index pairs recorded in *.fnc and the atomic-species blocks in *.cfg.

The check runs whenever a matching distance-constraint `.fnc` exists, regardless of the DAT mode. It compares each FNC lower bound with the numeric DAT cutoff for the corresponding atom type pair.

- `cfg_name` is the shared basename of the DAT, FNC, and CFG files. Omitting it uses the current configuration basename.
- Returns `True` if the check passes or is skipped because the FNC file is absent. Returns `False` if the required input cannot be read or the settings fail the consistency check.

### `run(self, cfg_name: Optional[str]=None, blocking: Optional[bool]=True, save_stdout: Optional[bool]=True)`

Omit `cfg_name` to use the instance base name. Set `save_stdout=True` to log the output.
With the default `blocking=True`, a successful exit returns `True` and a nonzero exit returns `False`.
With `blocking=False`, `True` only confirms that the process started.

### `ensure_vasp5_format(poscar_name: str, element_info: Optional[str]=None, logger: XLogger=XLogger())`

This method **overwrites line 6** of `poscar_name` with the first line of
the element file specified by `element_info` (default `label.txt`). List the
symbols in type order. The method uses `logger` to record the result and
returns `True` on success or `False` if the element file or line 6 is missing.

If line 6 contains the atom counts in a VASP4 file, the overwrite discards
those counts. When converting a CFG, pass `element_info` to `cfg2poscar()`
to write the element symbols during conversion.

## Converting CFG to POSCAR

Use the module function `rmc_util.util.cfg2poscar.cfg2poscar(cfg_name, vasp_name=None, element_info=None, logger=None)`.
Supply base names without extensions. By default the output uses the input
base name and the `.vasp` extension. Pass the elements in CFG type order
(e.g. `["Fe", "Si"]`) as `element_info` to include the element line.
Omitting it produces VASP4 format.

## API list based on the implementation


### Methods of `RmcPot`

| Method | Definition line | Description |
|---|---:|---|
| `__init__()` | 30 | Set the calculation name, DAT, log and run settings. |
| `rmc_dat` | 107 | Property holding the `RmcPotDat` editor for this calculation. |
| `get_cfg_name()` | 111 | Return the current calculation name. |
| `set_cfg_name()` | 115 | Update the calculation name for the run, DAT and log. |
| `set_tag()` | 134 | Compatibility interface for calling set_xxx methods of RmcPotData. |
| `get_tag()` | 150 | Compatibility interface for calling get_xxx methods of RmcPotData. |
| `init()` | 169 | RMC-DFT begins with RMC, but the structural file starts from a VASP-based format |
| `preprocess()` | 179 | Check the input files required before running RMC_POT. |
| `postprocess()` | 263 | Postprocessing |
| `check_fnc_cutoff_consistency()` | 304 | Before running RMC_POT, check the rmin in *.fnc against the hard-sphere cutoff in *.dat |
| `run()` | 706 | Run RMC |
| `ensure_vasp5_format()` | 847 | RMC_POT lacks elemental-species information and can only generate the equivalent of a VASP4 POSCAR |

## Argument and return-value list based on source code


### `RmcPot.__init__`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `rmc_log` | `Optional[RmcPotLog]` |
| `rmc_dat` | `Optional[RmcPotDat]` |
| `config` | `Optional[Config]` |
| `cfg_name` | `Optional[str]` |
| `use_free_format` | `bool` |
| `logger` | `Optional[XLogger]` |

Return type annotation: `None`. Definition location: `rmc_pot.py:30`.

### `RmcPot.rmc_dat`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |

Return type annotation: `Not specified`. Definition location: `rmc_pot.py:107`.

### `RmcPot.get_cfg_name`

Takes only `self` and returns a `str`.

### `RmcPot.set_cfg_name`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `cfg_name` | `str` |

Return type annotation: `Not specified`. Definition location: `rmc_pot.py:115`.

### `RmcPot.set_tag`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `tag_name` | `str` |
| `args` | `Not specified` |

Return type annotation: `None`. Definition location: `rmc_pot.py:134`.

### `RmcPot.get_tag`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `tag_name` | `str` |
| `args` | `Not specified` |

Return type annotation: `Not specified`. Definition location: `rmc_pot.py:150`.

### `RmcPot.init`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `cfg_name` | `str` |

Return type annotation: `Not specified`. Definition location: `rmc_pot.py:169`.

### `RmcPot.preprocess`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |

Return type annotation: `bool`. Definition location: `rmc_pot.py:179`.

### `RmcPot.postprocess`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `log_dir` | `Optional[str]` |
| `cfg_name` | `Optional[str]` |
| `element_info` | `Optional[Union[str, Sequence[str]]]` |

Return type annotation: `bool`. Definition location: `rmc_pot.py:263`.

### `RmcPot.check_fnc_cutoff_consistency`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `cfg_name` | `Optional[str]` |

Return type annotation: `bool`. Definition location: `rmc_pot.py:304`.

### `RmcPot.run`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `cfg_name` | `Optional[str]` |
| `blocking` | `Optional[bool]` |
| `save_stdout` | `Optional[bool]` |

Return type annotation: `bool`. Definition location: `rmc_pot.py:706`.

### `RmcPot.ensure_vasp5_format`

| Argument | Type annotation |
|---|---|
| `poscar_name` | `str` |
| `element_info` | `Optional[str]` |
| `logger` | `XLogger` |

Return type annotation: `bool`. Definition location: `rmc_pot.py:847`.

### Converting CFG to VASP format

Use `rmc_util.util.cfg2poscar.cfg2poscar()` to write a named `.vasp` file from CFG. If a working `POSCAR` is needed, place it after a successful conversion.
