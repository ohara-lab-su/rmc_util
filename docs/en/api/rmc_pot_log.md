# `rmc_util.rmc_pot_log`

Source: `src/rmc_util/rmc_pot_log.py`

## Class `RmcPotLog`

Reads RMC_POT log files and provides calculation status and statistics.

### `__init__(self, config: Optional[Config]=None, logger: Optional[XLogger]=None, *, cfg_name: Optional[str]=None, log_filename: Optional[str]=None)`

When a config instance is supplied, cfg_name is not required.

Args:
    config (Config): The shared Config() instance.
    logger (XLogger): The shared XLogger() instance.
    cfg_name (str):
    log_filename (str): Specify the log filename when RMC output is redirected to a job log.
                        Otherwise, the log filename is cfg_name.log.

### `load_log(self, log_filename: str=None)`

Read the log file if it exists and
store its contents in self._log_lines.
(The complete file contents are retained.)

### `set_cfg_name(self, cfg_name: str)`



### `get_cfg_name(self)`



### `is_finished(self)`

Determine whether the final RMC section of the log completed successfully.

- No RMC section appears       → False
- The final RMC section has only a start marker   → False
- The final RMC section has start and end markers   → True

Here, “final” refers to the last
RMC_POT++ program ... start block in the log.

### `get_num_rmc_block(self)`

Return the number of RMC sections (start blocks) in the log.
An incomplete block is also counted.

### `get_num_rmc_loop(self, block_index: int)`

Count the loops in an RMC block.
Args:
    block_index:

Returns:

### `get_generated(self, block: int, loop: int)`



### `get_tried(self, block: int, loop: int)`



### `get_accepted(self, block: int, loop: int)`



### `get_chi2_tot(self, block: int, loop: int)`

The name uses tot to align with Hst terminology (formerly global).
(Take care when comparing the meaning of the values.)

Possibly
log side (global)
hst side (total)
refer to the same quantity.

Args:
    block:
    loop:

Returns:

### `get_chi2_dataset(self, block: int, loop: int)`

dataset refers to an individual dataset rather than the global value.

Previously,
Hst uses set1 (specific set)
The log uses dataset (individual set)
The statistical populations may differ.

Args:
    block:
    loop:

Returns:

### `get_rw(self, block: int, loop: int)`



### `get_tried_per_generated(self, block: int, loop: int)`



### `get_accepted_per_tried(self, block: int, loop: int)`



### `clear(self, cfg_name: str)`

Remove RMC_POT output files.

Args:
    cfg_name (str):

Returns:

### `remove_file(self, filename: str)`

Remove the specified file from the current working directory.

Args:
    filename (str): Filename to remove (relative or absolute path).

### `collect_result(self)`



### `backup_result(self, log_dir: Optional[str]=None, cfg_name: Optional[str]=None)`

Copy RMC log files to the specified directory.

Args:
    log_dir (str): Directory to copy the log files to.
    cfg_name (str): Name of the configuration file.


## API listing

### `RmcPotLog` methods

| Method | Definition line | Description (first line of docstring) |
|---|---:|---|
| `__init__()` | 23 | When a config instance is supplied, cfg_name is not required. |
| `load_log()` | 79 | Read the log file if it exists and |
| `set_cfg_name()` | 114 | — |
| `get_cfg_name()` | 124 | — |
| `is_finished()` | 536 | Determine whether the final RMC section of the log completed successfully. |
| `get_num_rmc_block()` | 567 | Return the number of RMC sections (start blocks) in the log. |
| `get_num_rmc_loop()` | 575 | Count the loops in an RMC block. |
| `get_generated()` | 599 | — |
| `get_tried()` | 609 | — |
| `get_accepted()` | 619 | — |
| `get_chi2_tot()` | 629 | The name uses tot to align with Hst terminology (formerly global). |
| `get_chi2_dataset()` | 651 | dataset refers to an individual dataset rather than the global value. |
| `get_rw()` | 672 | — |
| `get_tried_per_generated()` | 678 | — |
| `get_accepted_per_tried()` | 692 | — |
| `clear()` | 710 | Remove RMC_POT output files. |
| `remove_file()` | 755 | Remove the specified file from the current working directory. |
| `collect_result()` | 774 | — |
| `backup_result()` | 777 | Copy RMC log files to the specified directory. |

