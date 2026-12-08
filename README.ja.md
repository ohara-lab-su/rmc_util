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

SHIK の配布例は `energy_scale=1.0` と `cutoff=shik.cutoff`（10 Å）を明示します。新規計算は `prefer_existing=False`、保存済みの DAT と表を使う継続は `True` です。Linux 版 v2023.1 の旧 kJ/原子ペア表のしきい値、Thomas の結合入力・重み、外部表で表現できる範囲は[ポテンシャルの選択と設定例](docs/ja/potentials.md)を参照してください。

そのため、RMC の実行ごとに `.dat` を手作業で書き換えるのではなく、上位スクリプトから計算条件を組み立てたり変更したりできます。

### FNC と topology

`RmcPotDatFnc` は、FNC データの作成、読み込み、編集、検証、書き出しを扱います。constraint type ごとの距離範囲、各原子のneighbour、原子ペアなどを
Python から操作できます。

`RmcPotDatTop` は、RMC_POT の topology を Python から構築・編集するための機能を提供します。molecule、atom、bond、angle、dihedral、exclusion、virtual
site などを扱い、topology の検証も行えます。

### 計算結果と解析

RMC_POT の実行部分とは独立して、出力ファイルの読み取りにも利用できます。

- `RmcPotLog`：RMC_POT のログを読み取り、generated / tried / accepted、χ²、Rw、RMC block / loop などを取得します。計算結果の収集・バックアップも扱います。
- `RmcPotHst`：`.hst` の履歴を読み取り、acceptance や χ² の履歴取得、収束判定を行います。
- `RmcPotFit`：`.fit` を読み取り、計算・実験 F (Q)、background、および対応する S (Q) を取得します。
- `RmcPotPpcf`：`.ppcf` を読み取り、部分二体分布関数 `g_ij(r)` を取得します。

## 基本例：RMC_POT `.dat` の設定

`RmcPotDat` は必要になるまで初期化を遅延できますが、明示的に `init()` することもできます。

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
rmc_dat.set_density(0.0665715652, auto_write=False)
rmc_dat.set_cutoffs([1.9, 1.1, 1.9], auto_write=False)
rmc_dat.set_maximum_moves([0.01, 0.01], auto_write=False)
rmc_dat.set_r_spacing(0.025, auto_write=False)
rmc_dat.write()
```

この例は `sample.dat` を新規生成します。作成済みのファイルを開く場合は、新しい編集オブジェクトで `rmc_dat.init()` を呼びます。既存ファイルの形式と値を引き継ぎ、Config は新規生成時の初期値として使います。既存形式と食い違う形式を `init()` に明示するとエラーになります。

### DAT を直接編集する

固定形式の物理行は、以下では配布版の X 線1件の入力を基準にします。実験データや拘束の件数を変更すると後続の行が移動します。自由形式では先頭に `#003` を置き、下表のセクションに値を書きます。

| 設定 | 固定 DAT | 自由 DAT | Python |
| --- | --- | --- | --- |
| 数密度 | 2行目 | `[ GENERAL ] NDENS` | `set_density()` |
| cutoff・最大移動幅 | 3・4行目 | `CUT-OFF`・`MAX-MOVES` | `set_cutoffs()`・`set_maximum_moves()` |
| 動径ビン幅・実行と保存の時間 | 5・9行目 | `R-SPACING`・`RUN-TIME`・`SAVE-TIME` | `set_r_spacing()`・`set_time_and_save()` |
| 実験データ | 10行目に件数 `0 0 1 0`、11行目以降にファイル・範囲・重み等 | `[ EXP ]` の `TYPE = XRD`、`DATAFILE`、`POINT-RANGE`、`SIGMA` 等 | `set_exp_filename()`・`set_exp_range()`・`set_sigma_factor()` |
| 距離 FNC・トポロジー | FNC スイッチ3・4 | `FNC-TYPE = MOVE_IN`・`[ BPOT ]` | `set_fnc_switch(3)`・`set_fnc_switch(4)` |

たとえば X 線1件のファイル名と使用点範囲を設定する場合、固定 DAT の10〜12行目は次のように書きます。その後ろには同じ実験データの補正と重みの行が続きます。

```text
0 0 1 0
sample.xsq
1 588
```

自由 DAT では同じデータを `[ EXP ]` に指定します。

```text
[ EXP ]
TYPE = XRD
DATAFILE = sample.xsq
POINT-RANGE = 1 588
SIGMA = 0.05
```

Python で既存の XRD 1件を編集する場合は `rmc_dat.init()` で開き、`set_exp_filename("sample.xsq")`、`set_exp_range(1, 588)`、`set_sigma_factor(0.05)` を呼びます。

実験データ、FNC、トポロジー、構造拘束、ポテンシャルの書き方と対応する Python API は [DAT 編集のガイド](docs/ja/tutorial/input_editing.md) を参照してください。

### 非周期の球状試料

RMC_POT v2023.1 の Linux ソースで `make NOPER=0` を実行し、`rmcp_nop.exe sample` を使います。CFG の総原子数 `N` と球半径 `R` から、数密度を `N/(4πR³/3)` とします。固定形式では非周期でも2行目の密度が必須で、半径行はスレッド数の直後です。自由形式では `NDENS` と `[ NOPER ] SAMPLE-RADIUS` を揃えます。指定密度と半径が食い違うと本体は半径を再計算します。

Python では原子系 `sample.cfg` を用意し、`set_sphere_radius(25.0, recentre=False)` で半径と球密度を一緒に書きます。密度だけを計算し直す場合は `set_density_from_sphere_radius(25.0)` です。配置・動径ビン・非周期で併用できない設定、および実験データ0件の制限は [非周期入力ガイド](docs/ja/guide/input.md#noper) に記載しています。

周期計算ではセルの体積を使います。非周期では試料を箱の中心に置き、v2023.1 では全箱長を `4R` に揃えます。球面で切られる殻体積が補正されるため、動径ヒストグラムの設定も変わります。たとえばシフト0、半径25 Å, ビン幅0.1 Å なら250ビンで、xmax は0.5です。初回のログでは非周期バナーと、有効な半径・箱寸法・ビン幅を確認します。FNC、結合・非結合ポテンシャル、AENET はこの計算ではオフにします。

## 例：自由形式の coordination / Qn constraint

自由形式では、構造制約を Python から直接設定できます。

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
