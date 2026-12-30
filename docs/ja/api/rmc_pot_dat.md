# `rmc_util.rmc_pot_dat`

用途、形式、呼び出し順は [DAT の用途別 API](dat_methods.md) を参照。


ソース: `src/rmc_util/rmc_pot_dat.py`（定義行は `v0.3.0` 基準）

## クラス `RmcPotDat`

`rmc_init.py` で計算条件を設定する入口です。`init()` が既存 DAT の形式を判定し、
または新規作成する形式を選びます。`set_coord_constraint()` などの呼び出しは
`RmcPotDatFixed` または `RmcPotDatFree` に渡されます。スクリプトでは
中心型、近接距離、目標の配位数と割合を指定します。件数行や繰り返しキーの管理は
形式別クラスが担当します。利用できる引数と戻り値は操作ごとに確認してください。

### `__init__(self, config: Optional[Config]=None, logger: Optional[XLogger]=None, *, cfg_name: Optional[str]=None, auto_write: bool=True, use_free_format: Optional[bool]=None)`

RmcPotDat ラッパーを生成する。

Args:
    config: Config インスタンス。
    logger: XLogger インスタンス。
    cfg_name: *.dat の拡張子を除いたファイル名。
    auto_write: DAT の即時保存。既定は True。各 setter の auto_write を省略すると
        この設定に従う。False の場合、新規 DAT も最後の write() で保存する。
    use_free_format: 新規 *.dat 作成時に使う既定形式。
        True は自由形式、False は固定形式、None は自由形式を既定とする。

Notes:
    コンストラクタでは *.dat の読込み・生成を行わない。
    実際の初期化は init() で行う。

### `set_free_format(self, use_free_format: bool)`

新規 ``*.dat`` 作成時に使用する形式を設定する。

初期化前は保持中の形式指定を更新する。初期化後は現在の ``*.dat`` の
形式を変更せず、実際に使用している形式をログへ出力する。

### `get_cfg_name(self) -> str`

現在の計算名を拡張子なしで返します。初期化前にも呼べます。DAT は開きません。

### `set_cfg_name(self, cfg_name: str)`

DAT の読み書きに使う計算名を変更します。初期化後は固定・自由形式のいずれでも
編集中の値を保ち、次の保存先に新しい名前を使います。既存ファイルの名前と
`Config.cfg_name` は変わりません。

### `init(self, *, use_free_format: Optional[bool]=None, prefer_existing: bool=True, use_template: bool=True)`

*.dat を読み込むか、各形式クラスの初期値から新規作成する。

Args:
    use_free_format: 明示する形式。既存 DAT と異なる場合は ValueError。
        None なら、既存の形式または新規作成時の既定形式を使う。
    use_template: 自由形式の新規作成で既定のセクションと初期値を使用する。
        False は必要な設定を明示して組み立てる場合に使う。
    prefer_existing: 新規計算では False を指定する。既存ファイルは
        .bak_init に退避し、指定形式の初期値で作り直す。
        True は既存 DAT を優先する。既存 DAT で汎用の
        set_pair_potential() を呼ぶ場合は保存済みの設定と参照表を照合する。
        自由形式で SHIK の方式を切り替える場合は SHIK 専用メソッドを使う。

既存 DAT を開くときは、ファイル内の値を保持します。Config は新規作成時の初期値です。

`prefer_existing=False` によるコピーは `auto_write=False` でも初期化時に行います。
同じ `.dat.bak_init` があれば上書きされます。初期化後の `init()` は内容を作り直しません。
再度ファイルを選び直す場合は別の `RmcPotDat` を使います。

<a id="dat-save-order"></a>

(rmc-dat-save-order)=
### DAT の保存と設定順

`auto_write=True`（既定）で即時保存に対応する setter を使うと、変更をその場で保存し、書き出した DAT を同じオブジェクトに読み戻します。一連の設定を即時保存する場合、末尾の `write()` は不要です。たとえば既存の `sample.dat` の時間だけを変更する場合は次のようにします。

```python
from rmc_util import RmcPotDat

dat = RmcPotDat(cfg_name="sample", auto_write=True)
dat.init()
dat.set_time_and_save(15, 1)
```

`auto_write=False` を指定した編集は、末尾の `write()` でまとめて反映できます。setter の引数を省略するとオブジェクトの設定に従い、個別に `True`・`False` を指定した場合はその呼び出しに適用されます。

