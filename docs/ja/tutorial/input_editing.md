# RMC_POT 入力ファイルの編集

`RmcPotDat` は、固定形式と自由形式の `.dat` ファイルに共通の Python インターフェースを提供します。

## DAT を直接編集する

次は X 線データ1件の抜粋です。固定形式では10行目の件数と、直後の実験データブロックを一緒に編集します。この例の11〜18行は、ファイル、使用点範囲、差し引く定数、sigma、renormalization、定数・一次・二次の背景項です。

```text
0 0 1 0  ! GR, ND, XRD, EXAFS の件数
sample.xsq
1 588
1.0
0.05
.false.
.true.
.false.
.false.
```

自由形式では、`#003` DAT の `[ GENERAL ]` に原子種などを設定し、実験データを `[ EXP ]` に書きます。

```text
[ EXP ]
TYPE = XRD
DATAFILE = sample.xsq
POINT-RANGE = 1 588
SIGMA = 0.05
```

Python では `set_exp_filename("sample.xsq")`、`set_exp_range(1, 588)`、`set_sigma_factor(0.05)` で対応する項目を更新できます。固定形式の距離 FNC は FNC スイッチ3と `sample.fnc`、自由形式では `FNC-TYPE = MOVE-IN` を使います。Python は `set_fnc_switch(3)` です。トポロジーでは固定のスイッチ4、自由の `[ BPOT ]`、Python の `set_fnc_switch(4)` が対応します。 [入力仕様](../reference/rmcpot_input_explained.md)

自由形式の角度・配位・SNC 制約は `[ COS ]`、`[ COORD ]`、`[ SNC ]`、Python では `set_angle_constraint()`、`set_coord_constraint()`、`set_qn_constraint()` で指定します。古典ポテンシャルでは自由形式の `[ NBPOT ]` と `set_lj_potential()` または `set_pair_potential()` を使います。 [構造制約](constraints.md) · [ポテンシャル](../potentials.md)

## Python で既存 DAT を編集する

```python
from rmc_util import RmcPotDat

rmc_dat = RmcPotDat(cfg_name="sample", auto_write=False)
rmc_dat.init()
rmc_dat.set_density(0.0665715652)
rmc_dat.set_cutoffs([2.40, 1.25, 2.10])
rmc_dat.set_maximum_moves([0.01, 0.01])
rmc_dat.write()
```

既存入力は形式と値を保持し、明示した setter だけで編集します。既存 DAT と矛盾する形式を `init()` に指定するとエラーになります。新規の固定形式ファイルを作成する場合は `init(use_free_format=False, prefer_existing=False)` を使います。Config の値は新規作成時の初期値です。

形式別の処理は `rmc_pot_dat_fixed` と `rmc_pot_dat_free` に分かれていますが、通常の入力編集には共通の `RmcPotDat` インターフェースを使用します。FNC とトポロジーの設定には対応する補助モジュールを使用します。配位数や SNC 制約などの自由形式セクションは自由形式の機能を必要とし、固定形式のテキストレコードと互換ではありません。

原子種数の異なる設定例や構造制約の例は [計算条件](configure.md) と [構造制約](constraints.md) を参照してください。Python インターフェースは [API リファレンス](../api/rmc_pot_dat.md)、ファイル仕様は [RMC_POT 入力形式](../reference/rmcpot_input_explained.md) に記載しています。

球状非周期試料の固定・自由 DAT の直接編集と Python 設定は、{ref}`非周期入力ガイド <noper>` を参照してください。
