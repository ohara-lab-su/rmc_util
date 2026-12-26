# Implementation index

Find definitions by module. See the [Sphinx API](generated/modules.rst) for signatures, return types and docstrings.

## `rmc_util`

`src/rmc_util/__init__.py`

Collects package entry points.

## `rmc_util.config`

`src/rmc_util/config.py`

- `Config` (L14)
  - `resolve_plot_cfg_name()` (L91)
  - `__init__()` (L135)
  - `load_yaml()` (L154)

## `rmc_util.install`

`src/rmc_util/install.py`

- `find_installed_scripts` (L36)
- `install_scripts` (L63)
- `main` (L128)

## `rmc_util.potential_reaxff`

`src/rmc_util/potential_reaxff.py`

- `ReaxffPotential` (L107)
  - `__init__()` (L134)
  - `evaluate()` (L143)
  - `evaluate_cfg()` (L191)

## `rmc_util.potential_shik`

`src/rmc_util/potential_shik.py`

- `ShikPotential` (L10)
  - `__init__()` (L90)
  - `make_potential()` (L113)

## `rmc_util.potential_thomas`

`src/rmc_util/potential_thomas.py`

- `ThomasPotential` (L16)
  - `__init__()` (L68)
  - `make_bonds_from_cfg()` (L123)
  - `from_cfg()` (L211)
  - `from_file()` (L227)
  - `make_potential()` (L236)

## `rmc_util.rmc_pot`

`src/rmc_util/rmc_pot.py`

- `RmcPot` (L25)
  - `__init__()` (L31)
  - `rmc_dat()` (L111)
  - `set_cfg_name()` (L115)
  - `set_tag()` (L135)
  - `get_tag()` (L151)
  - `init()` (L170)
  - `preprocess()` (L180)
  - `postprocess()` (L264)
  - `check_fnc_cutoff_consistency()` (L305)
  - `run()` (L703)
  - `ensure_vasp5_format()` (L845)

## `rmc_util.rmc_pot_dat`

`src/rmc_util/rmc_pot_dat.py`

- `RmcPotDat` (L24)
  - `__init__()` (L48)
  - `set_free_format()` (L80)
  - `set_cfg_name()` (L96)
  - `init()` (L108)
  - `set_last_gen()` (L199)
  - `set_exp_filename()` (L223)
  - `set_xray_weights()` (L284)
  - `set_calculated_xray_weights()` (L355)
  - `set_density_from_sphere_radius()` (L519)
  - `set_sphere_radius()` (L538)
  - `validate_lammps_shik_input_file()` (L617)
  - `is_free_format()` (L628)
- `main` (L659)

## `rmc_util.rmc_pot_dat_fixed`

`src/rmc_util/rmc_pot_dat_fixed.py`

