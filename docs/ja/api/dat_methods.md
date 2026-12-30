# DAT の用途別 API

`rmc_init.py` の `run_rmc_init(config, rmc_dat, logger)` は起動側から受け取った
`RmcPotDat` を設定する。固定・自由の変換は、選択された形式別クラスが担当する。
新規入力では形式を選んで初期化し、原子種、実験データ、制約の順に設定して保存する。
[CCl₄・Ar の完全な初期化例](../tutorial/dat_cases.md)も参照できる。

## 初期化と保存

| 操作 | 書き方 | 結果 |
| --- | --- | --- |
| 新規の固定 DAT | `init(use_free_format=False, prefer_existing=False)` | 必須の位置依存レコードを持つ初期値から作成 |
| 新規の自由 DAT | `init(use_free_format=True, prefer_existing=False)` | 初期セクションと Config の初期値を使用 |
| 必要項目だけの自由 DAT | `init(use_free_format=True, prefer_existing=False, use_template=False)` | 設定済みの項目だけを出力。本体で省略できるかを確認して使う |
| 既存 DAT を編集 | `init(prefer_existing=True)` | ファイルから形式と設定を読む。指定形式が一致しなければ例外 |
| 一括保存 | Config の `auto_write: false` と末尾の `write()` | 設定途中の DAT を書き出さず、最後に保存 |

新規作成を選んで同名 DAT があると、初期化時に `*.dat.bak_init` にコピーする。
初期化済みのオブジェクトにもう一度 `init()` を呼んでも再生成されない。
単独ランチャーを終了して別プロセスで再実行する場合と、RMC–DFT の同一プロセスで
次の番号付き init を読む場合では、その時点のオブジェクトの状態が異なる。
既存 DAT を開くと保存済みの値が優先され、新規作成では明示した setter が Config の
初期値に優先する。TOP・ITP・FNC にはそれぞれ別の保存操作がある。

## セル・移動・停止・出力

| 設定 | メソッド | 引数と注意点 |
| --- | --- | --- |
| 数密度 | `set_density(value)` | Å⁻³。周期セルなら原子数をセル体積で割る |
| 原子対の最接近距離 | `set_cutoffs(values)` | Å。CFG の型順を使い、上三角順に並べる |
| 型別の最大移動 | `set_maximum_moves(values)` | Å。CFG の型順で一つずつ指定 |
| 動径ビン幅 | `set_r_spacing(value)` | Å。実験系列固有の幅は `set_exp_r_spacing()` |
| 近すぎる原子の優先移動 | `set_moveout_option(enabled)`、`set_moveout_fraction(fraction)` | 有効化と選択割合を個別に扱う |
| 配置の収集 | `set_num_config_to_collect(count)`、`set_collection_step_factor(factor)` | 保存に対する収集の間隔を設定 |
| 時間・保存 | `set_run_time(minutes)` または `set_time_and_save(minutes, save_minutes)` | 分。自由形式で保存間隔を省略するなら前者 |
| 候補生成数による停止 | `set_last_gen(count, save_time=...)` | 候補の生成数。受理数とは別。最後に設定した停止条件が有効 |
| 進捗・履歴 | `set_print_interval()`、`set_history_buffer_size()`、`set_display_update_interval()` | 試行間隔、行数、保存回数倍率を区別 |
| 集計・近接探索 | `set_xmax_used()`、`set_max_atoms_per_cell()`、`set_thread_count()` | 箱の半辺長に対する倍率、セル当たりの原子数、OpenMP スレッド数 |
| 非線形フィット | `set_nonlinear_fit(damping=..., damping_factor=..., failure_limit=..., max_iterations=..., tolerance=...)` | 減衰、更新倍率、失敗上限、反復上限、許容差をまとめて設定 |
| 補正更新と出力 | `set_spectral_update_intervals(exafs_shift=..., iq_background=..., axs_shift=...)`、`set_output_options(...)` | 前者は試行回数。後者はログ、EXAFS 係数、旧形式出力、部分 PCF 平均などを個別に選択 |
| 交換移動 | `set_swap_settings(fraction, pairs=...)` | 割合と許可対を分ける。固定形式の例では `pairs` に原子対順の 0/1 列を渡す |

## 実験系列

`set_data_flags()` の順は GR、ND、XRD、EXAFS。
新規の単一 ND では `set_data_flags([0, 1, 0, 0], partial_coeffs=[...])`、
`set_exp_filename(path)`、範囲、`set_sigma_factor()` の順で設定する。
自由形式の `set_data_flags()` は種別ごとの先頭を残して他の系列を落とす。
既存系列を残して増やすときは `add_experiment()` を使う。

| 項目 | 固定 | 自由 |
| --- | --- | --- |
| 範囲 | `set_exp_range(start, end)`。1 始まりで両端を含む点番号 | `set_exp_q_range(start, end, exp_index=0)` など実軸の範囲。Q は Å⁻¹ |
| 系列追加 | `add_experiment("ND", path, sigma, point_range=(1, 60), partial_coefficients=[...])` | `add_experiment("ND", path, sigma, q_range=(0.55, 9.15), partial_coefficients=[...])` |
| 系列の番号 | GR、ND、XRD、EXAFS の種別順で挿入 | EXP の追加順。返る番号と `exp_index` は 0 始まり |
| 系列固有の幅・R-factor | 幅は単一 ND。R-factor は単一 ND または XRD | `exp_index` で対象を選ぶ |
| 背景項 | ND/XRD では定数・一次・二次 | 最大 4 項を `background_terms` で指定可能 |
| 係数 | GR/ND の追加には部分係数が必要 | `partial_coefficients` や XRD 列を指定可能 |

