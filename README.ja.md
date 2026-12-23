# rmc_util

[![en](https://img.shields.io/badge/lang-en-red.svg)](./README.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](./README.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.ja.html)

`rmc_util` は、**統合計算ツール RMC–DFT から RMC_POT の機能を分離した Python パッケージ**です。`rmc_dft` が RMC_POT と VASP を交互に実行する際に、RMC の入力作成、構造制約の設定、実行、結果解析、構造の受け渡しに使う CFG–POSCAR 変換を担います。同じ API とスクリプトを RMC_POT の単独計算にも使えます。

RMC–DFT 全体の目的は、実験データに合う原子構造を RMC で求め、DFT のエネルギー・力による構造緩和、機械学習ポテンシャル、古典分子動力学（MD）を組み合わせて、構造を評価・改善することです。現在の連成実装は RMC_POT と VASP の交互実行を中心としています。RMC 側では、古典ポテンシャルと学習済み AENET をそれぞれ設定できます。DFT 側の拡張、ポテンシャルの学習、古典 MD を連成に組み込む部分は今後の整備対象です。 [目的とパッケージ構成](docs/ja/guide/architecture.md#rmc-dft-design)

連成を制御する `rmc_dft` と、VASP の機能を分離した `vasp_util` も、それぞれ Python パッケージとして公開しています。 [rmc_dft（PyPI）](https://pypi.org/project/rmc-dft/) · [vasp_util（PyPI）](https://pypi.org/project/vasp-util/) · [尾原研究室のソフトウェア](https://ohara-lab-su.github.io/index.ja.html)

**初期構造の作成には、
同じく公開している
[`packmol_util`](https://github.com/ohara-lab-su/packmol_util)
も利用できます。**
組成・密度・原子数からの非晶質構造生成に加え、
RMC_POT 用 FNC ファイルの生成に対応しています。
両パッケージは独立して利用できます。

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

**v0.2.12** PuReMD の電荷モデルを自由形式 DAT と Python で指定できます。
[PuReMD・LAMMPS の設定例](#組み込みの-reaxff-を選ぶ) · [変更履歴](CHANGELOG.ja.md#v0212-2026-12-24)

**v0.2.8** `RmcPotDat.set_last_gen()` で固定・自由形式の候補生成回数を
指定できます。[変更履歴](CHANGELOG.ja.md#v028)

**v0.2.7（バグフィックス）** 計算名を省略した作図で、`aaa` の出力がなく
`config.yml` が空でも、対応する DAT と出力を照合します。
[変更履歴](CHANGELOG.ja.md#v027)

**v0.2.6（バグフィックス）** `plot_fit.py` の通常起動で計算 S(Q) と
規格化実験 S(Q) を重ねて比較できるように戻しました。[変更履歴](CHANGELOG.ja.md#v026)

**v0.2.5** `rmc_util install list` で配布ファイルの配置コマンドを確認でき、
`plot_fit.py` でデータセットと列を選択できます。[変更履歴](CHANGELOG.ja.md#v025)

**v0.2.4** PuReMD の QEq 警告を受けたときの動作を、対応する RMC_POT で選べます。
[PuReMD の設定](docs/ja/puremd.md) · [変更履歴](CHANGELOG.ja.md#v024)

**v0.2.1** `rmc_util` に xreac 0.10.0 を使う周期系の ReaxFF 評価器と常駐 worker を追加しました。試行中に全系エネルギーを評価できるよう、RMC_POT++ v2023.1 の C++ ソースを変更し、`rmc_util` 対応版を作成しました。 [xreac の選定・実装・再現手順](README_xreac.ja.md) · [CHANGELOG](CHANGELOG.ja.md#v021)

**v0.2.0** では、分離後に残っていた実行と構造受け渡しを整理し、RMC 単独の実行・退避と RMC-DFT での連携を整備しました。 [変更履歴](CHANGELOG.ja.md#v020)

**v0.1.28** では、固定・自由 DAT の即時保存と一括保存を揃えました。 [変更履歴](CHANGELOG.ja.md#v0128)

**v0.1.27** では、CIF→POSCAR 変換の既定の元素順を CIF の原子サイトでの初出順に変更しました。従来の英字順を再現するには `--sort` を指定します。 [変更履歴](CHANGELOG.ja.md#v0127)

## インストール

Python 3.10 以上では、PyPI で公開されているパッケージを次のコマンドでインストールできます。

```bash
pip install rmc-util
```

PyPI 上のプロジェクト名は `rmc-util`、Python から利用するときのパッケージ名は `rmc_util` です。

```python
from rmc_util import RmcPot, RmcPotDat, RmcPotHst
```

ソースからの導入と Python 3.6 でのテンプレート配置については
[セットアップガイド](https://ohara-lab-su.github.io/rmc_util/ja/guide/installation.html)
を参照してください。

通常配布の 0.2.1 から、`share/rmc_util/` に日英の README・CHANGELOG・Pages 原稿、[常駐 worker の試験例](example/test_reaxff_worker.py)、[RMC_POT v2023.1 の対応版を作る差分](reproduction/xreac/rmc_pot-2023.1.patch) と SHA-256 を収録しています。[xreac 手順書の第2節](README_xreac.ja.md) に、インストール先の確認、復元とビルドの手順があります。RMC_POT の原版、xreac 0.10.0 と係数は別途必要です。

<a id="python36-setup"></a>

[Python 3.6 でのテンプレート配置](https://ohara-lab-su.github.io/rmc_util/ja/guide/installation.html#python36-setup)

<a id="rmc-pot-build-options"></a>

## RMC_POT のコンパイルオプション

Linux 用 RMC_POT v2023.1 の配布ソースを展開し、`Source/` で目的のコマンドを一つ実行します。以下は各オプションを単独で指定した場合の名前です。配布 Makefile では `=0` を付けて指定すると機能が有効になります。同じ `Source/` でビルド条件を切り替える場合は、ビルド前に `make clean` を実行します。

| 用途 | ビルドコマンド | 生成ファイル | 起動時の確認 |
| --- | --- | --- | --- |
| 非周期の球状試料 | `make NOPER=0` | `rmcp_nop.exe` | `_NO_PERIODIC option is ON` |
| Qn / SNC（第二近接配位数拘束） | `make AGC=0` | `rmcp_agc.exe` | `_ADVANCED_GEOM_CONST option is ON` |
| 学習済み AENET | `make AENET=0` | `rmcp_ann.exe` | `AENET option is ON` |

AENET の配布 Makefile は `libaenet.a`、`liblbfgsb.a`、Fortran ランタイム、BLAS をリンクします。ライブラリが別の場所にある場合は `LIB_AENET` を環境に合わせて設定します。v2023.1 の AENET ビルドでは `[ AENET ]` が必須です。ポテンシャルなし、SHIK、Thomas を選ぶ場合は AENET を組み込んでいない実行ファイルを選びます。

**配布ランチャーで実行する場合**は、作業ディレクトリの `config.yml` で、計算に合う行を一つ使います。`/path/to/Source/` は実際のビルド先に置き換えます。

```yaml
rmc_bin: "/path/to/Source/rmcp_nop.exe"  # 非周期
# rmc_bin: "/path/to/Source/rmcp_agc.exe"  # Qn / SNC
```

**RMC_POT を直接実行する場合**は、`sample.cfg` と `sample.dat` を置いた計算ディレクトリから、対象の実行ファイルに拡張子なしの基底名 `sample` を渡します。

```bash
/path/to/Source/rmcp_nop.exe sample  # 非周期
# /path/to/Source/rmcp_agc.exe sample  # Qn / SNC
```

非周期では固定・自由 DAT のどちらも使えます。Qn / SNC には自由 DAT の `[ SNC ]` が必要です。入力例はこの README の各節にあります。 [ビルドの詳細](docs/ja/guide/installation.md#rmc-pot-build-options)

## 起動スクリプトと設定ファイルの配置

指定なしの `rmc_util install`、`rmc_util install all`、`rmc_util install script` はいずれも、`rmc.py`、`rmc_init.py`、`config.yml`、4本の作図スクリプト、3本の構造変換スクリプトをカレントディレクトリに配置します。

```bash
rmc_util install
rmc_util install list
rmc_util install plot_fit.py
rmc_util install cif2poscar
rmc_util install config
```

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

`rmc_util install list` はファイルごとの配置コマンドと用途を表示します。
従来の `rmc_util list` でも同じ一覧を表示します。
個別指定では `.py` と `.yml` を省略できます。たとえば `plot_fit` と `plot_fit.py`、`config` と `config.yml` はそれぞれ同じファイルを指定します。

POSIX 環境では、配置した `.py` に実行権限を付けます。既存の同名ファイルは上書きせず、スキップします。明示的に上書きする場合は次を実行します。

```bash
rmc_util install --force
```

配置した `config.yml` で実行ファイルと実験データを指定し、`rmc_init.py` で計算条件を編集します。パッケージを更新しても、配置済みのファイルは自動更新されません。準備ができたら、同じ作業ディレクトリで `python rmc.py` を実行します。

## 構造ファイルの変換

RMC 単独で使う原子系 CFG の読み込みは `rmc_util` が担当します。CFG→VASP の変換は `rmc_util.util.cfg2poscar` にあり、分離前と同じ関数で CFG 読み取り、半格子と中心基準座標の換算、VASP 形式への出力を行います。逆方向の POSCAR→CFG には `rmc_dft` が必要です。POSCAR または CONTCAR の Direct・Cartesian の判定と分率座標への変換は `vasp_util.VaspPoscar` が担当します。RMC_POT の単独計算と RMC の結果退避は `rmc_util` で利用できます。RMC-DFT では統合側が退避先の番号と次段階の構造を管理します。

配布スクリプトは CFG→VASP で `rmc_util.util.cfg2poscar`、POSCAR→CFG で `rmc_dft.util.poscar2cfg` を呼び出します。

```bash
python cif2poscar.py sample.cif aaa Ni,Fe,O  # sample.cif → aaa.vasp
python poscar2cfg.py aaa.vasp aaa          # aaa.vasp → aaa.cfg
python cfg2poscar.py aaa Ni,Fe,O           # aaa.cfg → aaa.vasp と POSCAR
```

`cif2poscar.py` は、元素順を省略すると CIF の原子サイトで各元素が最初に現れる順に座標をまとめます。従来の英字順で出力するには `python cif2poscar.py --sort sample.cif aaa` とします。VASP の POTCAR や RMC の CFG 型順に合わせる場合は、上の例のように元素順を指定できます。CIF の占有率が 1 でないサイト、または同じ位置に複数のサイトがあれば変換は停止します。変換時は占有率の記載状況と元素別原子数を表示します。CFG から変換するときは、名前付き `.vasp` を生成し、その内容で `POSCAR` を更新します。 [各コマンドの引数](docs/ja/guide/installation.md#structure-conversion)

## 実行処理と計算条件の分離

RMC の実行系は、**パッケージで管理する実行処理**と、**計算ごとに編集するパラメーター**から構成されます。実行処理はパッケージ内に置き、作業ディレクトリには起動用スクリプトと計算条件を配置します。

- `src/rmc_util/runners/run_rmc.py`：パッケージ側で保守する RMC 実行処理。各作業ディレクトリにはコピーしません。
- `scripts/rmc.py`：設定とログを準備して `run_rmc_init()` を実行し、`config`、`rmc_log`、`rmc_dat` を runner に渡す起動スクリプト。
- `scripts/rmc_init.py`：計算条件を編集するための初期化・パラメータースクリプト。`rmc.py` が、このファイルで設定した条件をパッケージ側の runner に渡します。
- `scripts/config.yml`：`rmc.py` が起動時に読み込む設定の雛形です。
- `src/rmc_util/install.py`：同梱ファイルを作業ディレクトリに展開します。
- `find_next_log_index.py` の `next_log_dir_name()`：既存のログディレクトリを毎回検索して次の名前を決めます。番号は **0
  始まり**で、中央管理のカウンターは持ちません。計算条件・実行スクリプトと計算結果を対応付けて保存するための命名規則です。

リポジトリ直下の `scripts/` は配布する編集用ファイルの置き場所であり、Python パッケージ内の `runners/` とは役割が異なります。
runner の修正はパッケージの更新によって反映されます。

単独計算の `rmc.py` は `rmc_util.runners.run_rmc` を使います。自動退避先は `logN_rmc` の履歴で採番します。RMC-DFT では `rmc_dft` の runner が共通採番と構造の受け渡しを管理します。どちらも計算本体は `RmcPot.run()` で起動します。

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

標準機能を使う場合は Python が RMC_POT の入力を準備し、試行中のエネルギー評価は RMC_POT が行います。配布版 `rmc_init.py` の設定例から、目的に合う入力を選べます。

SHIK は骨格の結合相手を固定しない距離依存の二体表です。Thomas は既知の骨格を TOP の調和結合・角度で保ち、RMC_POT 標準の LJ＋Coulomb を使います。配布 Thomas 例は Urey–Bradley 項を省いた近似です。 `ThomasPotential.make_bonds_from_cfg()` で結合表だけを作って確認でき、候補範囲内で完成できないときは不足した原子番号を確認できます。 [SHIK 原論文](https://doi.org/10.1063/1.5079663) · [Thomas 原論文](https://doi.org/10.1016/j.micromeso.2020.110119) · [AENET 原論文](https://doi.org/10.1016/j.commatsci.2015.11.047)

xreac では単一配置を Python で評価できます。試行ごとの評価には、`rmc_util` の常駐 worker を呼ぶ xreac 対応版の RMC_POT を使います。 [xreac の選定・実装・再現手順](README_xreac.ja.md)

`ReaxffPotential` では公式 xreac v0.10.0 と係数ファイルを使い、原子系 CFG または周期座標から全系エネルギーと部分電荷を求めます。無効な結合次数項を指数計算前に除外し、力の計算を省きます。対応版は距離検査を通った試行の全座標を worker に渡し、最終受理後にだけ基準エネルギーを更新します。 [ReaxFF の使い方](docs/ja/potentials.md#reaxff-standalone)

`v2023.1_xreac_server/Source` で `make AGC=0` を実行して対応版をビルドします。`rmc_bin` に `rmcp_xreac_agc.exe` の絶対パスを指定し、`RMC_XREAC_FFIELD` と `RMC_XREAC_SIGMA` を設定します。実行ファイルが `python -X utf8 -m rmc_util.runners.reaxff_worker` を自動起動します。 [常駐プロセスの通信形式](docs/ja/potentials.md#reaxff-worker)

### 組み込みの ReaxFF を選ぶ

PuReMD 版と LAMMPS 版は別の実行ファイルです。どちらも中性の周期立方セル、
固定された原子数・原子型、交換移動なしの計算で使います。
`CHEMICAL-SYMBOLS` は CFG の型順にします。力場の相対パスは計算フォルダー
が基準で、重み σ の二乗の単位は kcal/mol です。
Python で入力を生成する場合は両版とも先に
`rmc_dat.init(use_free_format=True, prefer_existing=False)` と
`rmc_dat.set_element_info(config.element_info)` を呼びます。試料の実験・拘束、
距離・終了条件を指定して DAT を保存し、`python rmc.py` で起動します。
1回の計算では評価器を一つ選びます。

#### PuReMD による ReaxFF

`config.yml` の `rmc_bin` に `rmcp_puremd_agc.exe` の絶対パスを指定します。
以下は `#003` 自由形式 DAT の `[GENERAL]` の抜粋です。

```text
PUREMD-REAXFF = 1
PUREMD-REAXFF-FILE = ffield
PUREMD-REAXFF-SIGMA = 0.10
PUREMD-REAXFF-TOTAL-CHARGE = 0
PUREMD-REAXFF-CHARGE-MODEL = QEQ
PUREMD-REAXFF-QEQ-FAILURE = STOP
PUREMD-REAXFF-DEBUG = 1
```

Python で生成する場合は `rmc_init.py` の `run_rmc_init()` に次を入れます。

```python
rmc_dat.set_puremd_potential(force_field="ffield", sigma=0.10, total_charge=0.0)
rmc_dat.set_puremd_charge_model("QEQ")
rmc_dat.set_puremd_qeq_failure("STOP")
rmc_dat.set_puremd_debug(True)
```

電荷モデルは `QEQ`（既定）、`EE`、`ACKS2` から力場に合わせて選びます。
この指定は `rmc-util` 0.2.12 と [RMC_POT PuReMD 版 v0.1.1](https://github.com/ohara-lab-su/rmcpot_relaxFF/releases/tag/v0.1.1)
以降で使えます。反復上限警告時は `STOP`、`RETRY`（一度再評価）、
`CONTINUE` を選べます。上記の評価器専用診断キーで
`PUREMD_TRIAL` を出します。既存の API が書く `USE-PUREMD` や
`PUREMD-FILE` などは対応する RMC_POT の入力別名です。

#### LAMMPS による ReaxFF

`rmc_bin` には `rmcp_lammps_agc.exe` の絶対パスを指定します。
自由形式 DAT の `[GENERAL]` に次を設定します。

```text
LAMMPS-REAXFF = 1
LAMMPS-REAXFF-FILE = ffield
LAMMPS-REAXFF-SIGMA = 0.10
LAMMPS-REAXFF-DEBUG = 1
```

Python の対応する指定は以下です（`rmc-util` 0.2.11 以降）。

```python
rmc_dat.set_lammps_potential(force_field="ffield", sigma=0.10)
rmc_dat.set_lammps_debug(True)
```

RMC_POT の LAMMPS 版は総電荷 0 e と `qeq/reaxff` を使います。
反復上限到達を排除できなければ停止します。
診断行は `LAMMPS_TRIAL` です。

[古典ポテンシャルの設定ガイド](docs/ja/potentials.md#reaxff-の設定) · [PuReMD の実装と原版からの復元](docs/ja/puremd.md)

### 二体表と学習済みポテンシャル

SHIK は固定・自由形式のどちらでも `set_pair_potential()` を使います。固定形式は番号 `10` と表の参照レコードを出力します。以下のタグ形式の記述は自由形式に対応します。周期系で、用途に合わせて次の設定を選びます。

| 配布例 | DAT を直接編集 | Python で設定 |
| --- | --- | --- |
| 学習済み AENET | `[ AENET ]` に `IND_ANN-FILE_TYPE-NAME = 1 Si.nn Si` を型ごとに置く。`SIGMA = 1.0`、`AENET-STEP = 1`、`WRITE-ATOMIC-ENERGY = 1` は配布例の重み・再評価間隔・原子別エネルギー出力。`CUTOFF-AENET` の省略時はモデルの値を使う。 | `set_aenet_potential(potentials=[(1, "Si.nn", "Si"), (2, "O.nn", "O")], sigma=1.0, aenet_step=1, write_atomic_energy=True)`。モデルの型順を CFG と揃え、AENET 対応の本体を使う。 [DAT と Python の例](docs/ja/tutorial/constraints.md#aenet-dat) |
| SHIK の外部二体表 | `[ NBPOT ]` に `NB-TYPE = TABULATED`、`CUTOFF-TAB = 10`、ペア番号・重み・表ファイル名を `IND_SIGMA_FILE` の順で各ペアに指定する。`FNC-TYPE = NONE` を使う。 | `ShikPotential(元素別原子数).make_potential()` で距離–eV 表を生成し、`set_pair_potential(tables=..., cutoff=10.0, energy_scale=1.0, sigma=...)` で登録する。既存表には `partials=`。 [SHIK の手順](docs/ja/potentials.md#shik-zeolite) |
| Thomas の TOP＋LJ | `[ GENERAL ] FNC-TYPE = NONE` と `[ BPOT ]` で同名 `.top` を使う。`[ NBPOT ]` に `NB-TYPE = LJ`、`NGR-TYPES`、`CUTOFF-VDW_COUL`、`LJ-SIG-AMEAN`、`LJ-EPS-GMEAN` と重みを設定する。 | `ThomasPotential.from_cfg()` または `from_file()` → `make_potential()` → `topology.write()`。DAT には `set_fnc_switch(4)` と `set_lj_potential(**lj_settings)`。 [Thomas の手順](docs/ja/potentials.md#thomas-zeolite) |

SHIK は固定・自由形式で配布例の設定を使えます。Thomas の配布例は自由形式を選びます。AENET とは併用しません。SHIK の表の単位と重み、Thomas の TOP 型順と結合の除外は、採用したモデルで揃えます。

SHIK の配布例は `energy_scale=1.0` と `cutoff=shik.cutoff`（10 Å）を明示します。新規計算は `prefer_existing=False`、保存済みの DAT と表を使う継続は `True` です。Linux 版 v2023.1 の旧 kJ/原子ペア表のしきい値、Thomas の結合入力・重み、外部表で表現できる範囲は[ポテンシャルの選択と設定例](docs/ja/potentials.md)を参照してください。

そのため、RMC の実行ごとに `.dat` を手作業で書き換えるのではなく、上位スクリプトから計算条件を組み立てたり変更したりできます。

**配布版の古典ポテンシャル例。** `prefer_existing=False` で新規 DAT を用意します。SHIK は固定・自由形式、Thomas の配布例は自由形式を選びます。型順は CFG に合わせ、固定形式の SHIK では `config.element_info`、自由形式では `set_element_info()` または `config.element_info` を使います。Thomas では `config.element_info` も同じ順に揃えます。SHIK の元素別原子数は実際の CFG に合わせます。

```python
from rmc_util.potential_shik import ShikPotential

shik = ShikPotential({"Si": 488, "Al": 12, "O": 1000, "Na": 12})
rmc_dat.set_pair_potential(
    tables=shik.make_potential(),
    cutoff=shik.cutoff,
    energy_scale=1.0,
    sigma=0.237009665774,
)
```

SHIK を手書きする場合は、各表の1行目に点数、2行目にコメント、3行目以降に距離 [Å] とエネルギー [eV] を等間隔の点で書きます。`IND_SIGMA_FILE = 1 0.237009665774 Si-Si.tabpot` はペア1の例です。4型では `11, 12, 13, 14, 22, 23, 24, 33, 34, 44` の順に全10ペアを指定します。

Thomas のコメント例を有効にするときは、`config.yml` に選んだ `thomas_potential_sigma` を記入します。以下は CFG から結合候補を選び、同じ基底名の新規 TOP を保存する例です。検証済みの結合表を使う場合は `ThomasPotential.from_file("thomas_network.json")` に置き換えます。JSON の `elements` は CFG の原子番号順の元素、`bonds` は1始まりの原子番号ペアの配列です。

```python
from rmc_util.potential_thomas import ThomasPotential
from rmc_util.util.zeolite import ZeoliteCutoffs

thomas = ThomasPotential.from_cfg(
    f"{config.cfg_name}.cfg",
    config.element_info,
    cutoffs=ZeoliteCutoffs(si_o=(1.40, 1.90), al_o=(1.55, 2.10)),
)
topology, lj_settings = thomas.make_potential(
    config.cfg_name,
    cutoff=12.0,
    exclusions=2,
    sigma=config.thomas_potential_sigma,
)
topology.write()
rmc_dat.set_fnc_switch(4)
rmc_dat.set_lj_potential(**lj_settings)
```

手書きでは同じ CFG に対応する TOP に結合・角度・電荷・除外段数を記入します。自由 DAT の `[ BPOT ]` で TOP を有効にし、下の LJ 例を使う場合は TOP に現れる力場型の順序を `Si, Al, O_Si, O_Al, Na` に揃えます。元素型4種とは別に酸素を2つの力場型に分けます。`SIGMA-OVERALLPOT = 1.0` は手書き例の値で、実際には選んだ重みに置き換えます。

```text
[ BPOT ]

[ NBPOT ]
NB-TYPE = LJ
NGR-TYPES = 5
CUTOFF-VDW_COUL = 12 12
LJ-SIG-AMEAN = 3.92 3.92 3.15 3.15 2.43
LJ-EPS-GMEAN = 2.51 2.72 0.64 0.64 0.67
SIGMA-OVERALLPOT = 1.0
LJ-POW = 12
1-4-SCALE-VDW_COUL = 1 1
```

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
| FNC・TOP を使わない | FNC スイッチを `0` | `FNC-TYPE = NONE` とし、`[ BPOT ]` を外す | 新規テンプレートの既定。既存の距離 FNC や TOP の選択を外す場合は `set_fnc_switch(0)` |

自由形式で TOP（モード 4）から距離 FNC（モード 1～3）に戻すときは、先に `set_fnc_switch(False)` で `[ BPOT ]` を解除します。 `set_fnc_distance_ranges()` は、DAT 側の自動保存設定にかかわらず既存の `.fnc` に書き込みます。 [両形式でのオプションの扱い](docs/ja/guide/constraints.md#fnc-dat-api)

距離 FNC を手書きで修正する場合は、`sample.fnc` の `No. of possible rmin-rmax pairs:` の直後に型数、型順の下限 [Å]、型順の上限 [Å] を書きます。型1だけの例なら順に `1`、`1.20`、`1.80` です。TOP に切り替える場合は `sample.top` を用意し、平衡結合長はそのファイルで設定します。 [FNC・TOP の直接編集と設定例](docs/ja/tutorial/input_editing.md#fnc-top-settings)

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
)

rmc_dat.init(
    use_free_format=False,  # 固定形式。
    prefer_existing=False,
)

rmc_dat.set_comment("SiO2 sample")
rmc_dat.set_density(0.0665715652)
rmc_dat.set_cutoffs([2.40, 1.25, 2.10])
rmc_dat.set_maximum_moves([0.01, 0.01])
rmc_dat.set_r_spacing(0.025)
rmc_dat.set_time_and_save(15, 1)
rmc_dat.set_data_flags([0, 0, 1, 0])
rmc_dat.set_exp_filename("sample.xsq")
rmc_dat.set_exp_range(1, 588)
rmc_dat.set_xray_weights()
rmc_dat.set_scale_factor(1.0)  # 第2列の S(Q) から1を引く。
rmc_dat.set_sigma_factor(0.05)
rmc_dat.write()
```

この例では `auto_write=False` を指定し、最後の `write()` で `sample.dat` を作成します。既定の `auto_write=True` で即時保存に対応する setter を使う場合は、各変更をその場で保存して読み戻すため、最後の `write()` は不要です。個別の `auto_write=False` や自由形式の `add()` による編集は、最後に `write()` で反映します。作成済みのファイルを開く場合は、新しい編集オブジェクトで `rmc_dat.init()` を呼びます。既存ファイルの形式と値を引き継ぎ、Config は新規生成時の初期値として使います。既存形式と食い違う形式を `init()` に明示するとエラーになります。

自由形式が必要な機能を使う場合は `use_free_format=True` に変更し、`set_element_info()` で CFG の型順を指定します。`prefer_existing=False` で既存 DAT があれば `.dat.bak_init` に退避します。`rmc_dat.is_free_format` で編集対象の形式を確認できます。`CONTINUE_NUMBERED_INIT` は RMC–DFT が次回も番号付き init を使うかを指定する Python 側の設定です。

既存の `EXP`・`COORD` は番号ごとに編集でき、独立した項目の順序は入れ替えられます。新しい実験を使う場合は対象の `EXP` を用意し、外部重みを検証・登録する前に実験ファイルを指定します。同じ X 線セットの係数モードは後の指定が有効です。AENET から LJ に切り替える場合は先に AENET を解除します。 [DAT の保存と設定順](docs/ja/api/rmc_pot_dat.md#dat-save-order)

### DAT を直接編集する

固定形式の物理行は、以下では配布版の X 線1件の入力を基準にします。実験データや拘束の件数を変更すると後続の行が移動します。自由形式では先頭に `#003` を置き、下表のセクションに値を書きます。

配布版 `rmc_init.py` のコメント例は、条件ごとに有効な呼び出しを選んで使います。FeSiB、Li₃PO₄、SiO₂、ゼオライト、LiSPC を切り替える場合は、表題、数密度、cutoff のペア順、移動幅の型順、実験ファイルと使用点範囲を一組として置き換えます。試行条件の異なる同じ setter を複数有効にすると、後の呼び出しがその値を書き換えます。自由形式では元素記号も CFG 型順に設定します。

| 選ぶ例 | `rmc_init.py` で変更する箇所 |
| --- | --- |
| 新規作成・既存 DAT の利用 | 新規は `init(use_free_format=..., prefer_existing=False)` を使います。既存を使う場合は先頭の `init()` と `return True` の例を有効にし、編集する setter はその間に置きます。`auto_write=False` の場合は `write()` もその間に置きます。 |
| X 線重み付きファイル | `set_exp_filename()` と `set_exp_range()` を組で指定し、右列の利用を `set_xray_weights()`、自由形式での計算を `set_calculated_xray_weights(True)` で選びます。減算定数と背景補正は X 線の表に従います。 |
| 非周期 | 周期用の `set_density()` と `set_r_spacing(0.025)` を外し、非周期の半径・ビン幅・シフト・xmax の例を有効にします。FNC・TOP・ポテンシャルを外します。 |
| 距離 FNC または TOP | `set_fnc_switch(3)` または `set_fnc_switch(4)` を選びます。距離範囲の変更例 `set_fnc_distance_ranges()` は距離 FNC を選んだ場合に使います。 |
| SHIK | 固定・自由形式で SHIK の設定を有効にします。 |
| AENET、Thomas、PuReMD | 自由形式で対象のブロックを一つ選びます。 |
| 角度・配位数・Qn / SNC | 自由形式で対象の呼び出しを選び、同じ制約種別の別設定には異なる `index` を使います。固定形式の角度・配位数は下の物理レコードを直接編集します。 |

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

#### 固定 DAT・自由 DAT・Python の対応

X 線1件で `Ni3Fe1_08W.xsq` の全 1,065 点を使う例です。第2列が `S(Q)` の通常ビルドでは、減算定数を `1.0` にします。すでに `S(Q)-1` なら `0.0` です。

| 操作 | 固定 DAT | 自由 DAT | Python の `RmcPotDat` |
| --- | --- | --- | --- |
| データと使用点を指定 | 件数行に `0 0 1 0`。X 線ブロックの冒頭に `Ni3Fe1_08W.xsq` と `1 1065` | `[ EXP ]` に `TYPE = XRD`、`DATAFILE = Ni3Fe1_08W.xsq`、`POINT-RANGE = 1 1065` | 準備済み X 線ブロックに `dat.set_exp_filename("Ni3Fe1_08W.xsq")` と `dat.set_exp_range(1, 1065)` |
| ファイルの右列を使う | 常に右列を読む | XRD の `READ-COEFFS = 1` | `dat.set_xray_weights()`。自由形式で計算値から戻すには `dat.set_calculated_xray_weights(False)` も使える |
| RMC_POT が係数を計算する | 固定形式では右列を使う | XRD の `READ-COEFFS = 0`、`[ GENERAL ]` に CFG 型順で `CHEMICAL-SYMBOLS = Ni Fe` | 自由形式で `dat.set_element_info(["Ni", "Fe"])` と `dat.set_calculated_xray_weights(True)`。先にファイル係数を選んでいても切り替わる |
| 減算定数・残差の重みを設定 | X 線ブロックの3行目に `1.0`、4行目に `0.01`（σの例） | XRD に `CONST-SUBTRACT = 1.0` と `SIGMA = 0.01` | `dat.set_scale_factor(1.0)` と `dat.set_sigma_factor(0.01)` |
| 振幅の再規格化・背景補正を無効にする | X 線ブロックの5～8行目を `.false.` | XRD に `RENORM = 0` と `POLY-BACK-FLAGS = 0 0 0 0` | `dat.set_amplitude_scaling(False)`、`dat.set_constant_background(False)`、`dat.set_linear_background(False)`、`dat.set_quadratic_background(False)` |

標準の XRD 1件の固定 DAT では、上の4項目は物理15〜18行目に対応します。v0.1.23 でこの4項目の番号付き getter・setter を削除しました。 [旧名と新しい名前の対応](docs/ja/api/rmc_pot_dat.md#xray-fit-corrections)

自由形式で `READ-COEFFS` を省略したときの既定は、`#002` が右列、`#003` が RMC_POT による計算です。固定形式で計算への切替を呼ぶと警告が出ます。手編集で係数列を並べ替えるときは、実験ファイルを別名で保存し、その名前を DAT に指定します。 [固定・自由 DAT の全 X 線ブロックと Python の設定例](docs/ja/tutorial/input_editing.md#xray-dat)

### 非周期の球状試料

[コンパイルオプション](#rmc-pot-build-options)の非周期版を使います。非周期例では FNC、結合・非結合ポテンシャル、AENET を外します。配布版 `rmc_init.py` の AENET の呼び出しはコメントアウトしたままにします。起動後は有効半径、箱寸法、ビン幅を確認します。

#### 半径と数密度の計算例

原子数 `N = 5389`、ビン幅 `Δr = 0.1 Å`、シフト 0、中心合わせなしの例です。球の中心は原点です。表の最遠距離は、RMC_POT が箱長を有効半径の4倍に合わせた後、座標を拡大・縮小する前の値です。

| 例 | 入力と初期配置 | RMC_POT v2023.1 が採用する値と処理 |
| --- | --- | --- |
| A. 半径を省略 | 半径行または `SAMPLE-RADIUS` を省く | 固定・自由とも半径の指定が必要です。原子座標から外接球は求めません。 |
| B. 密度だけ省略 | 自由形式で半径 25 Å、CFG の全箱長 100 Å。 `NDENS` と `HALFBOX` を省く | CFG の全箱長の 1/4 から数密度を求めます。有効半径は 25 Å、数密度は 0.082337855 Å⁻³ です。 |
| C. 半径と密度が整合し、球内に収まる | 半径 25 Å、数密度 0.082337855 Å⁻³、最遠距離 24.997 Å | 半径・密度は入力どおりです。この最遠距離では座標の拡大・縮小も行いません。 |
| D. 指定密度と半径が不整合 | 半径 25 Å、数密度 0.09119 Å⁻³ | 指定密度を使い、有効半径は約 24.163367 Å になります。先にこの半径に合わせて箱長を変更し、その後に座標を検査します。 |
| E. 半径を指定しても球外に原子がある | 半径 25 Å、数密度 0.082337855 Å⁻³、最遠距離 28 Å | 半径・数密度・原子数を維持し、最遠距離が 24.995 Å になるよう全座標を一律に縮めます。 |
| F. 球内だが配置が小さい | 半径 25 Å、数密度 0.082337855 Å⁻³、最遠距離 20 Å | 半径・数密度・原子数を維持し、最遠距離が 24.995 Å になるよう全座標を一律に拡大します。 |

球の数密度は `N/(4πR³/3)`、指定密度から求める半径は `(3N/(4πρ))^(1/3)` です。例 E・F の目標距離は `R − Δr/20 = 24.995 Å` です。

#### 半径・数密度の固定 DAT・自由 DAT・Python の対応

次の表では、固定 DAT の「半径行」はスレッド数の直後、自由 DAT の `NDENS` と `HALFBOX` は `[ GENERAL ]` の項目です。既存の計算用 DAT を Python で編集するときは `dat.init()` で形式を読み込み、該当する setter を呼びます。`auto_write=False` の場合は最後に `dat.write()` で保存します。

| 計算例 | 固定 DAT | 自由 DAT | Python の `RmcPotDat` |
| --- | --- | --- | --- |
| A. 半径を省略 | 半径行を省いた入力は不可 | `SAMPLE-RADIUS` を省いた非周期入力は不可 | `set_sphere_radius()` に半径 [Å] を明示する |
| B. 密度を省略 | 物理2行目の数密度が必須。25 Å の例なら `0.082337855` | `SAMPLE-RADIUS = 25.0` を残し、`NDENS` と `HALFBOX` を両方削除する | CFG の箱長に基づく自動計算を使う場合、その自由 DAT を手編集して `dat.init()` で読み込む。`set_sphere_radius(25.0)` は密度も明示する |
| C・E・F. 半径と密度を揃える | 物理2行目に `0.082337855`、半径行に `25.0 0` | `NDENS = 0.082337855`、`[ NOPER ]` に `SAMPLE-RADIUS = 25.0` と `RECENTRE-SPHERE = 0` | `dat.set_sphere_radius(25.0, recentre=False)`。C・E・F の違いは CFG の座標 |
| D. 指定密度で有効半径が変わる | 物理2行目に `0.09119`、半径行に `25.0 0` | `NDENS = 0.09119`、`[ NOPER ]` に `SAMPLE-RADIUS = 25.0` | `dat.set_sphere_radius(25.0)` の後で `dat.set_density(0.09119)`。密度を後から指定した結果の確認例 |
| 密度欄だけを合わせ直す | 物理2行目を修正し、半径行を保持する | `NDENS` を修正し、`SAMPLE-RADIUS` を保持する | 半径がすでに 25 Å なら `dat.set_density_from_sphere_radius(25.0)` |

中心合わせは固定の半径行の第2値、自由の `RECENTRE-SPHERE` を 1 にするか、Python の `recentre=True` で有効にします。シフト0、半径25 Å、ビン幅0.1 Å なら250ビンで、xmax は0.5です。固定 DAT の標準 X 線1件例では物理5・24・25行目、自由 DAT では `R-SPACING = 0.1`、`BIN-SHIFT = 0`、`XMAX-FACTOR = 0.5` に対応し、Python では `set_r_spacing(0.1)`、`set_initial_bin_shift(0)`、`set_xmax_used(0.5)` を使います。CFG のセットアップや固定 DAT の実験データ0件・X線1件の物理行の詳細も Pages にあります。 [計算例](docs/ja/guide/input.md#noper-calculation) · [DAT と Python の設定例](docs/ja/guide/input.md#noper-dat-python)

## 例：自由形式の coordination / Qn constraint

自由形式では、構造制約を Python から直接設定できます。

固定形式の COS・COORD は付随行ごと手編集します。自由形式では距離窓を Å、割合を0〜1、Python の `index` を同名セクション内の0始まりで指定します。SNC では [コンパイルオプション](#rmc-pot-build-options)の Qn / SNC 用実行ファイルを使います。ゼオライトの例では Si と Al の両方を第二近接候補にでき、Al–O–Al を除く場合は Al 中心の候補から Al を外します。 [固定・自由の角度と配位数の実物](docs/ja/tutorial/input_editing.md#geometry-dat)・[SNC の DAT と Python](docs/ja/tutorial/constraints.md#snc-dat)

**固定形式を直接編集する場合。** 配布の X 線1件例で、XRD ブロック直後の COS・COORD・平均配位数の件数行を次の5行に置き換えます。順に COS の件数とビン幅、角度分布、COORD の件数と近接型数・サブ制約数、4配位のレコード、平均配位数の件数です。次行以降にポテンシャルや FNC のレコードが続きます。追加後に後続項目を直すときは、標準テンプレートの物理行番号ではなく配置後の実際の行を使います。固定形式に SNC は追加できません。

```text
1 0.05
1 1 2 2 1.40 1.40 1.90 1.90 109.47 0.12 0.01
1 1 1
1 2 1.40 1.90 4 1.0 0.01
0
```

**自由形式を直接編集する場合。** 同じ角度と第一近接配位数は `[ COS ]` と `[ COORD ]` で指定します。SNC を使う場合だけ `[ SNC ]` を追加します。

```text
[ COS ]
DISTRIB-TYPE = GAUSSIAN
CENT-TYPE = 1
NEIGH-TYPE_FROM_TO = 2 1.40 1.90
NEIGH-TYPE_FROM_TO = 2 1.40 1.90
DISTRIB-DEGREES = 109.47
DISTRIB-WIDTH = 0.12
DCOSTH = 0.05
SIGMA = 0.01

[ COORD ]
CENT-TYPE = 1
NEIGH-TYPE_FROM_TO = 2 1.40 1.90
COORDNUM_FRACT_SIGMA = 4 1.0 0.01

[ SNC ]
CTYPE_FTYPE_FROM_TO = 1 2 1.45 1.80
STYPE_FROM_TO = 1 1.45 1.80
COORDNUM_FRACT_SIGMA = 4 1.0 0.04
```

**Python で作る場合。** 以下は3つの制約を設定する例です。使う制約の呼び出しを選び、配布版の SiO₂ 用 Q5・Q4・Q3 の分布を使う場合は、最後の Q4 一件を `(配位数, 割合, σ) = (5, 0.002, 0.04), (4, 0.994, 0.04), (3, 0.004, 0.04)` の3件に置き換え、各 `index` を 0、1、2 とします。手書きでは `COORDNUM_FRACT_SIGMA` を変えた独立の `[ SNC ]` を3つ置きます。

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
    use_free_format=False,  # 新規作成時。既存 DAT は保存済みの形式に従う。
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

この例は、連成ワークフローからも利用できる RMC 側の操作を示しています。RMC–DFT の交互実行では、`rmc_dft` が RMC 後の構造を VASP 側へ渡し、VASP で緩和した構造を次の RMC 計算に戻します。 [目的とパッケージ構成](docs/ja/guide/architecture.md#rmc-dft-design)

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

- [ドキュメントホーム](docs/ja/index.md)
- [RMC 法と RMC_POT](docs/ja/guide/overview.md)
- [入力ファイル](docs/ja/guide/input.md)
- [構造制約](docs/ja/guide/constraints.md)
- [出力と解析](docs/ja/guide/output.md)
- [ファイル形式の詳説](docs/ja/reference/index.md)
- [API リファレンス](docs/ja/api/index.md)

ドキュメントをローカルで HTML 化する場合は次を実行します。

```bash
docs/build.sh
```

HTML は `docs/_build/html/` に出力されます。

## ソースコード

ソースコードと開発履歴は [GitHub](https://github.com/ohara-lab-su/rmc_util) で公開しています。

## 参考文献

Orsolya Gereben, *RMC_POT user guide for version 2023.1* (2023).

本ソフトウェアが研究の参考になったり、研究成果に役立ったりした場合には、論文等の謝辞（Acknowledgments）に「島根大学 Ohara Lab」の名前を記載していただけると幸いです。

## 単独計算と継続

`rmc.py` は起動ごとに `rmc_init.py` を呼び出します。継続時は既存の CFG を使い、DAT を再利用する場合は init で明示してください。単独計算の出力は作業ディレクトリに残ります。退避する場合は `RmcPot.postprocess(log_dir=...)` を呼ぶか、起動例の `postprocess=True` を有効にします。

単独で退避先を省略すると、runner は既存の `logN_rmc` だけを数えます。Ctrl+C 後は本体の停止を待ってから退避し、RMC–VASP 共通の採番や次回用 `POSCAR` の配置は `rmc_dft` が担当します。

[単独実行・継続ガイド](docs/ja/guide/workflow.md)
