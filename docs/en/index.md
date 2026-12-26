# rmc_util

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/rmc_util/en/)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/rmc_util/ja/)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

`rmc_util` is a Python package for preparing RMC_POT inputs, running
calculations, and examining structural results and scattering fits.
It uses a separate RMC_POT executable, an initial CFG, and experimental
scattering data for the sample.

| Goal | Tools |
| --- | --- |
| Run a standalone RMC calculation | Set DAT parameters with `RmcPotDat` and run `python rmc.py` |
| Examine the results | Use `RmcPotFit` to compare experimental and calculated values and `RmcPotHst` to follow the objective function |
| Alternate RMC and DFT | `rmc_dft` alternates RMC_POT and VASP, with `rmc_util` and `vasp_util` handling each calculation |

The [first calculation](tutorial/first_run.md) guide shows how to match the
CFG and DAT basenames to the executable and experimental data.
[Classical potentials](potentials.md) describes the inputs for each evaluator.

## Find your next step

- [Start with worked inputs](tutorial/dat_cases.md) for fixed and free CCl₄ and Ar DAT files.
- [Choose a DAT method](api/dat_methods.md) by task, format and call order.
- [Connect the packages](guide/integrations.md) from Packmol through VASP and coupled RMC–DFT.
- [Changelog](https://github.com/ohara-lab-su/rmc_util/blob/main/CHANGELOG.md)

```{toctree}
:maxdepth: 2

User Guide <guide/index>
Tutorial <tutorial/index>
Classical potentials <potentials>
PuReMD implementation and reconstruction <puremd>
xreac selection, implementation and reproduction <xreac>
API Reference <api/index>
RMC Theory and File Formats <reference/index>
```
