# Build and reconstruct RMC_POT with PuReMD

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/rmc_util/en/puremd.html)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/rmc_util/ja/puremd.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/en/puremd.html)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

## What this release implements

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

`rmc_util` prepares inputs for the PuReMD build of RMC_POT++. The optional Linux reconstruction on GitHub produces RMC_POT
`2023.1` with PuReMD integration patch `2`.
The central change is **whole-cell ReaxFF evaluation and trial acceptance inside RMC_POT**. Its C++ code calls the serial PuReMD C API in the same process. `rmc_init.py` generates the free-format DAT. The existing `rmc.py` launcher starts the executable selected by `rmc_bin` in `config.yml`. The v0.2.1 Python/xreac route uses a separate build that exchanges JSON with a persistent Python worker. [Python/xreac implementation](xreac.md)

## RMC_POT C++ changes

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

The current ReaxFF implementation using PuReMD is in `v2023.1_ReaxFF/Source/`.
From the [rmcpot_relaxFF](https://github.com/ohara-lab-su/rmcpot_relaxFF)
root, run `./v2023.1_ReaxFF/build_rmc_pot.sh` and set `rmc_bin` in
`config.yml` to the absolute path of
`v2023.1_ReaxFF/bin/rmcp_puremd_agc.exe`. Use the dedicated
`set_puremd_potential()` method to configure this potential. For the LAMMPS edition, select `rmcp_lammps_agc.exe` and use
`set_lammps_potential()` and `set_lammps_debug()` (rmc-util 0.2.11).
The PuReMD edition in rmcpot_relaxFF v0.1.0 defaults to `STOP` on a QEq
iteration-limit warning. The source line references below follow the reconstruction patch baseline, commit
`5aeba4096d22d703dee1d3198c802a628c41cf73`.

| File | Change |
|---|---|
| `global.cpp:89`, `classes1.h`, `RunParams.cpp:4972,5506,7720` | Declare, read, validate, and save `USE-PUREMD`, `PUREMD-FILE`, `PUREMD-SIGMA`, `PUREMD-TOTAL-CHARGE`, and `PUREMD-DEBUG` in `[GENERAL]`. PuReMD is off by default. The parser rejects nonzero total charge, invalid sigma, and conflicts with AENET or built-in energy terms. |
| `RMC_POT.cpp:568,693` | Reject PuReMD selection with an executable built without support. After loading the initial configuration, expand `CHEMICAL-SYMBOLS` using per-type atom counts and compute the initial reference U₀. |
| `PuReMDPotential.h`, `PuReMDPotential.cpp` | `Start` maps element symbols to ffield atom-type indices. `Evaluate` converts all coordinates, initializes or reuses the C API handle, and obtains the finite whole-cell potential energy. |
| `RMC_POT.cpp:2215,2384,2396,2505,2628,3140,3181,3763` | Evaluate the candidate after the distance checks. Use ΔU in the potential test, log the decision and reason, and commit the candidate U only after final acceptance. An evaluation error restores trial coordinates and the neighbor grid and ends the run with a nonzero status. |
| `RMC_POT.cpp:1042` | Correct the bond-valence-sum member reference used when compiling AGC with AENET. PuReMD and AENET runs use separate DATs and executables. |
| `Makefile_puremd`, `build_rmc_pot.sh` | Include the original `Makefile` and add `_PUREMD`, the adapter, and version-specific dynamic linking. Pass `AGC=0` and leave `AENET`, `I32`, and `NOPER` unset. Install the executable as `rmcp_puremd_agc.exe` after checking the link. |

### Coordinates, charge, and the reference energy

The adapter supports a neutral periodic cubic cell with a fixed atom count and type order. For centered, reduced RMC coordinates x and half-side h [Å], it sends (x+1)h with a cell of side 2h and angles of 90°. It calls `setup2` once and reuses the handle with `reset2` for later evaluations. With `nsteps=0`, `simulate` evaluates step zero. `get_system_info` returns the whole-cell potential energy [kcal/mol]. For configurations containing H, the adapter sets `hbond_cutoff=7.5` Å. The adapter checks that the returned potential energy is finite.

QEq solves the stationarity condition of E(q)=χᵀq+qᵀHq/2 subject to fixed total charge. The pinned PuReMD build solves two linear systems iteratively by default. `reset2` reuses working arrays for an unchanged atom count. The adapter sets `cm_init_guess_extrap1=5` and `cm_init_guess_extrap2=5` to start both solves from zero, so trial history in those arrays does not seed a later evaluation. PuReMD manages the charge solve and its stopping rule. [Pinned reset2 implementation](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem/puremd.c#L627-L740) · [QEq initial guesses](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem/charges.c#L336-L415)

The following excerpts come from three points in the trial loop.

```cpp
// RMC_POT.cpp:2396  Configuration after the distance checks
puremd_energy_trial = puremd.Evaluate(config.positions);

// RMC_POT.cpp:2517  Exponent for the shared potential test
const double delta_u = puremd_energy_trial - puremd_energy_accepted;
chidiff = -0.5 * (delta_u / puremd_sigma_squared);

// RMC_POT.cpp:3181  Final acceptance of an atomic move
puremd_energy_accepted = puremd_energy_trial;
```

Ordinary trials proceed from the potential test to the existing data and constraint test. A data-only move leaves U unchanged. The unit of σ² is kcal/mol and energies apply to the whole cell. `PUREMD_TRIAL` records `U_before`, `U_trial`, `delta_U`, `U_after`, `reason`, and `updated`. A cutoff rejection before evaluation shows `NA` for the trial energy and ΔU. Energy and data rejections leave `U_after=U_before` and `updated=0`.

## Optional source reconstruction from the original Linux v2023.1

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

Use this procedure if you have the original Linux distribution and need to
create a PuReMD-enabled source tree. The current
`rmcpot_relaxFF/v2023.1_ReaxFF` already contains the ReaxFF overlay.
The standalone reconstruction below uses the former directory name
`v2023.1_PuReMD`. Apply the patch only to
a fresh copy of the original distribution. Generate inputs with `rmc_init.py`
and run calculations with `rmc.py`.

{download}`Optional patch for the original Linux release <../../reproduction/puremd/rmc_pot-2023.1.patch>`.

Set `RMC_FILES` to the absolute path of the corrected GitHub source tree.
Use the patch and checksum manifests from the same revision in the
[reconstruction directory](https://github.com/ohara-lab-su/rmc_util/tree/main/reproduction/puremd).
The restored executable reports `VERSION 2023.1` and `PuReMD integration patch: 2` at startup.
The PyPI v0.2.4 distribution contains the earlier reconstruction files. Set `ARCHIVE` to the absolute path of `Source_RMC_POT_lin_2023.1.tar.gz` from the [official RMC_POT distribution](https://www.szfki.hu/~nphys/rmc%2B%2B/). The following commands use a new `$HOME/rmcpot/v2023.1_PuReMD` directory.

```bash
(
    set -eu
    rec="$RMC_FILES/reproduction/puremd"
    dest="$HOME/rmcpot/v2023.1_PuReMD"
    printf '%s  %s\n' ca52a58c8c7de11dc8a95c4000b19363990706ee999d5220b95398deb055fa30 "$ARCHIVE" | sha256sum -c -
    mkdir -p "$HOME/rmcpot"
    mkdir "$dest"
    tar -xzf "$ARCHIVE" -C "$dest"
    cd "$dest"
    export GIT_CEILING_DIRECTORIES="$(cd .. && pwd -P)"
    sha256sum -c "$rec/original.sha256"
    git apply --check "$rec/rmc_pot-2023.1.patch"
    git apply "$rec/rmc_pot-2023.1.patch"
    sha256sum -c "$rec/compatible.sha256"
)
```

The recorded Linux environment is zaiene-hpcs2024, AlmaLinux 8.7 x86_64, GCC/G++ 8.5.0, GNU Make 4.2.1, and Intel oneAPI MKL 2023.2.0. The build also uses Autoconf, Automake, Libtool, zlib development headers, `curl`, `unzip`, `readelf`, `ldd`, and `sha256sum`. PuReMD is pinned to public commit **7276c1545a029ae438f0a6bbc2f4a2147822695c**, after `v1.0-rc1`. This version provides the serial C API needed for `setup2`, `reset2`, and energy and charge retrieval. The local symlink `v7276c1545` resolves to that commit. The {download}`detailed verification record <../../README_PuReMD.md>` covers release identification and existing installations.

The example below uses a new library directory and keeps the original archive and source checksum manifest in `~/pubRemod/`.

```bash
(
    set -euo pipefail
    rec="$RMC_FILES/reproduction/puremd"
    rev=7276c1545a029ae438f0a6bbc2f4a2147822695c
    mkdir "$HOME/pubRemod"
    cd "$HOME/pubRemod"
    cp "$rec/env_puremd.sh" "$rec/build_puremd.sh" .
    zip="PuReMD-$rev.zip"
    curl --fail --location "https://github.com/msu-sparta/PuReMD/archive/$rev.zip" -o "$zip.part"
    printf '%s  %s\n' 604fe7471ec9416a0170bcc1f2dee05666e1ab82477cc64fce04f65305738c9d "$zip.part" | sha256sum -c -
    mv "$zip.part" "$zip"
    unzip -q "$zip"
    ln -s "PuReMD-$rev" v7276c1545
    source ./env_puremd.sh
    (cd "$PUREMD_ROOT" && find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum) \
        > "PuReMD-$rev.sources.sha256"
    bash ./build_puremd.sh
    bash "$HOME/rmcpot/v2023.1_PuReMD/Source/build_rmc_pot.sh"
)
```

`build_puremd.sh` builds the upstream `lib/libpuremd.la` target using `--enable-serial=yes --enable-openmp=no --enable-shared --disable-static`. `build_rmc_pot.sh` checks the resolved `libpuremd.so.1` and RPATH using `ldd -r` and `readelf -d`. Set the MKL path in the environment script to match the installation on the target machine. The distribution includes the patch and build scripts.

## Generate the input and inspect a run

Select `use_free_format=True`, `prefer_existing=False`, and CFG-ordered `CHEMICAL-SYMBOLS` in `rmc_init.py`. Use `FNC-TYPE=NONE`, zero swap rate, total charge 0 e, and select PuReMD as the sole potential. The example uses the verification weight of `sigma=0.10`.

```python
rmc_dat.set_puremd_potential(force_field="ffield", sigma=0.10, total_charge=0.0)
```

Check `USE-PUREMD`, `PUREMD-FILE`, `PUREMD-SIGMA`, and `PUREMD-TOTAL-CHARGE` in the generated DAT. A relative `PUREMD-FILE` path resolves from the run directory. Set `rmc_bin` in `config.yml` to the absolute path of `rmcp_puremd_agc.exe`, source `~/pubRemod/env_puremd.sh` for the shared-library environment, and launch with `python rmc.py`. {ref}`DAT and input examples <reaxff-puremd>`

Earlier builds ran same-coordinate comparisons against xreac, a 12-generated-move trial, and a check that rejection preserves the reference U. Verification of the current DAT route covers input generation and reloading, compilation on HPC, and dynamic linking. Trial execution with the current executable and accuracy of inferred structures remain unverified. Conditions and numerical results are in the verification history of the {download}`detailed verification record <../../README_PuReMD.md>`.

(puremd-charge-model-en)=
### Select the PuReMD charge model

Set `rmc_bin` in `config.yml` to a PuReMD edition of RMC_POT with
charge-model support. In free-format DAT, set `PUREMD-REAXFF = 1`
in the `[GENERAL]` section and add the charge-model key.

```text
PUREMD-REAXFF-CHARGE-MODEL = EE
```

| Value | Charge model |
| --- | --- |
| `QEQ` | Charge Equilibration, the default when the key is omitted. |
| `EE` | Electronegativity Equalization. |
| `ACKS2` | Atom-Condensed Kohn–Sham DFT to Second Order. |

Use the charge model intended for the force field. ACKS2 needs positive
bond softness (general parameter 35) and a positive ACKS2 radius for
each atom type in use. The total charge is 0 e for every model.

To generate DAT with `rmc-util` 0.2.12 or later, make this
call alongside `set_puremd_potential()` in `rmc_init.py`.

```python
rmc_dat.set_puremd_charge_model("EE")
```

The setter trims whitespace and normalizes the value to uppercase.
For fixed format it warns and leaves the DAT unchanged. Use an
executable that supports charge-model selection. The reconstruction
patch on this page predates that feature.

### Enable per-trial PuReMD output

In `rmc_util` 0.2.3 and later, call `dat.set_puremd_debug(True)` when preparing a
free-format DAT in `rmc_init.py`. The method writes `PUREMD-DEBUG = 1` in
`[ GENERAL ]` and removes the development key `PUREMD-TRACE`. Pass `False`
to write `0`. This setting is independent of the RMC_POT-wide `DEBUG` option.
Enabling it on a fixed-format DAT emits a warning.

Per-trial lines require a PuReMD-enabled executable that reads `PUREMD-DEBUG`.
The optional Linux patch also reads and saves `PUREMD-DEBUG`.

(puremd-qeq-failure-en)=
### When QEq reaches the iteration limit

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

PuReMD can issue a GMRES convergence warning and return finite potential
energy. Set `PUREMD-QEQ-FAILURE` in a free-format DAT to select the response.
The reconstruction patch defaults to `CONTINUE`. That policy shows the warning and uses a finite energy returned on
C API success. `RETRY` evaluates the same configuration once with a fresh
PuReMD handle, then stops if the warning recurs. `STOP` stops on the first
warning. To configure this in Python, initialize a free-format DAT in
`rmc_init.py` and call:

~~~python
rmc_dat.set_puremd_qeq_failure("STOP")
~~~

The retry and stop modes apply to the recognized GMRES iteration-limit
warning in the compatible Linux and macOS builds. The C API has no
per-solve convergence result. A fatal library error that exits the process
cannot be retried in that process. The force-field parameters, solver
tolerance and RMC acceptance rule are the same for each choice.

## Primary sources

- van Duin, Dasgupta, Lorant, and Goddard III, *ReaxFF: A Reactive Force Field for Hydrocarbons*, J. Phys. Chem. A 105, 9396–9409 (2001). Eqs. (1)–(5) cover the energy terms, bond order and corrections, and bond energy. [Paper](https://doi.org/10.1021/jp004368u)
- Rappé and Goddard III, *Charge Equilibration for Molecular Dynamics Simulations*, J. Phys. Chem. 95, 3358–3363 (1991). Charge equilibration subject to the total-charge constraint. [Paper](https://doi.org/10.1021/j100161a070)
- Aktulga, Pandit, van Duin, and Grama, *Reactive Molecular Dynamics: Numerical Methods and Algorithmic Techniques*, SIAM J. Sci. Comput. 34, C1–C23 (2012). ReaxFF and QEq numerical methods. [Paper](https://doi.org/10.1137/100808599)
- Zhang, Liu, van Duin, Lu, and Meijer, *Development and validation of a general-purpose ReaxFF reactive force field for earth material modeling*, J. Chem. Phys. 160, 094103 (2024). Eq. (1) and Supplement S3 document the energy terms and coefficients used in the comparison. [Paper and supplement](https://doi.org/10.1063/5.0194486)
- Gereben and Pusztai, *RMC_POT*, J. Comput. Chem. 33, 2285–2291 (2012). RMC_POT potential selection and input conventions. The PuReMD coupling is implemented in the compatible C++ source tree. [Paper](https://doi.org/10.1002/jcc.23058) · [Official manual](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf)
