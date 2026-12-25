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
  - `__init__()` (L78)
  - `make_potential()` (L101)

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
  - `ensure_vasp5_format()` (L835)

## `rmc_util.rmc_pot_dat`

`src/rmc_util/rmc_pot_dat.py`

- `RmcPotDat` (L24)
  - `__init__()` (L48)
  - `set_free_format()` (L80)
  - `set_cfg_name()` (L96)
  - `init()` (L107)
  - `set_last_gen()` (L198)
  - `set_exp_filename()` (L222)
  - `set_xray_weights()` (L283)
  - `set_calculated_xray_weights()` (L354)
  - `set_density_from_sphere_radius()` (L518)
  - `set_sphere_radius()` (L537)
  - `is_free_format()` (L615)
- `main` (L646)

## `rmc_util.rmc_pot_dat_fixed`

`src/rmc_util/rmc_pot_dat_fixed.py`

- `RmcPotDatFixed` (L69)
  - `__init__()` (L84)
  - `set_cfg_name()` (L175)
  - `create_dat_file()` (L184)
  - `load()` (L251)
  - `write()` (L283)
  - `set_element_info()` (L437)
  - `get_comment()` (L453)
  - `set_comment()` (L464)
  - `get_density()` (L475)
  - `set_density()` (L500)
  - `get_cutoffs()` (L511)
  - `set_cutoffs()` (L534)
  - `get_maximum_moves()` (L617)
  - `get_max_moves()` (L641)
  - `set_maximum_moves()` (L648)
  - `get_r_spacing()` (L677)
  - `set_r_spacing()` (L705)
  - `get_moveout_option()` (L717)
  - `set_moveout_option()` (L763)
  - `get_num_config_to_collect()` (L799)
  - `set_num_config_to_collect()` (L840)
  - `set_collection_step_factor()` (L879)
  - `set_moveout_fraction()` (L887)
  - `get_print_interval()` (L896)
  - `set_print_interval()` (L932)
  - `get_time_and_save()` (L963)
  - `set_run_time()` (L1001)
  - `set_time_and_save()` (L1008)
  - `get_data_flags()` (L1062)
  - `set_data_flags()` (L1103)
  - `get_exp_filename()` (L1170)
  - `set_exp_filename()` (L1236)
  - `get_exp_range()` (L1300)
  - `set_exp_range()` (L1336)
  - `set_exp_q_range()` (L1368)
  - `set_exp_r_spacing()` (L1389)
  - `set_exp_rfactor()` (L1408)
  - `set_nonlinear_fit()` (L1426)
  - `set_spectral_update_intervals()` (L1442)
  - `set_output_options()` (L1456)
  - `set_r_switch_power()` (L1473)
  - `get_scale_factor()` (L1485)
  - `set_scale_factor()` (L1489)
  - `get_sigma_factor()` (L1505)
  - `set_partial_coeffs()` (L1538)
  - `set_sigma_factor()` (L1556)
  - `get_amplitude_scaling()` (L1598)
  - `set_amplitude_scaling()` (L1608)
  - `get_constant_background()` (L1637)
  - `set_constant_background()` (L1645)
  - `get_linear_background()` (L1659)
  - `set_linear_background()` (L1667)
  - `get_quadratic_background()` (L1681)
  - `set_quadratic_background()` (L1689)
  - `add_experiment()` (L1703)
  - `get_angle_constraint_count()` (L1782)
  - `set_angle_constraint_count()` (L1786)
  - `set_angle_constraint()` (L1790)
  - `set_angle_bin_width()` (L1832)
  - `get_coord_constraint_count()` (L1842)
  - `set_coord_constraint_count()` (L1846)
  - `set_coord_constraint()` (L1850)
  - `get_avg_coord_constraint_count()` (L1883)
  - `set_avg_coord_constraint_count()` (L1887)
  - `add_average_coord_constraint()` (L1891)
  - `set_lj_potential()` (L1937)
  - `get_pair_potential_settings()` (L2027)
  - `set_tabulated_shik_potential()` (L2058)
  - `set_pair_potential()` (L2086)
  - `clear_pair_potential()` (L2245)
  - `set_lammps_shik_potential()` (L2286)
  - `set_lammps_shik_debug()` (L2302)
  - `set_lammps_potential()` (L2228)
  - `set_lammps_debug()` (L2243)
  - `set_puremd_debug()` (L2255)
  - `set_puremd_qeq_failure()` (L2268)
  - `set_puremd_charge_model()` (L2280)
  - `set_puremd_potential()` (L2291)
  - `get_potential_flag()` (L2310)
  - `set_potential_flag()` (L2328)
  - `get_fnc_switch()` (L2345)
  - `get_fnc_options()` (L2369)
  - `set_fnc_switch()` (L2429)
  - `get_fnc_distance_ranges()` (L2528)
  - `set_fnc_distance_ranges()` (L2591)
  - `get_initial_bin_shift()` (L2671)
  - `set_initial_bin_shift()` (L2684)
  - `get_xmax_used()` (L2695)
  - `set_xmax_used()` (L2708)
  - `get_num_atoms_per_move()` (L2721)
  - `set_num_atoms_per_move()` (L2744)
  - `get_history_buffer_size()` (L2756)
  - `set_history_buffer_size()` (L2769)
  - `get_display_update_interval()` (L2780)
  - `set_display_update_interval()` (L2789)
  - `get_custom_move_flag()` (L2800)
  - `set_custom_move_flag()` (L2809)
  - `get_load_histogram_flag()` (L2820)
  - `set_load_histogram_flag()` (L2829)
  - `get_max_atoms_per_cell()` (L2840)
  - `set_max_atoms_per_cell()` (L2849)
  - `get_swap_settings()` (L2860)
  - `set_swap_settings()` (L2873)
  - `set_bonded_potential()` (L2886)
  - `set_local_invariance_spacing()` (L2890)
  - `get_thread_count()` (L2894)
  - `set_thread_count()` (L2903)
  - `get_local_invariance()` (L2914)
  - `set_local_invariance()` (L2939)
  - `set_local_invariance_intervals()` (L2976)
  - `get_non_periodic()` (L2983)
  - `set_non_periodic()` (L3010)
  - `get_vibrational_amplitudes()` (L3111)
  - `set_vibrational_amplitudes()` (L3128)
