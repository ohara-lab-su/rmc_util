# Implementation index

Find definitions by module. See the [Sphinx API](generated/modules.rst) for signatures, return types and docstrings.

## `rmc_util`

`src/rmc_util/__init__.py`

Collects package entry points.

## `rmc_util.config`

`src/rmc_util/config.py`

- `Config` (L14)
  - `resolve_plot_cfg_name()` (L91)
  - `__init__()` (L137)
  - `load_yaml()` (L156)

## `rmc_util.install`

`src/rmc_util/install.py`

- `find_installed_scripts` (L36)
- `install_scripts` (L66)
- `main` (L134)

## `rmc_util.potential_reaxff`

`src/rmc_util/potential_reaxff.py`

- `ReaxffPotential` (L109)
  - `__init__()` (L136)
  - `evaluate()` (L145)
  - `evaluate_cfg()` (L193)

## `rmc_util.potential_shik`

`src/rmc_util/potential_shik.py`

- `ShikPotential` (L10)
  - `__init__()` (L90)
  - `make_potential()` (L114)

## `rmc_util.potential_thomas`

`src/rmc_util/potential_thomas.py`

- `ThomasPotential` (L19)
  - `__init__()` (L74)
  - `make_bonds_from_cfg()` (L134)
  - `from_cfg()` (L230)
  - `from_file()` (L246)
  - `make_potential()` (L255)

## `rmc_util.rmc_pot`

`src/rmc_util/rmc_pot.py`

- `RmcPot` (L25)
  - `__init__()` (L31)
  - `rmc_dat()` (L119)
  - `set_cfg_name()` (L123)
  - `set_tag()` (L143)
  - `get_tag()` (L159)
  - `init()` (L178)
  - `preprocess()` (L188)
  - `postprocess()` (L272)
  - `check_fnc_cutoff_consistency()` (L313)
  - `run()` (L715)
  - `ensure_vasp5_format()` (L857)

## `rmc_util.rmc_pot_dat`

`src/rmc_util/rmc_pot_dat.py`

- `RmcPotDat` (L24)
  - `__init__()` (L48)
  - `set_free_format()` (L92)
  - `set_cfg_name()` (L111)
  - `init()` (L123)
  - `set_last_gen()` (L223)
  - `set_exp_filename()` (L247)
  - `set_xray_weights()` (L308)
  - `set_calculated_xray_weights()` (L386)
  - `set_density_from_sphere_radius()` (L567)
  - `set_sphere_radius()` (L586)
  - `validate_lammps_shik_input_file()` (L665)
  - `is_free_format()` (L676)
- `main` (L707)

## `rmc_util.rmc_pot_dat_fixed`

`src/rmc_util/rmc_pot_dat_fixed.py`

