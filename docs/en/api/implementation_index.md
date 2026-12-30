# Implementation index

Definition lines refer to `src/rmc_util/` in `v0.3.0`. Search by class or function name in other revisions.
See the [Sphinx API](generated/modules.rst) for signatures, return types and docstrings.

## `rmc_util`

`src/rmc_util/__init__.py`

Collects package entry points.

## `rmc_util.config`

`src/rmc_util/config.py`

- [`Config`](config.md) (L14)
  - `__init__()` (L91)
  - `load_yaml()` (L109)

## `rmc_util.install`

`src/rmc_util/install.py`

- `find_installed_scripts` (L36)
- `install_scripts` (L66)
- `main` (L132)

## `rmc_util.potential_reaxff`

`src/rmc_util/potential_reaxff.py`

- `ReaxffPotential` (L108)
  - `__init__()` (L135)
  - `evaluate()` (L144)
  - `evaluate_cfg()` (L192)

## `rmc_util.potential_shik`

`src/rmc_util/potential_shik.py`

- `ShikPotential` (L10)
  - `__init__()` (L90)
  - `make_potential()` (L117)

## `rmc_util.potential_thomas`

`src/rmc_util/potential_thomas.py`

- `ThomasPotential` (L17)
  - `__init__()` (L73)
  - `make_bonds_from_cfg()` (L134)
  - `from_cfg()` (L228)
  - `from_file()` (L244)
  - `make_potential()` (L253)

## `rmc_util.rmc_pot`

`src/rmc_util/rmc_pot.py`

- `RmcPot` (L25)
  - `__init__()` (L30)
  - `rmc_dat` (L107, property)
  - [`get_cfg_name()`](rmc_pot.md) (L111)
  - `set_cfg_name()` (L115)
  - `set_tag()` (L134)
  - `get_tag()` (L150)
  - `init()` (L169)
  - `preprocess()` (L179)
  - `postprocess()` (L263)
  - `check_fnc_cutoff_consistency()` (L304)
  - `run()` (L706)
  - `ensure_vasp5_format()` (L847)

## `rmc_util.rmc_pot_dat`

`src/rmc_util/rmc_pot_dat.py`

- `RmcPotDat` (L24)
  - `__init__()` (L48)
  - `set_free_format()` (L83)
  - [`get_cfg_name()`](rmc_pot_dat.md) (L102)
  - `set_cfg_name()` (L106)
  - `init()` (L116)
  - `set_last_gen()` (L215)
  - `set_exp_filename()` (L239)
  - `set_xray_weights()` (L301)
  - `set_calculated_xray_weights()` (L376)
  - `set_density_from_sphere_radius()` (L560)
  - `set_sphere_radius()` (L579)
  - `validate_lammps_shik_input_file()` (L657)
  - `is_free_format()` (L667)
- `main` (L697)

## `rmc_util.rmc_pot_dat_fixed`

`src/rmc_util/rmc_pot_dat_fixed.py`

