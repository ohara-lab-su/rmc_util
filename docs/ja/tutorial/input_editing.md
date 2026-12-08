# RMC_POT 入力ファイルの編集

`RmcPotDat` は、固定形式と自由形式の `.dat` ファイルに共通の Python インターフェースを提供します。

## DAT を直接編集する

周期性のある SiO₂ を想定した X 線データ1件の例です。構造を `sample.cfg`、実験データを `sample.xsq`、以下の片方を `sample.dat` とし、同じディレクトリから `rmcp.exe sample` を実行します。CFG の型順は Si、O です。測定ファイルは点数とタイトルに続けて `Q, F(Q), c11, c12, c22` を含み、例では1〜588点を使います。密度・距離・点数は実際の試料に合わせます。

### 固定形式

物理10行目の `0 0 1 0` は GR、ND、XRD、EXAFS の件数です。続く8行が XRD の入力で、拘束件数はその後に並びます。以下は追加の固定形式レコードを要求しない標準ビルド用です。末尾のスレッド数までを書きます。

```text
SiO2 XRD
0.0665715652 ! Number density [atoms / Å^3]
2.40 1.25 2.10 ! Cutoffs Si-Si, Si-O, O-O [Å]
0.01 0.01 ! Maximum moves Si, O [Å]
0.025 ! Radial bin width [Å]
.false. ! MOVEOUT
0 ! Configurations to collect
5000 ! Progress interval [moves]
15 1 ! Run time and save interval [min]
0 0 1 0 ! GR, ND, XRD, EXAFS counts
sample.xsq
1 588 ! First and last data points
1.0 ! Constant to subtract
0.05 ! Sigma
.false. ! Amplitude renormalization
.true. ! Constant background
.false. ! Linear background
.false. ! Quadratic background
0 ! COS constraints
0 ! COORD constraints
0 ! AVCOORD constraints
0 ! Nonbonded potential off
0 ! FNC / topology off
0 ! Bin shift
1 ! xmax factor
1 ! Atoms per move
200 ! History buffer
10 ! History save multiplier
0 ! Custom move off
0 ! Histogram reload off
5 ! Maximum atoms per grid cell
0 0 ! Swap fraction and pair flag
4 ! Threads
```

### 自由形式

`[ GENERAL ]` は計算条件、`[ EXP ]` は実験データです。

```text
#003
[ GENERAL ]
TITLE = SiO2 XRD
CHEMICAL-SYMBOLS = Si O
NDENS = 0.0665715652
CUT-OFF = 2.40 1.25 2.10
MAX-MOVES = 0.01 0.01
R-SPACING = 0.025
MOVEOUT = 0
PRINT-STEP = 5000
RUN-TIME = 15
SAVE-TIME = 1
FNC-TYPE = NONE
BIN-SHIFT = 0
XMAX-FACTOR = 1
HST-BUFFSIZE = 200
HST-STEP-FACTOR = 10
RELOAD = 0
ATOMS-IN-GRIDCELL = 5
THREADS = 4

[ EXP ]
TYPE = XRD
DATAFILE = sample.xsq
POINT-RANGE = 1 588
CONST-SUBTRACT = 1.0
SIGMA = 0.05
READ-COEFFS = 1
RENORM = 0
POLY-BACK-FLAGS = 1 0 0 0
```

Python では `set_exp_filename("sample.xsq")`、`set_exp_range(1, 588)`、`set_sigma_factor(0.05)` で対応する項目を更新できます。固定形式の距離 FNC は FNC スイッチ3と `sample.fnc`、自由形式では `FNC-TYPE = MOVE_IN` を使います。Python は `set_fnc_switch(3)` です。トポロジーでは固定のスイッチ4、自由の `[ BPOT ]`、Python の `set_fnc_switch(4)` が対応します。 [入力仕様](../reference/rmcpot_input_explained.md)

自由形式の角度・配位・SNC 制約は `[ COS ]`、`[ COORD ]`、`[ SNC ]`、Python では `set_angle_constraint()`、`set_coord_constraint()`、`set_qn_constraint()` で指定します。古典ポテンシャルでは自由形式の `[ NBPOT ]` と `set_lj_potential()` または `set_pair_potential()` を使います。 [構造制約](constraints.md) · [ポテンシャル](../potentials.md)

## Python で新規 DAT を作る

