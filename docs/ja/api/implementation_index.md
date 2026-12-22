# API 定義索引

RMC_UTIL のモジュール別に、クラス、関数、メソッドと定義位置を示します。詳細は各モジュールの API リファレンスを参照してください。



## [`config`](config.md)


- クラス `Config`（定義行 13）
  - `__init__()`（定義行 88）
  - `load_yaml()`（定義行 107）

## [`install`](install.md)


- 関数 `find_installed_scripts()`（定義行 35）
- 関数 `install_scripts()`（定義行 62）
- 関数 `main()`（定義行 126）

## 古典ポテンシャル

- `rmc_util.potential_shik.ShikPotential.make_potential()` は SHIK の距離–エネルギー表を生成します。
- `rmc_util.potential_reaxff.ReaxffPotential` の `evaluate_cfg()` と `evaluate()` は全系エネルギーと部分電荷を返します。 [`rmc_util.runners.reaxff_worker`](../xreac.md)
- `rmc_util.potential_thomas.ThomasPotential` は `make_bonds_from_cfg()` で周期結合表を作り、`from_cfg()` または `from_file()` で力場型を割り当てます。`make_potential()` は TOP と LJ の設定を用意します。

設定手順と適用範囲は [古典ポテンシャル](../potentials.md) を参照してください。

## [`rmc_pot`](rmc_pot.md)


- クラス `RmcPot`（定義行 28）
  - `__init__()`（定義行 34）
  - `rmc_dat()`（定義行 114）
  - `set_cfg_name()`（定義行 117）
  - `set_tag()`（定義行 132）
  - `get_tag()`（定義行 148）
  - `init()`（定義行 167）
  - `preprocess()`（定義行 181）
  - `postprocess()`（定義行 261）
  - `check_fnc_cutoff_consistency()`（定義行 342）
  - `run()`（定義行 740）
  - `ensure_vasp5_format()`（定義行 850）
  - `cfg2poscar()`（定義行 874）

## [`rmc_pot_dat`](rmc_pot_dat.md)


- クラス `RmcPotDat`（定義行 24）
  - `__init__()`（定義行 37）
  - `set_free_format()`（定義行 67）
  - `set_cfg_name()`（定義行 83）
  - `init()`（定義行 94）
  - `is_free_format()`（定義行 562）
- 関数 `main()`（定義行 587）

## [`rmc_pot_dat_fixed`](rmc_pot_dat_fixed.md)


