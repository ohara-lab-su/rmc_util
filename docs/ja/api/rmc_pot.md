# `rmc_util.rmc_pot`

ソース: `src/rmc_util/rmc_pot.py`

## クラス `RmcPot`

Utility class for managing and running local RMC commands.
And parsing configuration files.

### `__init__(self, *, rmc_log: Optional[RmcPotLog]=None, rmc_dat: Optional[RmcPotDat]=None, config: Optional[Config]=None, cfg_name: Optional[str]=None, use_free_format: bool=False, logger: Optional[XLogger]=None)`

config インスタンスを与えると、cfg_name はいらない

Args:
    rmc_log: RMC_POT のログ処理用のインスタンス
    rmc_dat: RMC_POT のDAT処理用のインスタンス
    config (Config): 全てのインスタンスが同じ Config()
    logger (XLogger): 全てインスタンスが同じ XLogger()
    cfg_name (str): cfg-filename

### `rmc_dat(self)`

このメソッドには docstring がありません。動作の詳細は実装を参照してください。

### `set_cfg_name(self, cfg_name: str)`

このメソッドには docstring がありません。動作の詳細は実装を参照してください。

### `set_tag(self, tag_name: str, *args)`

RmcPotData 側の set_xxx メソッドを呼び出す互換I/F。

Args:
    tag_name (str): タグ名（例: 'cutoffs', 'potential'）
    *args: set_xxx に渡す引数

### `get_tag(self, tag_name: str, *args)`

RmcPotData 側の get_xxx メソッドを呼び出す互換I/F。

Args:
    tag_name (str): タグ名（例: 'cutoffs', 'potential'）
    *args: get_xxx に渡す引数（必要な場合）

Returns:
    Any: 対応する get_xxx の戻り値

### `init(self, cfg_name: str)`

従来のスクリプトとの互換用で、`cfg_name` を受け取って何もせずに戻る。
RMC–DFT の初期構造が VASP 形式の場合は、RMC の実行前に CFG を用意する。

### `preprocess(self)`

実行ディレクトリに同じ基底名の `.cfg` と `.dat` があるかを調べる。
`Config.element_info` が文字列なら、指定したファイル（既定は `label.txt`）も必要になる。

DAT で実験データを使う場合は、`get_exp_filename()` で得たファイル名
（例 `fesi04_smbt-rmc.txt`）を実行ディレクトリから確認する。
全てのデータ種別が無効なら、実験ファイルの検査は省略する。
必要なファイルが揃えば `True`、不足する場合や実験ファイル名を取得できない場合は
`False` を返す。初期構造の変換は行わない。

### `postprocess(self, log_dir: Optional[str]=None, cfg_name: Optional[str]=None, element_info: Optional[Union[str, Sequence[str]]]=None)`

計算結果を `collect_result()` で集め、`backup_result()` で退避する。
`log_dir` の既定値は `Config.rmc_log_dir`、`cfg_name` は初期化時の基底名である。
`element_info` は旧版との互換用で、退避には使わない。処理が完了すると `True` を返す。

RMC–DFT で次の VASP 計算に渡す POSCAR は、`rmc_dft.runners.run_rmc` が
`cfg2poscar()` に元素情報を渡して作成する。VASP 4 形式を経て VASP 5 形式に直す
従来の二段階の変換は不要である。

### `check_fnc_cutoff_consistency(self, cfg_name: Optional[str]=None)`

RMC_POT 実行前に、*.fnc の rmin と *.dat の hard-sphere cutoff の
整合性を確認する。

FNC の constraint type 番号と原子種ペアを固定対応させず、
*.fnc に記録された実際の原子 index ペアと *.cfg の原子種別ブロックから
対応する RMC 原子タイプを決定する。

DAT のモードにかかわらず、同名の距離制約用 `.fnc` がある場合に検査します。DAT の各原子タイプ対の数値カットオフに対し、対応する FNC の下限がそれ以上であることを確認します。

- `cfg_name` は DAT、FNC、CFG 共通のベース名です。省略時は現在の構成名を使います。
- 検査に成功した場合、または FNC がなく検査を省略した場合は `True` を返します。入力を取得できないか整合性を満たさない場合は `False` を返します。

### `run(self, cfg_name: Optional[str]=None, blocking: Optional[bool]=True, save_stdout: Optional[bool]=True)`

`cfg_name` を省くとインスタンスの基底名を使います。`save_stdout=True` で出力をログに保存します。
既定の `blocking=True` では正常終了時に `True`、終了コードが非ゼロの場合は `False` を返します。
`blocking=False` の `True` は起動できたことだけを示します。

### `ensure_vasp5_format(poscar_name: str, element_info: Optional[str]=None, logger: XLogger=XLogger())`

