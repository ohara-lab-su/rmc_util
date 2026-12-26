# Rebuild CCl₄ and Ar DAT inputs in Python

These initialization scripts are based on the source cases in
`rmcpot_relaxFF/test_exe`. Each `rmc_init.py` takes the corresponding
configuration, initial CFG and experimental files. Supply the data files,
executable and force-field files separately. The case numbers identify the
sources. Case 1 runs the original DAT directly as a baseline, while cases
2–4 show how to generate its input through Python.

Run `rmc_util install` in the run directory and place the input files there.
Set `rmc_bin` in `config.yml` to a RMC_POT executable that supports the
input and potential. Save the selected example as `rmc_init.py` and run
`python rmc.py`. Set `auto_write: false` to save the inputs once at the end.

## Inputs and case selection

- Set `cfg_name: ccl4_at` for atomic CCl₄, or `cfg_name: ccl4_mol` for
  molecular moves. Both use `element_info: [C, Cl]` and
  `rmc_exp_filename: c4.sq`. Case 6 also needs `ccl4_mol.cus`.
- Ar uses `cfg_name: Ar_pot`, `element_info: [Ar]` and
  `rmc_exp_filename: Ar.sq`. Each Ar LJ case requires the relevant
  `ffoplsaa.itp` and the 4,000-atom `Ar_pot.cfg`. The TOP molecule count
  belongs to this input.
- The CCl₄ FNC maps C and four Cl site groups to known molecules and checks
  distances through the periodic cell. Adjust the mapping for a CFG that
  uses a different atom order. The coefficients and stopping settings are
  case parameters.
- The fixed example selects data points. The detailed free example can
  select physical Q bounds. The minimal examples use `use_template=False`
  and `set_run_time()` to omit optional settings supported by the executable.
- Inspect the generated DAT and FNC or TOP along with the log and HST.
  Evaluate completion, fit and structural quality separately.

See [DAT methods by task](../api/dat_methods.md) for the method contracts.