- `main` (L3173)

## `rmc_util.rmc_pot_dat_fnc`

`src/rmc_util/rmc_pot_dat_fnc.py`

- `FncNeighbour` (L23)
- `RmcPotDatFnc` (L35)
  - `__init__()` (L43)
  - `path()` (L95)
  - `initialize()` (L103)
  - `load()` (L132)
  - `write()` (L209)
  - `set_title()` (L258)
  - `get_title()` (L268)
  - `get_atom_count()` (L276)
  - `set_distance_range()` (L284)
  - `set_distance_ranges()` (L316)
  - `get_distance_ranges()` (L350)
  - `set_atom_neighbours()` (L358)
  - `get_atom_neighbours()` (L389)
  - `add_neighbour()` (L404)
  - `add_pair()` (L439)
  - `add_pairs()` (L466)
  - `remove_pair()` (L488)
  - `clear_atom_neighbours()` (L514)
  - `add_template_instance()` (L542)
  - `add_template_instances()` (L570)
  - `add_group_complete_graph()` (L592)
  - `validate()` (L618)
  - `as_pairs()` (L654)
- `main` (L758)

## `rmc_util.rmc_pot_dat_free`

`src/rmc_util/rmc_pot_dat_free.py`

- `RmcPotTabulatedTable` (L56)
  - `prepare()` (L60)
  - `write()` (L123)
