# `rmc_util.util.resolve_plot_cfg_name`

<!-- K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## `resolve_plot_cfg_name(result_suffix: str) -> str`

When the calculation name is omitted, the plotting scripts use this function
to select an output in the working directory. Pass `.fit` for `plot_fit.py`,
`.hst` for `plot_hst.py` and `.ppcf` for `plot_ppcf.py` or `plot_ppcf2.py`.
An explicit calculation name bypasses the search.

```python
from rmc_util.util.resolve_plot_cfg_name import resolve_plot_cfg_name

cfg_name = resolve_plot_cfg_name(".fit")
```

For example, if `sample.dat` and `sample.fit` are the only matching pair and
the first two rules do not apply, the call returns `"sample"`. The function
compares filenames without reading or writing DAT contents.

1. If `aaa` has an output with the requested suffix, return `"aaa"`.
2. If `config.yml` specifies `cfg_name` and that output exists, return that name.
3. If exactly one DAT has an output with the same base name, return that name.
4. If only one output has the requested suffix, return its base name.

Missing output raises `FileNotFoundError`. If several candidates remain,
`ValueError` lists them. See the [plotting instructions](../guide/installation.md)
for how to select a calculation explicitly.