- クラス `RmcPotDatFixed`（定義行 68）
  - `__init__()`（定義行 83）
  - `set_cfg_name()`（定義行 187）
  - `create_dat_file()`（定義行 196）
  - `load()`（定義行 263）
  - `write()`（定義行 295）
  - `get_line()`（定義行 314）
  - `insert_line()`（定義行 358）
  - `remove_line()`（定義行 382）
  - `set_element_info()`（定義行 447）
  - `get_comment()`（定義行 463）
  - `set_comment()`（定義行 474）
  - `get_density()`（定義行 485）
  - `set_density()`（定義行 510）
  - `get_cutoffs()`（定義行 521）
  - `set_cutoffs()`（定義行 544）
  - `get_max_moves()`（定義行 627）
  - `set_maximum_moves()`（定義行 651）
  - `get_r_spacing()`（定義行 680）
  - `set_r_spacing()`（定義行 708）
  - `get_moveout_option()`（定義行 719）
  - `set_moveout_option()`（定義行 765）
  - `get_num_config_to_collect()`（定義行 801）
  - `set_num_config_to_collect()`（定義行 842）
  - `get_print_interval()`（定義行 880）
  - `set_print_interval()`（定義行 916）
  - `get_time_and_save()`（定義行 947）
  - `set_time_and_save()`（定義行 984）
  - `get_data_flags()`（定義行 1027）
  - `set_data_flags()`（定義行 1068）
  - `get_exp_filename()`（定義行 1117）
  - `set_exp_filename()`（定義行 1181）
  - `get_exp_range()`（定義行 1237）
  - `set_exp_range()`（定義行 1283）
  - `get_scale_factor()`（定義行 1321）
  - `set_scale_factor()`（定義行 1325）
  - `get_sigma_factor()`（定義行 1341）
  - `set_sigma_factor()`（定義行 1369）
  - `get_amplitude_scaling()`（定義行 1385）
  - `set_amplitude_scaling()`（定義行 1395）
  - `get_constant_background()`（定義行 1405）
  - `set_constant_background()`（定義行 1412）
  - `get_linear_background()`（定義行 1425）
  - `set_linear_background()`（定義行 1432）
  - `get_quadratic_background()`（定義行 1445）
  - `set_quadratic_background()`（定義行 1452）
  - `get_angle_constraint_count()`（定義行 1465）
  - `set_angle_constraint_count()`（定義行 1478）
  - `get_coord_constraint_count()`（定義行 1487）
  - `set_coord_constraint_count()`（定義行 1500）
  - `get_avg_coord_constraint_count()`（定義行 1509）
  - `set_avg_coord_constraint_count()`（定義行 1522）
  - `get_potential_flag()`（定義行 1531）
  - `set_potential_flag()`（定義行 1544）
  - `get_fnc_switch()`（定義行 1553）
  - `get_fnc_options()`（定義行 1577）
  - `set_fnc_switch()`（定義行 1637）
  - `get_fnc_distance_ranges()`（定義行 1732）
  - `set_fnc_distance_ranges()`（定義行 1795）
  - `get_initial_bin_shift()`（定義行 1875）
  - `set_initial_bin_shift()`（定義行 1888）
  - `get_xmax_used()`（定義行 1897）
  - `set_xmax_used()`（定義行 1910）
  - `get_num_atoms_per_move()`（定義行 1919）
  - `set_num_atoms_per_move()`（定義行 1942）
  - `get_history_buffer_size()`（定義行 1952）
  - `set_history_buffer_size()`（定義行 1965）
  - `get_display_update_interval()`（定義行 1974）
  - `set_display_update_interval()`（定義行 1983）
  - `get_custom_move_flag()`（定義行 1992）
  - `set_custom_move_flag()`（定義行 2001）
  - `get_load_histogram_flag()`（定義行 2010）
  - `set_load_histogram_flag()`（定義行 2019）
  - `get_max_atoms_per_cell()`（定義行 2028）
  - `set_max_atoms_per_cell()`（定義行 2037）
  - `get_swap_settings()`（定義行 2046）
  - `set_swap_settings()`（定義行 2059）
  - `get_thread_count()`（定義行 2079）
  - `set_thread_count()`（定義行 2088）
  - `get_local_invariance()`（定義行 2097）
  - `set_local_invariance()`（定義行 2122）
  - `get_non_periodic()`（定義行 2159）
  - `set_non_periodic()`（定義行 2184）
  - `get_vibrational_amplitudes()`（定義行 2278）
  - `set_vibrational_amplitudes()`（定義行 2295）
- 関数 `main()`（定義行 2345）

## [`rmc_pot_dat_fnc`](rmc_pot_dat_fnc.md)


- クラス `FncNeighbour`（定義行 22）
- クラス `RmcPotDatFnc`（定義行 34）
  - `__init__()`（定義行 42）
  - `path()`（定義行 94）
  - `initialize()`（定義行 102）
  - `load()`（定義行 131）
  - `write()`（定義行 208）
  - `set_title()`（定義行 257）
  - `get_title()`（定義行 267）
  - `get_atom_count()`（定義行 275）
  - `set_distance_range()`（定義行 283）
  - `set_distance_ranges()`（定義行 315）
  - `get_distance_ranges()`（定義行 349）
  - `set_atom_neighbours()`（定義行 357）
  - `get_atom_neighbours()`（定義行 388）
  - `add_neighbour()`（定義行 403）
  - `add_pair()`（定義行 438）
  - `add_pairs()`（定義行 465）
  - `remove_pair()`（定義行 487）
  - `clear_atom_neighbours()`（定義行 513）
  - `add_template_instance()`（定義行 541）
  - `add_template_instances()`（定義行 569）
  - `add_group_complete_graph()`（定義行 591）
  - `validate()`（定義行 617）
  - `as_pairs()`（定義行 653）