- `RmcPotDatFree` (L151)
  - `__init__()` (L175)
  - `create_dat_file()` (L267)
  - `load()` (L287)
  - `write()` (L354)
  - `initialize_qn_constraints()` (L683)
  - `set_cfg_name()` (L777)
  - `set_element_info()` (L788)
  - `get_comment()` (L911)
  - `set_comment()` (L919)
  - `get_density()` (L937)
  - `set_density()` (L955)
  - `get_cutoffs()` (L981)
  - `set_cutoffs()` (L1004)
  - `get_maximum_moves()` (L1029)
  - `get_max_moves()` (L1044)
  - `set_maximum_moves()` (L1051)
  - `get_r_spacing()` (L1069)
  - `set_r_spacing()` (L1081)
  - `get_moveout_option()` (L1095)
  - `set_moveout_option()` (L1107)
  - `get_num_config_to_collect()` (L1121)
  - `set_num_config_to_collect()` (L1130)
  - `set_collection_step_factor()` (L1143)
  - `set_moveout_fraction()` (L1154)
  - `get_print_interval()` (L1165)
  - `set_print_interval()` (L1174)
  - `get_time_and_save()` (L1187)
  - `set_time_and_save()` (L1202)
  - `set_run_time()` (L1233)
  - `get_data_flags()` (L1258)
  - `set_data_flags()` (L1266)
  - `add_experiment()` (L1334)
  - `get_exp_filename()` (L1450)
  - `set_exp_filename()` (L1482)
  - `get_exp_range()` (L1553)
  - `set_exp_range()` (L1582)
  - `set_exp_q_range()` (L1622)
  - `set_exp_r_spacing()` (L1646)
  - `set_exp_rfactor()` (L1664)
  - `set_nonlinear_fit()` (L1680)
  - `set_spectral_update_intervals()` (L1704)
  - `set_output_options()` (L1724)
  - `set_r_switch_power()` (L1751)
  - `get_scale_factor()` (L1765)
  - `set_scale_factor()` (L1784)
  - `get_sigma_factor()` (L1805)
  - `set_partial_coeffs()` (L1827)
  - `set_sigma_factor()` (L1844)
  - `get_amplitude_scaling()` (L1925)
  - `set_amplitude_scaling()` (L1937)
  - `get_constant_background()` (L1967)
  - `set_constant_background()` (L1975)
  - `get_linear_background()` (L1994)
  - `set_linear_background()` (L2002)
  - `get_quadratic_background()` (L2021)
  - `set_quadratic_background()` (L2029)
  - `get_angle_constraint_count()` (L2048)
  - `set_angle_constraint_count()` (L2056)
  - `get_coord_constraint_count()` (L2091)
  - `set_coord_constraint_count()` (L2099)
  - `get_avg_coord_constraint_count()` (L2134)
  - `set_avg_coord_constraint_count()` (L2142)
  - `get_potential_flag()` (L2179)
  - `set_potential_flag()` (L2191)
  - `get_fnc_switch()` (L2229)
  - `get_fnc_options()` (L2261)
  - `set_fnc_switch()` (L2338)
  - `set_lammps_potential()` (L2426)
  - `set_lammps_debug()` (L2461)
  - `set_lammps_shik_potential()` (L2474)
  - `set_lammps_shik_debug()` (L2543)
  - `set_puremd_debug()` (L2497)
  - `set_puremd_qeq_failure()` (L2519)
  - `set_puremd_charge_model()` (L2551)
  - `set_puremd_potential()` (L2580)
  - `validate_lammps_shik_input()` (L2764)
  - `validate_mode_configuration()` (L2782)
  - `get_fnc_distance_ranges()` (L2776)
  - `set_fnc_distance_ranges()` (L2839)
  - `get_initial_bin_shift()` (L2919)
  - `set_initial_bin_shift()` (L2928)
  - `get_xmax_used()` (L2941)
  - `set_xmax_used()` (L2950)
  - `get_num_atoms_per_move()` (L2961)
  - `set_num_atoms_per_move()` (L2970)
  - `get_history_buffer_size()` (L3001)
  - `set_history_buffer_size()` (L3011)
  - `get_display_update_interval()` (L3025)
  - `set_display_update_interval()` (L3034)
  - `get_custom_move_flag()` (L3047)
  - `set_custom_move_flag()` (L3057)
  - `get_load_histogram_flag()` (L3094)
  - `set_load_histogram_flag()` (L3103)
  - `get_max_atoms_per_cell()` (L3116)
  - `set_max_atoms_per_cell()` (L3125)
  - `get_swap_settings()` (L3148)
  - `set_swap_settings()` (L3160)
  - `get_thread_count()` (L3208)
  - `set_thread_count()` (L3217)
  - `get_angle_constraints()` (L3367)
  - `set_angle_constraint()` (L3489)
  - `remove_angle_constraint()` (L3632)
  - `clear_angle_constraints()` (L3652)
  - `get_coord_constraints()` (L3669)
  - `add_coord_constraint()` (L3759)
  - `set_coord_constraint()` (L3800)
  - `add_average_coord_constraint()` (L3906)
  - `remove_coord_constraint()` (L3946)
  - `clear_coord_constraints()` (L3966)
  - `get_qn_constraints()` (L3983)
  - `remove_qn_constraint()` (L4084)
  - `add_qn_constraint()` (L4104)
  - `set_qn_constraint()` (L4157)
  - `clear_qn_constraints()` (L4287)
  - `get_bvs_constraints()` (L4302)
  - `set_bvs_constraint()` (L4399)
  - `remove_bvs_constraint()` (L4542)
  - `clear_bvs_constraints()` (L4561)
  - `get_pair_potential_settings()` (L4694)
  - `set_tabulated_shik_potential()` (L4770)
  - `set_pair_potential()` (L4818)
  - `clear_pair_potential()` (L5096)
  - `write_pair_potential_file()` (L5129)
  - `get_cos_constraints()` (L4956)
  - `set_cos_constraint()` (L4963)
  - `get_snc_constraints()` (L4978)
  - `set_snc_constraint()` (L4985)
  - `get_lj_potential()` (L5000)
  - `set_lj_potential()` (L5019)
  - `set_bonded_potential()` (L5135)
  - `get_custom_move()` (L5154)
  - `set_custom_move()` (L5169)
  - `get_local_invariance()` (L5201)
  - `set_local_invariance()` (L5228)
  - `get_non_periodic()` (L5286)
  - `set_non_periodic()` (L5304)
  - `get_vibrational_amplitudes()` (L5336)
  - `set_vibrational_amplitudes()` (L5354)
  - `get_common_neighbor_constraints()` (L5380)
  - `set_common_neighbor_constraint()` (L5395)
  - `get_ann_potential_settings()` (L5459)
  - `set_ann_potential()` (L5466)
  - `get_aenet_settings()` (L5490)
  - `set_aenet_potential()` (L5576)
  - `add_aenet_potential_file()` (L5683)
  - `remove_aenet_potential_file()` (L5745)
  - `clear_aenet_potential()` (L5801)