- `RmcPotDatFixed` (L70)
  - `__init__()` (L85)
  - `set_cfg_name()` (L176)
  - `create_dat_file()` (L185)
  - `load()` (L252)
  - `write()` (L284)
  - `set_element_info()` (L438)
  - `get_comment()` (L454)
  - `set_comment()` (L465)
  - `get_density()` (L476)
  - `set_density()` (L501)
  - `get_cutoffs()` (L512)
  - `set_cutoffs()` (L535)
  - `get_maximum_moves()` (L618)
  - `get_max_moves()` (L642)
  - `set_maximum_moves()` (L649)
  - `get_r_spacing()` (L678)
  - `set_r_spacing()` (L706)
  - `get_moveout_option()` (L718)
  - `set_moveout_option()` (L764)
  - `get_num_config_to_collect()` (L800)
  - `set_num_config_to_collect()` (L841)
  - `set_collection_step_factor()` (L880)
  - `set_moveout_fraction()` (L888)
  - `get_print_interval()` (L897)
  - `set_print_interval()` (L933)
  - `get_time_and_save()` (L964)
  - `set_run_time()` (L1002)
  - `set_time_and_save()` (L1009)
  - `get_data_flags()` (L1063)
  - `set_data_flags()` (L1104)
  - `get_exp_filename()` (L1171)
  - `set_exp_filename()` (L1237)
  - `get_exp_range()` (L1301)
  - `set_exp_range()` (L1337)
  - `set_exp_q_range()` (L1369)
  - `set_exp_r_spacing()` (L1390)
  - `set_exp_rfactor()` (L1409)
  - `set_nonlinear_fit()` (L1427)
  - `set_spectral_update_intervals()` (L1443)
  - `set_output_options()` (L1457)
  - `set_r_switch_power()` (L1474)
  - `get_scale_factor()` (L1486)
  - `set_scale_factor()` (L1490)
  - `get_sigma_factor()` (L1506)
  - `set_partial_coeffs()` (L1539)
  - `set_sigma_factor()` (L1557)
  - `get_amplitude_scaling()` (L1599)
  - `set_amplitude_scaling()` (L1609)
  - `get_constant_background()` (L1638)
  - `set_constant_background()` (L1646)
  - `get_linear_background()` (L1660)
  - `set_linear_background()` (L1668)
  - `get_quadratic_background()` (L1682)
  - `set_quadratic_background()` (L1690)
  - `add_experiment()` (L1704)
  - `get_angle_constraint_count()` (L1783)
  - `set_angle_constraint_count()` (L1787)
  - `set_angle_constraint()` (L1791)
  - `set_angle_bin_width()` (L1833)
  - `get_coord_constraint_count()` (L1843)
  - `set_coord_constraint_count()` (L1847)
  - `set_coord_constraint()` (L1851)
  - `get_avg_coord_constraint_count()` (L1884)
  - `set_avg_coord_constraint_count()` (L1888)
  - `add_average_coord_constraint()` (L1892)
  - `set_lj_potential()` (L1938)
  - `get_pair_potential_settings()` (L2027)
  - `set_tabulated_shik_potential()` (L2058)
  - `set_pair_potential()` (L2086)
  - `clear_pair_potential()` (L2245)
  - `set_lammps_shik_potential()` (L2286)
  - `set_lammps_shik_debug()` (L2302)
  - `set_lammps_potential()` (L2258)
  - `set_lammps_debug()` (L2273)
  - `set_puremd_debug()` (L2314)
  - `set_puremd_qeq_failure()` (L2327)
  - `set_puremd_charge_model()` (L2339)
  - `set_puremd_potential()` (L2350)
  - `get_potential_flag()` (L2369)
  - `set_potential_flag()` (L2387)
  - `get_fnc_switch()` (L2404)
  - `get_fnc_options()` (L2428)
  - `set_fnc_switch()` (L2488)
  - `get_fnc_distance_ranges()` (L2587)
  - `set_fnc_distance_ranges()` (L2650)
  - `get_initial_bin_shift()` (L2730)
  - `set_initial_bin_shift()` (L2743)
  - `get_xmax_used()` (L2754)
  - `set_xmax_used()` (L2767)
  - `get_num_atoms_per_move()` (L2780)
  - `set_num_atoms_per_move()` (L2803)
  - `get_history_buffer_size()` (L2815)
  - `set_history_buffer_size()` (L2828)
  - `get_display_update_interval()` (L2839)
  - `set_display_update_interval()` (L2848)
  - `get_custom_move_flag()` (L2859)
  - `set_custom_move_flag()` (L2868)
  - `get_load_histogram_flag()` (L2879)
  - `set_load_histogram_flag()` (L2888)
  - `get_max_atoms_per_cell()` (L2899)
  - `set_max_atoms_per_cell()` (L2908)
  - `get_swap_settings()` (L2919)
  - `set_swap_settings()` (L2932)
  - `set_bonded_potential()` (L2945)
  - `set_local_invariance_spacing()` (L2949)
  - `get_thread_count()` (L2953)
  - `set_thread_count()` (L2962)
  - `get_local_invariance()` (L2973)
  - `set_local_invariance()` (L2998)
  - `set_local_invariance_intervals()` (L3035)
  - `get_non_periodic()` (L3042)
  - `set_non_periodic()` (L3069)
  - `get_vibrational_amplitudes()` (L3170)
  - `set_vibrational_amplitudes()` (L3187)
- `main` (L3232)

## `rmc_util.rmc_pot_dat_fnc`

`src/rmc_util/rmc_pot_dat_fnc.py`

- `FncNeighbour` (L23)
- `RmcPotDatFnc` (L32)
  - `__init__()` (L40)
  - `path()` (L92)
  - `initialize()` (L100)
  - `load()` (L129)
  - `write()` (L206)
  - `set_title()` (L255)
  - `get_title()` (L265)
  - `get_atom_count()` (L273)
  - `set_distance_range()` (L281)
  - `set_distance_ranges()` (L313)
  - `get_distance_ranges()` (L347)
  - `set_atom_neighbours()` (L355)
  - `get_atom_neighbours()` (L386)
  - `add_neighbour()` (L401)
  - `add_pair()` (L436)
  - `add_pairs()` (L463)
  - `remove_pair()` (L485)
  - `clear_atom_neighbours()` (L511)
  - `add_template_instance()` (L539)
  - `add_template_instances()` (L567)
  - `add_group_complete_graph()` (L589)
  - `validate()` (L615)
  - `as_pairs()` (L651)