- 関数 `main()`（定義行 757）

## [`rmc_pot_dat_free`](rmc_pot_dat_free.md)


- クラス `RmcPotDatFree`（定義行 55）
  - `__init__()`（定義行 75）
  - `create_dat_file()`（定義行 173）
  - `load()`（定義行 243）
  - `write()`（定義行 299）
  - `add()`（定義行 520）
  - `get()`（定義行 539）
  - `get_all()`（定義行 561）
  - `initialize_sections()`（定義行 581）
  - `initialize_qn_constraints()`（定義行 615）
  - `add_section()`（定義行 629）
  - `remove_section()`（定義行 644）
  - `remove()`（定義行 663）
  - `section_count()`（定義行 679）
  - `set_cfg_name()`（定義行 690）
  - `set_element_info()`（定義行 701）
  - `get_comment()`（定義行 820）
  - `set_comment()`（定義行 828）
  - `get_density()`（定義行 846）
  - `set_density()`（定義行 864）
  - `get_cutoffs()`（定義行 892）
  - `set_cutoffs()`（定義行 915）
  - `get_max_moves()`（定義行 940）
  - `set_maximum_moves()`（定義行 955）
  - `get_r_spacing()`（定義行 973）
  - `set_r_spacing()`（定義行 985）
  - `get_moveout_option()`（定義行 999）
  - `set_moveout_option()`（定義行 1011）
  - `get_num_config_to_collect()`（定義行 1025）
  - `set_num_config_to_collect()`（定義行 1034）
  - `get_print_interval()`（定義行 1047）
  - `set_print_interval()`（定義行 1056）
  - `get_time_and_save()`（定義行 1069）
  - `set_time_and_save()`（定義行 1080）
  - `get_data_flags()`（定義行 1103）
  - `set_data_flags()`（定義行 1111）
  - `get_exp_filename()`（定義行 1188）
  - `set_exp_filename()`（定義行 1220）
  - `get_exp_range()`（定義行 1289）
  - `set_exp_range()`（定義行 1318）
  - `get_scale_factor()`（定義行 1357）
  - `set_scale_factor()`（定義行 1376）
  - `get_sigma_factor()`（定義行 1397）
  - `set_sigma_factor()`（定義行 1415）
  - `get_amplitude_scaling()`（定義行 1487）
  - `set_amplitude_scaling()`（定義行 1499）
  - `get_constant_background()`（定義行 1518）
  - `set_constant_background()`（定義行 1526）
  - `get_linear_background()`（定義行 1545）
  - `set_linear_background()`（定義行 1553）
  - `get_quadratic_background()`（定義行 1572）
  - `set_quadratic_background()`（定義行 1580）
  - `get_angle_constraint_count()`（定義行 1599）
  - `set_angle_constraint_count()`（定義行 1607）
  - `get_coord_constraint_count()`（定義行 1642）
  - `set_coord_constraint_count()`（定義行 1650）
  - `get_avg_coord_constraint_count()`（定義行 1685）
  - `set_avg_coord_constraint_count()`（定義行 1693）
  - `get_potential_flag()`（定義行 1730）
  - `set_potential_flag()`（定義行 1742）
  - `get_fnc_switch()`（定義行 1780）
  - `get_fnc_options()`（定義行 1812）
  - `set_fnc_switch()`（定義行 1889）
  - `validate_mode_configuration()`（定義行 1976）
  - `get_fnc_distance_ranges()`（定義行 2083）
  - `set_fnc_distance_ranges()`（定義行 2146）
  - `get_initial_bin_shift()`（定義行 2226）
  - `set_initial_bin_shift()`（定義行 2235）
  - `get_xmax_used()`（定義行 2248）
  - `set_xmax_used()`（定義行 2257）
  - `get_num_atoms_per_move()`（定義行 2268）
  - `set_num_atoms_per_move()`（定義行 2280）
  - `get_history_buffer_size()`（定義行 2312）
  - `set_history_buffer_size()`（定義行 2321）
  - `get_display_update_interval()`（定義行 2334）
  - `set_display_update_interval()`（定義行 2343）
  - `get_custom_move_flag()`（定義行 2356）
  - `set_custom_move_flag()`（定義行 2366）
  - `get_load_histogram_flag()`（定義行 2403）
  - `set_load_histogram_flag()`（定義行 2412）
  - `get_max_atoms_per_cell()`（定義行 2425）
  - `set_max_atoms_per_cell()`（定義行 2434）
  - `get_swap_settings()`（定義行 2457）
  - `set_swap_settings()`（定義行 2470）
  - `get_thread_count()`（定義行 2502）
  - `set_thread_count()`（定義行 2511）
  - `get_angle_constraints()`（定義行 2661）
  - `set_angle_constraint()`（定義行 2782）
  - `remove_angle_constraint()`（定義行 2928）
  - `clear_angle_constraints()`（定義行 2948）
  - `get_coord_constraints()`（定義行 2965）
  - `add_coord_constraint()`（定義行 3055）
  - `set_coord_constraint()`（定義行 3096）
  - `remove_coord_constraint()`（定義行 3209）
  - `clear_coord_constraints()`（定義行 3229）
  - `get_qn_constraints()`（定義行 3246）
  - `remove_qn_constraint()`（定義行 3353）
  - `add_qn_constraint()`（定義行 3373）
  - `set_qn_constraint()`（定義行 3426）
  - `clear_qn_constraints()`（定義行 3561）
  - `get_bvs_constraints()`（定義行 3576）
  - `set_bvs_constraint()`（定義行 3672）
  - `remove_bvs_constraint()`（定義行 3819）
  - `clear_bvs_constraints()`（定義行 3838）
  - `get_pair_potential_settings()`（定義行 3850）
  - `set_pair_potential()`（定義行 3927）
  - `clear_pair_potential()`（定義行 4228）
  - `write_pair_potential_file()`（定義行 4258）
  - `get_cos_constraints()`（定義行 4301）
  - `set_cos_constraint()`（定義行 4308）
  - `get_snc_constraints()`（定義行 4323）
  - `set_snc_constraint()`（定義行 4330）
  - `get_lj_potential()`（定義行 4345）
  - `set_lj_potential()`（定義行 4364）
  - `get_custom_move()`（定義行 4460）
  - `set_custom_move()`（定義行 4475）
  - `get_local_invariance()`（定義行 4507）
  - `set_local_invariance()`（定義行 4534）
  - `get_non_periodic()`（定義行 4587）
  - `set_non_periodic()`（定義行 4605）
  - `get_vibrational_amplitudes()`（定義行 4636）
  - `set_vibrational_amplitudes()`（定義行 4654）
  - `get_common_neighbor_constraints()`（定義行 4680）
  - `set_common_neighbor_constraint()`（定義行 4695）
  - `get_ann_potential_settings()`（定義行 4764）
  - `set_ann_potential()`（定義行 4771）
  - `get_aenet_settings()`（定義行 4806）
  - `set_aenet_potential()`（定義行 4895）
  - `add_aenet_potential_file()`（定義行 5005）
  - `remove_aenet_potential_file()`（定義行 5067）
  - `clear_aenet_potential()`（定義行 5117）
