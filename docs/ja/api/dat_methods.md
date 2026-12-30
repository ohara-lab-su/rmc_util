# DAT の用途別 API

配布版の `rmc.py` は `rmc_init.py` の
`run_rmc_init(config=config, rmc_dat=rmc_dat, logger=logger)` に編集用の
`RmcPotDat` を渡します。`logger` はキーワード引数です。`rmc_init.py` では受け取った
オブジェクトを初期化し、CFG の型順に移動幅や最接近距離を設定してから、
実験データと制約を設定して保存します。`RmcPotDat` が形式を選び、固定形式の行と
自由形式のセクションへの書き込みはそれぞれのクラスが担当します。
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

配布スクリプトは新規作成時に固定形式を選びます。単独の `RmcPotDat` で形式を省略し、
既存ファイルもないときの既定は自由形式です。`is_free_format()` を初期化前に
呼ぶと `init()` が実行されるため、形式を選ぶ場合は先に `init()` で指定します。
`auto_write=False` でも同名 DAT のバックアップ、`.fnc` の距離変更、実験ファイルの列を
並べ替えた別ファイルの出力は、それぞれの操作時に行われます。

## セル・移動・停止・出力

| 設定 | メソッド | 引数と注意点 |
| --- | --- | --- |
| 数密度 | `set_density(value)` | Å⁻³。周期セルなら原子数をセル体積で割る |
| 原子対の最接近距離 | `set_cutoffs(values)` | Å。CFG の型順を使い、上三角順に並べる |
| 型別の最大移動 | `set_maximum_moves(values)` | Å。CFG の型順で一つずつ指定。`get_maximum_moves()` は固定では先頭2値（2値未満で例外）、自由では全値を返す |
| 動径ビン幅 | `set_r_spacing(value)` | Å。実験系列固有の幅は `set_exp_r_spacing()` |
| 近すぎる原子の優先移動 | `set_moveout_option(enabled)`、`set_moveout_fraction(fraction)` | 有効化は両形式。選択割合の指定は自由形式 |
| 配置の収集 | `set_num_config_to_collect(count)`、`set_collection_step_factor(factor)` | 保存に対する収集の間隔を設定 |
| 時間・保存 | `set_run_time(minutes)` または `set_time_and_save(minutes, save_minutes)` | 分。自由形式で保存間隔を省略するなら前者 |
| 候補生成数による停止 | `set_last_gen(last_gen, save_time=...)` | 候補の生成数。受理数とは別。最後に設定した停止条件が有効 |
| 進捗・履歴 | `set_print_interval()`、`set_history_buffer_size()`、`set_display_update_interval()` | 試行間隔、行数、保存回数倍率を区別 |
| 集計・近接探索 | `set_xmax_used()`、`set_max_atoms_per_cell()`、`set_thread_count()` | 箱の半辺長に対する倍率、セル当たりの原子数、OpenMP スレッド数 |
| 非線形フィット（自由形式） | `set_nonlinear_fit(damping=..., damping_factor=..., failure_limit=..., max_iterations=..., tolerance=...)` | 減衰、更新倍率、失敗上限、反復上限、許容差をまとめて設定 |
| 補正更新と出力（自由形式） | `set_spectral_update_intervals(exafs_shift=..., iq_background=..., axs_shift=...)`、`set_output_options(...)` | 前者は試行回数。後者はログ、EXAFS 係数、旧形式出力、部分 PCF 平均などを個別に選択 |
| 交換移動 | `set_swap_settings(0.1, 1)` | 2型で10 % の交換試行を許可。対象のペアを選ぶ引数は形式別 |

`set_time_and_save(60, 0.5)` は60分の実行上限と30秒の保存間隔です。
どちらの形式でも `get_time_and_save()` は保存間隔を整数の分に変換し、`(60.0, 0)` を返します。
その後 `set_run_time()` で時間を変えると、固定では整数の間隔が書き戻され、自由では
`SAVE-TIME` が維持されます。固定で小数を保つには両方の値を指定します。

固定形式で `set_moveout_fraction()`、`set_nonlinear_fit()`、`set_spectral_update_intervals()`、
`set_output_options()`、`set_r_switch_power()` を呼ぶと、警告が出て `False` が返り、
設定は変わりません。

