# `rmc_util.rmc_pot_fit`

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

Source `src/rmc_util/rmc_pot_fit.py`

## Class `RmcPotFit`

Reads RMC_POT `.fit` tables in file order. Access the original numeric
columns through `datasets[dataset_name][column_heading]`.

### `__init__(self, *, fit_name: Optional[str] = None, cfg_name: Optional[str] = None, config: Optional[Config] = None, logger: Optional[Any] = None)`

`fit_name` is the filename with its extension. `cfg_name` is the calculation name.
`config` supplies the default calculation name, and `logger` receives log messages.

### `read_fit(self, filename: Optional[str] = None) -> bool`

Reads all datasets and returns `True` on success. Omitting the filename
uses the filename from initialization.

### `get_column(self, column: Union[str, int] = 2, *, dataset: Optional[str] = None) -> List[float]`

Selects a column by its heading or one-based index. The default is the
first dataset’s second column. Pass a key from `datasets` to select a table.

### `get_S_calc()` / `get_S_exp()` / `get_S_exp_original()` / `as_dict()`

The S(Q) getters return F(Q) + 1 from the first F(Q) table. When no F(Q)
table is present, they use the corresponding calculated or experimental
column from the first S(Q) table. `as_dict()` retains the existing keys.