- `RmcPotDatFixed` (L70)
  - `__init__()` (L85)
  - `set_cfg_name()` (L186)
  - `create_dat_file()` (L195)
  - `load()` (L268)
  - `write()` (L300)
  - `set_element_info()` (L458)
  - `get_comment()` (L474)
  - `set_comment()` (L485)
  - `get_density()` (L496)
  - `set_density()` (L521)
  - `get_cutoffs()` (L532)
  - `set_cutoffs()` (L555)
  - `get_maximum_moves()` (L638)
  - `get_max_moves()` (L662)
  - `set_maximum_moves()` (L669)
  - `get_r_spacing()` (L698)
  - `set_r_spacing()` (L726)
  - `get_moveout_option()` (L738)
  - `set_moveout_option()` (L784)
  - `get_num_config_to_collect()` (L820)
  - `set_num_config_to_collect()` (L861)
  - `set_collection_step_factor()` (L900)
  - `set_moveout_fraction()` (L908)
  - `get_print_interval()` (L917)
  - `set_print_interval()` (L953)
  - `get_time_and_save()` (L984)
  - `set_run_time()` (L1022)
  - `set_time_and_save()` (L1029)
  - `get_data_flags()` (L1083)
  - `set_data_flags()` (L1129)
  - `get_exp_filename()` (L1212)
  - `set_exp_filename()` (L1278)
  - `get_exp_range()` (L1344)
  - `set_exp_range()` (L1380)
  - `set_exp_q_range()` (L1412)
  - `set_exp_r_spacing()` (L1433)
  - `set_exp_rfactor()` (L1452)
  - `set_nonlinear_fit()` (L1470)
  - `set_spectral_update_intervals()` (L1486)
  - `set_output_options()` (L1500)
  - `set_r_switch_power()` (L1517)
  - `get_scale_factor()` (L1529)
  - `set_scale_factor()` (L1533)
  - `get_sigma_factor()` (L1549)
  - `set_partial_coeffs()` (L1582)
  - `set_sigma_factor()` (L1608)
  - `get_amplitude_scaling()` (L1650)
  - `set_amplitude_scaling()` (L1660)
  - `get_constant_background()` (L1689)
  - `set_constant_background()` (L1697)
  - `get_linear_background()` (L1711)
  - `set_linear_background()` (L1719)
  - `get_quadratic_background()` (L1733)
  - `set_quadratic_background()` (L1741)
  - `add_experiment()` (L1755)
  - `get_angle_constraint_count()` (L1849)
  - `set_angle_constraint_count()` (L1853)
  - `set_angle_constraint()` (L1857)
  - `set_angle_bin_width()` (L1899)
  - `get_coord_constraint_count()` (L1909)
  - `set_coord_constraint_count()` (L1913)
  - `set_coord_constraint()` (L1917)
  - `get_avg_coord_constraint_count()` (L1956)
  - `set_avg_coord_constraint_count()` (L1960)
  - `add_average_coord_constraint()` (L1964)
  - `set_lj_potential()` (L2014)
  - `get_pair_potential_settings()` (L2105)
  - `set_tabulated_shik_potential()` (L2136)
  - `set_pair_potential()` (L2164)
  - `clear_pair_potential()` (L2331)
  - `set_lammps_shik_potential()` (L2372)
  - `set_lammps_shik_debug()` (L2388)
  - `set_lammps_potential()` (L2344)
  - `set_lammps_debug()` (L2359)
  - `set_puremd_debug()` (L2400)
  - `set_puremd_qeq_failure()` (L2413)
  - `set_puremd_charge_model()` (L2425)
  - `set_puremd_potential()` (L2436)
  - `get_potential_flag()` (L2455)
  - `set_potential_flag()` (L2473)
  - `get_fnc_switch()` (L2490)
  - `get_fnc_options()` (L2514)
  - `set_fnc_switch()` (L2580)
  - `get_fnc_distance_ranges()` (L2679)
  - `set_fnc_distance_ranges()` (L2746)
  - `get_initial_bin_shift()` (L2834)
  - `set_initial_bin_shift()` (L2847)
  - `get_xmax_used()` (L2858)
  - `set_xmax_used()` (L2871)
  - `get_num_atoms_per_move()` (L2884)
  - `set_num_atoms_per_move()` (L2907)
  - `get_history_buffer_size()` (L2919)
  - `set_history_buffer_size()` (L2932)
  - `get_display_update_interval()` (L2943)
  - `set_display_update_interval()` (L2952)
  - `get_custom_move_flag()` (L2963)
  - `set_custom_move_flag()` (L2972)
  - `get_load_histogram_flag()` (L2983)
  - `set_load_histogram_flag()` (L2992)
  - `get_max_atoms_per_cell()` (L3003)
  - `set_max_atoms_per_cell()` (L3012)
  - `get_swap_settings()` (L3023)
  - `set_swap_settings()` (L3036)
  - `set_bonded_potential()` (L3059)
  - `set_local_invariance_spacing()` (L3063)
  - `get_thread_count()` (L3067)
  - `set_thread_count()` (L3076)
  - `get_local_invariance()` (L3087)
  - `set_local_invariance()` (L3116)
  - `set_local_invariance_intervals()` (L3153)
  - `get_non_periodic()` (L3160)
  - `set_non_periodic()` (L3187)
  - `get_vibrational_amplitudes()` (L3288)
  - `set_vibrational_amplitudes()` (L3308)
- `main` (L3353)

## `rmc_util.rmc_pot_dat_fnc`

`src/rmc_util/rmc_pot_dat_fnc.py`

- `FncNeighbour` (L23)
- `RmcPotDatFnc` (L35)
  - `__init__()` (L43)
  - `path()` (L98)
  - `initialize()` (L106)
  - `load()` (L138)
  - `write()` (L225)
  - `set_title()` (L288)
  - `get_title()` (L298)
  - `get_atom_count()` (L306)
  - `set_distance_range()` (L314)
  - `set_distance_ranges()` (L346)
  - `get_distance_ranges()` (L383)
  - `set_atom_neighbours()` (L391)
  - `get_atom_neighbours()` (L425)
  - `add_neighbour()` (L440)
  - `add_pair()` (L475)
  - `add_pairs()` (L502)
  - `remove_pair()` (L524)
  - `clear_atom_neighbours()` (L558)
  - `add_template_instance()` (L587)
  - `add_template_instances()` (L615)
  - `add_group_complete_graph()` (L637)
  - `validate()` (L665)
  - `as_pairs()` (L701)
