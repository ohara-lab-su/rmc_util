# Compare settings or continue from the last structure

Use the zeolite inputs from the [first run](first_run.md).
To **compare maximum displacements**, start both calculations from the same
initial coordinates. To **extend the search by 15 minutes**, start from the
final coordinates of the first run. The choice of `aaa.cfg` for the second
run determines which comparison you make.

## Compare maximum displacements from the same starting structure

Examine how increasing the allowed displacement affects the acceptance rate
and the fit to the experimental profile.

1. Create two empty directories, `move_001` and `move_002`, and run
   `rmc_util install` in each. Place copies of the same original `aaa.cfg`
   and `SQ_AO40.txt` in both. Use the same executable, thread count, density,
   cutoffs, point range and run time.
2. In `move_001` keep the supplied 0.01 Å for all four types.
   In `move_002/rmc_init.py` change the active `set_maximum_moves` call
   inside `run_rmc_init()` as shown, in Si, Al, O, Na order.

   ```python
   rmc_dat.set_maximum_moves([0.02, 0.02, 0.02, 0.02])
   ```

3. Keep the supplied `rmc.py` settings and run `python rmc.py` once in
   each directory. Each directory keeps its own output. Check the maximum
   displacements and the other settings in the two `aaa.dat` files.
4. Run `python plot_hst.py` and `python plot_fit.py` in each directory.
   Compare peak differences over the same Q range. Use `move_001` and
   `move_002` in the [history comparison](analysis.md). Check the number of
   attempted moves too. Equal run times can give different trial counts,
   and the random moves introduce variation.

## Continue from the final structure for another 15 minutes

Start in a new `ao40` directory. Keep the structure obtained in the first
run and check how much the additional search improves the fit.

### Keep the first result

Prepare the first-run inputs. Before launching, select these settings near
the top of `rmc.py`.

```python
auto_converge = False
postprocess = True
log_dir_rmc = None
```

```bash
python rmc.py
```

If `ao40` has no numbered results yet, the first copy goes into `log0_rmc`.
Check `aaa.log` for normal termination and look for `log0_rmc/aaa.cfg`,
`log0_rmc/aaa.dat`, `log0_rmc/aaa.hst` and `log0_rmc/aaa.fit`.
The working copies remain in place.

If you already ran without archiving, save the current output separately
before launching again. Changing the setting takes effect on the next run.
Each launch rewrites `aaa.log`.

### Reuse the final configuration and the calculation settings

Keep the final `aaa.cfg` and the existing `aaa.dat` in `ao40`. Leave the
POSCAR-to-CFG block in `rmc.py` commented out. Near the start of
`run_rmc_init()` in `rmc_init.py`, uncomment the following two lines in
the existing DAT block. Keep the indentation inside the function.

```python
rmc_dat.init()
return True
```

This reads the existing format and values and returns before the section
that creates a new DAT. In this example the saved DAT specifies 15 minutes
with a one-minute save interval. The new DAT option copies an existing DAT
to `aaa.dat.bak_init` before replacing it. A subsequent replacement
overwrites this backup.

Run again from `ao40`.

```bash
python rmc.py
```

Check the second run for normal termination and verify the files in
`log1_rmc` before plotting.

```bash
python plot_fit.py log0_rmc aaa
python plot_fit.py log1_rmc aaa
```

Compare the same peaks on the two plots. [Compare χ² and acceptance rates](analysis.md) to look for
stagnation. This procedure reuses the configuration without restoring the
exact random state of an interrupted process.

## Repeat automatically until the search stalls

Once the data and DAT settings are settled and each run produces enough
history for a stopping decision, select these settings in `rmc.py` and run
`python rmc.py` once.

```python
auto_converge = True
postprocess = True
log_dir_rmc = None
```

The launcher applies `rmc_init.py` once and runs RMC_POT repeatedly with
the same settings. In each `aaa.hst` it looks for two consecutive comparisons
with relative χ² improvement below 1% and acceptance below 0.1%.
Fewer than three records cause an error. The loop has no preset limit
while the criterion remains unmet. Use `auto_converge = False` for a fixed
time budget or a calculation without experimental data.

## Choose an archive location and handle interruptions

- Automatic numbering starts with `log0_rmc`, then `log1_rmc`. The next
  number is one above the highest existing `logN_rmc` number, retaining
  the digit width. For example, `log007_rmc` is followed by `log008_rmc`.
- For a single run with a named destination, set `postprocess = True`
  and choose a name such as `rmc_log_dir: "ao40_first"` in `config.yml`.
  In `rmc.py` comment out `log_dir_rmc = None` and enable
  `log_dir_rmc = config.rmc_log_dir`. Use an unused directory name because
  files with matching names are overwritten. Automatic repetition with
  archiving requires automatic numbering.
- The copy includes available files such as `rmc_init.py`, DAT, CFG, log,
  FIT, HST, PPCF, FNC and TOP. Keep the original initial configuration,
  `config.yml`, `rmc.py` and `SQ_AO40.txt` separately.
- If input validation or the FNC and cutoff check fails, neither the run
  nor the copy starts. On Ctrl+C during execution, the launcher waits up
  to ten seconds for RMC_POT to exit and stops it if necessary. With
  archiving enabled it attempts to copy the partial files. The launcher
  exits with status 130. Failed runs can also leave output. Check file
  timestamps, the end of the log and the CFG before continuing.

For integration into your own program, see the [Python example](../api/runners_run_rmc.md),
[execution and archiving](../api/rmc_pot.md) and
[history analysis](../api/rmc_pot_hst.md).