| 操作 | 呼び出し順の条件 |
| --- | --- |
| 既存の実験系列を編集 | `get_data_flags()` で件数を確認し、固定・自由とも `exp_index` で系列を選ぶ。 |
| 配位数制約の追加・置換 | 両形式で `set_coord_constraint()` を使う。配位数制約の数が `n` なら `index=n` で追加、0から `n-1` で置換する。角度制約は別に数える。 |
| 実験ファイル・使用点・外部重み | ファイル名と点範囲は個別に設定できる。`set_xray_weights()` は `xrd_index` で選んだ XRD のファイルを検査する。 |
| 同じ X 線セットの内部計算と外部読み込み | 自由形式では `READ-COEFFS` の最後の指定が有効。内部計算には CFG 型順の `CHEMICAL-SYMBOLS` が必要。固定形式はファイル係数を使う。 |
| AENET から LJ へ切り替え | 自由形式で `clear_aenet_potential()` の後に `set_lj_potential()` を呼ぶ。 |
| TOP から距離 FNC へ切り替え | 自由形式では `set_fnc_switch(0)` で `[ BPOT ]` を解除してからモード1～3を指定する。固定形式では直接指定できる。旧オプションを消すには `keep_existing_opt=False` を指定する。 |
| 表ポテンシャルと元素順 | CFG の型順を確定してから登録します。登録後に元素順を変える場合は、`clear_pair_potential()` で参照を解除してから表を登録し直します。 |
| 非周期の半径と数密度 | `set_sphere_radius()` は半径と密度を揃えて設定します。密度を別に明示する場合は、その後で `set_density()` を呼びます。 |

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

### `set_last_gen(last_gen, *, save_time=None, auto_write=None)`

候補の生成回数で停止します。距離検査などで棄却された候補も数えます。
自由形式は `LAST-GEN`、固定形式は第9行の負値で指定します。
`save_time` は途中保存の間隔（分）です。省略すると現在の値を維持します。

両形式とも `set_time_and_save(-1000, 0.05)` は候補1,000回で停止し、
`set_time_and_save(2, 0.05)` は2分で停止します。
最後に呼んだメソッドで指定した停止条件が有効です。

### `set_exp_filename(path, *, columns=None, point_range=None, exp_index=0, auto_write=None)`

`columns` は元のファイルの列を1から数え、出力順に指定します。省略時は列順を維持します。使用点は `set_exp_range(first, last)` で設定します。点番号は1始まりで両端を含みます。列を変更したデータは別ファイルに保存します。`point_range` は互換引数です。通常の範囲指定には `set_exp_range()` を使います。

`exp_index` は全系列を固定では GR、ND、XRD、EXAFS の順、自由では `[ EXP ]`
の出現順に0から数えます。実験が0件なら対象はありません。
固定形式では EXAFS の全点欄と使用点欄を区別します。`columns` による変換ファイルは
`auto_write=False` でもその場で作られます。

### `set_xray_weights(path=None, *, weight_columns=None, number_of_types=None, xrd_index=0, sum_tolerance=1e-5, auto_write=None)`

`weight_columns` は現在の参照先の右列だけを1から数え、出力順に指定します。Q と実験値の列は保持します。`number_of_types` は型数、`sum_tolerance` は各点で係数の合計を1とみなす絶対許容差です。v0.1.19 のファイル名付き呼び出しも維持しています。

### `set_calculated_xray_weights(cal=False, *, xrd_index=0, auto_write=None)`

`True` で自動計算、`False`（既定）で実験ファイルの右列を使います。自由形式で選択でき、固定形式では警告を出して設定を保持します。ファイルの係数列を検証・指定するには `set_xray_weights()` を使います。`set_xray_weights()` を先に呼んでいても、後から `True` を指定すれば RMC_POT の計算値に切り替わります。

<a id="xray-fit-corrections"></a>

### X 線の振幅倍率と背景項のフィット

固定・自由形式とも同じ getter と setter を使います。setter は `True` で有効、`False` で無効にします。`auto_write=False` を指定した場合は、最後に `write()` で保存します。

通常の X 線 F(Q) フィットでは、RMC_POT は実験曲線を $aF_{\mathrm{exp}}(Q)+b+cQ+dQ^2+eQ^3$ として計算曲線と比較します。振幅倍率 $a$ は曲線全体に掛かり、背景項 $b$、$cQ$、$dQ^2$、$eQ^3$ は実験曲線に加わります。各スイッチは RMC_POT にその係数をフィットさせるかを指定します。出典は RMC_POT v2023.1 マニュアル I.G、式 E13 です。

| 設定 | 固定 DAT の物理行 | 自由 DAT の対象 `[ EXP ]` | v0.1.23 で削除した旧名 | 現行の名前 |
| --- | --- | --- | --- | --- |
| 振幅倍率 $a$ | 15 | `RENORM` | `get_flag_15()` / `set_flag_15()` | `get_amplitude_scaling()` / `set_amplitude_scaling()` |
| 定数背景 | 16 | `POLY-BACK-FLAGS` の第1値 | `get_flag_16()` / `set_flag_16()` | `get_constant_background()` / `set_constant_background()` |
| 一次背景 | 17 | `POLY-BACK-FLAGS` の第2値 | `get_flag_17()` / `set_flag_17()` | `get_linear_background()` / `set_linear_background()` |
| 二次背景 | 18 | `POLY-BACK-FLAGS` の第3値 | `get_flag_18()` / `set_flag_18()` | `get_quadratic_background()` / `set_quadratic_background()` |