3型で1–2だけを許可する場合、固定では `set_swap_settings(0.1, pairs=[1, 0, 0])`
で 1–2、1–3、2–3 の順に許可フラグを渡します。自由では
`set_swap_settings(0.1, 1, pairs=[(1, 2)])` とします。`get_swap_settings()` の
固定での戻り値は `(0, 1)` です。保存した小数は取得時に整数に変換され、
ペアは先頭のフラグだけを読みます。自由では割合と有効状態の `(0.1, 1)` が返ります。

## 実験系列

`get_data_flags()` は GR、ND、XRD、EXAFS の順に件数を返します。
`set_data_flags()` に渡せる値は各種別0か1です。新規テンプレートの XRD 1件を
ND 1件に切り替える場合は `set_data_flags([0, 1, 0, 0], partial_coeffs=[...])`、
`set_exp_filename(path)`、範囲、`set_sigma_factor()` の順に設定します。

- 固定形式では、この切替時に係数行を挿入します。全て0にできるのは実験0件または
  XRD 1件の入力です。件数の指定だけでは任意の実験レコードを作れません。
- 自由形式では、選択した種別の先頭だけを保持し、ない場合は `TYPE` を持つ節を作ります。
  残りは削除され、全て0なら全 `[ EXP ]` が消えます。
- 既存の全系列を保ちながら任意の系列を追加する公開メソッドはありません。
  複数の系列を編集するときは、必要な系列を含む DAT を開き、種別を再選択せずに
  対象のファイル名や範囲を変更します。

| 項目 | 固定 | 自由 |
| --- | --- | --- |
| 使用点 | `set_exp_range(start, end, exp_index=i)` は1始まりで両端を含む | 同じ点指定。ND・XRD の `set_exp_q_range()` は Q（Å⁻¹）を指定 |
| `exp_index` | GR、ND、XRD、EXAFS の順で全件を0から数える | 全 `[ EXP ]` を出現順に0から数える |
| `xrd_index` | XRD のみ0から数える | 同左 |
| 動径ビン幅・R-factor | 指定系列の使用点行・重み行に設定 | `exp_index` で選択した節に設定 |
| 背景補正 | 指定した系列にある項だけを更新 | 選択した節の `POLY-BACK-FLAGS` を更新 |
| `set_partial_coeffs(coefficients, exp_index=i)` | GR または ND | GR または ND |

両形式とも `exp_index` を省くと先頭を選びます。実験が0件なら編集する系列はありません。
固定形式で EXAFS が先頭なら、ファイル名は13行目、使用点は15行目です。
11・12行目のビン範囲と k のべきは保持されます。
自由形式の `set_exp_range()` は実験軸の範囲を `POINT-RANGE` に替えます。
EXAFS では動径方向の `R-RANGE` と `R-POINT-RANGE` を保持します。

`sigma_mode="normal"` は固定の重み、`"master"` は基準系列、
`"scalable"` は自動スケーリング対象。振幅のフィットは
`set_amplitude_scaling()`、定数背景のフィットは `set_constant_background()`。
実験値から先に引く定数は `set_scale_factor()` で指定する。
外部 X 線係数では先に `set_exp_filename()`、次に `set_xray_weights()` を呼ぶ。
実験なしの計算は `set_data_flags([0, 0, 0, 0])` とする。
散乱曲線や実験系列の χ² を終了判定に使わない単独ランでは
`auto_converge=False` を用いる。

### 新規 DAT の XRD 1件を ND 1件に切り替える

固定形式・自由形式とも、`rmc_init.py` で新規 DAT を初期化し、セルと移動条件を
設定した後に使う例です。CFG が2種類の原子を含む場合、部分係数は型の対
1–1、1–2、2–2 の順に指定します。係数、実験ファイル名、使用点、重みは試料と
測定データに合わせてください。

```python
rmc_dat.set_data_flags(
    [0, 1, 0, 0],
    partial_coeffs=[0.25, 0.50, 0.25],
)
rmc_dat.set_exp_filename("sample.sq")
rmc_dat.set_exp_range(1, 60)
rmc_dat.set_sigma_factor(0.02)
rmc_dat.write()
```

### 既存 DAT の ND と EXAFS を残して編集する

ND 1件、EXAFS 1件の順に並ぶ DAT を開いた場合、`get_data_flags()` は
`(0, 1, 0, 1)` を返します。`set_data_flags()` は呼びません。

**固定・自由の両形式**で、先頭の ND と2件目の EXAFS を区別して変更できます。
次の例は ND の使用点と EXAFS のファイル名を設定します。EXAFS のビン範囲や
吸収原子の指定は変わりません。固定形式では `sample.chik` が存在すると、
先頭行の点数が全点欄に反映されます。

