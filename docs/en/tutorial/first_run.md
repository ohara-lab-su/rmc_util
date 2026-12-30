# Fit the X-ray scattering data of a zeolite

Run the supplied example for 15 minutes and overlay the measured and calculated
S(Q) to find the Q ranges where they differ. Start with a single run.
If you plan to continue, select archiving in step 4 before starting the first run.

## 1. Set up a calculation directory

The Python distribution is `rmc-util` and the import name is `rmc_util`.
Obtain the RMC_POT executable separately. These commands place the launcher,
parameter script, configuration, plotting and conversion scripts in a new directory.

```bash
pip install rmc-util
mkdir ao40
cd ao40
rmc_util install
```

To use a local checkout, replace the first command with `pip install .` at the
repository root. The installer skips existing files. Save any edited copies of
`rmc.py`, `rmc_init.py` and `config.yml` before using `rmc_util install --force`,
which overwrites files. The [installation guide](../guide/installation.md)
also covers installing individual files.

## 2. Match the initial structure to the experimental data

Supply the following two files and place copies in `ao40`. The supplied
`rmc.py` expects an initial configuration. Keep the original so you can start
again from the same coordinates after the calculation updates `aaa.cfg`.

- `aaa.cfg` contains a periodic configuration with 488 Si, 12 Al, 1000 O and
  12 Na atoms in that type order.
- `SQ_AO40.txt` contains the X-ray data. After Q and S(Q), the ten weight
  columns follow the pair order Si–Si, Si–Al, Si–O, Si–Na, Al–Al, Al–O,
  Al–Na, O–O, O–Na, Na–Na.

Check these entries in `config.yml`. If `rmcp.exe` is outside the executable
search path, set `rmc_bin` to its absolute path. Adjust the thread count to
the available resources.

```yaml
element_info: ["Si", "Al", "O", "Na"]
cfg_name: "aaa"
rmc_exp_filename: "SQ_AO40.txt"
rmc_omp_num_threads: 8
rmc_bin: "rmcp.exe"
```

## 3. Choose the data range and run time

The supplied `rmc_init.py` generates a new fixed-format `aaa.dat` at launch.
You can start without a DAT. These lines are excerpts from the active settings
in `run_rmc_init()`. Keep the cutoffs, maximum displacements and final
`rmc_dat.write()` in place.

```python
rmc_dat.set_density(0.0570880440)
rmc_dat.set_time_and_save(15, 1)
rmc_dat.set_exp_range(1, 588)
rmc_dat.set_r_spacing(0.025)
rmc_dat.set_data_flags([0, 0, 1, 0])
```

The number density is 0.0570880440 atoms/Å³ and the radial bin width is
0.025 Å. The fit uses points 1–588 of one X-ray dataset. The run time is
15 minutes and the save interval is one minute. For another sample, match
the CFG type order, density, pair cutoffs, weight columns and data range.

For features that require free format, change the format selection in the new
DAT section of `rmc_init.py`. See [calculation settings](configure.md),
[input editing](input_editing.md), [constraint examples](constraints.md)
and the [input specification](../reference/rmcpot_input_explained.md).

## 4. Run once

Use these settings near the top of `rmc.py` to leave output in `ao40`.
Keep the indentation of the existing lines.
For an additional copy after each run, set `postprocess = True` before starting,
as in [continuing and comparing runs](workflow.md).

```python
auto_converge = False
postprocess = False
log_dir_rmc = None
```

If an older copy of `rmc.py` lacks this block, set the corresponding
arguments in its `run_rmc(...)` call near the end. You can omit
`log_dir_rmc` for automatic numbering.

Run this command in `ao40`.

```bash
python rmc.py
```

## 5. Check completion and evaluate the fit

Look for `END OF ATOMIC RMC++ PROGRAM` in the last run in `aaa.log`.
Check the experimental filename, point range and run time in `aaa.dat`.
Once you have verified that this run produced `aaa.hst` and `aaa.fit`,
run the following commands in the same directory.

```bash
python plot_hst.py
python plot_fit.py
```

Check whether χ² is still falling in the first plot. Close it to compare
the calculated and normalized experimental S(Q) in the next plot. Identify Q
ranges where peak positions or heights differ. Inspect pair distances in
`aaa.ppcf` as well. Assess agreement and structural validity separately from
normal termination. See [result analysis](analysis.md) and
[output files](../guide/output.md).