- 関数 `main()`（定義行 5139）

## [`rmc_pot_dat_top`](rmc_pot_dat_top.md)


- クラス `TopologySection`（定義行 21）
- クラス `RmcPotDatTop`（定義行 33）
  - `__init__()`（定義行 56）
  - `path()`（定義行 93）
  - `clear()`（定義行 101）
  - `load()`（定義行 110）
  - `write()`（定義行 130）
  - `add_raw_line()`（定義行 149）
  - `add_comment()`（定義行 159）
  - `add_include()`（定義行 171）
  - `add_ifdef()`（定義行 180）
  - `add_ifndef()`（定義行 189）
  - `add_else()`（定義行 198）
  - `add_endif()`（定義行 206）
  - `add_section()`（定義行 214）
  - `get_sections()`（定義行 234）
  - `get_last_section()`（定義行 249）
  - `add_section_line()`（定義行 263）
  - `remove_sections()`（定義行 289）
  - `begin_molecule_type()`（定義行 303）
  - `add_atom()`（定義行 326）
  - `add_virtual_atom()`（定義行 368）
  - `add_pair()`（定義行 399）
  - `add_bond()`（定義行 426）
  - `add_angle()`（定義行 457）
  - `add_periodic_dihedral()`（定義行 490）
  - `add_harmonic_dihedral()`（定義行 524）
  - `add_rb_dihedral()`（定義行 556）
  - `add_exclusion()`（定義行 586）
  - `add_virtual_site2()`（定義行 608）
  - `add_virtual_site3()`（定義行 634）
  - `add_virtual_site4()`（定義行 669）
  - `set_system()`（定義行 702）
  - `set_molecules()`（定義行 714）
  - `add_molecule_template()`（定義行 734）
  - `add_explicit_network_molecule()`（定義行 807）
  - `validate_rmc_index_progression()`（定義行 848）
  - `validate()`（定義行 871）