物理行番号は標準の XRD 1件の固定 DAT に対応します。`get_renorm()` と `set_renorm()` も互換名として使えます。三次背景項の設定は上の setter を呼んでも保持されます。 [DAT と Python の設定例](../tutorial/input_editing.md#xray-dat)

### FNC とトポロジー

固定・自由形式で同じ呼び出しを使えます。 `set_fnc_switch(value, *, opt=None, keep_existing_opt=True, auto_write=None)` でモードを設定し、`get_fnc_switch()` と `get_fnc_options()` で設定を読み取ります。追加オプションの書式とモード切替条件は形式によって異なります。 [形式ごとの違い](../guide/constraints.md#fnc-dat-api)

`get_fnc_distance_ranges(fnc_name=None)` は、1 始まりの制約タイプ番号を `(下限, 上限)` [Å] に対応付けた辞書を返します。 `set_fnc_distance_ranges(ranges, fnc_name=None)` は、指定タイプの範囲を同じ `.fnc` に即時保存します。 `fnc_name` の省略時は現在の構成名を使います。ペア自体の追加や削除には [FNC ファイル API](rmc_pot_dat_fnc.md) を使います。

### `set_sphere_radius(sphere_radius_angstrom, *, recentre=False, auto_write=None)`

指定した球半径 [Å] と初期配置の中心合わせを DAT に設定し、原子系 CFG v3 の総原子数から球密度も書きます。球内に収まるかは RMC_POT が実行時に座標を検査します。同じ呼び出しで固定・自由の両形式を設定します。固定形式の自動配置は、追加の拘束レコードがない実験0件・標準X線1件に対応します。

### `set_density_from_sphere_radius(sphere_radius_angstrom, *, auto_write=None)`

指定半径から計算した数密度だけを DAT に書き、半径欄はそのままです。数密度と半径が許容差を超えて食い違う場合、実行時の有効半径は数密度から決まります。どちらのメソッドも `auto_write=None` のときは編集オブジェクトの既定値に従います。 {ref}`非周期入力ガイド <noper>`

### `is_free_format()`

`rmc_dat.is_free_format()` は自由形式で `True`、固定形式で `False` を返します。

未初期化の場合は、既存 ``*.dat`` の読込みまたは初期ファイル生成を
遅延実行してから判定する。

## `main()`

SiO₂ の基本設定を書き込む利用例です。`sample_dat.dat` が存在しない場合は固定形式で作成します。既存 DAT の形式は保存済みの入力に従います。


## 実装に基づく API 一覧


### `RmcPotDat` のメソッド

| メソッド | 定義位置 | 説明 |
|---|---:|---|
| `__init__()` | 48 | RmcPotDat ラッパーを生成する。 |
| `set_free_format()` | 83 | 新規 \`\`*.dat\`\` 作成時に使用する形式を設定する。 |
| `get_cfg_name()` | 102 | 現在の計算名を返す。 |
| `set_cfg_name()` | 106 | 読み書き対象の構成名を変更する。 |
| `init()` | 116 | *.dat を読み込むか、各形式クラスの初期値から新規作成する。 |
| `set_last_gen()` | 215 | 試行回数を終了条件に設定する。 |
| `set_exp_filename()` | 239 | 実験ファイル、列順、使用点範囲を指定する。 |
| `set_xray_weights()` | 301 | 部分散乱重み付きの X 線 F(Q) ファイルを検証し、DAT に登録する。 |
| `set_calculated_xray_weights()` | 376 | 自由形式で X 線重みの計算とファイル入力を切り替える。 |
| `set_density_from_sphere_radius()` | 560 | 球の半径と原子数から数密度を設定する。 |
| `set_sphere_radius()` | 579 | 球の半径と数密度を設定する。 |
| `validate_lammps_shik_input_file()` | 657 | LAMMPS 版 SHIK の入力ファイルを検査する。 |
| `is_free_format()` | 667 | 現在使用中の実体が自由形式かどうかを返す。 |

### モジュール関数 `main()`

- 定義位置：697 行
- 説明：既存 DAT の形式を保持し、新規の場合は固定形式で SiO₂ の基本設定を書き込む。

## ソースコードに基づく引数・戻り値一覧


### `RmcPotDat.__init__`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `config` | `Optional[Config]` |
| `logger` | `Optional[XLogger]` |
| `cfg_name` | `Optional[str]` |
| `auto_write` | `bool` |
| `use_free_format` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat.py:48`。

### `RmcPotDat.set_free_format`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `use_free_format` | `bool` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat.py:83`。

### `RmcPotDat.get_cfg_name`

引数は `self` のみです。戻り値の型は `str` です。

### `RmcPotDat.set_cfg_name`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `cfg_name` | `str` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat.py:106`。

### `RmcPotDat.init`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `use_free_format` | `Optional[bool]` |
| `prefer_existing` | `bool` |
| `use_template` | `bool` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat.py:116`。

### `RmcPotDat.is_free_format()`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat.py:667`。

### `main`

| 引数 | 型注釈 |
|---|---|
| （なし） | — |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat.py:697`。