- `RmcPotDatFixed` (L69)
  - `__init__()` (L84)
  - `set_cfg_name()` (L177)
  - `create_dat_file()` (L185)
  - `load()` (L260)
  - `write()` (L292)
  - `set_element_info()` (L450)
  - `get_comment()` (L466)
  - `set_comment()` (L477)
  - `get_density()` (L487)
  - `set_density()` (L506)
  - `get_cutoffs()` (L516)
  - `set_cutoffs()` (L539)
  - `get_maximum_moves()` (L620)
  - `get_max_moves()` (L644)
  - `set_maximum_moves()` (L651)
  - `get_r_spacing()` (L678)
  - `set_r_spacing()` (L700)
  - `get_moveout_option()` (L712)
  - `set_moveout_option()` (L752)
  - `get_num_config_to_collect()` (L787)
  - `set_num_config_to_collect()` (L828)
  - `set_collection_step_factor()` (L867)
  - `set_moveout_fraction()` (L875)
  - `get_print_interval()` (L884)
  - `set_print_interval()` (L920)
  - `get_time_and_save()` (L951)
  - `set_run_time()` (L988)
  - `set_time_and_save()` (L995)
  - `get_data_flags()` (L1045)
  - `set_data_flags()` (L1069)
  - `get_exp_filename()` (L1213)
  - `set_exp_filename()` (L1252)
  - `get_exp_range()` (L1317)
  - `set_exp_range()` (L1332)
  - `set_exp_q_range()` (L1355)
  - `set_exp_r_spacing()` (L1370)
  - `set_exp_rfactor()` (L1386)
  - `set_nonlinear_fit()` (L1400)
  - `set_spectral_update_intervals()` (L1416)
  - `set_output_options()` (L1430)
  - `set_r_switch_power()` (L1447)
  - `get_scale_factor()` (L1459)
  - `set_scale_factor()` (L1466)
  - `get_sigma_factor()` (L1480)
  - `set_partial_coeffs()` (L1502)
  - `set_sigma_factor()` (L1515)
  - `get_amplitude_scaling()` (L1578)
  - `set_amplitude_scaling()` (L1582)
  - `get_constant_background()` (L1595)
  - `set_constant_background()` (L1599)
  - `get_linear_background()` (L1609)
  - `set_linear_background()` (L1613)
  - `get_quadratic_background()` (L1623)
  - `set_quadratic_background()` (L1627)
  - `get_angle_constraint_count()` (L1730)
  - `set_angle_constraint_count()` (L1734)
  - `set_angle_constraint()` (L1738)
  - `set_angle_bin_width()` (L1780)
  - `get_coord_constraint_count()` (L1790)
  - `set_coord_constraint_count()` (L1794)
  - `set_coord_constraint()` (L1798)
  - `get_avg_coord_constraint_count()` (L1837)
  - `set_avg_coord_constraint_count()` (L1841)
  - `add_average_coord_constraint()` (L1845)
  - `set_lj_potential()` (L1897)
  - `get_pair_potential_settings()` (L1988)
  - `set_tabulated_shik_potential()` (L2018)
  - `set_pair_potential()` (L2046)
  - `clear_pair_potential()` (L2214)
  - `set_lammps_shik_potential()` (L2252)
  - `set_lammps_shik_debug()` (L2267)
  - `set_lammps_potential()` (L2226)
  - `set_lammps_debug()` (L2240)
  - `set_puremd_debug()` (L2279)
  - `set_puremd_qeq_failure()` (L2291)
  - `set_puremd_charge_model()` (L2302)
  - `set_puremd_potential()` (L2313)
  - `get_potential_flag()` (L2332)
  - `set_potential_flag()` (L2350)
  - `get_fnc_switch()` (L2367)
  - `get_fnc_options()` (L2391)
  - `set_fnc_switch()` (L2457)
  - `get_fnc_distance_ranges()` (L2556)
  - `set_fnc_distance_ranges()` (L2623)
  - `get_initial_bin_shift()` (L2707)
  - `set_initial_bin_shift()` (L2720)
  - `get_xmax_used()` (L2731)
  - `set_xmax_used()` (L2744)
  - `get_num_atoms_per_move()` (L2757)
  - `set_num_atoms_per_move()` (L2774)
  - `get_history_buffer_size()` (L2785)
  - `set_history_buffer_size()` (L2798)
  - `get_display_update_interval()` (L2809)
  - `set_display_update_interval()` (L2818)
  - `get_custom_move_flag()` (L2829)
  - `set_custom_move_flag()` (L2838)
  - `get_load_histogram_flag()` (L2849)
  - `set_load_histogram_flag()` (L2858)
  - `get_max_atoms_per_cell()` (L2869)
  - `set_max_atoms_per_cell()` (L2878)
  - `get_swap_settings()` (L2889)
  - `set_swap_settings()` (L2902)
  - `set_bonded_potential()` (L2927)
  - `set_local_invariance_spacing()` (L2931)
  - `get_thread_count()` (L2935)
  - `set_thread_count()` (L2944)
  - `get_local_invariance()` (L2955)
  - `set_local_invariance()` (L2984)
  - `set_local_invariance_intervals()` (L3021)
  - `get_non_periodic()` (L3028)
  - `set_non_periodic()` (L3055)
  - `get_vibrational_amplitudes()` (L3156)
  - `set_vibrational_amplitudes()` (L3176)