- `main` (L812)

## `rmc_util.rmc_pot_dat_free`

`src/rmc_util/rmc_pot_dat_free.py`

- `RmcPotTabulatedTable` (L57)
  - `prepare()` (L61)
  - `write()` (L132)
- `RmcPotDatFree` (L166)
  - `__init__()` (L193)
  - `create_dat_file()` (L294)
  - `load()` (L314)
  - `write()` (L386)
  - `initialize_qn_constraints()` (L715)
  - `set_cfg_name()` (L809)
  - `set_element_info()` (L820)
  - `get_comment()` (L950)
  - `set_comment()` (L958)
  - `get_density()` (L976)
  - `set_density()` (L994)
  - `get_cutoffs()` (L1020)
  - `set_cutoffs()` (L1043)
  - `get_maximum_moves()` (L1068)
  - `get_max_moves()` (L1086)
  - `set_maximum_moves()` (L1093)
  - `get_r_spacing()` (L1111)
  - `set_r_spacing()` (L1123)
  - `get_moveout_option()` (L1137)
  - `set_moveout_option()` (L1149)
  - `get_num_config_to_collect()` (L1163)
  - `set_num_config_to_collect()` (L1172)
  - `set_collection_step_factor()` (L1185)
  - `set_moveout_fraction()` (L1196)
  - `get_print_interval()` (L1207)
  - `set_print_interval()` (L1216)
  - `get_time_and_save()` (L1229)
  - `set_time_and_save()` (L1244)
  - `set_run_time()` (L1275)
  - `get_data_flags()` (L1300)
  - `set_data_flags()` (L1308)
  - `add_experiment()` (L1384)
  - `get_exp_filename()` (L1502)
  - `set_exp_filename()` (L1534)
  - `get_exp_range()` (L1606)
  - `set_exp_range()` (L1635)
  - `set_exp_q_range()` (L1675)
  - `set_exp_r_spacing()` (L1699)
  - `set_exp_rfactor()` (L1717)
  - `set_nonlinear_fit()` (L1733)
  - `set_spectral_update_intervals()` (L1764)
  - `set_output_options()` (L1787)
  - `set_r_switch_power()` (L1814)
  - `get_scale_factor()` (L1828)
  - `set_scale_factor()` (L1847)
  - `get_sigma_factor()` (L1868)
  - `set_partial_coeffs()` (L1890)
  - `set_sigma_factor()` (L1915)
  - `get_amplitude_scaling()` (L1998)
  - `set_amplitude_scaling()` (L2010)
  - `get_constant_background()` (L2040)
  - `set_constant_background()` (L2048)
  - `get_linear_background()` (L2067)
  - `set_linear_background()` (L2075)
  - `get_quadratic_background()` (L2094)
  - `set_quadratic_background()` (L2102)
  - `get_angle_constraint_count()` (L2121)
  - `set_angle_constraint_count()` (L2129)
  - `get_coord_constraint_count()` (L2168)
  - `set_coord_constraint_count()` (L2176)
  - `get_avg_coord_constraint_count()` (L2215)
  - `set_avg_coord_constraint_count()` (L2223)
  - `get_potential_flag()` (L2264)
  - `set_potential_flag()` (L2276)
  - `get_fnc_switch()` (L2316)
  - `get_fnc_options()` (L2348)
  - `set_fnc_switch()` (L2425)
  - `set_lammps_potential()` (L2513)
  - `set_lammps_debug()` (L2548)
  - `set_lammps_shik_potential()` (L2560)
  - `set_lammps_shik_debug()` (L2633)
  - `set_puremd_debug()` (L2672)
  - `set_puremd_qeq_failure()` (L2694)
  - `set_puremd_charge_model()` (L2726)
  - `set_puremd_potential()` (L2755)
  - `validate_lammps_shik_input()` (L2857)
  - `validate_mode_configuration()` (L2875)
  - `get_fnc_distance_ranges()` (L2990)
  - `set_fnc_distance_ranges()` (L3057)
  - `get_initial_bin_shift()` (L3145)
  - `set_initial_bin_shift()` (L3154)
  - `get_xmax_used()` (L3167)
  - `set_xmax_used()` (L3176)
  - `get_num_atoms_per_move()` (L3187)
  - `set_num_atoms_per_move()` (L3196)
  - `get_history_buffer_size()` (L3227)
  - `set_history_buffer_size()` (L3237)
  - `get_display_update_interval()` (L3251)
  - `set_display_update_interval()` (L3260)
  - `get_custom_move_flag()` (L3273)
  - `set_custom_move_flag()` (L3283)
  - `get_load_histogram_flag()` (L3322)
  - `set_load_histogram_flag()` (L3331)
  - `get_max_atoms_per_cell()` (L3344)
  - `set_max_atoms_per_cell()` (L3353)
  - `get_swap_settings()` (L3376)
  - `set_swap_settings()` (L3388)
  - `get_thread_count()` (L3438)
  - `set_thread_count()` (L3447)
  - `get_angle_constraints()` (L3597)
  - `set_angle_constraint()` (L3719)
  - `remove_angle_constraint()` (L3862)
  - `clear_angle_constraints()` (L3882)
  - `get_coord_constraints()` (L3901)
  - `add_coord_constraint()` (L3991)
  - `set_coord_constraint()` (L4032)
  - `add_average_coord_constraint()` (L4149)
  - `remove_coord_constraint()` (L4189)
  - `clear_coord_constraints()` (L4209)
  - `get_qn_constraints()` (L4228)
  - `remove_qn_constraint()` (L4329)
  - `add_qn_constraint()` (L4349)
  - `set_qn_constraint()` (L4402)
  - `clear_qn_constraints()` (L4534)
  - `get_bvs_constraints()` (L4549)
  - `set_bvs_constraint()` (L4649)
  - `remove_bvs_constraint()` (L4795)
  - `clear_bvs_constraints()` (L4814)
  - `get_pair_potential_settings()` (L4826)
  - `set_tabulated_shik_potential()` (L4902)
  - `set_pair_potential()` (L4953)
  - `clear_pair_potential()` (L5238)
  - `write_pair_potential_file()` (L5273)
  - `get_cos_constraints()` (L5304)
  - `set_cos_constraint()` (L5311)
  - `get_snc_constraints()` (L5326)
  - `set_snc_constraint()` (L5333)
  - `get_lj_potential()` (L5348)
  - `set_lj_potential()` (L5367)
  - `set_bonded_potential()` (L5487)
  - `get_custom_move()` (L5511)
  - `set_custom_move()` (L5526)
  - `get_local_invariance()` (L5564)
  - `set_local_invariance()` (L5591)
  - `get_non_periodic()` (L5653)
  - `set_non_periodic()` (L5671)
  - `get_vibrational_amplitudes()` (L5707)
  - `set_vibrational_amplitudes()` (L5728)
  - `get_common_neighbor_constraints()` (L5758)
  - `set_common_neighbor_constraint()` (L5773)
  - `get_ann_potential_settings()` (L5837)
  - `set_ann_potential()` (L5844)
  - `get_aenet_settings()` (L5870)
  - `set_aenet_potential()` (L5956)
  - `add_aenet_potential_file()` (L6065)
  - `remove_aenet_potential_file()` (L6127)
  - `clear_aenet_potential()` (L6183)
