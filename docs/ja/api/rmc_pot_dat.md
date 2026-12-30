# `rmc_util.rmc_pot_dat`

用途、形式、呼び出し順は [DAT の用途別 API](dat_methods.md) を参照。


ソース: `src/rmc_util/rmc_pot_dat.py`

## クラス `RmcPotDat`

固定形式と自由形式の RmcPotDat を統一して扱う透明なラッパークラス。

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

### `set_cfg_name(self, cfg_name: str)`

読み書き対象の構成名を変更する。

初期化前はラッパーが保持する名前だけを変更する。初期化後は内部実装にも
同じ名前を反映する。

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
| 既存の `EXP`・`COORD` を番号で個別に編集 | 別の番号への独立した変更は逆順でも同じ結果になります。制約を新しく追加するときは次の連続した番号を使います。 |
| 実験ファイル・使用点・外部重み | 対象の `EXP` を先に用意します。ファイル名と使用点範囲は既存の同じセットに個別に設定できます。引数なしの `set_xray_weights()` は、先に指定したファイルの右列を検証・使用します。 |
| 同じ X 線セットの内部計算と外部読み込み | どちらも `READ-COEFFS` を変更するため、最後の指定が有効です。内部計算では `CHEMICAL-SYMBOLS` を CFG の型順に揃えます。 |
| AENET から LJ へ切り替え | `clear_aenet_potential()` の後で `set_lj_potential()` を呼びます。 |
| BPOT から距離 FNC へ切り替え | `set_fnc_switch(0)` で既存の BPOT を解除してから、距離 FNC のモードを指定します。 |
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

### `set_xray_weights(path=None, *, weight_columns=None, number_of_types=None, xrd_index=0, sum_tolerance=1e-5, auto_write=None)`

`weight_columns` は現在の参照先の右列だけを1から数え、出力順に指定します。Q と実験値の列は保持します。`number_of_types` は型数、`sum_tolerance` は各点で係数の合計を1とみなす絶対許容差です。v0.1.19 のファイル名付き呼び出しも維持しています。

### `set_calculated_xray_weights(cal=False, *, xrd_index=0, auto_write=None)`

`True` で自動計算、`False`（既定）で実験ファイルの右列を使います。自由形式で選択でき、固定形式では警告を出して設定を保持します。ファイルの係数列を検証・指定するには `set_xray_weights()` を使います。`set_xray_weights()` を先に呼んでいても、後から `True` を指定すれば RMC_POT の計算値に切り替わります。

<a id="xray-fit-corrections"></a>

### X 線の振幅倍率と背景項のフィット

固定・自由形式とも同じ getter と setter を使います。setter は `True` で有効、`False` で無効にします。`auto_write=False` を指定した場合は、最後に `write()` で保存します。

通常の X 線 F(Q) フィットでは、RMC_POT は実験曲線を $aF_{\mathrm{exp}}(Q)+b+cQ+dQ^2+eQ^3$ として計算曲線と比較します。振幅倍率 $a$ は曲線全体に掛かり、背景項 $b$、$cQ$、$dQ^2$、$eQ^3$ は実験曲線に加わります。各スイッチは RMC_POT にその係数をフィットさせるかを指定します。出典は RMC_POT v2023.1 マニュアル I.G、式 E13 です。

| 設定 | 固定 DAT の物理行 | 自由 DAT の先頭 `[ EXP ]` | v0.1.23 で削除した旧名 | 現行の名前 |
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

### `is_free_format(self)`

現在使用中の実体が自由形式かどうかを返す。

未初期化の場合は、既存 ``*.dat`` の読込みまたは初期ファイル生成を
遅延実行してから判定する。

## `main()`

SiO₂ の基本設定を書き込む利用例です。`sample_dat.dat` が存在しない場合は固定形式で作成します。既存 DAT の形式は保存済みの入力に従います。


## 実装に基づく API 一覧


### `RmcPotDat` のメソッド

| メソッド | 定義位置 | 説明（docstring 冒頭） |
|---|---:|---|
| `__init__()` | 37 | RmcPotDat ラッパーを生成する。 |
| `set_free_format()` | 67 | 新規 \`\`*.dat\`\` 作成時に使用する形式を設定する。 |
| `set_cfg_name()` | 83 | 読み書き対象の構成名を変更する。 |
| `init()` | 94 | *.dat を読み込むか、各形式クラスの初期値から新規作成する。 |
| `set_exp_filename()` | 173 | 実験ファイル、列順、使用点範囲を指定する。 |
| `set_xray_weights()` | 232 | 部分散乱重み付きの X 線 F(Q) ファイルを検証し、DAT に登録する。 |
| `is_free_format()` | 562 | 現在使用中の実体が自由形式かどうかを返す。 |

### モジュール関数 `main()`

- 定義位置：587 行
- 説明：自由形式 DAT を選択し、基本設定を書き込む利用例。

## ソースコードに基づく引数・戻り値一覧


### `RmcPotDat.__init__`

__init__| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `config` | `Optional[Config]` |
| `logger` | `Optional[XLogger]` |
| `cfg_name` | `Optional[str]` |
| `auto_write` | `bool` |
| `use_free_format` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat(20261116-081310).py:25`。

### `RmcPotDat.set_free_format`

set_free_format| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `use_free_format` | `bool` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat(20261116-081310).py:55`。

### `RmcPotDat.set_cfg_name`

set_cfg_name| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `cfg_name` | `str` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat(20261116-081310).py:71`。

### `RmcPotDat.init`

init| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `use_free_format` | `Optional[bool]` |
| `prefer_existing` | `bool` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat(20261116-081310).py:82`。

### `RmcPotDat.is_free_format`

is_free_format| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat(20261116-081310).py:155`。

### `main`

main| 引数 | 型注釈 |
|---|---|
| （なし） | — |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat(20261116-081310).py:181`。
