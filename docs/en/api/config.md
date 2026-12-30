# `rmc_util.config`

Source: `src/rmc_util/config.py`

## Class `Config`

`Config` holds the initial settings. The bundled `rmc.py` passes the same
`Config("config.yml")` instance to `RmcPotDat` and `run_rmc_init()`. The
initial calculation name `cfg_name` supplies the common base name for inputs
and outputs. For example, `aaa` gives `aaa.cfg` and `aaa.dat`. The plotting
scripts [select the output file](util_resolve_plot_cfg_name.md) separately.

For a new DAT, explicit settings in the script take precedence over the
initial values. Opening an existing DAT reads its saved values. Changing
the calculation name or editing a DAT leaves the initial settings intact.
Read edited values from the [DAT editor](dat_methods.md).

### `__init__(self, yaml_path: Optional[str]=None, *, logger: Optional[XLogger]=None)`

Pass `yaml_path` to load a UTF-8 YAML mapping into this instance. Omitting
it skips the file read. An empty file keeps the defaults.
The logger reports the path used.

### `load_yaml(cls, yaml_path=None)`

This class method updates the class defaults for declared settings.
Unknown names produce
`NO SUCH VAR` and are skipped. With no argument it reads the path from
`RMC_DFT_CONFIG_YAML` and returns without loading if the variable is unset.
Loading an empty YAML file raises `AttributeError`.
Use `Config("config.yml")` to apply settings to a single instance.

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## Methods


### Methods of `Config`

| Method | Definition line | Description |
|---|---:|---|
| `__init__()` | 91 | Load settings for one instance. |
| `load_yaml()` | 112 | Set class defaults for declared settings. |

## Arguments and Return Values

Arguments and return values without type annotations are marked “Not specified.” This does not imply that a function returns `None`.

### `Config.__init__`

| Argument | Type annotation |
|---|---|
| `self` | `Not specified` |
| `yaml_path` | `Optional[str]` |
| `logger` | `Optional[XLogger]` |

Return type annotation: `Not specified`. Definition location: `config.py:91`.

### `Config.load_yaml`

| Argument | Type annotation |
|---|---|
| `cls` | `Not specified` |
| `yaml_path` | `Not specified` |

Return type annotation: `Not specified`. Definition location: `config.py:112`.