- クラス `RmcPotDatItp`（定義行 1073）
- 関数 `main()`（定義行 1077）

## [`rmc_pot_fit`](rmc_pot_fit.md)

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

- クラス `RmcPotFit`（定義行 15）
  - `__init__()`（定義行 18）
  - `read_fit()`（定義行 55）
  - `get_column()`（定義行 140）
  - `get_S_calc()`（定義行 163）
  - `get_S_exp()`（定義行 169）
  - `get_S_exp_original()`（定義行 178）
  - `as_dict()`（定義行 184）

## [`rmc_pot_hst`](rmc_pot_hst.md)


- クラス `RmcPotHst`（定義行 39）
  - `__init__()`（定義行 41）
  - `read_chi2()`（定義行 202）
  - `detect_convergence()`（定義行 231）
  - `detect_convergence_set1()`（定義行 327）
  - `get_num_rmc_loops()`（定義行 368）
  - `get_generated()`（定義行 382）
  - `get_tried()`（定義行 413）
  - `get_accepted()`（定義行 441）
  - `get_time()`（定義行 469）
  - `get_tried_per_generated()`（定義行 497）
  - `get_accepted_per_tried()`（定義行 525）
  - `get_chi2_tot()`（定義行 553）
  - `get_chi2_set1()`（定義行 575）

## [`rmc_pot_log`](rmc_pot_log.md)


- クラス `RmcPotLog`（定義行 19）
  - `__init__()`（定義行 21）
  - `load_log()`（定義行 65）
  - `set_cfg_name()`（定義行 99）
  - `get_cfg_name()`（定義行 109）
  - `is_finished()`（定義行 521）
  - `get_num_rmc_block()`（定義行 552）
  - `get_num_rmc_loop()`（定義行 560）
  - `get_generated()`（定義行 584）
  - `get_tried()`（定義行 594）
  - `get_accepted()`（定義行 604）
  - `get_chi2_tot()`（定義行 614）
  - `get_chi2_dataset()`（定義行 636）
  - `get_rw()`（定義行 657）
  - `get_tried_per_generated()`（定義行 663）
  - `get_accepted_per_tried()`（定義行 677）
  - `clear()`（定義行 695）
  - `remove_file()`（定義行 740）
  - `collect_result()`（定義行 759）
  - `backup_result()`（定義行 762）

## [`rmc_pot_ppcf`](rmc_pot_ppcf.md)


- クラス `RmcPotPpcf`（定義行 16）
  - `__init__()`（定義行 17）
  - `load()`（定義行 42）
  - `get_r()`（定義行 82）
  - `get_gij()`（定義行 85）
  - `get_single()`（定義行 88）
  - `get_labels()`（定義行 94）

