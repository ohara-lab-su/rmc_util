# CCl₄ と Ar の DAT を Python で再構成する

`rmcpot_relaxFF/test_exe` の原本をもとにした初期化コード。各節の
`rmc_init.py` は対応するケースの `config.yml`、初期 CFG、実験データを
使う。データ本体、実行ファイル、力場ファイルは別に用意する。
表の数字は原本のケース番号。固定形式の Ar LJ は比較用の別例。case 1 は配布 DAT の直接実行を比較基準にした例で、
その Python 化は case 2–4 を参照する。

作業ディレクトリで `rmc_util install` を実行し、各ケースのファイルを配置する。
`config.yml` の `rmc_bin` に、その入力とポテンシャルを読める RMC_POT を指定する。
コードは `rmc_init.py` として保存し、`python rmc.py` で起動する。
各例では `auto_write: false` を指定し、入力を最後にまとめて保存する。

## 共通入力と選び方

- 原子別 CCl₄ は `cfg_name: ccl4_at`、分子移動ありの CCl₄ は
  `cfg_name: ccl4_mol`。いずれも `element_info: [C, Cl]`、
  `rmc_exp_filename: c4.sq`。case 6 では追加で `ccl4_mol.cus` を置く。
- Ar は `cfg_name: Ar_pot`、`element_info: [Ar]`、
  `rmc_exp_filename: Ar.sq`。Ar の LJ 例に、対応する力場の `ffoplsaa.itp` と
  4,000 原子の `Ar_pot.cfg` が必要。TOP の分子数はこの入力に固有。
- CCl₄ の FNC では CFG の C サイト群と四つの Cl サイト群を分子ごとに対応付け、
  周期境界込みの距離を制約範囲と照合する。別の原子順を使う構造では対応表を変える。
  選んだ係数や停止条件はケースの値であり、API の既定値ではない。
- 固定形式では点番号範囲、自由形式の詳細例では Q の実軸範囲を使う。
  最小自由形式では `use_template=False` と `set_run_time()` を使い、
  明示しない項目を省く。省略する条件の判断は対象実行ファイルの仕様に従う。
- 計算後は生成された DAT、FNC/TOP、ログ、HST を確認する。計算の終了と、
  フィット・構造・ポテンシャルの妥当性は個別に評価する。

[用途別 API と各メソッドの説明](../api/dat_methods.md)も参照できる。