- `main` (L3221)

## `rmc_util.rmc_pot_dat_fnc`

`src/rmc_util/rmc_pot_dat_fnc.py`

- `FncNeighbour` (L22)
- `RmcPotDatFnc` (L34)
  - `__init__()` (L42)
  - `path` (L94, property)
  - `initialize()` (L102)
  - `load()` (L134)
  - `write()` (L218)
  - `set_title()` (L281)
  - `get_title()` (L291)
  - `get_atom_count()` (L299)
  - `set_distance_range()` (L307)
  - `set_distance_ranges()` (L339)
  - `get_distance_ranges()` (L376)
  - `set_atom_neighbours()` (L384)
  - `get_atom_neighbours()` (L418)
  - `add_neighbour()` (L433)
  - `add_pair()` (L468)
  - `add_pairs()` (L495)
  - `remove_pair()` (L517)
  - `clear_atom_neighbours()` (L543)
  - `add_template_instance()` (L576)
  - `add_template_instances()` (L604)
  - `add_group_complete_graph()` (L626)
  - `validate()` (L654)
  - `as_pairs()` (L690)
- `main` (L797)

## `rmc_util.rmc_pot_dat_free`

`src/rmc_util/rmc_pot_dat_free.py`

- `RmcPotTabulatedTable` (L56)
  - `prepare()` (L60)
  - `write()` (L132)
