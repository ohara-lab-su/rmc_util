# Moving from v0.2.21 to v0.3.0 and comparing outputs

The workflow still prepares a DAT from the distributed example and starts the
calculation with `rmc.py`. The input and analysis code changed extensively.
The example produces the same fixed and free DAT files as before. Check the
following calls when reusing existing scripts.

## Updating scripts

- **Format check.** Change `if dat.is_free_format:` to
  `if dat.is_free_format():`. Without parentheses the method itself evaluates
  to true even for a fixed DAT. To choose a format for a new file, call
  `init()` before checking it. The `rmc_init.py` distributed in v0.3.1 and later
  uses this method and requires library version v0.3.0 or later.
- **Calculation name.** `Config.cfg_name` supplies the initial name.
  After `set_cfg_name()`, call `get_cfg_name()` on the relevant `RmcPotDat`
  or `RmcPot` object. Shared settings stay unchanged. Passing an empty YAML
  file to `Config.load_yaml()` now preserves the defaults.
- **Datasets.** The former `add_experiment()` is no longer public.
  For additional datasets, start with a DAT containing the required records.
  `set_exp_filename()` and `set_exp_range()` edit existing records.
- **Plots.** Replace `Config.resolve_plot_cfg_name(".fit")` with the
  [plot selection function](../api/util_resolve_plot_cfg_name.md).

```python
from rmc_util.util.resolve_plot_cfg_name import resolve_plot_cfg_name

cfg_name = resolve_plot_cfg_name(".fit")
```

The distributed `plot_fit.py`, `plot_hst.py`, `plot_ppcf.py` and
`plot_ppcf2.py` use this function. Upgrading the package leaves local copies
in place. To preserve edits, run a command such as `rmc_util install plot_fit.py`
in an empty directory and transfer the relevant changes to your copy.
`--force` overwrites a file of the same name. Keep your sample-specific
`rmc_init.py` and `config.yml`.

## Multiple datasets and EXAFS

When [editing datasets](../api/dat_methods.md), count from zero in GR, ND,
XRD and EXAFS order in a fixed DAT, or in `[ EXP ]` order in a free DAT.
After opening a DAT with one ND dataset followed by one EXAFS dataset,
these calls change only the point range of the second dataset.

```python
dat.set_exp_range(3, 77, exp_index=1)
dat.write()
```

Point numbers start at one and include both ends. Omitting `exp_index` selects
the first dataset. Fixed-format edits follow the record layout, preserving the
EXAFS bin range and k exponent. In a free DAT, replacing EXAFS `K-RANGE`
with point numbers preserves the radial limits. To retain multiple records,
open an existing DAT and edit them without reselecting types with `set_data_flags()`.

## Comparison with the previous version

The comparison used Python 3.12.11 and the examples from v0.2.21 and v0.3.0.
Run the following command in the repository root to repeat the regression checks.

```sh
python -m pytest -q tests/test_release_compatibility.py
```

| Operation | Conditions and result |
| --- | --- |
| Create a DAT | Using `scripts/config.yml` and `run_rmc_init()`, fixed, free and `None` (free for this example) each matched the old output under both immediate and deferred saving. |
| Edit a DAT | After reopening, change the point range to 3–77 and the filename to `observed.dat`. The entire file matched in all six cases. The tests also check write timing and protection against conflicting format requests. |
| Convert FIT values | Distinct calculated, renormalized and original experimental columns check the value and order of `S = F + 1` for each series. |

The tests compare whole-file SHA-256 digests from v0.2.21, detecting even
changes to numerical formatting and line endings. Separate comparisons
outside these seven tests matched 88 values read from fixed and free DAT files,
backups during DAT recreation, and FNC and TOP files after saving and editing.
These checks cover input preparation and data handling. They do not compare
the optimization trajectory or final structure from RMC_POT.