- `main` (L755)

## `rmc_util.rmc_pot_dat_free`

`src/rmc_util/rmc_pot_dat_free.py`

- `RmcPotTabulatedTable` (L57)
  - `prepare()` (L61)
  - `write()` (L124)
- `RmcPotDatFree` (L152)
  - `__init__()` (L176)
  - `create_dat_file()` (L268)
  - `load()` (L288)
  - `write()` (L355)
  - `initialize_qn_constraints()` (L684)
  - `set_cfg_name()` (L778)
  - `set_element_info()` (L789)
  - `get_comment()` (L912)
  - `set_comment()` (L920)
  - `get_density()` (L938)
  - `set_density()` (L956)
  - `get_cutoffs()` (L982)
  - `set_cutoffs()` (L1005)
  - `get_maximum_moves()` (L1030)
  - `get_max_moves()` (L1045)
  - `set_maximum_moves()` (L1052)
  - `get_r_spacing()` (L1070)
  - `set_r_spacing()` (L1082)
  - `get_moveout_option()` (L1096)
  - `set_moveout_option()` (L1108)
  - `get_num_config_to_collect()` (L1122)
  - `set_num_config_to_collect()` (L1131)
  - `set_collection_step_factor()` (L1144)
  - `set_moveout_fraction()` (L1155)
  - `get_print_interval()` (L1166)
  - `set_print_interval()` (L1175)
  - `get_time_and_save()` (L1188)
  - `set_time_and_save()` (L1203)
  - `set_run_time()` (L1234)
  - `get_data_flags()` (L1259)
  - `set_data_flags()` (L1267)
  - `add_experiment()` (L1335)
  - `get_exp_filename()` (L1451)
  - `set_exp_filename()` (L1483)
  - `get_exp_range()` (L1554)
  - `set_exp_range()` (L1583)
  - `set_exp_q_range()` (L1623)
  - `set_exp_r_spacing()` (L1647)
  - `set_exp_rfactor()` (L1665)
  - `set_nonlinear_fit()` (L1681)
  - `set_spectral_update_intervals()` (L1705)
  - `set_output_options()` (L1725)
  - `set_r_switch_power()` (L1752)
  - `get_scale_factor()` (L1766)
  - `set_scale_factor()` (L1785)
  - `get_sigma_factor()` (L1806)
  - `set_partial_coeffs()` (L1828)
  - `set_sigma_factor()` (L1845)
  - `get_amplitude_scaling()` (L1926)
  - `set_amplitude_scaling()` (L1938)
  - `get_constant_background()` (L1968)
  - `set_constant_background()` (L1976)
  - `get_linear_background()` (L1995)
  - `set_linear_background()` (L2003)
  - `get_quadratic_background()` (L2022)
  - `set_quadratic_background()` (L2030)
  - `get_angle_constraint_count()` (L2049)
  - `set_angle_constraint_count()` (L2057)
  - `get_coord_constraint_count()` (L2092)
  - `set_coord_constraint_count()` (L2100)
  - `get_avg_coord_constraint_count()` (L2135)
  - `set_avg_coord_constraint_count()` (L2143)
  - `get_potential_flag()` (L2180)
  - `set_potential_flag()` (L2192)
  - `get_fnc_switch()` (L2230)
  - `get_fnc_options()` (L2262)
  - `set_fnc_switch()` (L2339)
  - `set_lammps_potential()` (L2427)
  - `set_lammps_debug()` (L2462)
  - `set_lammps_shik_potential()` (L2474)
  - `set_lammps_shik_debug()` (L2543)
  - `set_puremd_debug()` (L2579)
  - `set_puremd_qeq_failure()` (L2601)
  - `set_puremd_charge_model()` (L2633)
  - `set_puremd_potential()` (L2662)
  - `validate_lammps_shik_input()` (L2764)
  - `validate_mode_configuration()` (L2782)
  - `get_fnc_distance_ranges()` (L2897)
  - `set_fnc_distance_ranges()` (L2960)
  - `get_initial_bin_shift()` (L3040)
  - `set_initial_bin_shift()` (L3049)
  - `get_xmax_used()` (L3062)
  - `set_xmax_used()` (L3071)
  - `get_num_atoms_per_move()` (L3082)
  - `set_num_atoms_per_move()` (L3091)
  - `get_history_buffer_size()` (L3122)
  - `set_history_buffer_size()` (L3132)
  - `get_display_update_interval()` (L3146)
  - `set_display_update_interval()` (L3155)
  - `get_custom_move_flag()` (L3168)
  - `set_custom_move_flag()` (L3178)
  - `get_load_histogram_flag()` (L3215)
  - `set_load_histogram_flag()` (L3224)
  - `get_max_atoms_per_cell()` (L3237)
  - `set_max_atoms_per_cell()` (L3246)
  - `get_swap_settings()` (L3269)
  - `set_swap_settings()` (L3281)
  - `get_thread_count()` (L3329)
  - `set_thread_count()` (L3338)
  - `get_angle_constraints()` (L3488)
  - `set_angle_constraint()` (L3610)
  - `remove_angle_constraint()` (L3753)
  - `clear_angle_constraints()` (L3773)
  - `get_coord_constraints()` (L3790)
  - `add_coord_constraint()` (L3880)
  - `set_coord_constraint()` (L3921)
  - `add_average_coord_constraint()` (L4027)
  - `remove_coord_constraint()` (L4067)
  - `clear_coord_constraints()` (L4087)
  - `get_qn_constraints()` (L4104)
  - `remove_qn_constraint()` (L4205)
  - `add_qn_constraint()` (L4225)
  - `set_qn_constraint()` (L4278)
  - `clear_qn_constraints()` (L4408)
  - `get_bvs_constraints()` (L4423)
  - `set_bvs_constraint()` (L4520)
  - `remove_bvs_constraint()` (L4663)
  - `clear_bvs_constraints()` (L4682)
  - `get_pair_potential_settings()` (L4694)
  - `set_tabulated_shik_potential()` (L4770)
  - `set_pair_potential()` (L4818)
  - `clear_pair_potential()` (L5096)
  - `write_pair_potential_file()` (L5129)
  - `get_cos_constraints()` (L5160)
  - `set_cos_constraint()` (L5167)
  - `get_snc_constraints()` (L5182)
  - `set_snc_constraint()` (L5189)
  - `get_lj_potential()` (L5204)
  - `set_lj_potential()` (L5223)
  - `set_bonded_potential()` (L5339)
  - `get_custom_move()` (L5358)
  - `set_custom_move()` (L5373)
  - `get_local_invariance()` (L5405)
  - `set_local_invariance()` (L5432)
  - `get_non_periodic()` (L5490)
  - `set_non_periodic()` (L5508)
  - `get_vibrational_amplitudes()` (L5540)
  - `set_vibrational_amplitudes()` (L5558)
  - `get_common_neighbor_constraints()` (L5584)
  - `set_common_neighbor_constraint()` (L5599)
  - `get_ann_potential_settings()` (L5663)
  - `set_ann_potential()` (L5670)
  - `get_aenet_settings()` (L5694)
  - `set_aenet_potential()` (L5780)
  - `add_aenet_potential_file()` (L5887)
  - `remove_aenet_potential_file()` (L5949)
  - `clear_aenet_potential()` (L6005)