## Argument and return type annotations

### `RmcPotLog.__init__`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `config` | `Optional[Config]` |
| `logger` | `Optional[XLogger]` |
| `cfg_name` | `Optional[str]` |
| `log_filename` | `Optional[str]` |

Return type annotation: `None`。Defined at: `src/rmc_util/rmc_pot_log.py:23`。

### `RmcPotLog.load_log`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `log_filename` | `str` |

Return type annotation: `None`。Defined at: `src/rmc_util/rmc_pot_log.py:79`。

### `RmcPotLog.set_cfg_name`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `cfg_name` | `str` |

Return type annotation: `None`。Defined at: `src/rmc_util/rmc_pot_log.py:114`。

### `RmcPotLog.get_cfg_name`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |

Return type annotation: `str`。Defined at: `src/rmc_util/rmc_pot_log.py:124`。

### `RmcPotLog.is_finished`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |

Return type annotation: `bool`。Defined at: `src/rmc_util/rmc_pot_log.py:536`。

### `RmcPotLog.get_num_rmc_block`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |

Return type annotation: `int`。Defined at: `src/rmc_util/rmc_pot_log.py:567`。

### `RmcPotLog.get_num_rmc_loop`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `block_index` | `int` |

Return type annotation: `int`。Defined at: `src/rmc_util/rmc_pot_log.py:575`。

### `RmcPotLog.get_generated`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `block` | `int` |
| `loop` | `int` |

Return type annotation: `Optional[int]`。Defined at: `src/rmc_util/rmc_pot_log.py:599`。

### `RmcPotLog.get_tried`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `block` | `int` |
| `loop` | `int` |

Return type annotation: `Optional[int]`。Defined at: `src/rmc_util/rmc_pot_log.py:609`。

### `RmcPotLog.get_accepted`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `block` | `int` |
| `loop` | `int` |

Return type annotation: `Optional[int]`。Defined at: `src/rmc_util/rmc_pot_log.py:619`。

### `RmcPotLog.get_chi2_tot`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `block` | `int` |
| `loop` | `int` |

Return type annotation: `Optional[float]`。Defined at: `src/rmc_util/rmc_pot_log.py:629`。

### `RmcPotLog.get_chi2_dataset`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `block` | `int` |
| `loop` | `int` |

Return type annotation: `Optional[float]`。Defined at: `src/rmc_util/rmc_pot_log.py:651`。

### `RmcPotLog.get_rw`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `block` | `int` |
| `loop` | `int` |

Return type annotation: `Optional[float]`。Defined at: `src/rmc_util/rmc_pot_log.py:672`。

### `RmcPotLog.get_tried_per_generated`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `block` | `int` |
| `loop` | `int` |

Return type annotation: `Optional[float]`。Defined at: `src/rmc_util/rmc_pot_log.py:678`。

### `RmcPotLog.get_accepted_per_tried`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `block` | `int` |
| `loop` | `int` |

Return type annotation: `Optional[float]`。Defined at: `src/rmc_util/rmc_pot_log.py:692`。

### `RmcPotLog.clear`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `cfg_name` | `str` |

Return type annotation: `None`。Defined at: `src/rmc_util/rmc_pot_log.py:710`。

### `RmcPotLog.remove_file`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `filename` | `str` |

Return type annotation: `bool`。Defined at: `src/rmc_util/rmc_pot_log.py:755`。

### `RmcPotLog.collect_result`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |

Return type annotation: `Not annotated`。Defined at: `src/rmc_util/rmc_pot_log.py:774`。

### `RmcPotLog.backup_result`

| Argument | Type annotation |
|---|---|
| `self` | `Not annotated` |
| `log_dir` | `Optional[str]` |
| `cfg_name` | `Optional[str]` |

Return type annotation: `Not annotated`。Defined at: `src/rmc_util/rmc_pot_log.py:777`。

