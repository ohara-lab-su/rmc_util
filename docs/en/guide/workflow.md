# Calculation workflow

1. Install `rmc-util` and deploy `rmc.py`, `rmc_init.py`, `config.yml`, and the plotting and structure conversion scripts with `rmc_util install`.
2. Edit `config.yml` and `rmc_init.py` for the intended material and calculation.
3. Prepare the structure (`.cfg`), RMC_POT settings (`.dat`), experimental profiles, and any required FNC or topology files.
4. Run `python rmc.py` in the calculation directory.
5. Inspect the logs and output files. Use the result-analysis classes when integrating into Python workflows.

`RmcPot.preprocess()` checks required inputs; it does not generate an initial structure automatically. `RmcPot.postprocess()` collects and archives RMC results. The standalone runner archives results when postprocessing is explicitly enabled. For coupled calculations, `rmc_dft` assigns the shared sequence number and transfers the CFG structure to POSCAR.

See [the first-run tutorial](../tutorial/first_run.md).

## Standalone runs and continuation

`rmc.py` calls `rmc_init.py` at each launch. To continue, use the existing CFG and select reuse explicitly in the init file if needed for the DAT. Standalone calculations leave their outputs in the working directory. To archive, call `RmcPot.postprocess(log_dir=...)` or enable `postprocess=True` in the launcher.

The archive contains the DAT, CFG, RMC log, and any available analysis output. If the runner has no explicit archive path, it numbers the archive from existing `logN_rmc` directories. On Ctrl+C it waits up to ten seconds for the solver to exit, stops it if still running, and then archives the available results. Configure the next standalone run in its init before launching again. Shared numbering, live selection of numbered init files, and restart-stage selection are provided by `rmc_dft`.