```python
from rmc_util import RmcPotDat

dat = RmcPotDat(cfg_name="sample", auto_write=False)
dat.init(use_free_format=True, prefer_existing=False)
dat.set_comment("SiO2 XRD", auto_write=False)
dat.set_density(0.0665715652, auto_write=False)
dat.set_cutoffs([2.40, 1.25, 2.10], auto_write=False)
dat.set_maximum_moves([0.01, 0.01], auto_write=False)
dat.set_r_spacing(0.025, auto_write=False)
dat.set_time_and_save(15, 1, auto_write=False)
dat.set_exp_filename("sample.xsq")
dat.set_exp_range(1, 588)
dat.set_sigma_factor(0.05)
dat.set_element_info(["Si", "O"])
dat.write()
```

固定形式では `init(use_free_format=False, prefer_existing=False)` に変更し、元素記号の呼び出しを外します。この例は新規テンプレートが持つ XRD 1件を編集します。複数の自由形式データセットでは `set_data_flags()` を一括編集として使わず、対象の `[ EXP ]` を確認して編集します。固定形式で件数の構成を変える場合は、手編集で件数とレコードを揃えます。

## Python で既存 DAT を編集する

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(cfg_name="sample", auto_write=False)
rmc_dat.init()
rmc_dat.set_density(0.0665715652, auto_write=False)
rmc_dat.set_cutoffs([2.40, 1.25, 2.10], auto_write=False)
rmc_dat.set_maximum_moves([0.01, 0.01], auto_write=False)
rmc_dat.write()
```

既存入力は形式と値を保持し、明示した setter だけで編集します。既存 DAT と矛盾する形式を `init()` に指定するとエラーになります。新規の固定形式ファイルを作成する場合は `init(use_free_format=False, prefer_existing=False)` を使います。Config の値は新規作成時の初期値です。

形式別の処理は `rmc_pot_dat_fixed` と `rmc_pot_dat_free` に分かれていますが、通常の入力編集には共通の `RmcPotDat` インターフェースを使用します。FNC とトポロジーの設定には対応する補助モジュールを使用します。配位数や SNC 制約などの自由形式セクションは自由形式の機能を必要とし、固定形式のテキストレコードと互換ではありません。

原子種数の異なる設定例や構造制約の例は [計算条件](configure.md) と [構造制約](constraints.md) を参照してください。Python インターフェースは [API リファレンス](../api/rmc_pot_dat.md)、ファイル仕様は [RMC_POT 入力形式](../reference/rmcpot_input_explained.md) に記載しています。

球状非周期試料の固定・自由 DAT の直接編集と Python 設定は、{ref}`非周期入力ガイド <noper>` を参照してください。

## 角度分布と配位数を追加する

上の SiO₂ 例で、型1の Si に型2の O が4配位する設定例です。近接距離の範囲は Å、配位の割合は0〜1です。角度は度で指定し、ガウス幅は `cos θ` 空間の値です。

**固定形式**。XRD ブロックに続く COS・COORD・平均配位数の3つの件数行を次の5行に置き換えます。この例では、その直後に potential スイッチ以降を続けます。

```text
1 0.05 ! COS 件数と cos θ のビン幅
1 1 2 2 1.40 1.40 1.90 1.90 109.47 0.12 0.01 ! Gaussian O-Si-O
1 1 1 ! COORD 件数、近接型数、サブ制約数
1 2 1.40 1.90 4 1.0 0.01 ! Si-O の4配位
0 ! AVCOORD 件数
```

**自由形式**。次の2セクションを追加します。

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
```

**Python**。自由形式では同じ値を以下のように設定します。固定形式クラスの件数 setter は制約レコードを挿入しないため、固定形式の例は DAT を直接編集します。

```python
dat.set_angle_constraint(
    central_type=1,
    neighbor1=(2, 1.40, 1.90),
    neighbor2=(2, 1.40, 1.90),
    distribution_type="GAUSSIAN",
    angle_degrees=109.47,
    distribution_width=0.12,
    dcosth=0.05,
    sigma=0.01,
)
dat.set_coord_constraint(
    central_type=1,
    neighbors=[(2, 1.40, 1.90)],
    subconstraints=[(4, 1.0, 0.01)],
)
dat.write()
```

SNC/Qn や AENET を利用する場合のビルド条件と Python 例は [構造制約](constraints.md)、LJ や外部二体表の DAT キーと Python 例は [ポテンシャル](../potentials.md) を参照してください。