`sigma_mode="normal"` は固定の重み、`"master"` は基準系列、
`"scalable"` は自動スケーリング対象。振幅のフィットは
`set_amplitude_scaling()`、定数背景のフィットは `set_constant_background()`。
実験値から先に引く定数は `set_scale_factor()` で指定する。
外部 X 線係数では先に `set_exp_filename()`、次に `set_xray_weights()` を呼ぶ。
実験なしの計算は `set_data_flags([0, 0, 0, 0])` とする。
散乱曲線や実験系列の χ² を終了判定に使わない単独ランでは
`auto_converge=False` を用いる。

### ND と EXAFS を同時に追加する

次の抜粋は新規 DAT の初期化とセル・移動条件の設定に続けて使う。
実験ファイル名、点番号・実軸範囲、部分係数、吸収原子の型は
各データの前処理と CFG の型順に合わせて置き換える。

**固定形式**では、空の実験欄から追加する。実験ファイル上の使用点、
フィット対象の点、距離ヒストグラムのビンを別々に指定する。

```python
rmc_dat.set_data_flags([0, 0, 0, 0])
rmc_dat.add_experiment(
    "ND", "sample.sq", 0.02, point_range=(1, 60),
    partial_coefficients=[0.25, 0.50, 0.25],
)
rmc_dat.add_experiment(
    "EXAFS", "sample.chik", 0.03, point_range=(1, 80),
    histogram_bin_range=(1, 120), chik_power=2, fit_point_range=(10, 70),
    absorber_type=1, backscatter_file="sample.backscatter",
)
rmc_dat.write()
```

**自由形式**では、同じデータを Q・k の実軸範囲（Å⁻¹）で選ぶ。
ND と EXAFS は別の EXP として記録される。既存の EXP を残す場合は
`set_data_flags()` を省く。

```python
rmc_dat.set_data_flags([0, 0, 0, 0])
rmc_dat.add_experiment(
    "ND", "sample.sq", 0.02, q_range=(0.55, 9.15),
    partial_coefficients=[0.25, 0.50, 0.25],
)
rmc_dat.add_experiment(
    "EXAFS", "sample.chik", 0.03, k_range=(3.0, 12.0),
    chik_power=2, absorber_type=1, backscatter_file="sample.backscatter",
)
rmc_dat.write()
```

## 拘束とポテンシャル

| 用途 | 公開 API |
| --- | --- |
| 距離 FNC | `set_fnc_switch(1)` と同名の FNC。 `RmcPotDatFnc.initialize()`、`set_distance_ranges()`、`add_template_instances()`、`write()` |
| トポロジー | モード 4 を選ぶ場合は TOP・ITP を用意。 `RmcPotDatTop.add_include()`、`begin_molecule_type()`、`add_atom()`、`set_system()`、`set_molecules()` |
| 角度 | `set_angle_constraint()` と `set_angle_bin_width()`。中心・近接型と距離条件を既存の署名に沿って指定 |
| 配位 | 個別は `set_coord_constraint()`。平均は `add_average_coord_constraint()`。固定の平均は近接型一つを使う |
| 分子移動 | 自由は `set_custom_move(move_type, parameters)`。固定は `set_custom_move_flag()` と同名の CUS |
| 局所不変性 | `set_local_invariance(mode, intervals)`。自由では `None` で距離基準のキーを省略。対応ビルドが必要 |
| LJ | `set_lj_potential(ngr_types=..., lj_sigma=..., lj_epsilon=..., cutoff_vdw=...)`。σ と cutoff は Å、ε は kJ/mol |
| 柔軟分子の結合項 | `set_bonded_potential(topology_defines)`。TOP の条件付き定義名を渡す |
| 外部二体表 | `set_pair_potential(partials=...)` で既存表を参照し、`tables=` で計算済みの点列を登録する。対応する固定・自由 DAT で使える。 |
| 表形式の SHIK | `set_tabulated_shik_potential(atom_counts=..., sigma=...)`。固定・自由 DAT に SHIK 表を生成して登録する。 |
| LAMMPS SHIK | `set_lammps_shik_potential(force_field=..., sigma=...)`。自由 DAT と対応本体を使う。 |
| 学習済み・ReaxFF | 機能と本体の選択は [ポテンシャル](../potentials.md) と [PuReMD](../puremd.md) |

(shik-dat-methods)=
### 外部二体表と SHIK の設定

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`set_pair_potential()` は、任意の二体表のファイルや計算済みの点列を
RMC_POT に渡します。表形式の SHIK を設定する場合は
`set_tabulated_shik_potential()` に CFG の元素別原子数を渡します。
LAMMPS SHIK を設定する場合は `set_lammps_shik_potential()` に
係数ファイルを渡します。固定形式で LAMMPS SHIK の有効化を指定すると
警告が出ます。 [外部表と SHIK の入力例](../potentials.md)

既存の自由 DAT は `init()` で開いてから変更します。表形式から
LAMMPS SHIK へ切り替える場合は `replace_tabulated=True` を指定します。
表形式へ戻す場合は `set_tabulated_shik_potential()` を呼びます。
`auto_write=False` で編集した DAT は `write()` で保存します。
{ref}`実行ファイルと切替手順 <lammps-shik>`

### LJ の重みと Coulomb 項

LJ の `vdw_sigma` は重みであり `lj_sigma` と別の量。
自由形式の `write_defaults=False` は本体既定値と同じ任意項目を省略し、
`use_coulomb=False` は Coulomb 重みを省略する。
固定形式では Coulomb を無効にする場合は `coul_sigma=0` を指定する。
対応できない任意設定は警告されることがあるので、実際に生成された DAT を確認する。

正確な引数・既定値の参照先は [形式別 API](index.md)。
上位クラスで動的委譲される操作のシグネチャは、Sphinx が生成する
`RmcPotDatFixed` と `RmcPotDatFree` の両方に掲載する。
