# RMC_POT++ v2023.1 with PuReMD

[![en](https://img.shields.io/badge/lang-en-red.svg)](./README_PuReMD.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](./README_PuReMD.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/en/puremd.html)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

`v2023.1_PuReMD` · `rmc_util` free-format DAT

[Detailed Japanese build history and logs](README_PuReMD.ja.md)

## What this release implements

`rmc_util` prepares inputs for the PuReMD build of RMC_POT++. The optional
[Linux reconstruction](docs/en/puremd.md) keeps the original RMC_POT
version `2023.1` and identifies PuReMD integration patch `2` separately. The central change is **whole-cell ReaxFF evaluation and trial acceptance inside RMC_POT**. Its C++ code calls the serial PuReMD C API in the same process. `rmc_init.py` generates the free-format DAT. The existing `rmc.py` launcher starts the executable selected by `rmc_bin` in `config.yml`. The v0.2.1 Python/xreac route uses a separate build that exchanges JSON with a persistent Python worker. [Python/xreac implementation](README_xreac.md)

## RMC_POT C++ changes

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

The PuReMD implementation is in `v2023.1_PuReMD/Source/` in rmcpot.
The acceptance logic follows commit `5aeba4096d22d703dee1d3198c802a628c41cf73`.
The optional reconstruction also supports selecting the response to QEq warnings.
Use the matching `build_rmc_pot.sh` if you already have that source tree.
An existing executable can be selected with `rmc_bin` in `config.yml`.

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
create a PuReMD-enabled source tree. The internally distributed
`v2023.1_PuReMD` already includes the integration. Apply the patch only to
a fresh copy of the original distribution. Generate inputs with `rmc_init.py`
and run calculations with `rmc.py`.

[Optional patch for the original Linux release](reproduction/puremd/rmc_pot-2023.1.patch).

Set `RMC_FILES` to the absolute path of the installed `share/rmc_util` or the source tree. Set `ARCHIVE` to the absolute path of `Source_RMC_POT_lin_2023.1.tar.gz` from the [official RMC_POT distribution](https://www.szfki.hu/~nphys/rmc%2B%2B/). The following commands use a new `$HOME/rmcpot/v2023.1_PuReMD` directory.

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

The recorded Linux environment is zaiene-hpcs2024, AlmaLinux 8.7 x86_64, GCC/G++ 8.5.0, GNU Make 4.2.1, and Intel oneAPI MKL 2023.2.0. The build also uses Autoconf, Automake, Libtool, zlib development headers, `curl`, `unzip`, `readelf`, `ldd`, and `sha256sum`. PuReMD is pinned to public commit **7276c1545a029ae438f0a6bbc2f4a2147822695c**, after `v1.0-rc1`. This version provides the serial C API needed for `setup2`, `reset2`, and energy and charge retrieval. The local symlink `v7276c1545` resolves to that commit. The [detailed Japanese verification record](README_PuReMD.ja.md) covers release identification and existing installations.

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
rmc_dat.init(use_free_format=True, prefer_existing=False)
rmc_dat.set_element_info(config.element_info)
rmc_dat.set_puremd_potential(force_field="ffield", sigma=0.10, total_charge=0.0)
```

The resulting free-format DAT contains these entries.

```ini
[GENERAL]
USE-PUREMD = 1
PUREMD-FILE = ffield
PUREMD-SIGMA = 0.10
PUREMD-TOTAL-CHARGE = 0
```

On the reference HPC host, set the launcher configuration as follows.

```yaml
rmc_bin: /home/hpc/rmcpot/v2023.1_PuReMD/Source/rmcp_puremd_agc.exe
```

With `WRITE-LOG=0`, the launcher saves the trial trace from standard output. For a new run, prepare the CFG and experimental inputs in advance and keep binary checkpoints from previous runs outside the run directory. A positive `RUN-TIME` is a duration in minutes. A negative value specifies a generated-move count.

Check `USE-PUREMD`, `PUREMD-FILE`, `PUREMD-SIGMA`, and `PUREMD-TOTAL-CHARGE` in the generated DAT. A relative `PUREMD-FILE` path resolves from the run directory. Set `rmc_bin` in `config.yml` to the absolute path of `rmcp_puremd_agc.exe`, source `~/pubRemod/env_puremd.sh` for the shared-library environment, and launch with `python rmc.py`. [DAT and input examples](https://ohara-lab-su.github.io/rmc_util/en/potentials.html#reaxff-puremd)

Earlier builds ran same-coordinate comparisons against xreac, a 12-generated-move trial, and a check that rejection preserves the reference U. Verification of the current DAT route covers input generation and reloading, compilation on HPC, and dynamic linking. Trial execution with the current executable and accuracy of inferred structures remain unverified. Conditions and numerical results are in Section 5 of the [detailed Japanese verification record](README_PuReMD.ja.md).

## Build and verification history

The Japanese README preserves the original command transcripts, per-build hashes, study conditions, and historical diagnostic output. The commands above reproduce the current source configuration from the official Linux archive. In the earlier builds, `RMC_PUREMD_*` supplied the force field, sigma, and charge. The current build reads those settings from DAT. Build names with `_datselect` and commands that directly invoke the old Makefile refer to intermediate tests.

PuReMD version selection was based on the C API. The public `v1.0-rc1` tag points to `dace6d031540bfbf6ce2d6472e964dcffd3177df` (2019-08-04 UTC). The pinned development commit was dated 2025-10-05 JST. Both trees report `1.0` in `configure.ac`. The earlier header lacked the direct coordinate setup, control, energy, and charge entry points needed here. [Official tags](https://github.com/msu-sparta/PuReMD/tags) · [Pinned serial header](https://github.com/msu-sparta/PuReMD/blob/7276c1545a029ae438f0a6bbc2f4a2147822695c/src/shared_mem/puremd.h)

| Earlier check | Conditions and result |
|---|---|
| Whole-cell energies and ΔU | Same coordinates, periodic cell, type order, and Zhang S3 parameter file. The 1,512-atom cell gave initial U of −217349.79664868 kcal/mol with xreac and −217349.83957214 kcal/mol with PuReMD. The largest absolute ΔU difference in six comparisons for this cell was 6.08×10⁻⁷ kcal/mol. Both evaluators warned about mixed van der Waals modes. |
| First integration runs | For the earlier runs, PuReMD generated 12 moves, tried 10, and accepted 5. xreac generated 12, tried 8, and accepted 6. The trial sequences were independent. The same eight configurations took 54.672 s with xreac and 0.877 s with PuReMD in a single timing that included process startup and shutdown. |
| Reference energy and trial trace | Two 12-generated-move runs preserved U across all 16 rejections and updated it on all 8 acceptances. In the run with stronger diffraction weighting, trial 6 passed the energy stage and failed the data stage. U remained −217350.04229373048 kcal/mol and was used again in trial 7. |
| Startup logging | With earlier startup logging enabled, the force-field path, sigma, total charge, and initial U matched byte for byte between console and RMC log. Trial 1 used the same initial U. |
| Reusing the PuReMD handle | For a 1,512-atom sequence, default `reset2` gave a maximum ΔU difference of 0.00463181 kcal/mol relative to a fresh `setup2` for each evaluation. Zero QEq initial guesses gave agreement to the printed precision for that sequence and for a nine-atom comparison. |
| Conventional, PuReMD, and ANN build combinations | The three earlier configurations were checked for compilation and linkage. The current release script uses the original Makefile with a PuReMD overlay, enables AGC, and leaves AENET, I32, and NOPER unset. |
| Current release | Verified source recovery from the official archive, DAT creation and reloading, HPC compilation and dynamic linkage, and inclusion of the patch and build helpers in the Python distribution. Trial execution with the current DAT-input executable and scientific accuracy remain open. |

The source checksum after fresh extraction of the pinned PuReMD ZIP covers 338 files. The manifest's SHA-256 is `f76a1e856cdecbb57c6e1daacd2cef2f58020e574f1a28ba54a7384614e018b3`. The recorded `libpuremd.so.1.0.0` SHA-256 is `10220320c66e0533bea63263460df099342aab890fd85d3233d08144265e062b`. Paths, compiler, and libraries can affect binary hashes. The source manifests packaged with this release verify the RMC_POT archive and the patched tree independently of binary hashes.

### When QEq reaches the iteration limit

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

PuReMD can issue a GMRES convergence warning and return finite potential
energy. Set `PUREMD-QEQ-FAILURE` in a free-format DAT to select the response.
The default `CONTINUE` shows the warning and uses a finite energy returned on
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

**Author**

K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
