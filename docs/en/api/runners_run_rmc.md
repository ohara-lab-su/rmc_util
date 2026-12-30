# `rmc_util.runners.run_rmc`

Source: `src/rmc_util/runners/run_rmc.py`. Source line numbers refer to `v0.3.0`.

## `run_rmc(config: Config, *, rmc_log: Optional[RmcPotLog]=None, rmc_dat: Optional[RmcPotDat]=None, rmc_pot: Optional[RmcPot]=None, auto_converge: Optional[bool]=False, postprocess: Optional[bool]=False, msg: Optional[str]=None, logger: Optional[Any]=None, log_dir_rmc: Optional[str]=None)`

`run_rmc()` checks the caller's `rmc_dat` and runs RMC_POT. It returns `True`
on success and `False` if `rmc_dat` is missing or the runner detects an input
or execution failure. A `KeyboardInterrupt` during execution reaches the caller.

The runner uses the current calculation name of the supplied `rmc_pot`.
If omitted, it creates [RmcPot](rmc_pot.md) with the name of `rmc_dat`.
Input checks, execution, archiving and HST lookup use that name.
The initial `Config` stays unchanged.

By default, output stays in the working directory. Enable archiving with
`postprocess=True`. Omit `log_dir_rmc` to select the next directory number
from the log history. Setting a fixed archive location with both archiving
and automatic convergence enabled raises `ValueError`.
## Run once from Python and keep a numbered copy

Use this example in the directory prepared for the [first run](../tutorial/first_run.md)
as an alternative to `python rmc.py`. It uses the local `rmc_init.py`. The
new DAT option replaces an existing DAT. To [continue a calculation](../tutorial/workflow.md),
select the existing DAT block first.

```python
from x_logger import XLogger
from rmc_util import Config, RmcPotDat
from rmc_util.runners.run_rmc import run_rmc
from rmc_init import run_rmc_init

logger = XLogger(log_level="info", logger_name="rmc")
config = Config("config.yml")
rmc_dat = RmcPotDat(config=config, logger=logger, auto_write=config.auto_write)
run_rmc_init(config=config, rmc_dat=rmc_dat, logger=logger)
ok = run_rmc(
    config=config,
    rmc_dat=rmc_dat,
    postprocess=True,
    logger=logger,
)
if not ok:
    raise SystemExit(1)
```

Pass the same `rmc_dat` used to configure the calculation. The runner creates
`rmc_log` and `rmc_pot` internally when omitted. The first archive is `log0_rmc`.
A return value of `True` indicates successful execution. This example runs
without automatic convergence checks. Follow the [analysis example](../tutorial/analysis.md)
to evaluate the fit and structure.


## Methods


### Module Function `run_rmc()`

- Definition line: 12
- Description: Check inputs, run the calculation and optionally archive its output.

## Arguments and Return Values

Arguments and return values without type annotations are marked “Not specified.” This does not imply that a function returns `None`.

### `run_rmc`

| Argument | Type annotation |
|---|---|
| `config` | `Config` |
| `rmc_log` | `Optional[RmcPotLog]` |
| `rmc_dat` | `Optional[RmcPotDat]` |
| `rmc_pot` | `Optional[RmcPot]` |
| `auto_converge` | `Optional[bool]` |
| `postprocess` | `Optional[bool]` |
| `msg` | `Optional[str]` |
| `logger` | `Optional[Any]` |
| `log_dir_rmc` | `Optional[str]` |

Return type annotation: `bool`. Definition location: `run_rmc.py:12`.