- `RmcPotDatFree` (L166)
  - `__init__()` (L193)
  - `create_dat_file()` (L289)
  - `load()` (L309)
  - `write()` (L380)
  - `initialize_qn_constraints()` (L725)
  - `set_cfg_name()` (L819)
  - `set_element_info()` (L829)
  - `get_comment()` (L964)
  - `set_comment()` (L972)
  - `get_density()` (L989)
  - `set_density()` (L1007)
  - `get_cutoffs()` (L1032)
  - `set_cutoffs()` (L1055)
  - `get_maximum_moves()` (L1079)
  - `get_max_moves()` (L1097)
  - `set_maximum_moves()` (L1104)
  - `get_r_spacing()` (L1120)
  - `set_r_spacing()` (L1132)
  - `get_moveout_option()` (L1145)
  - `set_moveout_option()` (L1157)
  - `get_num_config_to_collect()` (L1170)
  - `set_num_config_to_collect()` (L1179)
  - `set_collection_step_factor()` (L1192)
  - `set_moveout_fraction()` (L1203)
  - `get_print_interval()` (L1214)
  - `set_print_interval()` (L1223)
  - `get_time_and_save()` (L1236)
  - `set_time_and_save()` (L1250)
  - `set_run_time()` (L1277)
  - `get_data_flags()` (L1302)
  - `set_data_flags()` (L1310)
  - `get_exp_filename()` (L1490)
  - `set_exp_filename()` (L1522)
  - `get_exp_range()` (L1592)
  - `set_exp_range()` (L1621)
  - `set_exp_q_range()` (L1662)
  - `set_exp_r_spacing()` (L1684)
  - `set_exp_rfactor()` (L1702)
  - `set_nonlinear_fit()` (L1718)
  - `set_spectral_update_intervals()` (L1749)
  - `set_output_options()` (L1772)
  - `set_r_switch_power()` (L1799)
  - `get_scale_factor()` (L1813)
  - `set_scale_factor()` (L1834)
  - `get_sigma_factor()` (L1863)
  - `set_partial_coeffs()` (L1898)
  - `set_sigma_factor()` (L1914)
  - `get_amplitude_scaling()` (L2011)
  - `set_amplitude_scaling()` (L2023)
  - `get_constant_background()` (L2055)
  - `set_constant_background()` (L2063)
  - `get_linear_background()` (L2086)
  - `set_linear_background()` (L2094)
  - `get_quadratic_background()` (L2117)
  - `set_quadratic_background()` (L2125)
  - `get_angle_constraint_count()` (L2148)
  - `set_angle_constraint_count()` (L2166)
  - `get_coord_constraint_count()` (L2199)
  - `set_coord_constraint_count()` (L2207)
  - `get_avg_coord_constraint_count()` (L2240)
  - `set_avg_coord_constraint_count()` (L2248)
  - `get_potential_flag()` (L2283)
  - `set_potential_flag()` (L2295)
  - `get_fnc_switch()` (L2329)
  - `get_fnc_options()` (L2361)
  - `set_fnc_switch()` (L2438)
  - `set_lammps_potential()` (L2525)
  - `set_lammps_debug()` (L2559)
  - `set_lammps_shik_potential()` (L2570)
  - `set_lammps_shik_debug()` (L2638)
  - `set_puremd_debug()` (L2685)
  - `set_puremd_qeq_failure()` (L2706)
  - `set_puremd_charge_model()` (L2737)
  - `set_puremd_potential()` (L2766)
  - `validate_lammps_shik_input()` (L2866)
  - `validate_mode_configuration()` (L2884)
  - `get_fnc_distance_ranges()` (L2999)
  - `set_fnc_distance_ranges()` (L3066)
  - `get_initial_bin_shift()` (L3150)
  - `set_initial_bin_shift()` (L3159)
  - `get_xmax_used()` (L3172)
  - `set_xmax_used()` (L3181)
  - `get_num_atoms_per_move()` (L3192)
  - `set_num_atoms_per_move()` (L3201)
  - `get_history_buffer_size()` (L3232)
  - `set_history_buffer_size()` (L3242)
  - `get_display_update_interval()` (L3256)
  - `set_display_update_interval()` (L3265)
  - `get_custom_move_flag()` (L3278)
  - `set_custom_move_flag()` (L3288)
  - `get_load_histogram_flag()` (L3322)
  - `set_load_histogram_flag()` (L3331)
  - `get_max_atoms_per_cell()` (L3344)
  - `set_max_atoms_per_cell()` (L3353)
  - `get_swap_settings()` (L3376)
  - `set_swap_settings()` (L3388)
  - `get_thread_count()` (L3434)
  - `set_thread_count()` (L3443)
  - `get_angle_constraints()` (L3593)
  - `set_angle_constraint()` (L3715)
  - `remove_angle_constraint()` (L3858)
  - `clear_angle_constraints()` (L3878)
  - `get_coord_constraints()` (L3893)
  - `add_coord_constraint()` (L3983)
  - `set_coord_constraint()` (L4024)
  - `add_average_coord_constraint()` (L4133)
  - `remove_coord_constraint()` (L4173)
  - `clear_coord_constraints()` (L4193)
  - `get_qn_constraints()` (L4208)
  - `remove_qn_constraint()` (L4309)
  - `add_qn_constraint()` (L4329)
  - `set_qn_constraint()` (L4382)
  - `clear_qn_constraints()` (L4513)
  - `get_bvs_constraints()` (L4528)
  - `set_bvs_constraint()` (L4628)
  - `remove_bvs_constraint()` (L4774)
  - `clear_bvs_constraints()` (L4793)
  - `get_pair_potential_settings()` (L4805)
  - `set_tabulated_shik_potential()` (L4880)
  - `set_pair_potential()` (L4927)
  - `clear_pair_potential()` (L5208)
  - `write_pair_potential_file()` (L5239)
  - `get_cos_constraints()` (L5270)
  - `set_cos_constraint()` (L5277)
  - `get_snc_constraints()` (L5292)
  - `set_snc_constraint()` (L5299)
  - `get_lj_potential()` (L5314)
  - `set_lj_potential()` (L5333)
  - `set_bonded_potential()` (L5449)
  - `get_custom_move()` (L5472)
  - `set_custom_move()` (L5487)
  - `get_local_invariance()` (L5521)
  - `set_local_invariance()` (L5548)
  - `get_non_periodic()` (L5606)
  - `set_non_periodic()` (L5624)
  - `get_vibrational_amplitudes()` (L5656)
  - `set_vibrational_amplitudes()` (L5677)
  - `get_common_neighbor_constraints()` (L5703)
  - `set_common_neighbor_constraint()` (L5718)
  - `get_ann_potential_settings()` (L5782)
  - `set_ann_potential()` (L5789)
  - `get_aenet_settings()` (L5815)
  - `set_aenet_potential()` (L5901)
  - `add_aenet_potential_file()` (L6006)
  - `remove_aenet_potential_file()` (L6068)
  - `clear_aenet_potential()` (L6124)
