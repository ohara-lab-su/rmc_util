# rmc_util and xreac — ReaxFF trial energies in RMC_POT

[![en](https://img.shields.io/badge/lang-en-red.svg)](./README_xreac.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](./README_xreac.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/en/xreac.html)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

[README](README.md) · [CHANGELOG](CHANGELOG.md#v021)

<!-- xreac-body -->

## Development objective and selection

Version 0.2.1 of `rmc_util` evaluates RMC trial configurations whose bonding partners and partial charges can change. We implemented a whole-cell ReaxFF evaluator and a persistent worker in `rmc_util`. To use these energies in trial acceptance we modified the C++ sources of RMC_POT++ v2023.1. We call the resulting executable the **rmc_util-compatible build of RMC_POT**. Single-point and trial calculations use the same Python class. The worker starts once and reuses the parameters and cell across configurations.

### Force field, parameters and implementation

1. **Force field.** Connectivity in amorphous aluminosilicate precursors may be unknown. ReaxFF [3, 11] constructs continuous bond orders from distances, corrects them for coordination and redistributes charge. A pair contribution can change at the same distance as its environment changes. A fixed radial table cannot represent this dependency. Lolli et al. [12] show the effect of starting topology on X-ray PDF in Fig. 11. Dupuis et al. [13] studied hydrated precursor condensation, Dongol et al. [14] glass/water interfaces and Chen et al. [15] hydrated low-Si/Al gels. These studies motivate the approach. Their coordination and Qⁿ fractions cannot establish targets for another composition.
2. **Parameters.** Zhang et al. [4] S3 covers the framework elements and both Na and K in one set. Fig. 4 compares condensation energies with training DFT, Table I compares crystal cells and Figs. 8 and 10 compare hydrated structures with ab initio MD. Transfer to a dry high-Si/Al model remains a hypothesis. The authors used LAMMPS reax/c. Full equivalence to [SCM's listing](https://www.scm.com/doc/ReaxFF/Included_Forcefields.html) `HOAlSiNaK.ff` remains unverified.
3. **Implementation.** The priority was to inspect charges and whole-cell differences with the same coefficients. The table explains the xreac choice. Available evidence does not rank these engines by speed or usage for this specific composition.

| Engine | Evidence and decision |
| --- | --- |
| **xreac 0.10.0 [8]** | Direct Python access to the parameter file, explicit periodic images, file-defined upper taper radius, constrained direct solve and partial charges. Lower taper radius must be zero. Dense storage is O(N²), the general direct solve O(N³). Full reevaluation per eligible move remains costly. |
| **JAX-MD [9]** | In [0.2.29](https://pypi.org/project/jax-md/0.2.29/) `reaxff_energy.py`, `max_solver_iter=-1` selects a direct solve. The augmented matrix in the default CG path is indefinite and fails the [positive-definiteness assumption](https://docs.jax.dev/en/latest/_autosummary/jax.scipy.sparse.linalg.cg.html). Check residuals explicitly. Match the 0–10 Å taper and minimum-image path reviewed. A candidate for JIT, accelerators and independent comparison. |
| **PuReMD [10]** | Independent native parallel engine. A direct Python call requires build and interface work. Useful future comparator. |
| **AMS ReaxFF** | [Persistent PLAMS API](https://www.scm.com/doc.2026/plams/interfaces/amsworker.html). Requires licensing and verification of the bundled parameters. |

The initial review examined xreac 0.8.0 as used by [GDPy](https://gdpx.readthedocs.io/en/latest/potentials/reax.html). The implementation pins [8]. The JAX-MD direct comparison remains planned. Kang et al. [16] section 2.6.3 describe HRMC with fullrmc and LAMMPS for a different material. Section 5 documents our own two-stage interface.

### CFG file evaluation and live trial coordinates

| Component | Role |
| --- | --- |
| `rmc_util` CFG reader | `ReaxffPotential.evaluate_cfg()` uses the existing reader for file-based evaluation. `util/cfg2poscar.py::read_atomic_cfg_structure` doubles the half lattice of atomic CFG v3, converts reduced ξ to fractional (ξ+1)/2 and expands labels by type counts. |
| `vasp_util` 0.0.10 → 0.1.0 (`700e2c3`) | Reviewed periodic geometry and `VaspPoscar` scaling and Direct/Cartesian conversion. Standalone VASP postprocessing dropped automatic CFG generation and the RMC dependency. |
| `rmc_dft` 0.8.0 (`26a3ea3`) | `util/poscar2cfg.py` writes fractional data to CFG. The reverse direction uses rmc_util. The coupled runner controls sequencing, common log indices and restarts. |
| `rmc_util` 0.2.0 → 0.2.1 | During trials, C++ converts `config.positions` to Cartesian coordinates for every atom. The persistent worker passes them to `ReaxffPotential.evaluate()` without rereading a CFG file. |

The review of `vasp_util` and `rmc_dft` concerns coordinate conversion for VASP structure exchange. Neither package is required by the worker. X-ray pair weights belong to scattering and are independent of QEq charges and acceptance weights.

**Single-point and trial evaluation.** `ReaxffPotential` returns the whole-cell energy and partial charges directly. During RMC trials the compatible Linux build based on RMC_POT++ v2023.1 sends coordinates and the worker returns the whole-cell energy. Stock v2023.1 lacks this interface. Sections 2–6 cover installation and building, equations, communication, all C++ modifications and acceptance rules, and verification.

The 0.2.1 wheel and source distribution (sdist) contain the Python evaluator, persistent worker, test example, bilingual guides and changelogs, the patch for the rmc_util-compatible build of RMC_POT and SHA-256 checksums. Obtain the upstream RMC_POT sources, executable or build tools, papers and parameter file separately. Section 2 explains how to locate the files and restore the implementation.

## 1. Scope and versions

`scripts/rmc.py` prepares inputs with `run_rmc_init()` and launches RMC_POT through `run_rmc()`. C++ calls the worker for trials passing the distance checks. The following changes give C++ ownership of the accepted configuration and Python responsibility for its energy. C++ line numbers refer to the compatible build under `v2023.1_xreac_server/Source`.

| File | Implementation |
| --- | --- |
| `src/rmc_util/potential_reaxff.py` | New `ReaxffPotential` and `_ReaxffEnergyModel` for parameter loading, periodic charges and energy, and exclusion of inactive bond-order terms. |
| `src/rmc_util/runners/reaxff_worker.py` | New persistent evaluator. Initialize once, then return one whole-cell energy per full coordinate array. |
| `example/test_reaxff_worker.py` | New comparison of direct and subprocess paths using the installed package. |
| Working `config.yml` and `rmc_init.py` | Select the executable and generate a fresh free-format DAT. The distributed defaults and DAT grammar stay unchanged. |
| `Makefile`, `XreacWorker.h/.cpp`, `RMC_POT.cpp` | Separate build, bidirectional transport, potential decision and reference update at final acceptance. Keep the stock tree separate. |

**Input provenance.** Zhang et al. [4] give the energy decomposition in II.A Eq. (1) and parameters in supplementary S3. II.D describes their MD implementation, III.A.1 discusses charges, and III.B.1 and Table I cover crystal validation. Agreement between their EEM and this QEq implementation, amorphous scattering and pore structure require independent tests. Extract S3 from `Supplemental_material.docx` in the supplement ZIP. Preserve the header, comments and numbers in order, joining wrapped records. The following fingerprints identify the supplement archive and the extracted file used for verification. Distinguish whitespace and line-ending changes from parameter changes when extracting again.

```text
S3: 39 general / 7 types (H O Al Si Na K X) / 20 bond / 14 off-diagonal
    43 angle / 9 torsion / 1 hydrogen bond
SHA-256 ZIP     bfb6416b677dcae3c5c46c93e8920f4124f30673d9570416c838c392d24f4cb7
SHA-256 ffield  9415a95bbd11113ca7e80cec89ca95c1ef9a39ab3108dea215c10dfe6c9a739e
```

## 2. Build and inputs

Recorded environment: Python 3.11.13, NumPy 2.4.6, autograd 1.9.1 and unmodified xreac 0.10.0 [8]. The main rmc_util package requires Python 3.10 or newer. The evaluator checks the exact optional xreac version because it uses internal APIs. Set `RMC_UTIL_SRC` to the rmc_util 0.2.1 source directory, `XREAC_SRC` to the sources of [8] and `FFIELD` to the parameter file. Use absolute paths. The following unit test runs without RMC_POT.

```sh
python -m pip install numpy==2.4.6 autograd==1.9.1 "$XREAC_SRC" "$RMC_UTIL_SRC"
python -c 'from importlib.metadata import version; print(version("rmc-util"), version("xreac"))'
python "$RMC_UTIL_SRC/example/test_reaxff_worker.py" "$FFIELD"
```

### Locate the example and recovery files

After a regular wheel installation, use the package record to locate the absolute path to `share/rmc_util`. For a checkout or unpacked sdist, set `RMC_FILES="$RMC_UTIL_SRC"` instead.

```sh
RMC_FILES=$(python - <<'PY'
from importlib.metadata import distribution
dist = distribution("rmc-util")
entry = next(f for f in dist.files if f.as_posix().endswith("share/rmc_util/README_xreac.md"))
print(dist.locate_file(entry).resolve().parent)
PY
)
```

Open `$RMC_FILES/README_xreac.md` for this guide. Run `python "$RMC_FILES/example/test_reaxff_worker.py" "$FFIELD"` to compare the installed evaluator and persistent worker using the same example as above. Supply the parameter file separately. The `rmc_util install` command still copies only the ten templates into the run directory.

### Verify the Python implementation and packaging

The 0.2.1 source distribution contains the evaluator, worker, example and `pyproject.toml`. At the unpacked source root, verify all four files.

```sh
sha256sum -c reproduction/xreac/rmc_util.sha256
```

To reconstruct from the previous release, start with a fresh copy of `rmc_util` v0.2.0 (`a55fc26298e4d10f17bd2c118066d63b30f25f80`). Copy the three new files and the updated TOML to the paths in the checksum list. Use both languages of README, CHANGELOG and README_xreac, plus `docs/` and `reproduction/xreac/`, from the same 0.2.1 distribution. When recovering from an installed wheel, copy the evaluator and worker from the installed `rmc_util/` and `rmc_util/runners/` directories to the corresponding directories under `src/`. The remaining files are under `$RMC_FILES`. Stop on a mismatch and check versions before proceeding.

### Reconstruct the rmc_util-compatible build of RMC_POT

Set `ARCHIVE` to the absolute path of the original Linux `Source_RMC_POT_lin_2023.1.tar.gz` from [1]. Set `CPP_COPY` to an absolute path for a new directory outside any Git worktree. The commands below target Linux. Development started from `8d5197517e21b69a97dc80acb456986ee19e2dac`. Only the original archive and the packaged recovery files are needed.

```sh
(
    set -eu
    REC="$RMC_FILES/reproduction/xreac"
    mkdir "$CPP_COPY"
    cd "$CPP_COPY"
    printf '%s  %s\n' ca52a58c8c7de11dc8a95c4000b19363990706ee999d5220b95398deb055fa30 "$ARCHIVE" | sha256sum -c -
    mkdir v2023.1_xreac_server
    tar -xzf "$ARCHIVE" -C v2023.1_xreac_server
    sha256sum -c "$REC/original.sha256"
    git apply --check --unidiff-zero "$REC/rmc_pot-2023.1.patch"
    git apply --unidiff-zero "$REC/rmc_pot-2023.1.patch"
    sha256sum -c "$REC/compatible.sha256"
)
```

The patch omits surrounding source lines. Check the archive and the two original files before using `--unidiff-zero`. The last check covers all four files, including the two new ones. Stop if the destination already exists or any check fails. Section 5 maps the changes to the source and explains their purpose.

**Build.** After all checks pass, set `RMC_POT_SRC="$CPP_COPY/v2023.1_xreac_server/Source"`. For an existing compatible tree, verify `compatible.sha256` from the parent of `v2023.1_xreac_server` and use the absolute path of its `Source` directory. Run the next commands from an empty run directory.

```sh
make -C "$RMC_POT_SRC" AGC=0
rmc_util install
```

`make AGC=0` uses `Linuxobj_xreac/` and produces `rmcp_xreac_agc.exe`. `rmc_util install` places working scripts in the current directory. It does not migrate local edits. Supply `<cfg_name>.cfg` and the corresponding experimental data without a stale BCF, grid or history for the same basename. RMC_POT checks binary coordinates first even after a fresh DAT.

Edit the corresponding keys of `config.yml`. Two elements illustrate ordering only. Match the CFG blocks, composition, density and scattering-weight columns to the actual sample. Keep CFG order regardless of the parameter file order.

```yaml
rmc_bin: /absolute/path/to/Source/rmcp_xreac_agc.exe
cfg_name: sample
element_info: [Si, O]
rmc_exp_filename: sample.xsq
auto_write: true
```

Set the following blocks in `run_rmc_init` in the working `rmc_init.py`. This excerpt uses one X-ray dataset. Define `rho` as atoms per cell volume [Å⁻³], `cutoffs` in upper-triangle order (11,12,22), `moves` per type [Å], `dr` as the histogram spacing [Å], `n_used` as the last included point and `sigma_data` as the dataset weight. Supply sample-specific values before using the excerpt.

```python
rmc_dat.init(use_free_format=True, prefer_existing=False)
rmc_dat.set_element_info(config.element_info)
rmc_dat.set_density(rho)
rmc_dat.set_cutoffs(cutoffs)
rmc_dat.set_maximum_moves(moves)
rmc_dat.set_num_atoms_per_move(1)
rmc_dat.set_r_spacing(dr)
rmc_dat.set_data_flags([0, 0, 1, 0])
rmc_dat.set_exp_filename(config.rmc_exp_filename)
rmc_dat.set_exp_range(1, n_used)
rmc_dat.set_sigma_factor(sigma_data)
rmc_dat.set_time_and_save(15, 1)
rmc_dat.set_num_config_to_collect(0)
rmc_dat.set_print_interval(1)
rmc_dat.write()
```

Free format supplies `CHEMICAL-SYMBOLS`. `prefer_existing=False` backs up an existing DAT and initializes a fresh one. Avoid overrides later in the template. Use a periodic atomic configuration without swaps. Disable extended FNC, built-in energy terms and ANN. There is no ReaxFF DAT keyword, TOP or pair table. Record the independent choices and weights for coordination, angle and second-neighbour constraints.

Unsetting `RMC_XREAC_FFIELD` disables the interface. An empty string is an error. Enabling it requires a positive `RMC_XREAC_SIGMA` with a finite positive square. The value 0.1 below illustrates the weighting convention. `RMC_XREAC_TOTAL_CHARGE` is the cell charge [e], default 0. `RMC_XREAC_PYTHON` names a single executable, default `python3`. Shell inheritance allows the existing launcher to work without manually starting a server.

```sh
export RMC_XREAC_FFIELD="${FFIELD:?set an absolute parameter path}"
export RMC_XREAC_PYTHON="$(python -c 'import sys; print(sys.executable)')"
export RMC_XREAC_TOTAL_CHARGE=0
export RMC_XREAC_SIGMA=0.1
python rmc.py
```

`scripts/rmc.py` creates `Config`, `RmcPotLog` and `RmcPotDat`, sharing the DAT instance between initialization and `run_rmc`. `RmcPot.run` launches `[rmc_bin, cfg_name, "y"]`. `set_time_and_save(15, 1)` requests 15 minutes with a one-minute save interval. `RunParams.cpp:5265–5278` interprets negative RUN-TIME as an absolute generated-move count. Prefer a positive LAST-GEN for count control. Time updates on acceptance near `RMC_POT.cpp:3466` and synchronous evaluation preclude a strict wall-clock deadline. `auto_converge=False` stops outer Python repetition. `run_rmc.py:117–175` still reports convergence using the first record at `loop=0`. Check final counts and completion in the executable output and last HST record.

## 3. Energy evaluation in rmc_util

`ReaxffPotential(path)` runs `ForceField.from_file` and `validate_model` once. Compare these two paths for the same configuration. `types` holds symbols per type and `symbols` holds symbols per coordinate row.

```python
from rmc_util.potential_reaxff import ReaxffPotential

potential = ReaxffPotential(ffield)
u_cfg, q_cfg = potential.evaluate_cfg(cfg_path, types, total_charge=charge)
u, q = potential.evaluate(symbols, positions, cell, total_charge=charge)
```

`evaluate_cfg` reads one-site atomic CFG v3 without Euler angles and passes the real cell and Cartesian coordinates to `evaluate`. After `validate_input` and type validation, `evaluate` rebuilds directed periodic images with `replicated_neighbors` and calls `_ReaxffEnergyModel.components(x)` without fixed charges. It bypasses the force reverse pass in upstream `Calculator.evaluate`. The numerical specification is pinned to `forcefield.py`, `neighbors.py`, `energy.py` and `calculator.py` in [8]. No forces, stress or MD integration are provided.

### Charge equilibration

Following the electronegativity equalization and charge equilibration framework [5–7], impose stationarity of ½qᵀHq + χᵀq at fixed charge 1ᵀq = Q. The following numerical conventions follow [8]. For row cell matrix A and integer image S, r = ‖xⱼ − xᵢ + SA‖ [Å]. Omit the zero self-image. χ is electronegativity, γ shielding, η twice the file hardness and λ the multiplier. The zero-based general array `g` gives the S3 taper from `g[11]=0` to `R=g[12]=10` Å.

```text
T(r) = 1 − 35u⁴ + 84u⁵ − 70u⁶ + 20u⁷   (u=r/R < 1),    T(r≥R) = 0
w_ijS = T(r_ijS) / [r_ijS³ + (γ_i γ_j)^(−3/2)]^(1/3)
H_ij  = δ_ij η_i + 14.4 Σ_S w_ijS
[ H  1 ] [ q ]   [ −χ ]
[ 1ᵀ 0 ] [ λ ] = [  Q ]
U_Coul = (332.06371 / 2) Σ_ijS q_i q_j w_ijS
U_QEq  = 23.02 Σ_i (χ_i q_i + η_i q_i² / 2)
```

Preserve the implementation's matrix coefficient 14.4 and energy factors 332.06371 and 23.02 separately. The directed sum counts both orientations, hence the half factor. Use `numpy.linalg.solve` per configuration without fixing or recycling charges. Singular systems, non-finite charges or energies and |Σq−Q| > 10⁻⁸ e fail. The charge sum cannot establish stationarity. Record ‖Hq+χ+λ1‖∞ and the maximum charge difference in an independent comparison. The current worker does not return these diagnostics.

### Bond orders and energy

In van Duin et al. [3], Eq. (1) decomposes energy, (2) defines raw bond order, (3a–f) and (4) concern corrections and (5) gives bond energy. The following maps `potential_reaxff.py:23–105` to [8] `energy.py:105–165`. For edges with r ≤ min(5 Å, R), independently select positive atomic radii `r_s, r_pi, r_pi_pi` at both endpoints of each σ, π and ππ term before any power or exponential. Use pair radii `r_s, r_p, r_pp` as rₖ. Otherwise set bₖ=0. Exponentiating the entire array before selection can overflow discarded terms and produce non-finite force derivatives.

```text
c = 0.01 g[29]
b_k = exp[p_bo(2k−1) (r / r_k)^p_bo(2k)]     k = 1, 2, 3  (σ, π, ππ)
s = (1 + c) b_1 + b_2 + b_3
B = s − c                                    s ≥ c
D_i = Σ_jS B_ijS − valency_i
V_i = Σ_jS B_ijS − valency_val_i
f₂ = exp(−g[0] D_i) + exp(−g[0] D_j)
f₃ = −ln[(exp(−g[1] D_i) + exp(−g[1] D_j))/2] / g[1]
f₁ = ½ Σ_{a=i,j} (valency_a + f₂)/(valency_a + f₂ + f₃)
L_a = 1 / {1 + exp[(V_a − p_boc4 B²) p_boc3 + p_boc5]}
C = f₁ L_i L_j
BO = B C,    BO_π = b_2 C f₁,    BO_ππ = b_3 C f₁
BO_σ = BO − BO_π − BO_ππ
```

For S3, c is 0.001. Zero bond orders for s < c and sum retained directed edges per atom. Use f₁=1 for `ovc < 0.001` and both L=1 for `v13cor < 0.001`. Check finite `p_boc3–5` for active corrections. V uses `valency_val`, distinct from `valency_boc`. Scatter the four rows back to neighbour order and zero entries below 10⁻¹⁰. Preserve edges for nonbonded and charge terms.

U sums the following components of [8] `energy.py:180–229`, including zeros where inactive. rmc_util overrides bond-order evaluation and retains the pinned xreac functions and parameter mixing for the individual terms.

```text
U = bond + atom + lone_pair + molecule + angle + penalty
  + angle_conjugation + hydrogen_bond + torsion + conjugation
  + vdw + coulomb + electric_field + qeq
```

`Mixed van der Waals methods` reports the first parameter type's method selected by [8] `forcefield.py:103–118`. This choice is independent of CFG order. Preserve parameter order and record the warning when comparing to the original calculations.

## 4. The rmc_util process contract

The C++ main thread makes synchronous requests to one child. `python -X utf8 -m rmc_util.runners.reaxff_worker` retains parameters and the cell after initialization. Each request and response is one UTF-8 JSON object followed by LF. This sequence illustrates framing only. The energy is a placeholder.

```text
→ {"force_field_path":"/path/to/ffield","symbols":["Si","O"],"cell":[[24,0,0],[0,24,0],[0,0,24]],"total_charge":0}
← {"status": "ready"}
→ {"positions":[[12,12,12],[13.62,12,12]]}
← {"energy_kcal_mol": -1.0}
```

`_serve` requires a nonempty path, N nonempty labels, a finite right-handed nonsingular 3×3 row cell [Å] and finite numeric Q. Subsequent messages contain only finite N×3 positions [Å]. Missing or extra keys fail. Responses use `allow_nan=False` and flush immediately. Diagnostics go to stderr. Clean EOF exits 0. Exceptions return `{"error": "type: reason"}` and exit 1. A broken pipe exits 1. C++ requires the exact ready string including whitespace, then the single-key energy prefix above, a finite real, closing brace and optional trailing whitespace. No acceptance message exists. Only C++ retains the reference.

## 5. C++ implementation added for rmc_util

Manual [1] I.Q.1.3, I.Q.2 and II.I and the functions `FNC_POT.cpp::ReadTabPot` and `Aenet.cpp::CalcANN` identify a pair table and a dedicated ANN call. Supporting a general whole-cell evaluator required changes or additions to four files. Use `Source` in `Source_RMC_POT_lin_2023.1.tar.gz` as the baseline. The map below identifies insertion points in the original and the corresponding lines of the compatible build.

### Build and transport class

- In original `Makefile` lines 61, 82, 96, 101 and 119 set `EXENAME:=$(PROGRAM)_xreac` and `OBJDIR:= Linuxobj_xreac`, append `XreacWorker.o` and `XreacWorker.h` to the object and header lists and add `-D_XREAC_WORKER` to `SWITCH`. After line 250 add `$(OBJDIR)/RMC_POT.o $(OBJDIR)/XreacWorker.o: XreacWorker.h`. Use GNU make, g++ C++14 and pthread. `ifdef AGC` accepts nonempty 0, enabling `_ADVANCED_GEOM_CONST` and suffix `_agc`. Keep the object files and executable separate from those of the original build.
- In `XreacWorker.h` declare a noncopyable class holding `int socket_=-1`, `pid_t child_=-1`, `size_t atom_count_=0` and `double half_box_=0`. Expose `Start(python, force_field, symbols, half_box, total_charge)` and `double Evaluate(const double *positions) const`. Keep `std::string Exchange(const std::string &request) const` private.
- `XreacWorker.cpp:17–133`. Retain the parent end of `socketpair(AF_UNIX, SOCK_STREAM, 0, ...)`. Use `posix_spawnp` file actions to close the parent end in the child, duplicate the child end to fd 0 and 1, then close redundant descriptors. Inherit the environment, close the child end in the parent, start the module from section 4 and wait for readiness. Escape quotes, backslashes and control characters. Serialize doubles with classic locale and `max_digits10`.
- `135–166`. From cubic half-edge h = `SimpleCfg::boxedge` construct A=2hI and transform each component x=(ξ+1)h for ξ∈[−1,1). Send all N atoms in fixed order. Python accepts a general 3×3 cell but this C++ path is cubic only.
- `169–211`. Loop on short writes until complete and receive 512-byte chunks through LF. Retry EINTR. Use MSG_NOSIGNAL on Linux and SO_NOSIGPIPE where supported. Treat premature EOF, extra output in the same read, non-finite values and error replies as failures. The production exchange has no timeout. Close the parent socket at destruction and reap via `waitpid`, retrying EINTR.

### RMC_POT.cpp insertion map

Guard all insertions by `_XREAC_WORKER`. Preserve the original decision paths. The left column gives the last original line before the insertion. The middle column gives the resulting range.

| After original line | Compatible build lines | Implementation |
| --- | --- | --- |
| 14 | 15–39 | Include headers and add `XreacNumber`. Parse finite environment values in classic locale, rejecting trailing non-whitespace. |
| 666 | 692–743 | Initialize from actual loaded coordinates before threads start. Reject `_NO_PERIODIC`, `extended_fnc`, `is_ANN`, `RunParams::potential != 0` and missing labels. Repeat `chem_symbols_standard[type]` by `pnatoms[type]` and check the total. After `Start` store the first `Evaluate(config.positions)` as reference. Fail on initialization error. |
| 2272 | 2350–2369 | Immediately after `UpdateGrid` and `CheckCutoff`. Cutoff failure restores coordinates and grid without a request. On pass evaluate every coordinate. On exception call `ResetCoord` and `ResetGrid(move.indices)`, mark failure and break. |
| 2394 | 2492–2504 | Clear `acceptable` using the equation below. Enter existing rejection handling from line 2520, skipping scattering. |
| 2982 | 3093–3097 | Only on final acceptance of a real move assign `xreac_energy_accepted = xreac_energy_trial`. Keep it on data rejection (3264 onward) and no-move paths. |
| 3551 | 3667–3677 | After signalling thread shutdown, return `EXIT_FAILURE` on failure preserving the last checkpoint. Print final accepted energy on success. |

### Acceptance law and invariants

Following Metropolis [2] and the U/σ² convention of `ChiSquared.cpp:3440–3460`, we **added the first test** below. The second test already exists in `RMC_POT.cpp:2934–2966`. For an ordinary atomic move passing distance checks with successful data evaluation the conditional probability is

```text
ΔU = U(trial) − U(last accepted)
ℓ_U = −ΔU / (2 σ_U²)
ℓ_D = −[χ²_D(trial) − χ²_D(last accepted)] / 2
P(ℓ) = 0  (ℓ < −20),   exp(ℓ)  (−20 ≤ ℓ < 0),   1  (ℓ ≥ 0)
P_accept = P(ℓ_U) × P(ℓ_D)
```

σ_U is `RMC_XREAC_SIGMA`. Its square has the numerical energy scale kcal/mol. Use the entire cell energy without division by atom count. No physical temperature was calibrated. With σ_U=0.1, ΔU=0.02 kcal/mol passes with exp(−1), 0.4 with exp(−20), and values above 0.4 have zero probability. Draw no random number below the threshold or for nonnegative log probability. Otherwise reject when `exp(ℓ) < Ran1(seed)`.

Use `chisquare.total` for χ²_D without per-point normalization. For ordinary fixed weights this includes summed squared corrected data residuals divided by σ_data², coordination and SNC terms (achieved fraction − target fraction)²/σ² and residuals in cos θ space. Distribution width and weight are separate (`ChiSquared.cpp:2723,2742–2755,2848` onward and `CosDistrConst.cpp:422–449`). External U is absent from this sum and the built-in potential history. Separate gates prevent improvement in one from cancelling deterioration in the other. MOVEOUT with `move.ntcl_selected > 0` retains the energy gate and skips the second random decision. Truncation and exceptions preclude assuming equilibrium sampling.

## 6. Evidence and outstanding tests

- **Unit test.** `example/test_reaxff_worker.py` places neutral Si(OH)₄ in a 24 Å cube with Si at (12,12,12) Å. Divide directions (+++),(+−−),(−+−),(−−+) by √3. A uses Si–O 1.62 Å and collinear O–H 0.97 Å. B displaces the first H outward by 0.05 Å. Order the rows Si, four O, four H. Compare direct evaluation to A→B→A through one worker with absolute tolerance 10⁻⁸ kcal/mol and zero relative tolerance. Reject an unresolved ΔU. The test uses 60-second communication and exit timeouts and checks EOF and unsolicited replies.
- **Recorded results.** With S3, A=−913.747101359, B=−912.283269809, repeated A identical, ΔU=+1.4638315499 kcal/mol. For a separate neutral periodic 1,512-atom structure the worker with early masking gave −217349.79664867942 kcal/mol, matching the existing comparison value at reported precision. The vdW warning remained. These are regression checks of the same method.
- **Integration.** The compatible executable logged an initial energy of −217350 and a final accepted energy of −217351 kcal/mol. It terminated normally after 12 generated, 8 tried and 6 accepted moves, reporting 54 seconds. This verifies integration. The counts and elapsed time establish neither convergence nor standalone evaluator speed. `POTENTIAL will not be used` reports the built-in terms (near `RunParams.cpp:3341`). The separate `ReaxFF initial total energy` and `ReaxFF final accepted total energy` values are rounded. Two endpoints cannot identify individual ΔU values or reasons for rejection.
- **Open tests.** Record candidate and reference U, decisions and random draws per trial to verify the table below. Standard output lacks this trace. Independent charge and ΔU agreement, runtime breakdown and improvements to scattering, topology and pores remain unestablished.

| Event | Worker calls | Next reference |
| --- | --- | --- |
| Start / reload | 1 | U(loaded) |
| Cutoff failure | 0 | U(accepted) |
| Energy rejection | 1 | U(accepted) |
| Energy pass, data rejection | 1 | U(accepted) |
| Final acceptance | 1 | U(trial) |
| Evaluation error | 1 attempted | abort |

For publication, record software and source identities, parameter hash, cell, composition, net charge, CFG and experiment hashes, scattering corrections, weights and data range, minimum distances, displacement limits, MOVEOUT, constraints and σ, random seed, build flags, environment and stopping rule. Separate generated, evaluated and accepted counts and report numerical validation separately from material applicability.

### Independent validation protocol

Hold the parameter file, included energy terms, precision, cell, image selection, taper and total charge fixed. Compare direct solutions for the same A and B separately. Recover λ = −mean(Hq+χ) for residual checks. Compare max |q₁−q₂|, |Σq−Q|, ‖Hq+χ+λ1‖∞ and |(U₁B−U₁A)−(U₂B−U₂A)|. The proposed thresholds for small systems are 10⁻⁶ e, 10⁻⁸ e, 10⁻⁷ eV/e and 10⁻⁴ kcal/mol respectively. Only the charge sum is enforced by the evaluator. These are proposed numerical diagnostics, independent of RMC weights. Compare component conventions first, including the respective Coulomb prefactors 332.06371 and 332.0638.

A discriminating rejection test starts from A, passes the first gate for B, rejects B on the data gate, then proposes C. The next difference must be U(C)−U(A). Repeat with rejection at the energy gate and with final acceptance of B. Only the latter should use U(C)−U(B). The A→B→A socket test alone cannot exercise this state transition.

## 7. References and primary sources

1. O. Gereben, L. Pusztai. [RMC_POT: A computer code for reverse Monte Carlo modeling the structure of disordered systems containing molecules of arbitrary complexity](https://doi.org/10.1002/jcc.23058). *J. Comput. Chem.* **33**, 2285–2291 (2012). DOI 10.1002/jcc.23058. [RMC_POT++ User Guide](https://www.szfki.hu/~nphys/rmc%2B%2B/RMC_POT_user_guide.pdf), I.Q, I.Q.1.3, I.Q.2, II.C, II.I. [v2023.1](https://www.szfki.hu/~nphys/rmc%2B%2B/downloads.html).
2. N. Metropolis, A. W. Rosenbluth, M. N. Rosenbluth, A. H. Teller, E. Teller. [Equation of State Calculations by Fast Computing Machines](https://doi.org/10.1063/1.1699114). *J. Chem. Phys.* **21**, 1087–1092 (1953). DOI 10.1063/1.1699114.
3. A. C. T. van Duin, S. Dasgupta, F. Lorant, W. A. Goddard III. [ReaxFF: A Reactive Force Field for Hydrocarbons](https://doi.org/10.1021/jp004368u). *J. Phys. Chem. A* **105**, 9396–9409 (2001). DOI 10.1021/jp004368u. Eqs. (1), (2), (3a–f), (4), (5).
4. Y. Zhang, X. Liu, A. C. T. van Duin, X. Lu, E. J. Meijer. [Development and validation of a general-purpose ReaxFF reactive force field for earth material modeling](https://doi.org/10.1063/5.0194486). *J. Chem. Phys.* **160**, 094103 (2024). DOI 10.1063/5.0194486. II.A, Eq. (1), II.D, III.A.1, III.B.1, Table I. [University of Amsterdam, supplementary material S3](https://www.dare.uva.nl/id/b8ce9ab0-3c2e-4060-a228-819521e99518).
5. W. J. Mortier, S. K. Ghosh, S. Shankar. [Electronegativity-equalization method for the calculation of atomic charges in molecules](https://doi.org/10.1021/ja00275a013). *J. Am. Chem. Soc.* **108**, 4315–4320 (1986). DOI 10.1021/ja00275a013.
6. G. O. Janssens, B. G. Baekelandt, H. Toufar, W. J. Mortier, R. A. Schoonheydt. [Comparison of Cluster and Infinite Crystal Calculations on Zeolites with the Electronegativity Equalization Method (EEM)](https://doi.org/10.1021/j100010a041). *J. Phys. Chem.* **99**, 3251 (1995). DOI 10.1021/j100010a041.
7. A. K. Rappé, W. A. Goddard III. [Charge Equilibration for Molecular Dynamics Simulations](https://doi.org/10.1021/j100161a070). *J. Phys. Chem.* **95**, 3358–3363 (1991). DOI 10.1021/j100161a070.
8. hsulab, [xreac v0.10.0](https://github.com/hsulab/xreac/tree/2d0f2bda35056a1ac941a68d4df16670923ccfd5), `2d0f2bda35056a1ac941a68d4df16670923ccfd5`.
   [forcefield.py](https://github.com/hsulab/xreac/blob/2d0f2bda35056a1ac941a68d4df16670923ccfd5/src/xreac/forcefield.py) · [neighbors.py](https://github.com/hsulab/xreac/blob/2d0f2bda35056a1ac941a68d4df16670923ccfd5/src/xreac/neighbors.py) · [energy.py](https://github.com/hsulab/xreac/blob/2d0f2bda35056a1ac941a68d4df16670923ccfd5/src/xreac/energy.py) · [calculator.py](https://github.com/hsulab/xreac/blob/2d0f2bda35056a1ac941a68d4df16670923ccfd5/src/xreac/calculator.py).
9. Mehmet Cagri Kaymak, Samuel S. Schoenholz, Ekin D. Cubuk, Kurt A. O’Hearn, Kenneth M. Merz Jr., Hasan Metin Aktulga. *End-to-End Differentiable Reactive Molecular Dynamics Simulations Using JAX*. ICCS 2023, LNCS (2023). [DOI 10.1007/978-3-031-32041-5_11](https://doi.org/10.1007/978-3-031-32041-5_11)
10. Hasan Metin Aktulga, Joseph C. Fogarty, Sagar A. Pandit, Ananth Y. Grama. *Parallel reactive molecular dynamics: Numerical methods and algorithmic techniques*. Parallel Computing 38, 245–259 (2012). [DOI 10.1016/j.parco.2011.08.005](https://doi.org/10.1016/j.parco.2011.08.005)
11. T. P. Senftle, S. Hong, M. M. Islam, S. B. Kylasa, Y. Zheng, Y. K. Shin, C. Junkermeier, R. Engel-Herbert, M. J. Janik, H. M. Aktulga, T. Verstraelen, A. Grama, A. C. T. van Duin. *The ReaxFF reactive force-field: development, applications and future directions*. npj Comput. Mater. 2, 15011 (2016). [DOI 10.1038/npjcompumats201511](https://doi.org/10.1038/npjcompumats201511)
12. Francesca Lolli, Hegoi Manzano, John L. Provis, Maria Chiara Bignozzi, Enrico Masoero. *Atomistic Simulations of Geopolymer Models: The Impact of Disorder on Structure and Mechanics*. ACS Appl. Mater. Interfaces 10, 22809–22820 (2018). [DOI 10.1021/acsami.8b03873](https://doi.org/10.1021/acsami.8b03873)
13. Romain Dupuis, Seung Ho Hahn, Adri C. T. van Duin, Roland J.-M. Pellenq, Arnaud Poulesquen. *Condensation and growth of amorphous aluminosilicate nanoparticles via an aggregation process*. Phys. Chem. Chem. Phys. 24, 9229–9235 (2022). [DOI 10.1039/D1CP05412K](https://doi.org/10.1039/D1CP05412K)
14. R. Dongol, L. Wang, A. N. Cormack, S. K. Sundaram. *Molecular dynamics simulation of sodium aluminosilicate glass structures and glass surface-water reactions using the reactive force field (ReaxFF).* Applied Surface Science 439, 1103–1110 (2018). [DOI 10.1016/j.apsusc.2017.12.180](https://doi.org/10.1016/j.apsusc.2017.12.180)
15. Yun Chen, Jorge S. Dolado, Zhenming Li, Suhong Yin, Qijun Yu, Albina Kostiuchenko, Guang Ye. *A molecular dynamics study of N–A–S–H gel with various Si/Al ratios.* Journal of the American Ceramic Society 105, 6462–6474 (2022). [DOI 10.1111/jace.18597](https://doi.org/10.1111/jace.18597)
16. Long Kang, Xiaonan Yu, Jiayi Dong, Kefeng Yan, Zhiqiang Zhang. *Construction of Bituminous Coal Structure via a Molecular Dynamics-Coupled Hybrid Reverse Monte Carlo Approach*. ACS Omega 11, 31156–31168 (2026). [DOI 10.1021/acsomega.6c00765](https://doi.org/10.1021/acsomega.6c00765)

**Author**

K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
