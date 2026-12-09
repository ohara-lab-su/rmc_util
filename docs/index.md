# rmc_util

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/rmc_util/en/)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/rmc_util/ja/)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

`rmc_util` is the **Python package that provides the RMC_POT stage of the integrated RMC–DFT workflow**. RMC–DFT aims to combine atomic structure modeling against experimental data with DFT relaxation, machine-learned potentials, and classical molecular dynamics (MD).

In the current workflow, `rmc_dft` alternates RMC_POT and VASP, while `rmc_util` handles RMC input, execution, analysis, and structure conversion. It also supports standalone RMC_POT calculations. [Goals, design, and current capabilities](en/guide/architecture.md#rmc-dft-design)

The coupled workflow is distributed as `rmc_dft`, and the VASP tools are available separately as `vasp_util`. [rmc_dft on PyPI](https://pypi.org/project/rmc-dft/) · [vasp_util on PyPI](https://pypi.org/project/vasp-util/) · [Ohara Lab software](https://ohara-lab-su.github.io/)

Version 0.1.27 defaults to CIF atom-site order for element blocks when converting to POSCAR. Use `--sort` for the previous alphabetical order. [Structure conversion commands](en/guide/installation.md#structure-conversion)

[Structure conversion](en/guide/installation.md#structure-conversion) · [X-ray setup examples](en/tutorial/input_editing.md#xray-dat) · [FNC setup](en/guide/constraints.md#fnc-dat-api) · [Non-periodic calculations](en/guide/input.md#noper-calculation)

```{toctree}
:maxdepth: 2

User Guide <guide/index>
Tutorial <tutorial/index>
API Reference <api/index>
RMC Theory and File Formats <reference/index>
```