| Case | Input | Main operations |
| --- | --- | --- |
| [2](#dat-case-2) | Atomic CCl₄, free DAT | Physical Q range, ND coefficients and nonlinear fitting |
| [3](#dat-case-3) | Atomic CCl₄, fixed DAT | Point-index bounds and distance FNC |
| [4](#dat-case-4) | Atomic CCl₄, minimal free DAT | Empty initialization and omitted save interval |
| [5](#dat-case-5) | Molecular CCl₄, free DAT | Distance FNC and inline move parameters |
| [6](#dat-case-6) | Molecular CCl₄, fixed DAT | Distance FNC and external CUS |
| [7](#dat-case-7) | Molecular CCl₄, minimal free DAT | Distance FNC with minimal molecular move setup |
| [8](#dat-case-8) | Ar LJ, minimal free DAT | ND and LJ with optional default entries omitted |
| [9](#dat-case-9) | Ar LJ, free DAT | Q range, background and explicit LJ settings |
| [10](#dat-case-10) | Ar ReaxFF, free DAT | PuReMD and Yoon S2 |
| [Comparison](#ar-lj-fixed) | Ar LJ, fixed DAT | Point range, fixed LJ and TOP |

(dat-case-2)=
## 2. Atomic CCl₄, free DAT

Physical Q range, ND coefficients and nonlinear fitting  ·  `test_exe/test2_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Prepare atomic CCl₄ with a free-format DAT."""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """Assign intramolecular C–Cl and Cl–Cl distance constraints in CFG site order."""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # Site 0 is C and sites 1–4 are Cl. FNC types 1 and 2 are C–Cl and Cl–Cl.
    local_pairs = (
        (0, 1, 1),
        (0, 2, 1),
        (0, 3, 1),
        (0, 4, 1),
        (1, 2, 2),
        (1, 3, 2),
        (1, 4, 2),
        (2, 3, 2),
        (2, 4, 2),
        (3, 4, 2),
    )
    molecule_count, remainder = divmod(len(structure), len(elements_by_site))
    if remainder or molecule_count == 0:
        raise ValueError(f"Invalid atom count in CCl4 CFG: {len(structure)}")

    # Map equivalent sites across the CFG type blocks.
    instances = []
    for molecule_index in range(molecule_count):
        atom_numbers = {}
        for site, element in enumerate(elements_by_site):
            atom_index = molecule_index + site * molecule_count
            if structure[atom_index].specie.symbol != element:
                raise ValueError(f"CFG atom {atom_index + 1}: expected {element}")
            atom_numbers[site] = atom_index + 1

        for first_site, second_site, constraint_type in local_pairs:
            first_atom = atom_numbers[first_site]
            second_atom = atom_numbers[second_site]
            distance = structure.get_distance(first_atom - 1, second_atom - 1)
            lower, upper = distance_ranges[constraint_type - 1]
            if not lower <= distance <= upper:
                raise ValueError(
                    f"CFG atoms {first_atom} and {second_atom}: "
                    f"{distance:.6f} Å outside [{lower}, {upper}] Å"
                )
        instances.append(atom_numbers)

    fnc = RmcPotDatFnc(fnc_name, auto_write=False, logger=logger)
    fnc.initialize(len(structure), title="CCl4")
    fnc.set_distance_ranges(distance_ranges)
    fnc.add_template_instances(local_pairs, instances)
    logger.info(f"[rmc_init] Writing {fnc_name} for {molecule_count} CCl4 molecules")
    fnc.write()


def run_rmc_init(config, rmc_dat, logger):
    """Select the neutron data by Q range and configure nonlinear fitting."""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(use_free_format=True, prefer_existing=False)  # Select DAT format, fresh input, and template defaults
    rmc_dat.set_density(3.189999952755600e-02)  # Set number density in Å⁻³
    rmc_dat.set_comment("CCl4_at")  # Set the case title
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # Set closest approaches in Å, in upper-triangular pair order
    rmc_dat.set_maximum_moves([0.1, 0.1])  # Set the maximum move in Å per atom type
    rmc_dat.set_r_spacing(0.1)  # Set the radial histogram bin width in Å
    rmc_dat.set_max_atoms_per_cell(5)  # Set the neighbor-search cell capacity
    rmc_dat.set_moveout_option(False)  # Enable or disable priority for atoms that are too close
    rmc_dat.set_num_config_to_collect(0)  # Set the configuration collection count
    rmc_dat.set_collection_step_factor(2)  # Set the collection interval relative to saves
    rmc_dat.set_fnc_switch(1)  # Select the distance-FNC mode
    rmc_dat.set_xmax_used(1.414)  # Set the distance limit relative to the box half-length
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # Use the configured OpenMP thread count
    rmc_dat.set_print_interval(500)  # Set the progress interval in trials
    rmc_dat.set_time_and_save(6, 2)  # Set the run time and save interval in minutes
    rmc_dat.set_history_buffer_size(50)  # Set the history buffer row count
    rmc_dat.set_display_update_interval(5)  # Set the history interval relative to saves
    rmc_dat.set_moveout_fraction(0.5)  # Set the fraction for priority moves
    rmc_dat.set_nonlinear_fit(  # Set damping and the nonlinear-fit stopping conditions
        damping=0.001,
        damping_factor=10.0,
        failure_limit=10,
        max_iterations=1000,
        tolerance=0.001,
    )
    rmc_dat.set_spectral_update_intervals(  # Set correction update intervals in trials
        exafs_shift=1000,
        iq_background=1000,
        axs_shift=1000,
    )
    rmc_dat.set_output_options(  # Choose additional log, coefficient and histogram output
        debug=False,
        write_log=False,
        log_nonlinear_steps=False,
        write_exafs_coefficients=False,
        create_legacy_out=False,
        average_partial_pcf=False,
    )
    rmc_dat.set_r_switch_power(2)  # Set the r power for the supported g(r) correction
    rmc_dat.set_data_flags(  # Select one ND dataset and supply partial coefficients
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # Use the experimental file from config.yml
    rmc_dat.set_exp_q_range(0.55, 9.15)  # Select a Q range in Å⁻¹
    rmc_dat.set_exp_r_spacing(0.1)  # Set dataset-specific radial bins in Å
    rmc_dat.set_exp_rfactor(False)  # Choose the residual metric
    rmc_dat.set_scale_factor(0.0)  # Set the constant to subtract from the experimental data
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # Set the reference series standard deviation
    rmc_dat.set_amplitude_scaling(True)  # Select whether to fit the amplitude
    rmc_dat.set_constant_background(True)  # Select whether to fit a constant background
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # Save the DAT
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-3)=
## 3. Atomic CCl₄, fixed DAT

Point-index bounds and distance FNC  ·  `test_exe/test3_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Prepare atomic CCl₄ with a fixed-format DAT."""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """Assign intramolecular C–Cl and Cl–Cl distance constraints in CFG site order."""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # Site 0 is C and sites 1–4 are Cl. FNC types 1 and 2 are C–Cl and Cl–Cl.
    local_pairs = (
        (0, 1, 1),
        (0, 2, 1),
        (0, 3, 1),
        (0, 4, 1),
        (1, 2, 2),
        (1, 3, 2),
        (1, 4, 2),
        (2, 3, 2),
        (2, 4, 2),
        (3, 4, 2),
    )
    molecule_count, remainder = divmod(len(structure), len(elements_by_site))
    if remainder or molecule_count == 0:
        raise ValueError(f"Invalid atom count in CCl4 CFG: {len(structure)}")

    # Map equivalent sites across the CFG type blocks.
    instances = []
    for molecule_index in range(molecule_count):
        atom_numbers = {}
        for site, element in enumerate(elements_by_site):
            atom_index = molecule_index + site * molecule_count
            if structure[atom_index].specie.symbol != element:
                raise ValueError(f"CFG atom {atom_index + 1}: expected {element}")
            atom_numbers[site] = atom_index + 1

        for first_site, second_site, constraint_type in local_pairs:
            first_atom = atom_numbers[first_site]
            second_atom = atom_numbers[second_site]
            distance = structure.get_distance(first_atom - 1, second_atom - 1)
            lower, upper = distance_ranges[constraint_type - 1]
            if not lower <= distance <= upper:
                raise ValueError(
                    f"CFG atoms {first_atom} and {second_atom}: "
                    f"{distance:.6f} Å outside [{lower}, {upper}] Å"
                )
        instances.append(atom_numbers)

    fnc = RmcPotDatFnc(fnc_name, auto_write=False, logger=logger)
    fnc.initialize(len(structure), title="CCl4")
    fnc.set_distance_ranges(distance_ranges)
    fnc.add_template_instances(local_pairs, instances)
    logger.info(f"[rmc_init] Writing {fnc_name} for {molecule_count} CCl4 molecules")
    fnc.write()


def run_rmc_init(config, rmc_dat, logger):
    """Select the neutron data by point number and register the distance constraints."""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(use_free_format=False, prefer_existing=False)  # Select DAT format, fresh input, and template defaults
    rmc_dat.set_density(0.0319)  # Set number density in Å⁻³
    rmc_dat.set_comment("CCl4_at")  # Set the case title
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # Set closest approaches in Å, in upper-triangular pair order
    rmc_dat.set_maximum_moves([0.1, 0.1])  # Set the maximum move in Å per atom type
    rmc_dat.set_r_spacing(0.1)  # Set the radial histogram bin width in Å
    rmc_dat.set_max_atoms_per_cell(5)  # Set the neighbor-search cell capacity
    rmc_dat.set_moveout_option(False)  # Enable or disable priority for atoms that are too close
    rmc_dat.set_num_config_to_collect(0)  # Set the configuration collection count
    rmc_dat.set_collection_step_factor(2)  # Set the collection interval relative to saves
    rmc_dat.set_fnc_switch(1)  # Select the distance-FNC mode
    rmc_dat.set_xmax_used(1.414)  # Set the distance limit relative to the box half-length
    rmc_dat.set_swap_settings(0, pairs=[1, 0, 0])  # Set the swap fraction and permitted pairs
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # Use the configured OpenMP thread count
    rmc_dat.set_print_interval(500)  # Set the progress interval in trials
    rmc_dat.set_time_and_save(6, 2)  # Set the run time and save interval in minutes
    rmc_dat.set_history_buffer_size(50)  # Set the history buffer row count
    rmc_dat.set_display_update_interval(5)  # Set the history interval relative to saves
    rmc_dat.set_coord_constraint_count(0)  # Set the coordination constraint count
    rmc_dat.set_data_flags(  # Select one ND dataset and supply partial coefficients
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # Use the experimental file from config.yml
    rmc_dat.set_exp_range(1, 100)  # Select 1-based experimental point bounds
    rmc_dat.set_scale_factor(0.0)  # Set the constant to subtract from the experimental data
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # Set the reference series standard deviation
    rmc_dat.set_amplitude_scaling(True)  # Select whether to fit the amplitude
    rmc_dat.set_constant_background(True)  # Select whether to fit a constant background
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # Save the DAT
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-4)=
## 4. Atomic CCl₄, minimal free DAT

Empty initialization and omitted save interval  ·  `test_exe/test4_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Prepare atomic CCl₄ without a DAT template."""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """Assign intramolecular C–Cl and Cl–Cl distance constraints in CFG site order."""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # Site 0 is C and sites 1–4 are Cl. FNC types 1 and 2 are C–Cl and Cl–Cl.
    local_pairs = (
        (0, 1, 1),
        (0, 2, 1),
        (0, 3, 1),
        (0, 4, 1),
        (1, 2, 2),
        (1, 3, 2),
        (1, 4, 2),
        (2, 3, 2),
        (2, 4, 2),
        (3, 4, 2),
    )
    molecule_count, remainder = divmod(len(structure), len(elements_by_site))
    if remainder or molecule_count == 0:
        raise ValueError(f"Invalid atom count in CCl4 CFG: {len(structure)}")

    # Map equivalent sites across the CFG type blocks.
    instances = []
    for molecule_index in range(molecule_count):
        atom_numbers = {}
        for site, element in enumerate(elements_by_site):
            atom_index = molecule_index + site * molecule_count
            if structure[atom_index].specie.symbol != element:
                raise ValueError(f"CFG atom {atom_index + 1}: expected {element}")
            atom_numbers[site] = atom_index + 1

        for first_site, second_site, constraint_type in local_pairs:
            first_atom = atom_numbers[first_site]
            second_atom = atom_numbers[second_site]
            distance = structure.get_distance(first_atom - 1, second_atom - 1)
            lower, upper = distance_ranges[constraint_type - 1]
            if not lower <= distance <= upper:
                raise ValueError(
                    f"CFG atoms {first_atom} and {second_atom}: "
                    f"{distance:.6f} Å outside [{lower}, {upper}] Å"
                )
        instances.append(atom_numbers)

    fnc = RmcPotDatFnc(fnc_name, auto_write=False, logger=logger)
    fnc.initialize(len(structure), title="CCl4")
    fnc.set_distance_ranges(distance_ranges)
    fnc.add_template_instances(local_pairs, instances)
    logger.info(f"[rmc_init] Writing {fnc_name} for {molecule_count} CCl4 molecules")
    fnc.write()


def run_rmc_init(config, rmc_dat, logger):
    """Set the run time and leave the save interval unspecified."""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(  # Select DAT format, fresh input, and template defaults
        use_free_format=True,
        prefer_existing=False,
        use_template=False,
    )
    rmc_dat.set_comment("CCl4_at")  # Set the case title
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # Set closest approaches in Å, in upper-triangular pair order
    rmc_dat.set_moveout_option(False)  # Enable or disable priority for atoms that are too close
    rmc_dat.set_print_interval(500)  # Set the progress interval in trials
    rmc_dat.set_run_time(6)  # Set the run time in minutes and omit the save interval
    rmc_dat.set_history_buffer_size(50)  # Set the history buffer row count
    rmc_dat.set_display_update_interval(5)  # Set the history interval relative to saves
    rmc_dat.set_fnc_switch(1)  # Select the distance-FNC mode
    rmc_dat.set_xmax_used(1.414)  # Set the distance limit relative to the box half-length
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # Use the configured OpenMP thread count
    rmc_dat.set_data_flags(  # Select one ND dataset and supply partial coefficients
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # Use the experimental file from config.yml
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # Set the reference series standard deviation
    rmc_dat.set_amplitude_scaling(True)  # Select whether to fit the amplitude
    rmc_dat.set_constant_background(True)  # Select whether to fit a constant background
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # Save the DAT
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-5)=
## 5. Molecular CCl₄, free DAT

Distance FNC and inline move parameters  ·  `test_exe/test5_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Prepare a free-format DAT for molecular CCl₄ moves."""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """Assign intramolecular C–Cl and Cl–Cl distance constraints in CFG site order."""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # Site 0 is C and sites 1–4 are Cl. FNC types 1 and 2 are C–Cl and Cl–Cl.
    local_pairs = (
        (0, 1, 1),
        (0, 2, 1),
        (0, 3, 1),
        (0, 4, 1),
        (1, 2, 2),
        (1, 3, 2),
        (1, 4, 2),
        (2, 3, 2),
        (2, 4, 2),
        (3, 4, 2),
    )
    molecule_count, remainder = divmod(len(structure), len(elements_by_site))
    if remainder or molecule_count == 0:
        raise ValueError(f"Invalid atom count in CCl4 CFG: {len(structure)}")

    # Map equivalent sites across the CFG type blocks.
    instances = []
    for molecule_index in range(molecule_count):
        atom_numbers = {}
        for site, element in enumerate(elements_by_site):
            atom_index = molecule_index + site * molecule_count
            if structure[atom_index].specie.symbol != element:
                raise ValueError(f"CFG atom {atom_index + 1}: expected {element}")
            atom_numbers[site] = atom_index + 1

        for first_site, second_site, constraint_type in local_pairs:
            first_atom = atom_numbers[first_site]
            second_atom = atom_numbers[second_site]
            distance = structure.get_distance(first_atom - 1, second_atom - 1)
            lower, upper = distance_ranges[constraint_type - 1]
            if not lower <= distance <= upper:
                raise ValueError(
                    f"CFG atoms {first_atom} and {second_atom}: "
                    f"{distance:.6f} Å outside [{lower}, {upper}] Å"
                )
        instances.append(atom_numbers)

    fnc = RmcPotDatFnc(fnc_name, auto_write=False, logger=logger)
    fnc.initialize(len(structure), title="CCl4")
    fnc.set_distance_ranges(distance_ranges)
    fnc.add_template_instances(local_pairs, instances)
    logger.info(f"[rmc_init] Writing {fnc_name} for {molecule_count} CCl4 molecules")
    fnc.write()


def run_rmc_init(config, rmc_dat, logger):
    """Write the molecular move parameters and the distance constraints."""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(use_free_format=True, prefer_existing=False)  # Select DAT format, fresh input, and template defaults
    rmc_dat.set_density(3.189999952755600e-02)  # Set number density in Å⁻³
    rmc_dat.set_comment("CCl4_mol")  # Set the case title
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # Set closest approaches in Å, in upper-triangular pair order
    rmc_dat.set_maximum_moves([0.1, 0.1])  # Set the maximum move in Å per atom type
    rmc_dat.set_r_spacing(0.1)  # Set the radial histogram bin width in Å
    rmc_dat.set_max_atoms_per_cell(5)  # Set the neighbor-search cell capacity
    rmc_dat.set_moveout_option(False)  # Enable or disable priority for atoms that are too close
    rmc_dat.set_num_config_to_collect(0)  # Set the configuration collection count
    rmc_dat.set_collection_step_factor(5)  # Set the collection interval relative to saves
    rmc_dat.set_fnc_switch(1)  # Select the distance-FNC mode
    rmc_dat.set_xmax_used(1.414)  # Set the distance limit relative to the box half-length
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # Use the configured OpenMP thread count
    rmc_dat.set_print_interval(500)  # Set the progress interval in trials
    rmc_dat.set_time_and_save(6, 2)  # Set the run time and save interval in minutes
    rmc_dat.set_history_buffer_size(50)  # Set the history buffer row count
    rmc_dat.set_display_update_interval(5)  # Set the history interval relative to saves
    rmc_dat.set_moveout_fraction(0.5)  # Set the fraction for priority moves
    rmc_dat.set_nonlinear_fit(  # Set damping and the nonlinear-fit stopping conditions
        damping=0.001,
        damping_factor=10.0,
        failure_limit=10,
        max_iterations=1000,
        tolerance=0.001,
    )
    rmc_dat.set_spectral_update_intervals(  # Set correction update intervals in trials
        exafs_shift=1000,
        iq_background=1000,
        axs_shift=1000,
    )
    rmc_dat.set_output_options(  # Choose additional log, coefficient and histogram output
        debug=False,
        write_log=False,
        log_nonlinear_steps=False,
        write_exafs_coefficients=False,
        create_legacy_out=False,
        average_partial_pcf=False,
    )
    rmc_dat.set_r_switch_power(2)  # Set the r power for the supported g(r) correction
    rmc_dat.set_data_flags(  # Select one ND dataset and supply partial coefficients
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # Use the experimental file from config.yml
    rmc_dat.set_exp_q_range(0.55, 9.15)  # Select a Q range in Å⁻¹
    rmc_dat.set_exp_r_spacing(0.1)  # Set dataset-specific radial bins in Å
    rmc_dat.set_exp_rfactor(False)  # Choose the residual metric
    rmc_dat.set_scale_factor(0.0)  # Set the constant to subtract from the experimental data
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # Set the reference series standard deviation
    rmc_dat.set_amplitude_scaling(True)  # Select whether to fit the amplitude
    rmc_dat.set_constant_background(True)  # Select whether to fit a constant background
    rmc_dat.set_custom_move(5, [0.5, 5, 0.01, 0.01, 3.0])  # Set molecular translation, rotation and internal moves
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # Save the DAT
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-6)=
## 6. Molecular CCl₄, fixed DAT

Distance FNC and external CUS  ·  `test_exe/test6_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Prepare a fixed-format DAT for molecular CCl₄ moves."""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """Assign intramolecular C–Cl and Cl–Cl distance constraints in CFG site order."""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # Site 0 is C and sites 1–4 are Cl. FNC types 1 and 2 are C–Cl and Cl–Cl.
    local_pairs = (
        (0, 1, 1),
        (0, 2, 1),
        (0, 3, 1),
        (0, 4, 1),
        (1, 2, 2),
        (1, 3, 2),
        (1, 4, 2),
        (2, 3, 2),
        (2, 4, 2),
        (3, 4, 2),
    )
    molecule_count, remainder = divmod(len(structure), len(elements_by_site))
    if remainder or molecule_count == 0:
        raise ValueError(f"Invalid atom count in CCl4 CFG: {len(structure)}")

    # Map equivalent sites across the CFG type blocks.
    instances = []
    for molecule_index in range(molecule_count):
        atom_numbers = {}
        for site, element in enumerate(elements_by_site):
            atom_index = molecule_index + site * molecule_count
            if structure[atom_index].specie.symbol != element:
                raise ValueError(f"CFG atom {atom_index + 1}: expected {element}")
            atom_numbers[site] = atom_index + 1

        for first_site, second_site, constraint_type in local_pairs:
            first_atom = atom_numbers[first_site]
            second_atom = atom_numbers[second_site]
            distance = structure.get_distance(first_atom - 1, second_atom - 1)
            lower, upper = distance_ranges[constraint_type - 1]
            if not lower <= distance <= upper:
                raise ValueError(
                    f"CFG atoms {first_atom} and {second_atom}: "
                    f"{distance:.6f} Å outside [{lower}, {upper}] Å"
                )
        instances.append(atom_numbers)

    fnc = RmcPotDatFnc(fnc_name, auto_write=False, logger=logger)
    fnc.initialize(len(structure), title="CCl4")
    fnc.set_distance_ranges(distance_ranges)
    fnc.add_template_instances(local_pairs, instances)
    logger.info(f"[rmc_init] Writing {fnc_name} for {molecule_count} CCl4 molecules")
    fnc.write()


def run_rmc_init(config, rmc_dat, logger):
    """Select the scattering points and use the external CUS file for molecular moves."""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(use_free_format=False, prefer_existing=False)  # Select DAT format, fresh input, and template defaults
    rmc_dat.set_density(0.0319)  # Set number density in Å⁻³
    rmc_dat.set_comment("CCl4_mol")  # Set the case title
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # Set closest approaches in Å, in upper-triangular pair order
    rmc_dat.set_maximum_moves([0.1, 0.1])  # Set the maximum move in Å per atom type
    rmc_dat.set_r_spacing(0.1)  # Set the radial histogram bin width in Å
    rmc_dat.set_max_atoms_per_cell(5)  # Set the neighbor-search cell capacity
    rmc_dat.set_moveout_option(False)  # Enable or disable priority for atoms that are too close
    rmc_dat.set_num_config_to_collect(0)  # Set the configuration collection count
    rmc_dat.set_collection_step_factor(5)  # Set the collection interval relative to saves
    rmc_dat.set_fnc_switch(1)  # Select the distance-FNC mode
    rmc_dat.set_xmax_used(1.414)  # Set the distance limit relative to the box half-length
    rmc_dat.set_swap_settings(0, pairs=[1, 0, 0])  # Set the swap fraction and permitted pairs
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # Use the configured OpenMP thread count
    rmc_dat.set_print_interval(500)  # Set the progress interval in trials
    rmc_dat.set_time_and_save(6, 2)  # Set the run time and save interval in minutes
    rmc_dat.set_history_buffer_size(50)  # Set the history buffer row count
    rmc_dat.set_display_update_interval(5)  # Set the history interval relative to saves
    rmc_dat.set_coord_constraint_count(0)  # Set the coordination constraint count
    rmc_dat.set_data_flags(  # Select one ND dataset and supply partial coefficients
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # Use the experimental file from config.yml
    rmc_dat.set_exp_range(1, 100)  # Select 1-based experimental point bounds
    rmc_dat.set_scale_factor(0.0)  # Set the constant to subtract from the experimental data
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # Set the reference series standard deviation
    rmc_dat.set_amplitude_scaling(True)  # Select whether to fit the amplitude
    rmc_dat.set_constant_background(True)  # Select whether to fit a constant background
    rmc_dat.set_num_atoms_per_move(5)  # Set the number of atoms in a move
    rmc_dat.set_custom_move_flag(1)  # Select custom moves from the separate CUS file
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # Save the DAT
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-7)=
## 7. Molecular CCl₄, minimal free DAT

Distance FNC with minimal molecular move setup  ·  `test_exe/test7_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Prepare molecular CCl₄ without a DAT template."""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """Assign intramolecular C–Cl and Cl–Cl distance constraints in CFG site order."""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # Site 0 is C and sites 1–4 are Cl. FNC types 1 and 2 are C–Cl and Cl–Cl.
    local_pairs = (
        (0, 1, 1),
        (0, 2, 1),
        (0, 3, 1),
        (0, 4, 1),
        (1, 2, 2),
        (1, 3, 2),
        (1, 4, 2),
        (2, 3, 2),
        (2, 4, 2),
        (3, 4, 2),
    )
    molecule_count, remainder = divmod(len(structure), len(elements_by_site))
    if remainder or molecule_count == 0:
        raise ValueError(f"Invalid atom count in CCl4 CFG: {len(structure)}")

    # Map equivalent sites across the CFG type blocks.
    instances = []
    for molecule_index in range(molecule_count):
        atom_numbers = {}
        for site, element in enumerate(elements_by_site):
            atom_index = molecule_index + site * molecule_count
            if structure[atom_index].specie.symbol != element:
                raise ValueError(f"CFG atom {atom_index + 1}: expected {element}")
            atom_numbers[site] = atom_index + 1

        for first_site, second_site, constraint_type in local_pairs:
            first_atom = atom_numbers[first_site]
            second_atom = atom_numbers[second_site]
            distance = structure.get_distance(first_atom - 1, second_atom - 1)
            lower, upper = distance_ranges[constraint_type - 1]
            if not lower <= distance <= upper:
                raise ValueError(
                    f"CFG atoms {first_atom} and {second_atom}: "
                    f"{distance:.6f} Å outside [{lower}, {upper}] Å"
                )
        instances.append(atom_numbers)

    fnc = RmcPotDatFnc(fnc_name, auto_write=False, logger=logger)
    fnc.initialize(len(structure), title="CCl4")
    fnc.set_distance_ranges(distance_ranges)
    fnc.add_template_instances(local_pairs, instances)
    logger.info(f"[rmc_init] Writing {fnc_name} for {molecule_count} CCl4 molecules")
    fnc.write()


def run_rmc_init(config, rmc_dat, logger):
    """Write the minimal molecular move settings and the FNC reference."""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(  # Select DAT format, fresh input, and template defaults
        use_free_format=True,
        prefer_existing=False,
        use_template=False,
    )
    rmc_dat.set_comment("CCl4_mol")  # Set the case title
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # Set closest approaches in Å, in upper-triangular pair order
    rmc_dat.set_moveout_option(False)  # Enable or disable priority for atoms that are too close
    rmc_dat.set_print_interval(500)  # Set the progress interval in trials
    rmc_dat.set_run_time(6)  # Set the run time in minutes and omit the save interval
    rmc_dat.set_history_buffer_size(50)  # Set the history buffer row count
    rmc_dat.set_display_update_interval(5)  # Set the history interval relative to saves
    rmc_dat.set_fnc_switch(1)  # Select the distance-FNC mode
    rmc_dat.set_xmax_used(1.414)  # Set the distance limit relative to the box half-length
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # Use the configured OpenMP thread count
    rmc_dat.set_data_flags(  # Select one ND dataset and supply partial coefficients
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # Use the experimental file from config.yml
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # Set the reference series standard deviation
    rmc_dat.set_amplitude_scaling(True)  # Select whether to fit the amplitude
    rmc_dat.set_constant_background(True)  # Select whether to fit a constant background
    rmc_dat.set_custom_move(5, [0.5, 5, 0.01, 0.01, 3.0])  # Set molecular translation, rotation and internal moves
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # Save the DAT
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-8)=
## 8. Ar LJ, minimal free DAT

ND and LJ with optional default entries omitted  ·  `test_exe/test8_inp/rmc_init.py`

```python
#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Prepare a minimal free-format DAT for argon."""

from rmc_util.rmc_pot_dat_top import RmcPotDatTop


def write_argon_top(cfg_name, logger):
    """Write the Ar atom type and molecule count to the TOP file."""
    topology = RmcPotDatTop(cfg_name, auto_write=False, logger=logger)
    topology.clear()
    topology.add_include("ffoplsaa.itp")
    topology.begin_molecule_type("Ar", exclusions=1)
    topology.add_atom(
        serial=1,
        atom_type="opls_097",
        residue_number=1,
        residue_name="Ar",
        atom_name="Ar",
        charge_group=1,
        charge=0.0,
        mass=39.948,
        first_rmc_index=1,
        second_rmc_index=2,
    )
    topology.set_system("Argon")
    topology.set_molecules([("Ar", 4000)])
    logger.info(f"[rmc_init] Writing {cfg_name}.top")
    topology.write()


def run_rmc_init(config, rmc_dat, logger):
    """Set the neutron and Lennard-Jones terms and leave optional fields at their defaults."""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    write_argon_top(config.cfg_name, logger)
    rmc_dat.init(  # Select DAT format, fresh input, and template defaults
        use_free_format=True,
        prefer_existing=False,
        use_template=False,
    )
    rmc_dat.set_comment("Ar_pot_example")  # Set the case title
    rmc_dat.set_cutoffs([3.0])  # Set closest approaches in Å, in upper-triangular pair order
    rmc_dat.set_moveout_option(False)  # Enable or disable priority for atoms that are too close
    rmc_dat.set_print_interval(1000)  # Set the progress interval in trials
    rmc_dat.set_run_time(10)  # Set the run time in minutes and omit the save interval
    rmc_dat.set_history_buffer_size(1)  # Set the history buffer row count
    rmc_dat.set_display_update_interval(0)  # Set the history interval relative to saves
    rmc_dat.set_xmax_used(1.414)  # Set the distance limit relative to the box half-length
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # Use the configured OpenMP thread count
    rmc_dat.set_data_flags(  # Select one ND dataset and supply partial coefficients
        [0, 1, 0, 0],
        partial_coeffs=[1.0],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # Use the experimental file from config.yml
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # Set the reference series standard deviation
    rmc_dat.set_lj_potential(  # Set LJ distances in Å and energies in kJ/mol
        ngr_types=1,
        lj_sigma=[3.401],
        lj_epsilon=[0.027458],
        cutoff_vdw=10.0,
        vdw_sigma="ms0.05",
        scale_14_vdw=0.5,
        use_coulomb=False,
        write_defaults=False,
    )
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # Save the DAT
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-9)=
## 9. Ar LJ, free DAT

Q range, background and explicit LJ settings  ·  `test_exe/test9_inp/rmc_init.py`

```python
#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Prepare argon with explicit Lennard-Jones settings."""


from rmc_util.rmc_pot_dat_top import RmcPotDatTop


def write_argon_top(cfg_name, logger):
    """Write the Ar atom type and molecule count to the TOP file."""
    topology = RmcPotDatTop(cfg_name, auto_write=False, logger=logger)
    topology.clear()
    topology.add_include("ffoplsaa.itp")
    topology.begin_molecule_type("Ar", exclusions=1)
    topology.add_atom(
        serial=1,
        atom_type="opls_097",
        residue_number=1,
        residue_name="Ar",
        atom_name="Ar",
        charge_group=1,
        charge=0.0,
        mass=39.948,
        first_rmc_index=1,
        second_rmc_index=2,
    )
    topology.set_system("Argon")
    topology.set_molecules([("Ar", 4000)])
    logger.info(f"[rmc_init] Writing {cfg_name}.top")
    topology.write()


def run_rmc_init(config, rmc_dat, logger):
    """Write the Q range, background and Ar–Ar coefficients to a free-format DAT."""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    write_argon_top(config.cfg_name, logger)
    rmc_dat.init(use_free_format=True, prefer_existing=False)  # Select DAT format, fresh input, and template defaults
    rmc_dat.set_comment("Ar_pot_example")  # Set the case title
    rmc_dat.set_density(2.164700009306502e-02)  # Set number density in Å⁻³
    rmc_dat.set_cutoffs([3.0])  # Set closest approaches in Å, in upper-triangular pair order
    rmc_dat.set_maximum_moves([0.1])  # Set the maximum move in Å per atom type
    rmc_dat.set_r_spacing(0.1)  # Set the radial histogram bin width in Å
    rmc_dat.set_moveout_option(False)  # Enable or disable priority for atoms that are too close
    rmc_dat.set_moveout_fraction(0.5)  # Set the fraction for priority moves
    rmc_dat.set_print_interval(1000)  # Set the progress interval in trials
    rmc_dat.set_time_and_save(10, 2)  # Set the run time and save interval in minutes
    rmc_dat.set_history_buffer_size(1)  # Set the history buffer row count
    rmc_dat.set_display_update_interval(0)  # Set the history interval relative to saves
    rmc_dat.set_num_config_to_collect(0)  # Set the configuration collection count
    rmc_dat.set_collection_step_factor(1)  # Set the collection interval relative to saves
    rmc_dat.set_fnc_switch(0)  # Select the distance-FNC mode
    rmc_dat.set_xmax_used(1.414)  # Set the distance limit relative to the box half-length
    rmc_dat.set_max_atoms_per_cell(5)  # Set the neighbor-search cell capacity
    rmc_dat.set_spectral_update_intervals(  # Set correction update intervals in trials
        exafs_shift=1000,
        iq_background=1000,
        axs_shift=1000,
    )
    rmc_dat.set_nonlinear_fit(  # Set damping and the nonlinear-fit stopping conditions
        damping=0.001,
        damping_factor=10.0,
        failure_limit=10,
        max_iterations=1000,
        tolerance=0.001,
    )
    rmc_dat.set_output_options(  # Choose additional log, coefficient and histogram output
        debug=False,
        write_log=False,
        log_nonlinear_steps=False,
        write_exafs_coefficients=False,
        create_legacy_out=False,
        average_partial_pcf=False,
    )
    rmc_dat.set_r_switch_power(2)  # Set the r power for the supported g(r) correction
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # Use the configured OpenMP thread count
    rmc_dat.set_data_flags(  # Select one ND dataset and supply partial coefficients
        [0, 1, 0, 0],
        partial_coeffs=[1.0],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # Use the experimental file from config.yml
    rmc_dat.set_exp_q_range(0.2, 12.0)  # Select a Q range in Å⁻¹
    rmc_dat.set_exp_r_spacing(0.1)  # Set dataset-specific radial bins in Å
    rmc_dat.set_scale_factor(0.0)  # Set the constant to subtract from the experimental data
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # Set the reference series standard deviation
    rmc_dat.set_exp_rfactor(False)  # Choose the residual metric
    rmc_dat.set_amplitude_scaling(False)  # Select whether to fit the amplitude
    rmc_dat.set_constant_background(False)  # Select whether to fit a constant background
    rmc_dat.set_linear_background(False)  # Select whether to fit a linear background
    rmc_dat.set_quadratic_background(False)  # Select whether to fit a quadratic background
    rmc_dat.set_lj_potential(  # Set LJ distances in Å and energies in kJ/mol
        ngr_types=1,
        lj_sigma=[3.401],
        lj_epsilon=[0.027458],
        cutoff_vdw=10.0,
        vdw_sigma="ms0.05",
        coul_sigma="s0.05",
        scale_14_vdw=0.5,
    )
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # Save the DAT
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-10)=
## 10. Ar ReaxFF, free DAT

`test_exe/test10_inp/rmc_init.py` uses `Ar_pot.cfg` and `Ar.sq` with
`rmcp_puremd_agc.exe`. Place `Yoon-2016-S2.ffield` in the run directory.
`set_puremd_potential()` sets `PUREMD-REAXFF = 1`,
`PUREMD-REAXFF-FILE = Yoon-2016-S2.ffield` and `PUREMD-REAXFF-SIGMA = 0.10`
in `[GENERAL]`. Use `set_puremd_debug()` to inspect trial energies and
acceptance decisions. This case requires no TOP file.

(ar-lj-fixed)=
## Comparison with Ar LJ, fixed DAT

Point range, fixed LJ and TOP

```python
#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Prepare a fixed-format DAT and TOP for argon."""

from rmc_util.rmc_pot_dat_top import RmcPotDatTop


def write_argon_top(cfg_name, logger):
    """Write the Ar atom type and molecule count to the TOP file."""
    topology = RmcPotDatTop(cfg_name, auto_write=False, logger=logger)
    topology.clear()
    topology.add_include("ffoplsaa.itp")
    topology.begin_molecule_type("Ar", exclusions=1)
    topology.add_atom(
        serial=1,
        atom_type="opls_097",
        residue_number=1,
        residue_name="Ar",
        atom_name="Ar",
        charge_group=1,
        charge=0.0,
        mass=39.948,
        first_rmc_index=1,
        second_rmc_index=2,
    )
    topology.set_system("Argon")
    topology.set_molecules([("Ar", 4000)])
    logger.info(f"[rmc_init] Writing {cfg_name}.top")
    topology.write()


def run_rmc_init(config, rmc_dat, logger):
    """Select data by point number and register the Lennard-Jones interaction and topology."""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    write_argon_top(config.cfg_name, logger)
    rmc_dat.init(use_free_format=False, prefer_existing=False)  # Select DAT format, fresh input, and template defaults
    rmc_dat.set_comment("Ar_pot_example")  # Set the case title
    rmc_dat.set_density(0.021647)  # Set number density in Å⁻³
    rmc_dat.set_cutoffs([3.0])  # Set closest approaches in Å, in upper-triangular pair order
    rmc_dat.set_maximum_moves([0.1])  # Set the maximum move in Å per atom type
    rmc_dat.set_r_spacing(0.1)  # Set the radial histogram bin width in Å
    rmc_dat.set_moveout_option(False)  # Enable or disable priority for atoms that are too close
    rmc_dat.set_num_config_to_collect(0)  # Set the configuration collection count
    rmc_dat.set_print_interval(1000)  # Set the progress interval in trials
    rmc_dat.set_time_and_save(10, 2)  # Set the run time and save interval in minutes
    rmc_dat.set_data_flags(  # Select one ND dataset and supply partial coefficients
        [0, 1, 0, 0],
        partial_coeffs=[1.0],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # Use the experimental file from config.yml
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # Set the reference series standard deviation
    rmc_dat.set_exp_range(1, 60)  # Select 1-based experimental point bounds
    rmc_dat.set_scale_factor(0.0)  # Set the constant to subtract from the experimental data
    rmc_dat.set_amplitude_scaling(False)  # Select whether to fit the amplitude
    rmc_dat.set_constant_background(False)  # Select whether to fit a constant background
    rmc_dat.set_angle_bin_width(0.1)  # Set the cosine-bin width
    rmc_dat.set_coord_constraint_count(0)  # Set the coordination constraint count
    rmc_dat.set_lj_potential(  # Set LJ distances in Å and energies in kJ/mol
        ngr_types=1,
        lj_sigma=[3.401],
        lj_epsilon=[0.027458],
        cutoff_vdw=10.0,
        vdw_sigma="ms0.05",
        scale_14_vdw=0.5,
        coul_sigma="s0.05",
    )
    rmc_dat.set_fnc_switch(0)  # Select the distance-FNC mode
    rmc_dat.set_xmax_used(1.414)  # Set the distance limit relative to the box half-length
    rmc_dat.set_history_buffer_size(1)  # Set the history buffer row count
    rmc_dat.set_display_update_interval(0)  # Set the history interval relative to saves
    rmc_dat.set_max_atoms_per_cell(5)  # Set the neighbor-search cell capacity
    rmc_dat.set_swap_settings(0, pairs=[1, 0, 0])  # Set the swap fraction and permitted pairs
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # Use the configured OpenMP thread count
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # Save the DAT
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```