`poscar_name` で指定したファイルの **6行目を上書き** します。
`element_info` に元素名を型順に並べたファイルを指定すると、その先頭行を使います。
省略時は `label.txt` を読みます。`logger` は処理結果の記録先です。
書き込みに成功すると `True`、元素名ファイルがない場合や6行目がない場合は `False` を返します。

VASP4 形式で6行目に原子数があると、その原子数が失われます。
CFG から元素名付きで出力する場合は、変換時に `cfg2poscar()` の `element_info` を指定します。

## CFG から POSCAR への変換

`rmc_util.util.cfg2poscar` の関数 `cfg2poscar(cfg_name, vasp_name=None, element_info=None, logger=None)` を使います。
入力と出力は拡張子を除いた基底名で指定します。`vasp_name` を省くと入力と同じ基底名の
`.vasp` に保存します。`element_info` に CFG 型順の元素記号（例 `["Fe", "Si"]`）を
指定すると元素行を出力し、省略すると VASP4 形式になります。

## 実装に基づく API 一覧


### `RmcPot` のメソッド

| メソッド | 定義位置 | 説明（docstring 冒頭） |
|---|---:|---|
| `__init__()` | 31 | config インスタンスを与えると、cfg_name はいらない |
| `rmc_dat()` | 111 | ソース内に説明なし |
| `set_cfg_name()` | 115 | ソース内に説明なし |
| `set_tag()` | 135 | RmcPotData 側の set_xxx メソッドを呼び出す互換I/F。 |
| `get_tag()` | 151 | RmcPotData 側の get_xxx メソッドを呼び出す互換I/F。 |
| `init()` | 170 | RMC-DFT は RMC から始める。しかし構造ファイルは VASP ベースから |
| `preprocess()` | 180 | RMC_POT の実行前に必要な入力ファイルを検査する。 |
| `postprocess()` | 264 | 後処理 |
| `check_fnc_cutoff_consistency()` | 305 | RMC_POT 実行前に、*.fnc の rmin と *.dat の hard-sphere cutoff の |
| `run()` | 703 | RMC を実行する |
| `ensure_vasp5_format()` | 845 | RMC_POT には元素種の情報がなくて、VASP4 の POSCAR 相当のものしか |

## ソースコードに基づく引数・戻り値一覧


### `RmcPot.__init__`

__init__| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `rmc_log` | `Optional[RmcPotLog]` |
| `rmc_dat` | `Optional[RmcPotDat]` |
| `config` | `Optional[Config]` |
| `cfg_name` | `Optional[str]` |
| `use_free_format` | `bool` |
| `logger` | `Optional[XLogger]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot(20261116-081310).py:34`。

### `RmcPot.rmc_dat`

rmc_dat| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `rmc_pot(20261116-081310).py:114`。

### `RmcPot.set_cfg_name`

set_cfg_name| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `cfg_name` | `str` |

戻り値の型注釈: `指定なし`。定義位置: `rmc_pot(20261116-081310).py:117`。

### `RmcPot.set_tag`

set_tag| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `tag_name` | `str` |
| `args` | `指定なし` |

戻り値の型注釈: `None`。定義位置: `rmc_pot(20261116-081310).py:132`。

### `RmcPot.get_tag`

get_tag| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `tag_name` | `str` |
| `args` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `rmc_pot(20261116-081310).py:148`。

### `RmcPot.init`

init| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `cfg_name` | `str` |

戻り値の型注釈: `指定なし`。定義位置: `rmc_pot(20261116-081310).py:167`。

### `RmcPot.preprocess`

preprocess| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot(20261116-081310).py:181`。

### `RmcPot.postprocess`

postprocess| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `log_dir` | `Optional[str]` |
| `cfg_name` | `Optional[str]` |
| `element_info` | `Optional[Union[str, Sequence[str]]]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot(20261116-081310).py:261`。

### `RmcPot.check_fnc_cutoff_consistency`

check_fnc_cutoff_consistency| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `cfg_name` | `Optional[str]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot(20261116-081310).py:342`。

### `RmcPot.run`

run| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `cfg_name` | `Optional[str]` |
| `blocking` | `Optional[bool]` |
| `save_stdout` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot(20261116-081310).py:729`。

### `RmcPot.ensure_vasp5_format`

ensure_vasp5_format| 引数 | 型注釈 |
|---|---|
| `poscar_name` | `str` |
| `element_info` | `Optional[str]` |
| `logger` | `XLogger` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot(20261116-081310).py:839`。

### CFG から VASP 形式への変換

`rmc_util.util.cfg2poscar.cfg2poscar()` を使うと、CFG から名前付き `.vasp` を作成できます。作業用 `POSCAR` が必要な場合は、変換が成功した後、呼び出し元で配置します。