```python
rmc_dat.set_exp_range(1, 60, exp_index=0)
rmc_dat.set_exp_filename("sample.chik", exp_index=1)
rmc_dat.write()
```

**自由形式**では、先頭の ND の範囲を Q = 0.55～9.15 Å⁻¹ に変更し、
2番目の EXAFS のファイル名だけを変更できます。EXAFS の k の範囲、吸収原子の型、
後方散乱ファイルなどは元の設定を引き継ぐため、新しいデータとの対応を確認します。

```python
rmc_dat.set_exp_q_range(0.55, 9.15, exp_index=0)
rmc_dat.set_exp_filename("sample.chik", exp_index=1)
rmc_dat.write()
```

## 拘束とポテンシャル

| 用途 | 公開 API |
| --- | --- |
| 距離 FNC | `set_fnc_switch(1)` と同名の FNC。 `RmcPotDatFnc.initialize()`、`set_distance_ranges()`、`add_template_instances()`、`write()` |
| トポロジー | モード 4 を選ぶ場合は TOP・ITP を用意。 `RmcPotDatTop.add_include()`、`begin_molecule_type()`、`add_atom()`、`set_system()`、`set_molecules()` |
| 角度 | 両形式で `set_angle_constraint()`。中心・近接型と距離条件を指定。固定の `dcosth` は全角度で共有し、`set_angle_bin_width()` は固定専用 |
| 配位 | 個別は `set_coord_constraint()`。平均は `add_average_coord_constraint()`。固定の平均は近接型一つを使う |
| 分子移動 | 自由は `set_custom_move(nmoved_atoms, custom_lines)`。固定は `set_custom_move_flag(value)` と同名の CUS |
| 局所不変性 | 対応ビルドを使用。固定は `set_local_invariance(line_no_1based, sigma_values, ratios, mode=1)`、自由は `set_local_invariance(mode, intervals)`。自由の `mode=None` は距離基準の既定を使うためキーを省略 |
| LJ | `set_lj_potential(ngr_types=..., lj_sigma=..., lj_epsilon=..., cutoff_vdw=...)`。σ と cutoff は Å、ε は kJ/mol |
| 柔軟分子の結合項 | `set_bonded_potential(topology_defines)`。TOP の条件付き定義名を渡す |
| 外部二体表 | `set_pair_potential(partials=...)` で既存表を参照し、`tables=` で計算済みの点列を登録する。対応する固定・自由 DAT で使える。 |
| 表形式の SHIK | `set_tabulated_shik_potential(atom_counts=..., sigma=...)`。固定・自由 DAT に SHIK 表を生成して登録する。 |
| LAMMPS SHIK | `set_lammps_shik_potential(force_field=..., sigma=...)`。自由 DAT と対応本体を使う。 |
| 学習済み・ReaxFF | 機能と本体の選択は [ポテンシャル](../potentials.md) と [PuReMD](../puremd.md) |

角度と配位数は別々に0から数えます。`index` が既存番号なら置換、現在の件数なら
追加します。固定形式の角度・配位数・平均配位数では `sigma_mode="master"` を、
配位数ではさらに `write_cnc_detail=True` を指定すると、警告して `False` を返し、
入力を変更しません。成功時は先頭の `0` を含む番号が返ります。
第二近接までを含む SNC / Qn には自由形式と対応ビルドが必要です。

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
自由形式で `use_coulomb=False` を使うときに `coul_sigma` または `overall_sigma` に
値を指定すると `ValueError` になる。

固定形式では個別の重みを使う。Coulomb の重みをゼロにするには `coul_sigma=0` を指定する。
`use_coulomb=False`、`overall_sigma` または `chi_lowlimit_ratio` の指定は、
警告とともに `False` を返し、DAT を変更しない。固定形式で設定に成功した場合は
`True`、自由形式で成功した場合は `None` が返る。
[固定形式の Ar の例](../tutorial/dat_cases.md#ar-lj-fixed)では個別の重みを使う。
[Thomas の例](../potentials.md#thomas-zeolite)では `make_potential()` が
共通の重み `overall_sigma` を返すため、自由形式を選ぶ。

正確な引数・既定値の参照先は [形式別 API](index.md)。
上位クラスで動的委譲される操作のシグネチャは、Sphinx が生成する
`RmcPotDatFixed` と `RmcPotDatFree` の両方に掲載する。