| 例 | 入力の構成 | 主な操作 |
| --- | --- | --- |
| [2](#dat-case-2) | 原子別 CCl₄、自由形式 | 実軸 Q 範囲・ND 係数・非線形設定 |
| [3](#dat-case-3) | 原子別 CCl₄、固定形式 | 点番号範囲・距離 FNC |
| [4](#dat-case-4) | 原子別 CCl₄、最小自由形式 | 空の初期化・保存間隔を省略 |
| [5](#dat-case-5) | 分子別 CCl₄、自由形式 | 距離 FNC と自由形式の移動パラメーター |
| [6](#dat-case-6) | 分子別 CCl₄、固定形式 | 距離 FNC と外部 CUS |
| [7](#dat-case-7) | 分子別 CCl₄、最小自由形式 | 距離 FNC と最小の分子移動設定 |
| [8](#dat-case-8) | Ar LJ、最小自由形式 | ND・LJ の既定項目を省略 |
| [9](#dat-case-9) | Ar LJ、自由形式 | Q 範囲・背景・明示した LJ 設定 |
| [10](#dat-case-10) | Ar ReaxFF、自由形式 | PuReMD・Yoon S2 |
| [比較](#ar-lj-fixed) | Ar LJ、固定形式 | 点番号・固定 LJ・TOP |

(dat-case-2)=
## 2. 原子別 CCl₄、自由形式

実軸 Q 範囲・ND 係数・非線形設定  ·  `test_exe/test2_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""配布された CCl4 の入力を公開 API で生成する。"""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """配布 CFG のサイト順と距離条件から分子内の FNC を生成する。"""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # 分子内サイト 0 は C、1〜4 は Cl。制約タイプ 1 は C–Cl、2 は Cl–Cl。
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

    # C と四つの Cl サイト群で同じ位置にある原子が同じ分子を作る。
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
    """配布例の条件で DAT と FNC を新規生成する。"""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(use_free_format=True, prefer_existing=False)  # 自由形式 DAT を新規作成
    rmc_dat.set_density(3.189999952755600e-02)  # 配布 DAT の原子数密度 [Å⁻³]
    rmc_dat.set_comment("CCl4_at")  # 計算タイトル
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # 最接近距離 [Å]、C–C、C–Cl、Cl–Cl の順
    rmc_dat.set_maximum_moves([0.1, 0.1])  # 最大移動幅 [Å]、C、Cl の順
    rmc_dat.set_r_spacing(0.1)  # 動径ヒストグラムのビン幅 [Å]
    rmc_dat.set_max_atoms_per_cell(5)  # 近接探索セル当たりの最大原子数
    rmc_dat.set_moveout_option(False)  # 近すぎる原子の優先移動を無効化
    rmc_dat.set_num_config_to_collect(0)  # 制限時間後の収集配置数
    rmc_dat.set_collection_step_factor(2)  # 配置を収集する保存回数の間隔
    rmc_dat.set_fnc_switch(1)  # FNC の通常距離拘束を有効化
    rmc_dat.set_xmax_used(1.414)  # 最大集計距離を箱の半辺長の倍数で指定
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # config.yml の OpenMP スレッド数
    rmc_dat.set_print_interval(500)  # 進捗表示の間隔 [試行回数]
    rmc_dat.set_time_and_save(6, 2)  # 制限時間と途中保存間隔 [分]
    rmc_dat.set_history_buffer_size(50)  # 履歴バッファの行数
    rmc_dat.set_display_update_interval(5)  # 履歴をバッファに追加する間隔 [保存回数]
    rmc_dat.set_moveout_fraction(0.5)  # 優先移動時に近すぎる原子を選ぶ割合
    rmc_dat.set_nonlinear_fit(  # 非線形最小二乗法の減衰係数と停止条件
        damping=0.001,
        damping_factor=10.0,
        failure_limit=10,
        max_iterations=1000,
        tolerance=0.001,
    )
    rmc_dat.set_spectral_update_intervals(  # EXAFS・I(Q)・AXS の補正更新間隔 [試行回数]
        exafs_shift=1000,
        iq_background=1000,
        axs_shift=1000,
    )
    rmc_dat.set_output_options(  # 追加ログ・補正係数・旧形式・部分 PCF 平均の出力設定
        debug=False,
        write_log=False,
        log_nonlinear_steps=False,
        write_exafs_coefficients=False,
        create_legacy_out=False,
        average_partial_pcf=False,
    )
    rmc_dat.set_r_switch_power(2)  # 対応ビルドで g(r) 補正に使う r の指数
    rmc_dat.set_data_flags(  # 中性子回折1件。部分散乱係数は C–C、C–Cl、Cl–Cl の順
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # config.yml の中性子散乱データ
    rmc_dat.set_exp_q_range(0.55, 9.15)  # フィットする Q の範囲 [Å⁻¹]
    rmc_dat.set_exp_r_spacing(0.1)  # 実験レコード固有の動径ビン幅 [Å]
    rmc_dat.set_exp_rfactor(False)  # 実験との残差を χ² で評価
    rmc_dat.set_scale_factor(0.0)  # 実験値からあらかじめ差し引く定数
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # 基準系列の標準偏差 σ
    rmc_dat.set_amplitude_scaling(True)  # 実験曲線の振幅倍率をフィット
    rmc_dat.set_constant_background(True)  # 実験曲線に加える定数背景をフィット
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # 設定を計算用 DAT に保存
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-3)=
## 3. 原子別 CCl₄、固定形式

点番号範囲・距離 FNC  ·  `test_exe/test3_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""配布された CCl4 の入力を公開 API で生成する。"""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """配布 CFG のサイト順と距離条件から分子内の FNC を生成する。"""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # 分子内サイト 0 は C、1〜4 は Cl。制約タイプ 1 は C–Cl、2 は Cl–Cl。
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

    # C と四つの Cl サイト群で同じ位置にある原子が同じ分子を作る。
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
    """配布例の条件で DAT と FNC を新規生成する。"""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(use_free_format=False, prefer_existing=False)  # 固定形式 DAT を新規作成
    rmc_dat.set_density(0.0319)  # 配布 DAT の原子数密度 [Å⁻³]
    rmc_dat.set_comment("CCl4_at")  # 計算タイトル
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # 最接近距離 [Å]、C–C、C–Cl、Cl–Cl の順
    rmc_dat.set_maximum_moves([0.1, 0.1])  # 最大移動幅 [Å]、C、Cl の順
    rmc_dat.set_r_spacing(0.1)  # 動径ヒストグラムのビン幅 [Å]
    rmc_dat.set_max_atoms_per_cell(5)  # 近接探索セル当たりの最大原子数
    rmc_dat.set_moveout_option(False)  # 近すぎる原子の優先移動を無効化
    rmc_dat.set_num_config_to_collect(0)  # 制限時間後の収集配置数
    rmc_dat.set_collection_step_factor(2)  # 配置を収集する保存回数の間隔
    rmc_dat.set_fnc_switch(1)  # FNC の通常距離拘束を有効化
    rmc_dat.set_xmax_used(1.414)  # 最大集計距離を箱の半辺長の倍数で指定
    rmc_dat.set_swap_settings(0, pairs=[1, 0, 0])  # 配布指定の交換対、試行割合は 0
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # config.yml の OpenMP スレッド数
    rmc_dat.set_print_interval(500)  # 進捗表示の間隔 [試行回数]
    rmc_dat.set_time_and_save(6, 2)  # 制限時間と途中保存間隔 [分]
    rmc_dat.set_history_buffer_size(50)  # 履歴バッファの行数
    rmc_dat.set_display_update_interval(5)  # 履歴をバッファに追加する間隔 [保存回数]
    rmc_dat.set_coord_constraint_count(0)  # 配位数拘束の件数
    rmc_dat.set_data_flags(  # 中性子回折1件。部分散乱係数は C–C、C–Cl、Cl–Cl の順
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # config.yml の中性子散乱データ
    rmc_dat.set_exp_range(1, 100)  # フィットするデータ点の範囲（1始まり）
    rmc_dat.set_scale_factor(0.0)  # 実験値からあらかじめ差し引く定数
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # 基準系列の標準偏差 σ
    rmc_dat.set_amplitude_scaling(True)  # 実験曲線の振幅倍率をフィット
    rmc_dat.set_constant_background(True)  # 実験曲線に加える定数背景をフィット
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # 設定を計算用 DAT に保存
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-4)=
## 4. 原子別 CCl₄、最小自由形式

空の初期化・保存間隔を省略  ·  `test_exe/test4_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""配布された CCl4 の入力を公開 API で生成する。"""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """配布 CFG のサイト順と距離条件から分子内の FNC を生成する。"""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # 分子内サイト 0 は C、1〜4 は Cl。制約タイプ 1 は C–Cl、2 は Cl–Cl。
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

    # C と四つの Cl サイト群で同じ位置にある原子が同じ分子を作る。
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
    """配布例の条件で DAT と FNC を新規生成する。"""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(  # 既定項目を補わずに自由形式 DAT を新規作成
        use_free_format=True,
        prefer_existing=False,
        use_template=False,
    )
    rmc_dat.set_comment("CCl4_at")  # 配布例の計算タイトル
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # C–C、C–Cl、Cl–Cl の最接近距離 [Å]
    rmc_dat.set_moveout_option(False)  # 近すぎる原子の優先移動を無効化
    rmc_dat.set_print_interval(500)  # 進捗表示の間隔 [試行回数]
    rmc_dat.set_run_time(6)  # 制限時間 [分]、保存間隔は本体既定値
    rmc_dat.set_history_buffer_size(50)  # 履歴バッファの行数
    rmc_dat.set_display_update_interval(5)  # 履歴追加の間隔 [保存回数]
    rmc_dat.set_fnc_switch(1)  # 分子内の通常距離拘束を有効化
    rmc_dat.set_xmax_used(1.414)  # 最大集計距離を箱の半辺長の倍数で指定
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # config.yml の OpenMP スレッド数
    rmc_dat.set_data_flags(  # 中性子回折1件。部分散乱係数は C–C、C–Cl、Cl–Cl の順
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # config.yml の散乱データ
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # 基準系列の標準偏差 σ
    rmc_dat.set_amplitude_scaling(True)  # 実験曲線の振幅倍率をフィット
    rmc_dat.set_constant_background(True)  # 定数背景をフィット
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # 計算用 DAT に保存
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-5)=
## 5. 分子別 CCl₄、自由形式

距離 FNC と自由形式の移動パラメーター  ·  `test_exe/test5_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""配布された CCl4 の入力を公開 API で生成する。"""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """配布 CFG のサイト順と距離条件から分子内の FNC を生成する。"""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # 分子内サイト 0 は C、1〜4 は Cl。制約タイプ 1 は C–Cl、2 は Cl–Cl。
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

    # C と四つの Cl サイト群で同じ位置にある原子が同じ分子を作る。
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
    """配布例の条件で DAT と FNC を新規生成する。"""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(use_free_format=True, prefer_existing=False)  # 自由形式 DAT を新規作成
    rmc_dat.set_density(3.189999952755600e-02)  # 配布 DAT の原子数密度 [Å⁻³]
    rmc_dat.set_comment("CCl4_mol")  # 計算タイトル
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # 最接近距離 [Å]、C–C、C–Cl、Cl–Cl の順
    rmc_dat.set_maximum_moves([0.1, 0.1])  # 最大移動幅 [Å]、C、Cl の順
    rmc_dat.set_r_spacing(0.1)  # 動径ヒストグラムのビン幅 [Å]
    rmc_dat.set_max_atoms_per_cell(5)  # 近接探索セル当たりの最大原子数
    rmc_dat.set_moveout_option(False)  # 近すぎる原子の優先移動を無効化
    rmc_dat.set_num_config_to_collect(0)  # 制限時間後の収集配置数
    rmc_dat.set_collection_step_factor(5)  # 配置を収集する保存回数の間隔
    rmc_dat.set_fnc_switch(1)  # FNC の通常距離拘束を有効化
    rmc_dat.set_xmax_used(1.414)  # 最大集計距離を箱の半辺長の倍数で指定
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # config.yml の OpenMP スレッド数
    rmc_dat.set_print_interval(500)  # 進捗表示の間隔 [試行回数]
    rmc_dat.set_time_and_save(6, 2)  # 制限時間と途中保存間隔 [分]
    rmc_dat.set_history_buffer_size(50)  # 履歴バッファの行数
    rmc_dat.set_display_update_interval(5)  # 履歴をバッファに追加する間隔 [保存回数]
    rmc_dat.set_moveout_fraction(0.5)  # 優先移動時に近すぎる原子を選ぶ割合
    rmc_dat.set_nonlinear_fit(  # 非線形最小二乗法の減衰係数と停止条件
        damping=0.001,
        damping_factor=10.0,
        failure_limit=10,
        max_iterations=1000,
        tolerance=0.001,
    )
    rmc_dat.set_spectral_update_intervals(  # EXAFS・I(Q)・AXS の補正更新間隔 [試行回数]
        exafs_shift=1000,
        iq_background=1000,
        axs_shift=1000,
    )
    rmc_dat.set_output_options(  # 追加ログ・補正係数・旧形式・部分 PCF 平均の出力設定
        debug=False,
        write_log=False,
        log_nonlinear_steps=False,
        write_exafs_coefficients=False,
        create_legacy_out=False,
        average_partial_pcf=False,
    )
    rmc_dat.set_r_switch_power(2)  # 対応ビルドで g(r) 補正に使う r の指数
    rmc_dat.set_data_flags(  # 中性子回折1件。部分散乱係数は C–C、C–Cl、Cl–Cl の順
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # config.yml の中性子散乱データ
    rmc_dat.set_exp_q_range(0.55, 9.15)  # フィットする Q の範囲 [Å⁻¹]
    rmc_dat.set_exp_r_spacing(0.1)  # 実験レコード固有の動径ビン幅 [Å]
    rmc_dat.set_exp_rfactor(False)  # 実験との残差を χ² で評価
    rmc_dat.set_scale_factor(0.0)  # 実験値からあらかじめ差し引く定数
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # 基準系列の標準偏差 σ
    rmc_dat.set_amplitude_scaling(True)  # 実験曲線の振幅倍率をフィット
    rmc_dat.set_constant_background(True)  # 実験曲線に加える定数背景をフィット
    rmc_dat.set_custom_move(5, [0.5, 5, 0.01, 0.01, 3.0])  # CCl₄ の並進・回転・内部移動条件
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # 設定を計算用 DAT に保存
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-6)=
## 6. 分子別 CCl₄、固定形式

距離 FNC と外部 CUS  ·  `test_exe/test6_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""配布された CCl4 の入力を公開 API で生成する。"""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """配布 CFG のサイト順と距離条件から分子内の FNC を生成する。"""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # 分子内サイト 0 は C、1〜4 は Cl。制約タイプ 1 は C–Cl、2 は Cl–Cl。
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

    # C と四つの Cl サイト群で同じ位置にある原子が同じ分子を作る。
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
    """配布例の条件で DAT と FNC を新規生成する。"""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(use_free_format=False, prefer_existing=False)  # 固定形式 DAT を新規作成
    rmc_dat.set_density(0.0319)  # 配布 DAT の原子数密度 [Å⁻³]
    rmc_dat.set_comment("CCl4_mol")  # 計算タイトル
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # 最接近距離 [Å]、C–C、C–Cl、Cl–Cl の順
    rmc_dat.set_maximum_moves([0.1, 0.1])  # 最大移動幅 [Å]、C、Cl の順
    rmc_dat.set_r_spacing(0.1)  # 動径ヒストグラムのビン幅 [Å]
    rmc_dat.set_max_atoms_per_cell(5)  # 近接探索セル当たりの最大原子数
    rmc_dat.set_moveout_option(False)  # 近すぎる原子の優先移動を無効化
    rmc_dat.set_num_config_to_collect(0)  # 制限時間後の収集配置数
    rmc_dat.set_collection_step_factor(5)  # 配置を収集する保存回数の間隔
    rmc_dat.set_fnc_switch(1)  # FNC の通常距離拘束を有効化
    rmc_dat.set_xmax_used(1.414)  # 最大集計距離を箱の半辺長の倍数で指定
    rmc_dat.set_swap_settings(0, pairs=[1, 0, 0])  # 配布指定の交換対、試行割合は 0
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # config.yml の OpenMP スレッド数
    rmc_dat.set_print_interval(500)  # 進捗表示の間隔 [試行回数]
    rmc_dat.set_time_and_save(6, 2)  # 制限時間と途中保存間隔 [分]
    rmc_dat.set_history_buffer_size(50)  # 履歴バッファの行数
    rmc_dat.set_display_update_interval(5)  # 履歴をバッファに追加する間隔 [保存回数]
    rmc_dat.set_coord_constraint_count(0)  # 配位数拘束の件数
    rmc_dat.set_data_flags(  # 中性子回折1件。部分散乱係数は C–C、C–Cl、Cl–Cl の順
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # config.yml の中性子散乱データ
    rmc_dat.set_exp_range(1, 100)  # フィットするデータ点の範囲（1始まり）
    rmc_dat.set_scale_factor(0.0)  # 実験値からあらかじめ差し引く定数
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # 基準系列の標準偏差 σ
    rmc_dat.set_amplitude_scaling(True)  # 実験曲線の振幅倍率をフィット
    rmc_dat.set_constant_background(True)  # 実験曲線に加える定数背景をフィット
    rmc_dat.set_num_atoms_per_move(5)  # 1試行で動かす分子内原子数
    rmc_dat.set_custom_move_flag(1)  # CFG と同名の .cus による分子移動を有効化
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # 設定を計算用 DAT に保存
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-7)=
## 7. 分子別 CCl₄、最小自由形式

距離 FNC と最小の分子移動設定  ·  `test_exe/test7_inp/rmc_init.py`

```python
#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""配布された CCl4 の入力を公開 API で生成する。"""

from rmc_util.rmc_pot_dat_fnc import RmcPotDatFnc
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure


def write_ccl4_fnc(structure, fnc_name, carbon_chlorine_range, chlorine_chlorine_range, logger):
    """配布 CFG のサイト順と距離条件から分子内の FNC を生成する。"""
    elements_by_site = ("C", "Cl", "Cl", "Cl", "Cl")
    distance_ranges = [carbon_chlorine_range, chlorine_chlorine_range]
    # 分子内サイト 0 は C、1〜4 は Cl。制約タイプ 1 は C–Cl、2 は Cl–Cl。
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

    # C と四つの Cl サイト群で同じ位置にある原子が同じ分子を作る。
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
    """配布例の条件で DAT と FNC を新規生成する。"""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    structure = read_atomic_cfg_structure(f"{config.cfg_name}.cfg", config.element_info)
    write_ccl4_fnc(
        structure,
        f"{config.cfg_name}.fnc",
        (1.69, 2.19),
        (2.70, 3.50),
        logger,
    )

    rmc_dat.init(  # 既定項目を補わずに自由形式 DAT を新規作成
        use_free_format=True,
        prefer_existing=False,
        use_template=False,
    )
    rmc_dat.set_comment("CCl4_mol")  # 配布例の計算タイトル
    rmc_dat.set_cutoffs([3.30, 1.69, 2.70])  # C–C、C–Cl、Cl–Cl の最接近距離 [Å]
    rmc_dat.set_moveout_option(False)  # 近すぎる原子の優先移動を無効化
    rmc_dat.set_print_interval(500)  # 進捗表示の間隔 [試行回数]
    rmc_dat.set_run_time(6)  # 制限時間 [分]、保存間隔は本体既定値
    rmc_dat.set_history_buffer_size(50)  # 履歴バッファの行数
    rmc_dat.set_display_update_interval(5)  # 履歴追加の間隔 [保存回数]
    rmc_dat.set_fnc_switch(1)  # 分子内の通常距離拘束を有効化
    rmc_dat.set_xmax_used(1.414)  # 最大集計距離を箱の半辺長の倍数で指定
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # config.yml の OpenMP スレッド数
    rmc_dat.set_data_flags(  # 中性子回折1件。部分散乱係数は C–C、C–Cl、Cl–Cl の順
        [0, 1, 0, 0],
        partial_coeffs=[0.0218, 0.2520, 0.7262],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # config.yml の散乱データ
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # 基準系列の標準偏差 σ
    rmc_dat.set_amplitude_scaling(True)  # 実験曲線の振幅倍率をフィット
    rmc_dat.set_constant_background(True)  # 定数背景をフィット
    rmc_dat.set_custom_move(5, [0.5, 5, 0.01, 0.01, 3.0])  # CCl₄ の並進・回転・内部移動条件
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # 計算用 DAT に保存
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-8)=
## 8. Ar LJ、最小自由形式

ND・LJ の既定項目を省略  ·  `test_exe/test8_inp/rmc_init.py`

```python
#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Ar の配布 DAT と TOP を生成する。"""

from rmc_util.rmc_pot_dat_top import RmcPotDatTop


def write_argon_top(cfg_name, logger):
    """配布 Ar の単原子分子型と分子数を TOP に設定する。"""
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
    """配布例の Ar に対応する計算入力を新規生成する。"""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    write_argon_top(config.cfg_name, logger)
    rmc_dat.init(  # 指定のある項目だけを持つ自由形式 DAT を作成
        use_free_format=True,
        prefer_existing=False,
        use_template=False,
    )
    rmc_dat.set_comment("Ar_pot_example")  # 配布例の計算タイトル
    rmc_dat.set_cutoffs([3.0])  # Ar–Ar の最接近距離 [Å]
    rmc_dat.set_moveout_option(False)  # 近すぎる原子の優先移動を無効化
    rmc_dat.set_print_interval(1000)  # 進捗表示の間隔 [試行回数]
    rmc_dat.set_run_time(10)  # 制限時間 [分]、保存間隔は本体既定値
    rmc_dat.set_history_buffer_size(1)  # 履歴バッファの行数
    rmc_dat.set_display_update_interval(0)  # 履歴の保存回数倍率
    rmc_dat.set_xmax_used(1.414)  # 最大集計距離を箱の半辺長の倍数で指定
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # config.yml の OpenMP スレッド数
    rmc_dat.set_data_flags(  # 中性子回折1件と Ar–Ar の部分散乱係数
        [0, 1, 0, 0],
        partial_coeffs=[1.0],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # 中性子散乱データのファイル
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # 基準系列の標準偏差 σ
    rmc_dat.set_lj_potential(  # Ar–Ar の LJ 項、距離 [Å]、エネルギー [kJ/mol]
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
    rmc_dat.write()  # 計算用 DAT に保存
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-9)=
## 9. Ar LJ、自由形式

Q 範囲・背景・明示した LJ 設定  ·  `test_exe/test9_inp/rmc_init.py`

```python
#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""配布の全項目版 Ar_pot.dat_free に対応する DAT を生成する。"""


from rmc_util.rmc_pot_dat_top import RmcPotDatTop


def write_argon_top(cfg_name, logger):
    """配布 Ar の単原子分子型と分子数を TOP に設定する。"""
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
    """Ar の中性子散乱と Lennard–Jones 非結合項を設定する。"""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    write_argon_top(config.cfg_name, logger)
    rmc_dat.init(use_free_format=True, prefer_existing=False)  # 自由形式 DAT を新規作成
    rmc_dat.set_comment("Ar_pot_example")  # 配布例の計算タイトル
    rmc_dat.set_density(2.164700009306502e-02)  # 配布 DAT の原子数密度 [Å⁻³]
    rmc_dat.set_cutoffs([3.0])  # Ar–Ar の最接近距離 [Å]
    rmc_dat.set_maximum_moves([0.1])  # Ar の最大移動幅 [Å]
    rmc_dat.set_r_spacing(0.1)  # 動径ヒストグラムのビン幅 [Å]
    rmc_dat.set_moveout_option(False)  # 近すぎる原子の優先移動を無効化
    rmc_dat.set_moveout_fraction(0.5)  # 優先移動時に近すぎる原子を選ぶ割合
    rmc_dat.set_print_interval(1000)  # 進捗表示の間隔 [試行回数]
    rmc_dat.set_time_and_save(10, 2)  # 制限時間と途中保存間隔 [分]
    rmc_dat.set_history_buffer_size(1)  # 履歴バッファの行数
    rmc_dat.set_display_update_interval(0)  # 履歴の保存回数倍率
    rmc_dat.set_num_config_to_collect(0)  # 制限時間後の収集配置数
    rmc_dat.set_collection_step_factor(1)  # 配置を収集する保存回数の間隔
    rmc_dat.set_fnc_switch(0)  # 距離 FNC を無効化
    rmc_dat.set_xmax_used(1.414)  # 最大集計距離を箱の半辺長の倍数で指定
    rmc_dat.set_max_atoms_per_cell(5)  # 近接探索セル当たりの最大原子数
    rmc_dat.set_spectral_update_intervals(  # EXAFS・I(Q)・AXS の補正更新間隔 [試行回数]
        exafs_shift=1000,
        iq_background=1000,
        axs_shift=1000,
    )
    rmc_dat.set_nonlinear_fit(  # 非線形最小二乗法の減衰係数と停止条件
        damping=0.001,
        damping_factor=10.0,
        failure_limit=10,
        max_iterations=1000,
        tolerance=0.001,
    )
    rmc_dat.set_output_options(  # 追加ログ・補正係数・旧形式・部分 PCF 平均の出力条件
        debug=False,
        write_log=False,
        log_nonlinear_steps=False,
        write_exafs_coefficients=False,
        create_legacy_out=False,
        average_partial_pcf=False,
    )
    rmc_dat.set_r_switch_power(2)  # 対応ビルドで g(r) 補正に使う r の指数
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # config.yml の OpenMP スレッド数
    rmc_dat.set_data_flags(  # 中性子回折1件と Ar–Ar の部分散乱係数
        [0, 1, 0, 0],
        partial_coeffs=[1.0],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # 中性子散乱データのファイル
    rmc_dat.set_exp_q_range(0.2, 12.0)  # フィットする Q の範囲 [Å⁻¹]
    rmc_dat.set_exp_r_spacing(0.1)  # 実験レコード固有の動径ビン幅 [Å]
    rmc_dat.set_scale_factor(0.0)  # 実験値から差し引く定数
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # 基準系列の標準偏差 σ
    rmc_dat.set_exp_rfactor(False)  # 実験との残差を χ² で評価
    rmc_dat.set_amplitude_scaling(False)  # 実験曲線の振幅倍率を固定
    rmc_dat.set_constant_background(False)  # 定数背景のフィットを無効化
    rmc_dat.set_linear_background(False)  # 一次背景のフィットを無効化
    rmc_dat.set_quadratic_background(False)  # 二次背景のフィットを無効化
    rmc_dat.set_lj_potential(  # Ar–Ar の LJ 非結合項、距離 [Å]、エネルギー [kJ/mol]
        ngr_types=1,
        lj_sigma=[3.401],
        lj_epsilon=[0.027458],
        cutoff_vdw=10.0,
        vdw_sigma="ms0.05",
        coul_sigma="s0.05",
        scale_14_vdw=0.5,
    )
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # 設定を計算用 DAT に保存
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```

(dat-case-10)=
## 10. Ar ReaxFF、自由形式

`test_exe/test10_inp/rmc_init.py` は `Ar_pot.cfg` と `Ar.sq` を使い、
`rmcp_puremd_agc.exe` で評価します。`set_puremd_potential()` が
`[GENERAL]` に `PUREMD-REAXFF = 1`、`PUREMD-REAXFF-FILE = Yoon-2016-S2.ffield`、
`PUREMD-REAXFF-SIGMA = 0.10` を設定します。係数ファイルを計算先に置きます。
`set_puremd_debug()` で試行ごとのエネルギーと採否を確認できます。TOP は使いません。

(ar-lj-fixed)=
## 比較用の Ar LJ、固定形式

点番号・固定 LJ・TOP

```python
#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Ar の配布 DAT と TOP を生成する。"""

from rmc_util.rmc_pot_dat_top import RmcPotDatTop


def write_argon_top(cfg_name, logger):
    """配布 Ar の単原子分子型と分子数を TOP に設定する。"""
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
    """配布例の Ar に対応する計算入力を新規生成する。"""
    logger.info(f"[rmc_init] Preparing inputs for {config.cfg_name}")
    write_argon_top(config.cfg_name, logger)
    rmc_dat.init(use_free_format=False, prefer_existing=False)  # 固定形式 DAT を新規作成
    rmc_dat.set_comment("Ar_pot_example")  # 配布例の計算タイトル
    rmc_dat.set_density(0.021647)  # 配布 DAT の原子数密度 [Å⁻³]
    rmc_dat.set_cutoffs([3.0])  # Ar–Ar の最接近距離 [Å]
    rmc_dat.set_maximum_moves([0.1])  # Ar の最大移動幅 [Å]
    rmc_dat.set_r_spacing(0.1)  # 動径ヒストグラムのビン幅 [Å]
    rmc_dat.set_moveout_option(False)  # 近すぎる原子の優先移動を無効化
    rmc_dat.set_num_config_to_collect(0)  # 制限時間後の収集配置数
    rmc_dat.set_print_interval(1000)  # 進捗表示の間隔 [試行回数]
    rmc_dat.set_time_and_save(10, 2)  # 制限時間と途中保存間隔 [分]
    rmc_dat.set_data_flags(  # 中性子回折1件と Ar–Ar の部分散乱係数
        [0, 1, 0, 0],
        partial_coeffs=[1.0],
    )
    rmc_dat.set_exp_filename(config.rmc_exp_filename)  # 中性子散乱データのファイル
    rmc_dat.set_sigma_factor(0.001, sigma_mode="master")  # 基準系列の標準偏差 σ
    rmc_dat.set_exp_range(1, 60)  # 1始まりの比較に使うデータ点の範囲
    rmc_dat.set_scale_factor(0.0)  # 実験値からあらかじめ差し引く定数
    rmc_dat.set_amplitude_scaling(False)  # 実験曲線の振幅を固定
    rmc_dat.set_constant_background(False)  # 定数背景を固定
    rmc_dat.set_angle_bin_width(0.1)  # 計算に使わない余弦ビン幅の配布指定
    rmc_dat.set_coord_constraint_count(0)  # 配位数拘束の件数
    rmc_dat.set_lj_potential(  # Ar–Ar の LJ 項、距離 [Å]、エネルギー [kJ/mol]
        ngr_types=1,
        lj_sigma=[3.401],
        lj_epsilon=[0.027458],
        cutoff_vdw=10.0,
        vdw_sigma="ms0.05",
        scale_14_vdw=0.5,
        coul_sigma="s0.05",
    )
    rmc_dat.set_fnc_switch(0)  # 距離 FNC を無効化
    rmc_dat.set_xmax_used(1.414)  # 最大集計距離を箱の半辺長の倍数で指定
    rmc_dat.set_history_buffer_size(1)  # 履歴バッファの行数
    rmc_dat.set_display_update_interval(0)  # 履歴の保存回数倍率
    rmc_dat.set_max_atoms_per_cell(5)  # 近接探索セル当たりの最大原子数
    rmc_dat.set_swap_settings(0, pairs=[1, 0, 0])  # 配布指定の交換対、試行割合は 0
    rmc_dat.set_thread_count(config.rmc_omp_num_threads)  # config.yml の OpenMP スレッド数
    logger.info(f"[rmc_init] Writing {config.cfg_name}.dat")
    rmc_dat.write()  # 計算用 DAT に保存
    logger.info(f"[rmc_init] Input preparation complete for {config.cfg_name}")
    return True
```