- `main` (L6146)

## `rmc_util.rmc_pot_dat_top`

`src/rmc_util/rmc_pot_dat_top.py`

- `TopologySection` (L21)
- `RmcPotDatTop` (L33)
  - `__init__()` (L56)
  - `path` (L93, property)
  - `clear()` (L101)
  - `load()` (L110)
  - `write()` (L130)
  - `add_raw_line()` (L152)
  - `add_comment()` (L162)
  - `add_include()` (L174)
  - `add_ifdef()` (L183)
  - `add_ifndef()` (L192)
  - `add_else()` (L201)
  - `add_endif()` (L209)
  - `add_section()` (L217)
  - `get_sections()` (L237)
  - `get_last_section()` (L257)
  - `add_section_line()` (L271)
  - `remove_sections()` (L297)
  - `begin_molecule_type()` (L312)
  - `add_atom()` (L335)
  - `add_virtual_atom()` (L377)
  - `add_pair()` (L408)
  - `add_bond()` (L435)
  - `add_angle()` (L470)
  - `add_periodic_dihedral()` (L507)
  - `add_harmonic_dihedral()` (L541)
  - `add_rb_dihedral()` (L573)
  - `add_exclusion()` (L603)
  - `add_virtual_site2()` (L628)
  - `add_virtual_site3()` (L654)
  - `add_virtual_site4()` (L689)
  - `set_system()` (L722)
  - `set_molecules()` (L734)
  - `add_molecule_template()` (L754)
  - `add_explicit_network_molecule()` (L837)
  - `validate_rmc_index_progression()` (L878)
  - `validate()` (L901)
- `RmcPotDatItp` (L1141)
- `main` (L1145)

## `rmc_util.rmc_pot_fit`

`src/rmc_util/rmc_pot_fit.py`

- `RmcPotFit` (L13)
  - `__init__()` (L16)
  - `read_fit()` (L53)
  - `get_column()` (L145)
  - `get_S_calc()` (L168)
  - `get_S_exp()` (L177)
  - `get_S_exp_original()` (L189)
  - `as_dict()` (L198)

## `rmc_util.rmc_pot_hst`

`src/rmc_util/rmc_pot_hst.py`

- `RmcPotHst` (L40)
  - `__init__()` (L42)
  - `read_chi2()` (L193)
  - `detect_convergence()` (L210)
  - `detect_convergence_set1()` (L306)
  - `get_num_rmc_loops()` (L347)
  - `get_generated()` (L361)
  - `get_tried()` (L392)
  - `get_accepted()` (L420)
  - `get_time()` (L448)
  - `get_tried_per_generated()` (L476)
  - `get_accepted_per_tried()` (L504)
  - `get_chi2_tot()` (L532)
  - `get_chi2_set1()` (L554)

## `rmc_util.rmc_pot_log`

`src/rmc_util/rmc_pot_log.py`

- `RmcPotLog` (L19)
  - `__init__()` (L21)
  - `load_log()` (L65)
  - `set_cfg_name()` (L99)
  - `get_cfg_name()` (L109)
  - `is_finished()` (L521)
  - `get_num_rmc_block()` (L552)
  - `get_num_rmc_loop()` (L560)
  - `get_generated()` (L584)
  - `get_tried()` (L594)
  - `get_accepted()` (L604)
  - `get_chi2_tot()` (L614)
  - `get_chi2_dataset()` (L636)
  - `get_rw()` (L657)
  - `get_tried_per_generated()` (L663)
  - `get_accepted_per_tried()` (L677)
  - `clear()` (L695)
  - `remove_file()` (L740)
  - `collect_result()` (L759)
  - `backup_result()` (L762)

## `rmc_util.rmc_pot_ppcf`

`src/rmc_util/rmc_pot_ppcf.py`

