# rmc_util

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/rmc_util/en/)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/rmc_util/ja/)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

`rmc_util` is the **Python package that provides the RMC_POT stage of the integrated RMC–DFT workflow**. RMC–DFT aims to combine atomic structure modeling against experimental data with DFT relaxation, machine-learned potentials, and classical molecular dynamics (MD).

In the current workflow, `rmc_dft` alternates RMC_POT and VASP, while `rmc_util` handles RMC input, execution, analysis, and standalone CFG reading. `rmc_dft` handles conversion between CFG and POSCAR. It also supports standalone RMC_POT calculations. [Goals, design, and current capabilities](guide/architecture.md#rmc-dft-design)

The coupled workflow is distributed as `rmc_dft`, and the VASP tools are available separately as `vasp_util`. [rmc_dft on PyPI](https://pypi.org/project/rmc-dft/) · [vasp_util on PyPI](https://pypi.org/project/vasp-util/) · [Ohara Lab software](https://ohara-lab-su.github.io/)

Version 0.1.28 makes immediate and deferred DAT saving consistent across both formats. {ref}`DAT saving and call order <rmc-dat-save-order>`

Version 0.1.27 defaults to CIF atom-site order for element blocks when converting to POSCAR. Use `--sort` for the previous alphabetical order. [Structure conversion commands](guide/installation.md#structure-conversion)

[Structure conversion](guide/installation.md#structure-conversion) · {ref}`X-ray setup examples <xray-weights>` · [FNC setup](guide/constraints.md#fnc-dat-api) · [Non-periodic calculations](guide/input.md#noper-calculation)

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

**v0.2.4** selects how a compatible RMC_POT executable responds to a PuReMD QEq warning.
[Compatible executables and setup](puremd.md)

**v0.2.1** `rmc_util` now includes a periodic ReaxFF evaluator and persistent worker using xreac 0.10.0. We modified RMC_POT++ v2023.1 in C++ to create an rmc_util-compatible build that evaluates whole-cell energies during RMC trials. [xreac selection, implementation and reproduction](xreac.md)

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