- `main` (L6027)

## `rmc_util.rmc_pot_dat_top`

`src/rmc_util/rmc_pot_dat_top.py`

- `TopologySection` (L22)
- `RmcPotDatTop` (L31)
  - `__init__()` (L54)
  - `path()` (L91)
  - `clear()` (L99)
  - `load()` (L108)
  - `write()` (L128)
  - `add_raw_line()` (L147)
  - `add_comment()` (L157)
  - `add_include()` (L169)
  - `add_ifdef()` (L178)
  - `add_ifndef()` (L187)
  - `add_else()` (L196)
  - `add_endif()` (L204)
  - `add_section()` (L212)
  - `get_sections()` (L232)
  - `get_last_section()` (L247)
  - `add_section_line()` (L261)
  - `remove_sections()` (L287)
  - `begin_molecule_type()` (L301)
  - `add_atom()` (L324)
  - `add_virtual_atom()` (L366)
  - `add_pair()` (L397)
  - `add_bond()` (L424)
  - `add_angle()` (L455)
  - `add_periodic_dihedral()` (L488)
  - `add_harmonic_dihedral()` (L522)
  - `add_rb_dihedral()` (L554)
  - `add_exclusion()` (L584)
  - `add_virtual_site2()` (L606)
  - `add_virtual_site3()` (L632)
  - `add_virtual_site4()` (L667)
  - `set_system()` (L700)
  - `set_molecules()` (L712)
  - `add_molecule_template()` (L732)
  - `add_explicit_network_molecule()` (L805)
  - `validate_rmc_index_progression()` (L846)
  - `validate()` (L869)
