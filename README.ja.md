# rmc_util

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/ohara-lab-su/rmc_util/blob/main/README.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://github.com/ohara-lab-su/rmc_util/blob/main/README.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/)

`rmc_util` は、 **RMC_POT の入力作成・計算実行・結果解析を
Python から扱うためのオープンソースライブラリ**です。
RMC_POT の既存の計算エンジンを利用しながら、
入力条件や構造拘束の編集、反復計算、
収束評価をプログラムで自動化できます。

`.dat`、FNC、topology の操作から、
`.log`・`.hst`・`.fit`・`.ppcf`
の解析までを対象とします。
RMC_POT を単独で使う研究にも、
RMC-DFT などの計算ワークフローにも利用できます。
もともと `RMC_DFT` から独立させたパッケージです。

**初期構造の作成には、
同じく公開している
[`packmol_util`](https://github.com/ohara-lab-su/packmol_util)
も利用できます。**
組成・密度・原子数からの非晶質構造生成に加え、
RMC_POT 用 FNC ファイルの生成に対応しています。
両パッケージは独立して利用できます。

**v0.1.20** では、X 線実験ファイルの列を指定できます。自由形式では、ファイルの係数と RMC_POT が計算する係数を切り替えられます。 [設定例](docs/ja/tutorial/input_editing.md#xray-dat) · [変更履歴](CHANGELOG.ja.md#v0120)

## インストール

PyPI で公開されているパッケージは次のコマンドでインストールできます。

```bash
pip install rmc-util
```

PyPI 上のプロジェクト名は `rmc-util`、Python から利用するときのパッケージ名は `rmc_util` です。

```python
from rmc_util import RmcPot, RmcPotDat, RmcPotHst
```

開発版をローカルに clone して利用する場合は、リポジトリのルートで次を実行します。

```bash
pip install .
```

## 起動スクリプトと設定ファイルの配置

指定なしの `rmc_util install`、`rmc_util install all`、`rmc_util install script` はいずれも、`rmc.py`、`rmc_init.py`、`config.yml` と4本の plot スクリプトをカレントディレクトリに配置します。

```bash
rmc_util install
rmc_util list
rmc_util install plot_fit.py
rmc_util install config
```

`rmc_util list` は配置可能なファイル名と用途を表示します。個別指定では `.py` と `.yml` を省略できます。たとえば `plot_fit` と `plot_fit.py`、`config` と `config.yml` はそれぞれ同じファイルを指定します。

既存の同名ファイルは上書きせず、スキップします。明示的に上書きする場合は次を実行します。

```bash
rmc_util install --force
```

配置した `config.yml` で実行ファイルや実験データなどを指定し、`rmc_init.py` で計算条件を編集します。パッケージを更新しても、作業ディレクトリに配置済みのファイルは自動更新されません。

## 実行処理と計算条件の分離

RMC の実行系は、**パッケージで管理する実行処理**と、**計算ごとに編集するパラメーター**から構成されます。実行処理はパッケージ内に置き、作業ディレクトリには起動用スクリプトと計算条件を配置します。

- `src/rmc_util/runners/run_rmc.py`：パッケージ側で保守する RMC 実行処理。各作業ディレクトリにはコピーしません。
- `scripts/rmc.py`：`rmc_util.runners.run_rmc` を起動するだけのスクリプト。`python rmc.py` で実行できます。
- `scripts/rmc_init.py`：計算条件を編集するための初期化・パラメータースクリプト。`rmc.py` が、このファイルで設定した条件をパッケージ側の runner に渡します。
- `scripts/config.yml`：`rmc.py` が起動時に読み込む設定の雛形です。
- `src/rmc_util/install.py`：同梱ファイルを作業ディレクトリに展開します。
- `find_next_log_index.py` の `next_log_dir_name()`：既存のログディレクトリを毎回検索して次の名前を決めます。番号は **0
  始まり**で、中央管理のカウンターは持ちません。計算条件・実行スクリプトと計算結果を対応付けて保存するための命名規則です。

リポジトリ直下の `scripts/` は配布する編集用ファイルの置き場所であり、Python パッケージ内の `runners/` とは役割が異なります。
runner の修正はパッケージの更新によって反映されます。

`rmc_dft` などの連携処理からも、パッケージ内の実行機能を呼び出せます。RMC の単独実行にも対応します。

## rmc_util が扱う範囲

### RMC_POT の入力条件と実行

`RmcPotDat` は RMC_POT の `.dat` を扱う中心的なインターフェースです。number density、cutoff、最大原子移動量、r
spacing、実験データ範囲、計算時間・保存間隔などの計算条件を Python から設定できます。

fixed format と free format に共通する計算条件は同じ API で扱えます。既存 `.dat` を `prefer_existing=True`
で使用する場合は形式を判定して読み込み、新規作成時には形式を指定できます。free format 固有の構造制約なども `RmcPotDat`
から設定できます。

`RmcPot` は RMC_POT の実行を扱います。現在の実装では、preprocess、入力検証、RMC_POT の実行、計算後の結果回収・退避に加え、FNC
の距離制約と原子種間 cutoff の整合性確認などを行えます。

### 自由形式の構造制約

自由形式 `.dat` では、Python から次のような構造制約を設定できます。

- angle constraint
- coordination constraint
- SNC / Qn constraint
- BVS constraint

### ポテンシャル

Python は RMC_POT の入力を準備し、試行中のエネルギー評価は RMC_POT が行います。配布版 `rmc_init.py` の設定例から、目的に合う入力を選べます。

| 入力 | 適した用途と `rmc_util` の対応 |
| --- | --- |
| **RMC_POT 標準の結合・非結合項** | `RmcPotDatTop` で調和結合・角度、周期・調和・Ryckaert–Bellemans 二面角を記述し、`set_lj_potential()` で組み込みの LJ と Coulomb を指定できます。既知の結合を柔軟に保つ分子・ネットワークに使います。 [RMC_POT 原論文](https://doi.org/10.1002/jcc.23058) |
| **Thomas（論文係数を RMC_POT 標準項に指定）** | 非結合項は `NB-TYPE = LJ` で、RMC_POT 標準の LJ＋Coulomb に Thomas らの係数・電荷を使います。調和結合・角度には `[ BPOT ]` と TOP で論文の係数と対象原子を指定します。`ThomasPotential.from_cfg()` は指定範囲内で各 T に4本・各 O に2本の結合を選び、酸素を2型に分けます。確認済みの結合表も入力できます。配布例は Urey–Bradley 項を省く近似です。 [Thomas ら、式 (1)–(4)・表 1–2](https://doi.org/10.1016/j.micromeso.2020.110119) |
| **SHIK または任意の外部二体表** | 骨格の結合相手を固定しない原子系の距離依存エネルギーを指定します。`ShikPotential.make_potential()` が Na–Si–Al–O の距離–エネルギー表を eV で計算し、`set_pair_potential(tables=...)` が `.tabpot` と DAT の参照を書きます。RMC_POT は `NB-TYPE = TABULATED` で表を補間します。既存の表は `partials=` で指定できます。SHIK の原著の検証対象は酸化物ガラス・融体です。 [SHIK 原論文、式 (1)–(3)・表 1–2](https://doi.org/10.1063/1.5079663) |
| **学習済み AENET** | `set_aenet_potential()` で対応する外部モデルを参照します。入力には学習済みファイルと AENET 対応の RMC_POT 実行ファイルが必要です。 [AENET 原論文](https://doi.org/10.1016/j.commatsci.2015.11.047) |

v0.1.17 から、`ThomasPotential.make_bonds_from_cfg()` で CFG から結合表だけを作って確認できます。候補範囲内で結合表を完成できなければ、選べた本数と不足した原子番号を表示します。

配布 init のポテンシャル例は、すべて自由形式 DAT 用です。固定形式には次のセクションを置けません。周期系で、用途に合わせて次の設定を選びます。

| 配布例 | DAT を直接編集 | Python で設定 |
| --- | --- | --- |
| 学習済み AENET | `[ AENET ]` に `IND_ANN-FILE_TYPE-NAME = 1 Si.nn Si` を型ごとに置く。`SIGMA = 1.0`、`AENET-STEP = 1`、`WRITE-ATOMIC-ENERGY = 1` は配布例の重み・再評価間隔・原子別エネルギー出力。`CUTOFF-AENET` の省略時はモデルの値を使う。 | `set_aenet_potential(potentials=[(1, "Si.nn", "Si"), (2, "O.nn", "O")], sigma=1.0, aenet_step=1, write_atomic_energy=True)`。モデルの型順を CFG と揃え、AENET 対応の本体を使う。 [DAT と Python の例](docs/ja/tutorial/constraints.md#aenet-dat) |
| SHIK の外部二体表 | `[ NBPOT ]` に `NB-TYPE = TABULATED`、`CUTOFF-TAB = 10`、ペア番号・重み・表ファイル名を `IND_SIGMA_FILE` の順で各ペアに指定する。`FNC-TYPE = NONE` を使う。 | `ShikPotential(元素別原子数).make_potential()` で距離–eV 表を生成し、`set_pair_potential(tables=..., cutoff=10.0, energy_scale=1.0, sigma=...)` で登録する。既存表には `partials=`。 [SHIK の手順](docs/ja/potentials.md#shik-zeolite) |
| Thomas の TOP＋LJ | `[ GENERAL ] FNC-TYPE = NONE` と `[ BPOT ]` で同名 `.top` を使う。`[ NBPOT ]` に `NB-TYPE = LJ`、`NGR-TYPES`、`CUTOFF-VDW_COUL`、`LJ-SIG-AMEAN`、`LJ-EPS-GMEAN` と重みを設定する。 | `ThomasPotential.from_cfg()` または `from_file()` → `make_potential()` → `topology.write()`。DAT には `set_fnc_switch(4)` と `set_lj_potential(**lj_settings)`。 [Thomas の手順](docs/ja/potentials.md#thomas-zeolite) |

SHIK または Thomas を選ぶときは、配布例で有効な AENET を外します。SHIK の表の単位と重み、Thomas の TOP 型順と結合の除外は、採用したモデルで揃えます。

SHIK の配布例は `energy_scale=1.0` と `cutoff=shik.cutoff`（10 Å）を明示します。新規計算は `prefer_existing=False`、保存済みの DAT と表を使う継続は `True` です。Linux 版 v2023.1 の旧 kJ/原子ペア表のしきい値、Thomas の結合入力・重み、外部表で表現できる範囲は[ポテンシャルの選択と設定例](docs/ja/potentials.md)を参照してください。

そのため、RMC の実行ごとに `.dat` を手作業で書き換えるのではなく、上位スクリプトから計算条件を組み立てたり変更したりできます。

### FNC と topology

`RmcPotDatFnc` は、FNC データの作成、読み込み、編集、検証、書き出しを扱います。constraint type ごとの距離範囲、各原子のneighbour、原子ペアなどを
Python から操作できます。

`RmcPotDatTop` は、RMC_POT の topology を Python から構築・編集するための機能を提供します。molecule、atom、bond、angle、dihedral、exclusion、virtual
site などを扱い、topology の検証も行えます。

| 操作 | 固定 DAT | 自由 DAT | Python |
| --- | --- | --- | --- |
| 距離 FNC | FNC スイッチ `3`。実験が標準 X 線1件で追加拘束がなければ23行目。 | `[ GENERAL ] FNC-TYPE = MOVE_IN` | `set_fnc_switch(3)`。`sample.fnc` の原子ペアと距離範囲を使う。 |
| TOP による結合・角度 | FNC スイッチ `4`。必要なコンパイル条件は使用する本体に合わせる。 | `[ GENERAL ] FNC-TYPE = NONE` と `[ BPOT ]` | `set_fnc_switch(4)`。`sample.top` または対応する topology 入力を用意する。 |
| FNC の許容距離だけを変更 | 同名 `.fnc` のヘッダーにある型ごとの `rmin`・`rmax` を変更。 | 同じ `.fnc` 書式 | `set_fnc_distance_ranges({1: (1.20, 1.80)})`。型1の距離 [Å] を変更し、原子ペアは保持する。この呼び出しは `.fnc` を保存する。 |

距離 FNC と TOP を切り替える場合は対応するファイルを用意します。`set_fnc_distance_ranges()` は TOP の平衡結合長の設定には使いません。 [FNC・TOP の直接編集と設定例](docs/ja/tutorial/input_editing.md#fnc-top-settings)

### 計算結果と解析

RMC_POT の実行部分とは独立して、出力ファイルの読み取りにも利用できます。

- `RmcPotLog`：RMC_POT のログを読み取り、generated / tried / accepted、χ²、Rw、RMC block / loop などを取得します。計算結果の収集・バックアップも扱います。
- `RmcPotHst`：`.hst` の履歴を読み取り、acceptance や χ² の履歴取得、収束判定を行います。
- `RmcPotFit`：`.fit` を読み取り、計算・実験 F (Q)、background、および対応する S (Q) を取得します。
- `RmcPotPpcf`：`.ppcf` を読み取り、部分二体分布関数 `g_ij(r)` を取得します。

## 基本例：RMC_POT `.dat` の設定

この例では、同じ計算ディレクトリに型順が Si、O の `sample.cfg` と、X 線データ `sample.xsq` を用意します。X 線データは588点以上で、第2列が `S(Q)`、右列が型順に対応する部分散乱重みとします。

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(
    cfg_name="sample",
    auto_write=False,
    use_free_format=True,
)

rmc_dat.init(
    use_free_format=True,
    prefer_existing=False,
)

rmc_dat.set_comment("SiO2 sample", auto_write=False)
rmc_dat.set_element_info(["Si", "O"], auto_write=False)  # 自由形式のみ。
rmc_dat.set_density(0.0665715652, auto_write=False)
rmc_dat.set_cutoffs([2.40, 1.25, 2.10], auto_write=False)
rmc_dat.set_maximum_moves([0.01, 0.01], auto_write=False)
rmc_dat.set_r_spacing(0.025, auto_write=False)
rmc_dat.set_time_and_save(15, 1, auto_write=False)
rmc_dat.set_data_flags([0, 0, 1, 0], auto_write=False)
rmc_dat.set_exp_filename("sample.xsq", auto_write=False)
rmc_dat.set_exp_range(1, 588, auto_write=False)
rmc_dat.set_scale_factor(1.0, auto_write=False)  # 第2列の S(Q) から1を引く。
rmc_dat.set_sigma_factor(0.05, auto_write=False)
rmc_dat.write()
```

この例は `sample.dat` を新規生成します。作成済みのファイルを開く場合は、新しい編集オブジェクトで `rmc_dat.init()` を呼びます。既存ファイルの形式と値を引き継ぎ、Config は新規生成時の初期値として使います。既存形式と食い違う形式を `init()` に明示するとエラーになります。

固定形式を新規生成する場合は `init(use_free_format=False, prefer_existing=False)` を使い、`set_element_info()` の行を外します。`prefer_existing=False` で既存 DAT があれば `.dat.bak_init` に退避します。`rmc_dat.is_free_format` で編集対象の形式を確認でき、`write()` で編集内容を保存します。`CONTINUE_NUMBERED_INIT` は RMC–DFT が次回も番号付き init を使うかを指定する Python 側の設定です。

### DAT を直接編集する

固定形式の物理行は、以下では配布版の X 線1件の入力を基準にします。実験データや拘束の件数を変更すると後続の行が移動します。自由形式では先頭に `#003` を置き、下表のセクションに値を書きます。

配布 init の FeSiB、Li₃PO₄、SiO₂、ゼオライト、LiSPC のコメント例は、同じ設定操作に与える試料別の値です。試料を切り替えるときは、表題、数密度、型順とペア順、移動幅、測定ファイルと点範囲を一緒に揃えます。

| 設定 | 固定 DAT | 自由 DAT | Python |
| --- | --- | --- | --- |
| 表題・原子型 | 1行目に表題。元素記号欄はない。 | `[ GENERAL ] TITLE`、`CHEMICAL-SYMBOLS = Si O` | `set_comment("SiO2 sample")`、自由で `set_element_info(["Si", "O"])`。元素の順序は CFG の型順。 |
| 数密度 [原子/Å³] | 2行目 | `[ GENERAL ] NDENS` | `set_density(0.0665715652)` |
| cutoff・最大移動幅 [Å] | 3行目に上三角ペア順の cutoff、4行目に型順の最大幅 | `[ GENERAL ] CUT-OFF`、`MAX-MOVES` | `set_cutoffs([2.40, 1.25, 2.10])` は Si–Si、Si–O、O–O。`set_maximum_moves([0.01, 0.01])` は Si、O。 |
| 動径ビン幅・シフト・xmax | 5・24・25行目 | `[ GENERAL ] R-SPACING`、`BIN-SHIFT`、`XMAX-FACTOR` | `set_r_spacing(0.025)`、`set_initial_bin_shift(0)`、`set_xmax_used(1.0)`。ビン幅は Å。非周期例は下記。 |
| cutoff 違反から離れる移動 | 6行目 `.true.` または `.false.` | `[ GENERAL ] MOVEOUT = 1` または `0` | `set_moveout_option(True)` は近すぎる対が離れる方向の移動を許す設定。 |
| 実行時間・保存間隔 [分] | 9行目 `15 1` | `[ GENERAL ] RUN-TIME = 15`、`SAVE-TIME = 1` | `set_time_and_save(15, 1)` |
| データ種別 | 10行目 `0 0 1 0`（GR、ND、XRD、EXAFS の件数）と実験ブロック | 実験ごとに `[ EXP ]` と `TYPE = XRD` など | `set_data_flags([0, 0, 1, 0])`。固定は件数行だけを変更。自由は選択した種別の先頭1件ずつを残す。 |
| 実験ファイル・範囲 | 標準 X 線1件では11・12行目 | `[ EXP ] DATAFILE`、`POINT-RANGE` | `set_exp_filename("sample.xsq")`、`set_exp_range(1, 588)`。点番号は1始まりで両端を含む。 |
| 実験値から引く定数・残差の重み | 13行目に定数、14行目に σ | `[ EXP ] CONST-SUBTRACT`、`SIGMA` | `set_scale_factor(1.0)` は定数の減算。`set_sigma_factor(0.05)` は実験残差の重みを指定する。 |
| 1回の移動で動かす原子数 | 26行目 `1` | 通常の1原子移動では設定なし。カスタム移動は `[ CUSTMOVE ] NMOVED-ATOMS` | `set_num_atoms_per_move(1)`。通常の自由 DAT でカスタム移動を追加しない。 |
| 履歴のバッファ・保存倍率 | 27・28行目 | `[ GENERAL ] HST_BUFFSIZE`、`HST-STEP-FACTOR` | `set_history_buffer_size(200)`、`set_display_update_interval(1)`。保存倍率は `SAVE-TIME` に対する倍率。 |
| 異種原子の交換 | 32行目に交換割合と異種ペア順の許可フラグ。例 `0.1 1` は2型で交換を10%指定。 | `[ SWAP ] FRACT = 0.1`、`PAIRS = ALL`。オフはセクションを外す。 | `set_swap_settings(0.0, 0)` で無効。`set_swap_settings(0.1, 1)` は自由で使う。現行の固定 setter は割合を整数化するため、小数の割合とペア別指定は固定 DAT を直接編集。 |

全体の DAT 例、Config と明示設定の優先順位、複数データセットを編集するときの注意は [基本設定と DAT 全体例](docs/ja/tutorial/input_editing.md)、履歴と交換は [履歴・移動の設定例](docs/ja/tutorial/input_editing.md#history-swap-settings) を参照してください。

上の X 線1件を手書きする場合、固定 DAT の10〜18行目に件数と実験ブロックを置きます。先頭9行の計算条件と、19行目以降に続く拘束・履歴などの行も揃えます。

```text
0 0 1 0 ! GR, ND, XRD, EXAFS の件数
sample.xsq
1 588
1.0     ! 実験値から引く定数
0.05    ! SIGMA
.false. ! 振幅の再規格化
.true.  ! 定数背景
.false. ! 一次背景
.false. ! 二次背景
```

自由 DAT では同じデータを `[ EXP ]` に指定します。

```text
[ EXP ]
TYPE = XRD
DATAFILE = sample.xsq
POINT-RANGE = 1 588
READ-COEFFS = 1
CONST-SUBTRACT = 1.0
SIGMA = 0.05
RENORM = 0
POLY-BACK-FLAGS = 1 0 0 0
```

Python で既存の XRD 1件を編集する場合は `rmc_dat.init()` で開き、`set_exp_filename("sample.xsq")`、`set_exp_range(1, 588)`、`set_sigma_factor(0.05)` を呼びます。

実験データ、FNC、トポロジー、構造拘束、ポテンシャルの書き方と対応する Python API は [DAT 編集のガイド](docs/ja/tutorial/input_editing.md) を参照してください。

### X 線データの右列にある部分散乱重み

`set_exp_filename()` は既定で元ファイルの点・列の順序と DAT の既存点範囲を維持します。使用点は `set_exp_range(1, 588)` で設定します。`set_exp_filename()` の `columns=(1, 2, 5, 4, 3)` は元ファイルの列の出力順です。`set_xray_weights(weight_columns=(3, 2, 1))` は、現在のファイルの右3列だけを逆順にします。並べ替えは元ファイルを保持して別ファイルに保存します。

`Q、実験値、w11、w12、w22` は2原子型の例です。右列は各 Q で部分構造因子を合成する係数です。`SIGMA` は全計算曲線と実験値を比較するときのデータセット単位の設定です。係数は CFG 型順の上三角に並べ、3型なら6列になります。

- **固定 DAT**。件数行で X 線セット数を指定し、X 線ブロックにデータファイル名を書きます。RMC_POT は右列の重みを読みます。第2列が `S(Q)` なら、通常ビルドでは X 線ブロックの3行目に減算定数 `1.0` を指定します。
- **自由 DAT**。対象の `[ EXP ]` に `TYPE = XRD`、`DATAFILE`、`READ-COEFFS = 1` を書きます。上と同じ減算は `CONST-SUBTRACT = 1.0` です。`#003` で `READ-COEFFS` を省略すると RMC_POT が係数を計算します。
- **Python**。ファイル名は `rmc_dat.set_exp_filename("sample.xsq")` で指定します。その右列を重みに使うときは `rmc_dat.set_xray_weights()` を呼びます。自由形式で RMC_POT に係数を計算させるときは `set_calculated_xray_weights(True)` を指定します。`set_xray_weights()` を先に呼んでいても、後から `True` を指定すれば RMC_POT の計算値を使います。固定形式は常に右列を使います。 [設定例と出力の照合](docs/ja/tutorial/input_editing.md#xray-dat)

### 非周期の球状試料

RMC_POT v2023.1 の Linux ソースで `make NOPER=0` を実行し、`rmcp_nop.exe sample` を使います。CFG の総原子数 `N` と球半径 `R` から、数密度を `N/(4πR³/3)` とします。固定形式では非周期でも2行目の密度が必須で、半径行はスレッド数の直後です。自由形式では `NDENS` と `[ NOPER ] SAMPLE-RADIUS` を揃えます。指定密度と半径が食い違うと本体は半径を再計算します。

Python では原子系 `sample.cfg` を用意し、`set_sphere_radius(25.0, recentre=False)` で半径と球密度を一緒に書きます。密度だけを計算し直す場合は `set_density_from_sphere_radius(25.0)` です。配置・動径ビン・非周期で併用できない設定、および実験データ0件の制限は [非周期入力ガイド](docs/ja/guide/input.md#noper) に記載しています。

周期計算ではセルの体積を使います。非周期では試料を箱の中心に置き、v2023.1 では全箱長を `4R` に揃えます。球面で切られる殻体積が補正されるため、動径ヒストグラムの設定も変わります。たとえばシフト0、半径25 Å, ビン幅0.1 Å なら250ビンで、xmax は0.5です。初回のログでは非周期バナーと、有効な半径・箱寸法・ビン幅を確認します。FNC、結合・非結合ポテンシャル、AENET はこの計算ではオフにします。

この例を手書きする場合は、固定で半径行に `25.0 0`、自由で `[ NOPER ]` に `SAMPLE-RADIUS = 25.0` と `RECENTRE-SPHERE = 0` を書きます。第2値または `RECENTRE-SPHERE` を1にすると中心合わせを有効にします。ビンの指定は固定なら物理5・24・25行目（標準X線1件）、自由なら `R-SPACING = 0.1`、`BIN-SHIFT = 0`、`XMAX-FACTOR = 0.5` です。Python は `set_r_spacing(0.1)`、`set_initial_bin_shift(0)`、`set_xmax_used(0.5)` を呼びます。 [固定0件・X線1件の行配置と非周期の詳細](docs/ja/guide/input.md#noper)

## 例：自由形式の coordination / Qn constraint

自由形式では、構造制約を Python から直接設定できます。

| 制約 | 固定 DAT | 自由 DAT と Python |
| --- | --- | --- |
| O–Si–O 角度分布 | COS の件数と `cos θ` のビン幅、中心型・近接型・距離窓・分布をレコードに書く。 | `[ COS ]` に中心型と近接2組、`DISTRIB-TYPE = GAUSSIAN`、`DISTRIB-DEGREES = 109.47`、`DISTRIB-WIDTH = 0.12`、`DCOSTH = 0.05`、`SIGMA = 0.01`。`set_angle_constraint()` で角度は度、ガウス幅は `cos θ` 空間の値で指定。 |
| Si–O 配位数 | COORD の件数、中心型・近接型・距離窓・配位数・割合・σを書く。 | `[ COORD ]` の `CENT-TYPE`、`NEIGH-TYPE_FROM_TO`、`COORDNUM_FRACT_SIGMA`。`set_coord_constraint()` の `(4, 1.0, 0.01)` は4配位、割合1.0、σ0.01。 |
| Si–O–Si の Qn / SNC | 配布例の SNC を置く欄はない。 | `[ SNC ]` の `CTYPE_FTYPE_FROM_TO = 1 2 1.45 1.80`、`STYPE_FROM_TO = 1 1.45 1.80`、`COORDNUM_FRACT_SIGMA = 4 1.0 0.04`。`set_qn_constraint()` は中央型・第一近接・第二近接と目標割合を設定する。 |

固定形式の COS・COORD は付随行ごと手編集します。自由形式では距離窓を Å、割合を0〜1、Python の `index` を同名セクション内の0始まりで指定します。SNC には `_ADVANCED_GEOM_CONST` を有効にした本体が必要です。ゼオライトの例では Si と Al の両方を第二近接候補にでき、Al–O–Al を除く場合は Al 中心の候補から Al を外します。 [固定・自由の角度と配位数の実物](docs/ja/tutorial/input_editing.md#geometry-dat)・[SNC の DAT と Python](docs/ja/tutorial/constraints.md#snc-dat)

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(
    cfg_name="sample",
    use_free_format=True,
)

rmc_dat.init(
    use_free_format=True,
    prefer_existing=False,
)

rmc_dat.set_element_info(["Si", "O"])

rmc_dat.set_angle_constraint(
    central_type=1,
    neighbor1=(2, 1.40, 1.90),
    neighbor2=(2, 1.40, 1.90),
    distribution_type="GAUSSIAN",
    angle_degrees=109.47,
    distribution_width=0.12,
    dcosth=0.05,
    sigma=0.01,
)

rmc_dat.set_coord_constraint(
    central_type=1,
    neighbors=[
        (2, 1.40, 1.90),
    ],
    subconstraints=[
        (4, 1.0, 0.01),
    ],
    index=0,
)

rmc_dat.set_qn_constraint(
    central_type=1,
    first_neighbor_type=2,
    first_neighbor_minimum=1.45,
    first_neighbor_maximum=1.80,
    second_neighbors=[
        (1, 1.45, 1.80),
    ],
    coordination_number=4,
    fraction=1.0,
    sigma=0.04,
    index=0,
)
```

複数原子種を含む系について、複数の coordination constraint や Qn constraint を設定することもできます。

## 例：RMC ワークフローから利用する

上位ワークフローでは、RMC の設定・実行オブジェクトを保持し、出力を読み取って次の処理を判断できます。

```python
from rmc_util import RmcPot, RmcPotDat, RmcPotHst, RmcPotLog

rmc_dat = RmcPotDat(
    cfg_name="sample",
    use_free_format=True,
)
rmc_dat.init(prefer_existing=True)

rmc_log = RmcPotLog(cfg_name="sample")

rmc = RmcPot(
    rmc_dat=rmc_dat,
    rmc_log=rmc_log,
    cfg_name="sample",
)

if not rmc.preprocess():
    raise RuntimeError("RMC_POT input validation failed.")

if not rmc.check_fnc_cutoff_consistency(cfg_name="sample"):
    raise RuntimeError("FNC and cutoff settings are inconsistent.")

try:
    run_ok = rmc.run()
finally:
    rmc.postprocess(
        cfg_name="sample",
    )

if not run_ok:
    raise RuntimeError("RMC_POT execution failed.")

hst = RmcPotHst(cfg_name="sample")
loop = hst.detect_convergence(
    rel_tol=1.0e-2,
    acc_tol=1.0e-3,
    min_consecutive=2,
)
```

このような使い方では、RMC_POT を単独の計算として実行するだけでなく、より大きな計算フローの一工程として扱えます。たとえば
RMC-DFT では、RMC 条件を変更して RMC_POT を実行し、収束状態を確認し、結果を退避した上で、得られた構造を DFT
側へ渡す、といった制御に利用できます。

`rmc_util` 自体は DFT 計算を提供するライブラリではなく、そのようなワークフローで必要となる RMC_POT 側のハンドリングを担当します。

## 主なモジュール

| 分野         | モジュール          | 内容                                                          |
|--------------|---------------------|---------------------------------------------------------------|
| RMC 実行     | `rmc_pot`           | RMC_POT の preprocess・実行・検証・postprocess                |
| DAT 共通     | `rmc_pot_dat`       | fixed / free の違いを隠蔽し、共通の RMC 条件を同一 API で操作 |
| 固定形式 DAT | `rmc_pot_dat_fixed` | 固定形式 RMC_POT パラメータの読み書き                         |
| 自由形式 DAT | `rmc_pot_dat_free`  | 自由形式パラメータ・構造制約・potential 設定の読み書き        |
| FNC          | `rmc_pot_dat_fnc`   | FNC の作成・編集・検証                                        |
| topology     | `rmc_pot_dat_top`   | topology / ITP 形式データの作成・編集・検証                   |
| RMC log      | `rmc_pot_log`       | RMC ログ解析、結果の収集・バックアップ                        |
| history      | `rmc_pot_hst`       | `.hst` の解析と収束判定                                       |
| fit          | `rmc_pot_fit`       | `.fit` の読み取りと F(Q) / S(Q) の取得                        |
| PPCF         | `rmc_pot_ppcf`      | 部分二体分布関数の読み取り                                    |

CFG / POSCAR 変換などの構造変換・補助機能は `rmc_util.util` に含まれます。

## ドキュメント

- [ドキュメントホーム](https://github.com/ohara-lab-su/rmc_util/blob/main/docs/index.md)
- [RMC 法と RMC_POT](https://github.com/ohara-lab-su/rmc_util/blob/main/docs/guide/overview.md)
- [入力ファイル](https://github.com/ohara-lab-su/rmc_util/blob/main/docs/guide/input.md)
- [構造制約](https://github.com/ohara-lab-su/rmc_util/blob/main/docs/guide/constraints.md)
- [出力と解析](https://github.com/ohara-lab-su/rmc_util/blob/main/docs/guide/output.md)
- [ファイル形式の詳説](https://github.com/ohara-lab-su/rmc_util/blob/main/docs/reference/index.md)
- [API リファレンス](https://github.com/ohara-lab-su/rmc_util/blob/main/docs/api/index.md)

ドキュメントをローカルで HTML 化する場合は次を実行します。

```bash
docs/build.sh
```

HTML は `docs/_build/html/` に出力されます。

## ソースコード

ソースコードと開発履歴は [GitHub](https://github.com/ohara-lab-su/rmc_util) で公開しています。

## 参考文献

Orsolya Gereben, *RMC_POT user guide for version 2023.1* (2023).

### RMCの実行

`rmc_util install` で同梱ファイルを展開し、`config.yml` と `rmc_init.py` を計算に合わせて編集した後、同じ作業ディレクトリで実行します。

```bash
rmc_util install
python rmc.py
```

`rmc.py` は `rmc_util.runners.run_rmc` を実行するだけで、実行処理を複製しません。runner が `__main__` として実行可能であることが前提です。

`run_rmc()` は `config` を必須引数として受け取り、`rmc_dat` などの実行に必要なオブジェクトを呼び出し側から受け取ります。
`scripts/rmc.py` で `Config("config.yml")`、`RmcPotLog`、`RmcPotDat` を生成し、`rmc_init.py` による条件設定後に
`run_rmc(config=..., rmc_log=..., rmc_dat=..., rmc_pot=None, auto_converge=False, postprocess=True, msg=None, logger=...)`
を呼び出します。runner 側に旧単独スクリプトの `if __name__ == "__main__":` は残しません。

本ソフトウェアが研究の参考になったり、研究成果に役立ったりした場合には、論文等の謝辞（Acknowledgments）に「島根大学 Ohara Lab」の名前を記載していただけると幸いです。