- `main` (L6205)

## `rmc_util.rmc_pot_dat_top`

`src/rmc_util/rmc_pot_dat_top.py`

- `TopologySection` (L22)
- `RmcPotDatTop` (L34)
  - `__init__()` (L57)
  - `path()` (L97)
  - `clear()` (L105)
  - `load()` (L114)
  - `write()` (L134)
  - `add_raw_line()` (L156)
  - `add_comment()` (L166)
  - `add_include()` (L178)
  - `add_ifdef()` (L187)
  - `add_ifndef()` (L196)
  - `add_else()` (L205)
  - `add_endif()` (L213)
  - `add_section()` (L221)
  - `get_sections()` (L241)
  - `get_last_section()` (L263)
  - `add_section_line()` (L277)
  - `remove_sections()` (L303)
  - `begin_molecule_type()` (L318)
  - `add_atom()` (L341)
  - `add_virtual_atom()` (L383)
  - `add_pair()` (L414)
  - `add_bond()` (L441)
  - `add_angle()` (L476)
  - `add_periodic_dihedral()` (L513)
  - `add_harmonic_dihedral()` (L547)
  - `add_rb_dihedral()` (L579)
  - `add_exclusion()` (L609)
  - `add_virtual_site2()` (L634)
  - `add_virtual_site3()` (L660)
  - `add_virtual_site4()` (L695)
  - `set_system()` (L728)
  - `set_molecules()` (L740)
  - `add_molecule_template()` (L760)
  - `add_explicit_network_molecule()` (L843)
  - `validate_rmc_index_progression()` (L884)
  - `validate()` (L907)
- `RmcPotDatItp` (L1146)
- `main` (L1150)

## `rmc_util.rmc_pot_fit`

`src/rmc_util/rmc_pot_fit.py`

