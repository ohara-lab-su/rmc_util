# RMC_POT 入力ファイルの編集

スクリプトからは `RmcPotDat` を使います。固定形式では値の並びと件数、
自由形式ではセクションとキーを、選んだ形式のクラスが管理します。
同じ SiO₂ の例で、DAT に直接書く値と Python から指定する値を比較します。

入力形式の選択と、既存 DAT に対応する Python の設定は
[実例集](dat_cases.md)に示します。

## DAT を直接編集する

周期性のある SiO₂ を想定した X 線データ1件の例です。構造を `sample.cfg`、実験データを `sample.xsq`、以下の片方を `sample.dat` とし、同じディレクトリから `rmcp.exe sample` を実行します。CFG の型順は Si、O です。測定ファイルは点数とタイトルに続けて `Q, S(Q), c11, c12, c22` を含み、例では1〜588点を使います。第2列から1を引いて S(Q)−1 を比較します。密度・距離・点数は実際の試料に合わせます。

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

角度分布と第一近接配位数は両形式で `set_angle_constraint()` と `set_coord_constraint()`
を使います。自由形式ではそれぞれ `[ COS ]`、`[ COORD ]` に対応します。
第二近接までの連結を調べる `set_qn_constraint()` には自由形式の `[ SNC ]` が必要です。
LJ は `set_lj_potential()`、外部二体表は `set_pair_potential()` で設定します。
固定形式ではポテンシャルのレコード、自由形式では `[ NBPOT ]` に対応します。
LJ の重みを個別に設定する[固定形式の Ar](dat_cases.md#ar-lj-fixed)と、
共通の重みを使う[自由形式の Thomas](../potentials.md#thomas-zeolite)で
[重みの指定方法](../api/dat_methods.md)が異なります。

[構造制約](constraints.md) · [ポテンシャル](../potentials.md)

## Python で新規 DAT を作る

```python
from rmc_util import RmcPotDat

dat = RmcPotDat(cfg_name="sample", auto_write=False)
dat.init(use_free_format=False, prefer_existing=False)
dat.set_comment("SiO2 XRD", auto_write=False)
dat.set_density(0.0665715652, auto_write=False)
dat.set_cutoffs([2.40, 1.25, 2.10], auto_write=False)
dat.set_maximum_moves([0.01, 0.01], auto_write=False)
dat.set_r_spacing(0.025, auto_write=False)
dat.set_time_and_save(15, 1, auto_write=False)
dat.set_exp_filename("sample.xsq")
dat.set_exp_range(1, 588)
dat.set_xray_weights(number_of_types=2)
dat.set_scale_factor(1.0)
dat.set_sigma_factor(0.05)
dat.set_amplitude_scaling(False)
dat.set_constant_background(True)
dat.set_linear_background(False)
dat.set_quadratic_background(False)
dat.write()
```

上の例では、新規テンプレートの XRD 1件を編集します。実行前に `sample.xsq` を用意します。
`set_xray_weights()` は各点に型ペア3組の係数があるか、係数の和が1に近いかを検査します。
自由形式で作る場合は `init()` の `use_free_format` を `True` に変更し、初期化直後に
`dat.set_element_info(["Si", "O"])` を呼びます。ここで指定していない計算条件には
テンプレートと Config の値が使われます。

自由形式の `set_data_flags()` には GR、ND、XRD、EXAFS の順で使用の有無を指定します。
有効な種別は先頭の `[ EXP ]` だけが残り、該当する節がなければ `TYPE` だけの節が作られます。
無効な種別の節は削除されます。同じ種別のデータを複数残す場合は、
`set_data_flags()` を使わず、対象の `[ EXP ]` を個別に編集してください。

既存の系列を残してファイル名や使用点を変更するときは、`set_exp_filename()` と
`set_exp_range()` を使います。`exp_index` は固定なら GR、ND、XRD、EXAFS の順、
自由なら全 `[ EXP ]` の出現順に0から数えます。
点番号は両形式とも1始まりで両端を含みます。これらの操作で系列数は増えません。
自由形式の ND と XRD では `set_exp_q_range()` で Q の範囲も選択できます。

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

`RmcPotDat` が `RmcPotDatFixed` または `RmcPotDatFree` に処理を渡します。
固定形式の角度・配位数制約は件数と付随行、自由形式では制約ごとのセクションに記録されます。
距離 FNC の原子対や TOP の分子定義は、DAT とは別に対応するファイルで管理します。

原子種数の異なる設定例や構造制約の例は [計算条件](configure.md) と [構造制約](constraints.md) を参照してください。Python インターフェースは [API リファレンス](../api/rmc_pot_dat.md)、ファイル仕様は [RMC_POT 入力形式](../reference/rmcpot_input_explained.md) に記載しています。

球状非周期試料は、[半径・数密度の計算例](../guide/input.md#noper-calculation) と [固定 DAT・自由 DAT・Python の対応](../guide/input.md#noper-dat-python) を参照してください。

(xray-dat)=

(xray-weights)=
## X 線実験ファイルの部分散乱重みを使う

RMC_POT v2023.1 の X 線 F(Q) フィットでは、実験ファイルの1行目に点数、2行目にタイトル、3行目以降に `Q [Å⁻¹]  実験値  w11  w12 ...` を書きます。原子型数を `t` とすると重みは `t(t+1)/2` 列です。2型なら `11, 12, 22`、3型なら `11, 12, 13, 22, 23, 33` の順。型数と型順は係数の作成条件と CFG で揃えます。たとえば Ni、Fe の順で作成した2型のファイルは Ni–Ni、Ni–Fe、Fe–Fe の順です。

各 Q で、RMC_POT は `F_calc(Q) = Σ w_ij(Q) [S_ij(Q) - 1]` を計算します。外部係数は濃度の掛け直し、異種ペアの2倍化、自動規格化を行わずに使います。通常は各行で係数の和を1に揃えます。`SIGMA` はこの全計算値と実験値の残差に対するデータセット単位の設定です。通常の χ² は残差二乗和を `SIGMA²` で割ります。このファイル形式に Q ごとの測定誤差を追加する欄はありません。

### 固定 DAT を直接編集する

通常ビルドで X 線1件だけなら、物理10行目の件数から次のように書きます。実際の DAT ではこの後に拘束・計算条件を続けます。先行データセットがある場合は件数と X 線ブロックの実際の位置を確かめます。

```text
0 0 1 0          ! GR, ND, XRD, EXAFS の件数
Ni3Fe1_08W.xsq
1 1065          ! 使用点範囲、1始まりで両端を含む
1.0             ! 実験値から引く定数
0.01            ! SIGMA の例
.false.         ! 振幅の再規格化
.false.         ! 定数背景
.false.         ! 一次背景
.false.         ! 二次背景
```

固定形式の X 線 F(Q) は常に実験ファイルから係数を読みます。モード指定の行は追加しません。

### 自由 DAT を直接編集する

`#003` の対象 `[ EXP ]` に次を書きます。`SIGMA` は例の値なので比較するデータと制約に合わせます。

```text
[ EXP ]
TYPE = XRD
DATAFILE = Ni3Fe1_08W.xsq
READ-COEFFS = 1
POINT-RANGE = 1 1065
CONST-SUBTRACT = 1.0
SIGMA = 0.01
RENORM = 0
POLY-BACK-FLAGS = 0 0 0 0
```

`READ-COEFFS` の省略時は `#002` が外部係数、`#003` が内蔵計算です。明示するなら `1` が外部、`0` が内蔵です。内蔵計算は `[ GENERAL ]` に CFG 型順の `CHEMICAL-SYMBOLS` を指定し、CFG の型別濃度と内蔵の原子散乱因子から係数を求めます。`0` の場合、F(Q) ファイルの右列は読み飛ばされ、2列のファイルも使えます。`FPRIME-INDEX_FPRIME` は内蔵計算の固定異常分散補正で、外部の F(Q) 係数とは併用できません。I(Q) フィットで `READ-COEFFS = 1` を使う場合、右列に書くのは部分係数ではなく原子型ごとの未規格化散乱因子です。

DAT は係数の取得方法と元素記号を指定します。自動計算を選ぶと、RMC_POT は実行時に原子散乱因子と CFG の型別濃度から各 Q の係数を求めます。

### Python でファイル係数を使う

既存の X 線1件の DAT を開く例です。配布版テンプレートから新規生成する場合も、X 線ブロックを用意してから同じ setter を呼びます。

```python
from rmc_util import RmcPotDat

dat = RmcPotDat(cfg_name="sample", auto_write=False)
dat.init()  # 準備済み DAT の固定・自由形式を引き継ぐ
dat.set_exp_filename("Ni3Fe1_08W.xsq", auto_write=False)
dat.set_exp_range(1, 1065, auto_write=False)
dat.set_xray_weights(auto_write=False)
dat.set_scale_factor(1.0, auto_write=False)  # 実験値から引く定数
dat.set_sigma_factor(0.01, auto_write=False)
dat.set_amplitude_scaling(False, auto_write=False)  # 振幅倍率 a のフィットを無効化
dat.set_constant_background(False, auto_write=False)  # 定数背景（旧 set_flag_16()、固定 DAT の物理16行目）
dat.set_linear_background(False, auto_write=False)  # 一次背景（旧 set_flag_17()、固定 DAT の物理17行目）
dat.set_quadratic_background(False, auto_write=False)  # 二次背景（旧 set_flag_18()、固定 DAT の物理18行目）
dat.write()
```

配布テンプレートでは定数背景が有効です。上の4行は手書き例と同じ条件にするため、振幅の再規格化と背景補正を明示的に無効にします。

`set_exp_filename()` の既定では、元ファイルの全列を同じ順序で参照し、DAT の既存範囲を使います。本体が使う点範囲は `set_exp_range()` で設定します。`columns` を指定したときは別ファイルに列順を反映し、点番号は維持します。

元の右3列が Fe–Fe、Ni–Fe、Ni–Ni の順の別ファイルを、Ni、Fe の CFG 用に並べ替える例です。次のどちらか一方を使います。

```python
dat.set_exp_filename("reversed.xsq", columns=(1, 2, 5, 4, 3))
dat.set_xray_weights()
```

```python
dat.set_exp_filename("reversed.xsq")
dat.set_xray_weights(weight_columns=(3, 2, 1))
```

`columns` は実験ファイル全体の列を数えます。`weight_columns` はその時点で DAT が指しているファイルの第3列から数えます。ファイル側で既に変換済みなら、その変換後の順序に対する指定です。重み側では Q と実験値を保持します。
両形式とも `exp_index` は全実験、`xrd_index` は XRD だけを0から数えます。
例えば ND の次に XRD がある場合は、`exp_index=1` でファイルを設定し、
`set_xray_weights()` には `xrd_index=0` を渡します。列を並べ替えた実験ファイルは
`auto_write=False` でも呼び出し時に作成されます。最後に `dat.write()` で DAT を保存します。

### 自由形式で RMC_POT の計算に切り替える

上の X 線1件の例を引き継ぎます。`[ GENERAL ]` の `CHEMICAL-SYMBOLS = Ni Fe` と対象 XRD の `READ-COEFFS = 0` に対応します。ファイルの右列を指定済みでも、同じファイルのまま切り替わります。

```python
dat.set_element_info(["Ni", "Fe"])  # CFG の型順
dat.set_calculated_xray_weights(True)
dat.write()
```

右列へ戻す場合は `dat.set_calculated_xray_weights(False)` と `dat.write()` を呼びます。自由 DAT では `READ-COEFFS = 1` に対応します。係数列を検証したり選び直したりする場合は `dat.set_xray_weights()` を使います。固定形式では右列を使い、切替メソッドを呼ぶと警告が出ます。

**第2列の規約**。通常ビルドでは第2列が `S(Q)` なら減算定数を1、すでに `S(Q)-1` なら0とします。元ファイルに減算を適用済みなら DAT で重ねて引きません。`MULQ=0` でビルドした本体は `Q[S(Q)-1]` に対応する入力を使うため、`S(Q)` から1を引くだけではその量に変換できません。

**実行後の確認**。同じセットと保存時点で `.expt` の採用した係数と減算後の観測値を確認します。`.expt` の係数と `.pfq` の部分値を Q ごとに内積した結果が `.fit` の全計算値に合うことを確認できます。出力の丸めを考慮し、Q とペア列の順序を揃えます。根拠はマニュアル I.A（E2–E4）、II.C、II.E.3 と v2023.1 の `ExptsData.cpp`、`CalcData.cpp`、`ChiSquared.cpp` です。

(fnc-top-settings)=

## 距離 FNC と TOP の設定を切り替える

固定形式で XRD 1件、追加の拘束やポテンシャルがない場合、FNC スイッチは物理23行目です。
`0` で無効、`3` で距離 FNC の MOVE_IN、`4` で TOP を選びます。
`set_fnc_switch()` は実験と拘束の件数、対応するポテンシャルのレコード数から
位置を求めます。上の入力に角度と配位数を1件ずつ加えると、スイッチは25行目に移ります。
固定形式の表ポテンシャル（番号10）ではスイッチを0にします。

自由形式の距離 FNC は `[ GENERAL ]` に `FNC-TYPE = MOVE_IN` を書き、`[ BPOT ]` を外します。TOP は `[ GENERAL ]` に `FNC-TYPE = NONE` を設定し、`[ BPOT ]` を追加します。本体に必要な追加オプションがある場合は固定のスイッチ行、または自由の `[ BPOT ] COMP-OPTION` に指定します。無効にする場合は `FNC-TYPE = NONE` とし、`[ BPOT ]` を外します。

```python
# sample.fnc を用意する。自由形式で TOP を使っている場合は、先に BPOT を解除する。
if dat.is_free_format() and dat.get_fnc_switch() == 4:
    dat.set_fnc_switch(0, auto_write=False)
dat.set_fnc_switch(3, auto_write=False)
dat.set_fnc_distance_ranges({1: (1.20, 1.80)})  # FNC 型1の rmin・rmax [Å]。
dat.write()
```

`set_fnc_distance_ranges()` は `auto_write=False` でも既存の `sample.fnc` に
その場で書き込みます。`dat.write()` で保存するのは DAT のモードです。

`.fnc` を直接編集する場合は、`No. of possible rmin-rmax pairs:` の次が型数、その次の2行が型順の `rmin` と `rmax` です。型1だけなら次のように書きます。既存の原子番号、近接番号、型番号は保持します。

```text
No. of possible rmin-rmax pairs:
1
1.20
1.80
```

距離 FNC に代えて TOP を使うときは `dat.set_fnc_switch(4)` を指定し、結合・角度などを `.top` に用意します。DAT の設定はファイルを選ぶ操作です。 [FNC の入出力 API](../api/rmc_pot_dat_fnc.md)・[TOP の入出力 API](../api/rmc_pot_dat_top.md)・[Thomas の TOP と LJ の例](../potentials.md#thomas-zeolite)

<a id="history-swap-settings"></a>

## 履歴と移動を設定する

標準の X 線1件の固定 DAT では、26行目が1回に動かす原子数、27行目が履歴バッファのサイズ、28行目が履歴保存の倍率です。自由形式で通常の1原子移動を使う場合は `[ CUSTMOVE ]` を置きません。`set_num_atoms_per_move(1)` は通常の自由 DAT にこのセクションを追加しません。複数原子を動かすカスタム移動では `[ CUSTMOVE ] NMOVED-ATOMS` と、本体側で対応する移動の定義が必要です。

自由 DAT の `[ GENERAL ]` に `HST-BUFFSIZE = 200` と `HST-STEP-FACTOR = 1` を置く設定は `set_history_buffer_size(200)` と `set_display_update_interval(1)` に対応します。履歴の倍率は `SAVE-TIME` を基準とします。

交換を無効にする固定レコードは `0 0`（2型の場合）、自由 DAT は `[ SWAP ]` を省略します。両形式の Python は `set_swap_settings(0.0, 0)` を使えます。自由形式で `set_swap_settings(0.1, 1)` を呼ぶと、次の設定を出力します。

```text
[ SWAP ]
FRACT = 0.1
PAIRS = ALL
```

固定形式の2型でも `set_swap_settings(0.1, 1)` で `0.1 1` が保存されます。
標準 XRD 1件の例では物理32行目です。`get_swap_settings()` は固定形式の割合を
整数に変換して先頭の許可フラグだけを返すため、この例の戻り値は `(0, 1)` です。
小数の割合と各ペアの許可状態は保存した DAT で確認します。自由形式では
戻り値が `(0.1, 1)` で、第2値は交換の有効状態を表します。

3型のうち型1と2だけを交換する場合、固定形式は異種対 1–2、1–3、2–3 の順で
`set_swap_settings(0.1, pairs=[1, 0, 0])`、自由形式は許可する対を挙げて
`set_swap_settings(0.1, 1, pairs=[(1, 2)])` とします。

(geometry-dat)=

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

**Python での指定**　どちらの形式でも、上の SiO₂ の DAT に次の2件を設定できます。
固定形式では件数と付随行を一緒に更新します。件数だけの setter では付随行は作られません。
自由形式では `[ COS ]` と `[ COORD ]` が作られます。最初の角度と最初の配位数なので、
どちらも既定の `index=0` を使います。同じ番号が既にある場合はその制約を置き換えます。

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