- `RmcPotDatItp` (L1097)
- `main` (L1101)

## `rmc_util.rmc_pot_fit`

`src/rmc_util/rmc_pot_fit.py`

- `RmcPotFit` (L15)
  - `__init__()` (L18)
  - `read_fit()` (L55)
  - `get_column()` (L140)
  - `get_S_calc()` (L163)
  - `get_S_exp()` (L169)
  - `get_S_exp_original()` (L178)
  - `as_dict()` (L184)

## `rmc_util.rmc_pot_hst`

`src/rmc_util/rmc_pot_hst.py`

- `RmcPotHst` (L41)
  - `__init__()` (L43)
  - `read_chi2()` (L204)
  - `detect_convergence()` (L221)
  - `detect_convergence_set1()` (L317)
  - `get_num_rmc_loops()` (L358)
  - `get_generated()` (L372)
  - `get_tried()` (L403)
  - `get_accepted()` (L431)
  - `get_time()` (L459)
  - `get_tried_per_generated()` (L487)
  - `get_accepted_per_tried()` (L515)
  - `get_chi2_tot()` (L543)
  - `get_chi2_set1()` (L565)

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
  - `get_r()` (L82)
  - `get_gij()` (L85)
  - `get_single()` (L88)
  - `get_labels()` (L94)

## `rmc_util.rmc_pot_snc`

`src/rmc_util/rmc_pot_snc.py`

- `RmcPotSnc` (L14)
  - `__init__()` (L17)
  - `load()` (L27)
  - `get_qn_counts()` (L69)
  - `get_common_qn_counts()` (L82)

## `rmc_util.runners`

`src/rmc_util/runners/__init__.py`

Collects package entry points.

## `rmc_util.runners.reaxff_worker`

`src/rmc_util/runners/reaxff_worker.py`

- `main` (L78)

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
- `read_atomic_cfg_structure` (L145)
- `cfg2poscar` (L172)

## `rmc_util.util.cif2vasp`

`src/rmc_util/util/cif2vasp.py`

- `cif2vasp` (L98)

## `rmc_util.util.ensure_vasp5_format`

`src/rmc_util/util/ensure_vasp5_format.py`

- `ensure_vasp5_format` (L10)

## `rmc_util.util.find_next_log_index`

`src/rmc_util/util/find_next_log_index.py`

- `next_log_dir_name` (L11)
- `find_next_log_index` (L94)

## `rmc_util.util.gromacs_top_to_rmc_top`

`src/rmc_util/util/gromacs_top_to_rmc_top.py`

- `TopologyConvertError` (L48)
- `GroAtom` (L52)
  - `__init__()` (L55)
- `MoleculeType` (L61)
  - `__init__()` (L64)
- `TopologyInfo` (L70)
  - `__init__()` (L73)
- `read_text_lines` (L110)
- `write_text_lines` (L116)
- `read_gro` (L126)
- `expand_local_includes` (L177)
- `parse_topology_info` (L240)
- `build_rmc_index_map` (L311)
- `replace_force_field_include` (L379)
- `convert_topology_lines` (L431)
- `convert_gromacs_top_to_rmc_top` (L490)
- `build_arg_parser` (L516)
- `main` (L545)

## `rmc_util.util.poscar2cfg`

`src/rmc_util/util/poscar2cfg.py`

- `contcar2cfg` (L40)
- `poscar2cfg` (L68)
- `vasp2cfg` (L97)

## `rmc_util.util.zeolite`

`src/rmc_util/util/zeolite.py`

- `ZeoliteCutoffs` (L47)
  - `range_for_t()` (L59)
- `ZeoliteRmcConfig` (L69)
- `load_zeolite_rmc_config_from_dat` (L136)
- `load_zeolite_rmc_config_from_init` (L258)
- `rmc_config_to_cutoffs` (L329)
- `find_rmc_parameter_source` (L342)
- `load_zeolite_rmc_config` (L375)
- `ZeoliteCriteria` (L394)
- `PeriodicEdge` (L412)
- `validate_framework_elements` (L451)
- `build_to_bonds` (L481)
- `coordination_distributions` (L541)
- `bond_length_statistics` (L651)
- `angle_statistics` (L678)
- `periodic_network_statistics` (L752)
- `build_tt_graph` (L833)
- `shortest_ring_statistics` (L900)
- `loewenstein_statistics` (L954)
- `framework_density` (L991)
- `evaluate_zeolite_like` (L997)
- `analyze_zeolite` (L1030)

## `rmc_util.version`

`src/rmc_util/version.py`

- `version` (L10)