- `RmcPotFit` (L15)
  - `__init__()` (L18)
  - `read_fit()` (L55)
  - `get_column()` (L151)
  - `get_S_calc()` (L174)
  - `get_S_exp()` (L183)
  - `get_S_exp_original()` (L195)
  - `as_dict()` (L204)

## `rmc_util.rmc_pot_hst`

`src/rmc_util/rmc_pot_hst.py`

- `RmcPotHst` (L41)
  - `__init__()` (L43)
  - `read_chi2()` (L208)
  - `detect_convergence()` (L225)
  - `detect_convergence_set1()` (L321)
  - `get_num_rmc_loops()` (L362)
  - `get_generated()` (L376)
  - `get_tried()` (L407)
  - `get_accepted()` (L435)
  - `get_time()` (L463)
  - `get_tried_per_generated()` (L491)
  - `get_accepted_per_tried()` (L519)
  - `get_chi2_tot()` (L547)
  - `get_chi2_set1()` (L569)

## `rmc_util.rmc_pot_log`

`src/rmc_util/rmc_pot_log.py`

- `RmcPotLog` (L21)
  - `__init__()` (L23)
  - `load_log()` (L79)
  - `set_cfg_name()` (L114)
  - `get_cfg_name()` (L124)
  - `is_finished()` (L536)
  - `get_num_rmc_block()` (L567)
  - `get_num_rmc_loop()` (L575)
  - `get_generated()` (L599)
  - `get_tried()` (L609)
  - `get_accepted()` (L619)
  - `get_chi2_tot()` (L629)
  - `get_chi2_dataset()` (L651)
  - `get_rw()` (L672)
  - `get_tried_per_generated()` (L678)
  - `get_accepted_per_tried()` (L692)
  - `clear()` (L710)
  - `remove_file()` (L755)
  - `collect_result()` (L774)
  - `backup_result()` (L777)

## `rmc_util.rmc_pot_ppcf`

`src/rmc_util/rmc_pot_ppcf.py`

- `RmcPotPpcf` (L18)
  - `__init__()` (L19)
  - `load()` (L47)
  - `get_r()` (L90)
  - `get_gij()` (L93)
  - `get_single()` (L96)
  - `get_labels()` (L102)

## `rmc_util.rmc_pot_snc`

`src/rmc_util/rmc_pot_snc.py`

- `RmcPotSnc` (L16)
  - `__init__()` (L19)
  - `load()` (L29)
  - `get_qn_counts()` (L71)
  - `get_common_qn_counts()` (L88)

## `rmc_util.runners`

`src/rmc_util/runners/__init__.py`

Collects package entry points.

## `rmc_util.runners.reaxff_worker`

`src/rmc_util/runners/reaxff_worker.py`

- `main` (L81)

## `rmc_util.runners.run_rmc`

`src/rmc_util/runners/run_rmc.py`

- `run_rmc` (L12)

## `rmc_util.util`

`src/rmc_util/util/__init__.py`

Collects package entry points.

## `rmc_util.util.cfg2poscar`

`src/rmc_util/util/cfg2poscar.py`

- `parse_elements` (L47)
- `make_vasp_elements_line` (L102)
- `read_atomic_cfg_structure` (L150)
- `cfg2poscar` (L177)

## `rmc_util.util.cif2vasp`

`src/rmc_util/util/cif2vasp.py`

- `cif2vasp` (L104)

## `rmc_util.util.ensure_vasp5_format`

`src/rmc_util/util/ensure_vasp5_format.py`

- `ensure_vasp5_format` (L12)

## `rmc_util.util.find_next_log_index`

`src/rmc_util/util/find_next_log_index.py`

- `next_log_dir_name` (L13)
- `find_next_log_index` (L96)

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
- `load_zeolite_rmc_config_from_init` (L261)
- `rmc_config_to_cutoffs` (L335)
- `find_rmc_parameter_source` (L348)
- `load_zeolite_rmc_config` (L381)
- `ZeoliteCriteria` (L400)
- `PeriodicEdge` (L418)
- `validate_framework_elements` (L457)
- `build_to_bonds` (L492)
- `coordination_distributions` (L552)
- `bond_length_statistics` (L668)
- `angle_statistics` (L695)
- `periodic_network_statistics` (L772)
- `build_tt_graph` (L860)
- `shortest_ring_statistics` (L929)
- `loewenstein_statistics` (L988)
- `framework_density` (L1031)
- `evaluate_zeolite_like` (L1037)
- `analyze_zeolite` (L1069)

## `rmc_util.version`

`src/rmc_util/version.py`

- `version` (L10)