## [`rmc_pot_snc`](rmc_pot_snc.md)


- クラス `RmcPotSnc`（定義行 14）
  - `__init__()`（定義行 17）
  - `load()`（定義行 27）
  - `get_qn_counts()`（定義行 69）
  - `get_common_qn_counts()`（定義行 82）

## [`runners_run_rmc`](runners_run_rmc.md)


- 関数 `run_rmc()`（定義行 11）

## [`util_cfg2poscar`](util_cfg2poscar.md)

- 関数 [`cif2vasp()`](util_cfg2poscar.md#cif2vasp)（`util/cif2vasp.py` の定義行 96）


- 関数 `parse_elements()`（定義行 47）
- 関数 `make_vasp_elements_line()`（定義行 92）
- 関数 `cfg2poscar()`（定義行 166）

## [`util_ensure_vasp5_format`](util_ensure_vasp5_format.md)


- 関数 `ensure_vasp5_format()`（定義行 10）

## [`util_find_next_log_index`](util_find_next_log_index.md)


- 関数 `next_log_dir_name()`（定義行 11）
- 関数 `find_next_log_index()`（定義行 94）

## [`util_gromacs_top_to_rmc_top`](util_gromacs_top_to_rmc_top.md)


- クラス `TopologyConvertError`（定義行 47）
- クラス `GroAtom`（定義行 51）
  - `__init__()`（定義行 54）
- クラス `MoleculeType`（定義行 60）
  - `__init__()`（定義行 63）
- クラス `TopologyInfo`（定義行 69）
  - `__init__()`（定義行 72）
- 関数 `read_text_lines()`（定義行 109）
- 関数 `write_text_lines()`（定義行 115）
- 関数 `read_gro()`（定義行 125）
- 関数 `expand_local_includes()`（定義行 176）
- 関数 `parse_topology_info()`（定義行 239）
- 関数 `build_rmc_index_map()`（定義行 310）
- 関数 `replace_force_field_include()`（定義行 378）
- 関数 `convert_topology_lines()`（定義行 430）
- 関数 `convert_gromacs_top_to_rmc_top()`（定義行 489）
- 関数 `build_arg_parser()`（定義行 515）
- 関数 `main()`（定義行 544）

## [`util_poscar2cfg`](util_poscar2cfg.md)


- 関数 `contcar2cfg()`（定義行 42）
- 関数 `poscar2cfg()`（定義行 67）
- 関数 `vasp2cfg()`（定義行 98）

## [`util_zeolite`](util_zeolite.md)


- クラス `ZeoliteCutoffs`（定義行 48）
  - `range_for_t()`（定義行 60）
- クラス `ZeoliteRmcConfig`（定義行 70）
- 関数 `load_zeolite_rmc_config_from_dat()`（定義行 137）
- 関数 `load_zeolite_rmc_config_from_init()`（定義行 259）
- 関数 `rmc_config_to_cutoffs()`（定義行 330）
- 関数 `find_rmc_parameter_source()`（定義行 343）
- 関数 `load_zeolite_rmc_config()`（定義行 376）
- クラス `ZeoliteCriteria`（定義行 395）
- クラス `PeriodicEdge`（定義行 413）
- 関数 `validate_framework_elements()`（定義行 452）
- 関数 `build_to_bonds()`（定義行 482）
- 関数 `coordination_distributions()`（定義行 542）
- 関数 `bond_length_statistics()`（定義行 652）
- 関数 `angle_statistics()`（定義行 679）
- 関数 `periodic_network_statistics()`（定義行 753）
- 関数 `build_tt_graph()`（定義行 834）
- 関数 `shortest_ring_statistics()`（定義行 901）
- 関数 `loewenstein_statistics()`（定義行 955）
- 関数 `framework_density()`（定義行 992）
- 関数 `evaluate_zeolite_like()`（定義行 998）
- 関数 `analyze_zeolite()`（定義行 1031）