- `RmcPotPpcf` (L16)
  - `__init__()` (L17)
  - `load()` (L42)
  - `get_r()` (L85)
  - `get_gij()` (L88)
  - `get_single()` (L91)
  - `get_labels()` (L97)

## `rmc_util.rmc_pot_snc`

`src/rmc_util/rmc_pot_snc.py`

- `RmcPotSnc` (L14)
  - `__init__()` (L17)
  - `load()` (L27)
  - `get_qn_counts()` (L69)
  - `get_common_qn_counts()` (L86)

## `rmc_util.runners`

`src/rmc_util/runners/__init__.py`

Collects package entry points.

## `rmc_util.runners.reaxff_worker`

`src/rmc_util/runners/reaxff_worker.py`

- `main` (L80)

## `rmc_util.runners.run_rmc`

`src/rmc_util/runners/run_rmc.py`

- `run_rmc` (L12)

## `rmc_util.util`

`src/rmc_util/util/__init__.py`

Collects package entry points.

## `rmc_util.util.cfg2poscar`

`src/rmc_util/util/cfg2poscar.py`

- `parse_elements` (L45)
- `make_vasp_elements_line` (L100)
- `read_atomic_cfg_structure` (L148)
- `cfg2poscar` (L175)

## `rmc_util.util.cif2vasp`

`src/rmc_util/util/cif2vasp.py`

- `cif2vasp` (L102)

## `rmc_util.util.ensure_vasp5_format`

`src/rmc_util/util/ensure_vasp5_format.py`

- `ensure_vasp5_format` (L10)

## `rmc_util.util.find_next_log_index`

`src/rmc_util/util/find_next_log_index.py`

- `next_log_dir_name` (L11)
- `find_next_log_index` (L94)

## `rmc_util.util.gromacs_top_to_rmc_top`

`src/rmc_util/util/gromacs_top_to_rmc_top.py`

- `TopologyConvertError` (L47)
- `GroAtom` (L51)
  - `__init__()` (L54)
- `MoleculeType` (L60)
  - `__init__()` (L63)
- `TopologyInfo` (L69)
  - `__init__()` (L72)
- `read_text_lines` (L109)
- `write_text_lines` (L115)
- `read_gro` (L125)
- `expand_local_includes` (L176)
- `parse_topology_info` (L239)
- `build_rmc_index_map` (L310)
- `replace_force_field_include` (L378)
- `convert_topology_lines` (L430)
- `convert_gromacs_top_to_rmc_top` (L489)
- `build_arg_parser` (L515)
- `main` (L544)

## `rmc_util.util.poscar2cfg`

`src/rmc_util/util/poscar2cfg.py`

- `contcar2cfg` (L40)
- `poscar2cfg` (L68)
- `vasp2cfg` (L97)

## `rmc_util.util.resolve_plot_cfg_name`

`src/rmc_util/util/resolve_plot_cfg_name.py`

- [`resolve_plot_cfg_name`](util_resolve_plot_cfg_name.md) (L10)

## `rmc_util.util.zeolite`

`src/rmc_util/util/zeolite.py`

- `ZeoliteCutoffs` (L47)
  - `range_for_t()` (L59)
- `ZeoliteRmcConfig` (L69)
- `load_zeolite_rmc_config_from_dat` (L136)
- `load_zeolite_rmc_config_from_init` (L255)
- `rmc_config_to_cutoffs` (L326)
- `find_rmc_parameter_source` (L339)
- `load_zeolite_rmc_config` (L372)
- `ZeoliteCriteria` (L391)
- `PeriodicEdge` (L409)
- `validate_framework_elements` (L448)
- `build_to_bonds` (L483)
- `coordination_distributions` (L543)
- `bond_length_statistics` (L659)
- `angle_statistics` (L686)
- `periodic_network_statistics` (L763)
- `build_tt_graph` (L844)
- `shortest_ring_statistics` (L913)
- `loewenstein_statistics` (L967)
- `framework_density` (L1010)
- `evaluate_zeolite_like` (L1016)
- `analyze_zeolite` (L1048)

## `rmc_util.version`

`src/rmc_util/version.py`

- `version` (L10)
