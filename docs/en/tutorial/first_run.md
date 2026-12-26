# First RMC Calculation

RMC_UTIL runs RMC_POT through `rmc.py` and `rmc_init.py` placed in a calculation directory. Install the RMC_UTIL Python package and prepare the RMC_POT executable separately.

## 1. Install the package

```bash
pip install rmc-util
```

To install from a repository checkout, run `pip install .` at the repository root. The distribution name is `rmc-util`; the Python import name is `rmc_util`.

## 2. Deploy the calculation scripts

Change to the calculation directory and run:

```bash
rmc_util install
```

This places `rmc.py` (launcher), `rmc_init.py` (calculation parameters), `config.yml` (launcher configuration), and the plotting and structure conversion scripts in the current directory. Existing files are not overwritten by default. `rmc_util install --force` overwrites existing files, including edited copies of `rmc_init.py` and `config.yml`. See the [installation guide](../guide/installation.md).

## 3. Prepare inputs and the execution environment

Edit the deployed `config.yml` for your calculation and prepare the initial atomic configuration `.cfg`, experimental data, and RMC_POT executable. When structural constraints are used, also check the corresponding FNC or topology inputs.

For example, if the calculation directory contains `sample.cfg`, set
these keys in `config.yml` and substitute the path to your executable.

```yaml
cfg_name: sample
rmc_bin: /path/to/rmcp.exe
```

`cfg_name` is the basename without an extension. The corresponding input
is `sample.dat`. Have the initial CFG and the experimental files referenced
by the DAT in place before launching. See [input files](../guide/input.md) for `.cfg` and `.dat` formats and the [input-format reference](../reference/rmcpot_input_explained.md) for RMC_POT specifications.

## 4. Configure the calculation in `rmc_init.py`

The `run_rmc_init()` function in `rmc_init.py` configures `RmcPotDat`. Initialize a fixed-format or free-format `.dat` file with `rmc_dat.init()`, then set number density, cutoffs, maximum displacements, and structural constraints through the same Python API.

The bundled script generates a fresh fixed-format DAT. The bundled example uses a CFG with Si, Al, O, and Na in that order. It uses points 1–588 from `SQ_AO40.txt`, whose columns give Q, S(Q), and ten partial scattering weights. When a feature requires free format, select it near the top of `rmc_init.py` and enable the relevant settings. To use a saved `sample.dat`, enable `rmc_dat.init()` and `return True`
in the existing-input block at the start of `run_rmc_init()`. This loads
the format and calculation parameters from the saved DAT and returns before
the bundled new-input settings are applied. [Configuration](configure.md) · [Input editing](input_editing.md) · [Constraint examples](constraints.md)

## 5. Run the calculation

```bash
python rmc.py
```

The launcher reads `Config("config.yml")`, constructs `RmcPotLog` and `RmcPotDat`, applies settings through `run_rmc_init()`, and calls `run_rmc()`. The `auto_converge` and `postprocess` arguments control execution independently of the `.dat` file format. See the [execution workflow](workflow.md).

## 6. Inspect the outputs

Evaluate normal termination, attempted and accepted moves, the objective-function history, agreement with experimental data, and satisfaction of structural constraints separately. Normal termination does not establish structural convergence. See [result analysis](analysis.md) and the [output guide](../guide/output.md).
