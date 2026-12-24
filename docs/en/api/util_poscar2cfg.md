# `rmc_util.util.poscar2cfg`

Source: `src/rmc_util/util/poscar2cfg.py`

Accepts VASP5 input with an element-symbol line and Direct or Cartesian
coordinates. CFG type order follows the input atom counts and coordinate blocks.
`vasp_util.VaspPoscar` supplies fractional coordinates and `rmc_dft` writes
the CFG file.

## Functions

- `contcar2cfg(cfg_name, logger=None)` reads `CONTCAR` in the working directory.
- `poscar2cfg(cfg_name, poscar_name=None, logger=None)` reads the specified file.
  When the input name is omitted, it reads `POSCAR` in the working directory.
- `vasp2cfg(vasp_name, cfg_name=None, logger=None)` reads `<vasp_name>.vasp`.
  When `cfg_name` is omitted, it uses the input basename.

The functions return `True` after writing the CFG, or `False` if the input
is missing or cannot be opened.

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