- `main` (L5823)

## `rmc_util.rmc_pot_dat_top`

`src/rmc_util/rmc_pot_dat_top.py`

- `TopologySection` (L22)
- `RmcPotDatTop` (L34)
  - `__init__()` (L57)
  - `path()` (L94)
  - `clear()` (L102)
  - `load()` (L111)
  - `write()` (L131)
  - `add_raw_line()` (L150)
  - `add_comment()` (L160)
  - `add_include()` (L172)
  - `add_ifdef()` (L181)
  - `add_ifndef()` (L190)
  - `add_else()` (L199)
  - `add_endif()` (L207)
  - `add_section()` (L215)
  - `get_sections()` (L235)
  - `get_last_section()` (L250)
  - `add_section_line()` (L264)
  - `remove_sections()` (L290)
  - `begin_molecule_type()` (L304)
  - `add_atom()` (L327)
  - `add_virtual_atom()` (L369)
  - `add_pair()` (L400)
  - `add_bond()` (L427)
  - `add_angle()` (L458)
  - `add_periodic_dihedral()` (L491)
  - `add_harmonic_dihedral()` (L525)
  - `add_rb_dihedral()` (L557)
  - `add_exclusion()` (L587)
  - `add_virtual_site2()` (L609)
  - `add_virtual_site3()` (L635)
  - `add_virtual_site4()` (L670)
  - `set_system()` (L703)
  - `set_molecules()` (L715)
  - `add_molecule_template()` (L735)
  - `add_explicit_network_molecule()` (L808)
  - `validate_rmc_index_progression()` (L849)
  - `validate()` (L872)
- `RmcPotDatItp` (L1100)
- `main` (L1104)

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
