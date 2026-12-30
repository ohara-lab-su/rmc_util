# `rmc_util.rmc_pot_log`

ソース: `src/rmc_util/rmc_pot_log.py`

## クラス `RmcPotLog`

RMC_POTのログファイルを読み込み、計算状況と統計値を取得するクラスです。

### `__init__(self, config: Optional[Config]=None, logger: Optional[XLogger]=None, *, cfg_name: Optional[str]=None, log_filename: Optional[str]=None)`

config インスタンスを与えると、cfg_name はいらない

Args:
    config (Config): 全てインスタンスが同じ Config()
    logger (XLogger): 全てのインスタンスが同じ XLogger()
    cfg_name (str):
    log_filename (str): jobファイル中にRMCのログを垂れ流した時はそれを書く
                        この指定がない時は cfg_name.log がログファイルとなる

### `load_log(self, log_filename: str=None)`

log ファイルが存在するなら読み込み、
self._log_lines に保存する。
(保存される内容はファイル全てなので、ファイルの中身は実はどうでもいい)

### `set_cfg_name(self, cfg_name: str)`



### `get_cfg_name(self)`



### `is_finished(self)`

ログの「最後の RMC パート」が正常終了しているかを判定する。

- RMC パートが一度も現れない       → False
- 最後の RMC パートが start のみ   → False
- 最後の RMC パートが start〜end   → True

ここでの「最後」は、ログの末尾から見て最後に現れた
RMC_POT++ program ... の開始ブロックを意味する。

### `get_num_rmc_block(self)`

ログ中に出現した RMC パートの個数（開始ブロックの個数）を返す。
未完のブロックも 1 と数える。

### `get_num_rmc_loop(self, block_index: int)`

RMC ブロック内での loop 数の数
Args:
    block_index:

Returns:

### `get_generated(self, block: int, loop: int)`



### `get_tried(self, block: int, loop: int)`



### `get_accepted(self, block: int, loop: int)`



### `get_chi2_tot(self, block: int, loop: int)`

Hst 側に合わせて golbal -> tot に名前を変える
(意味が変わってしまうかもしれないので注意)

おそらく
log側 (global)
hst側 (total)
で同じものを指している

Args:
    block:
    loop:

Returns:

### `get_chi2_dataset(self, block: int, loop: int)`

Golobal に対して、データーセット別の意味で dataset

もともと、
hst 側では set1(特定セット)
log 側では dataset(個別セット)
統計集団が異なる可能性があるので注意

Args:
    block:
    loop:

Returns:

### `get_rw(self, block: int, loop: int)`



### `get_tried_per_generated(self, block: int, loop: int)`



### `get_accepted_per_tried(self, block: int, loop: int)`



### `clear(self, cfg_name: str)`

rmc_pot の出力ファイルを消す

Args:
    cfg_name (str):

Returns:

### `remove_file(self, filename: str)`

現在の作業ディレクトリ（スクリプト実行フォルダ）にある指定ファイルを削除する。

Args:
    filename (str): 削除するファイル名（相対/絶対どちらでも可）

### `collect_result(self)`



### `backup_result(self, log_dir: Optional[str]=None, cfg_name: Optional[str]=None)`

Copy RMC log files to the specified directory.

Args:
    log_dir (str): Directory to copy the log files to.
    cfg_name (str): Name of the configuration file.


## API 一覧

### `RmcPotLog` のメソッド

| メソッド | 定義位置 | 説明（docstring 冒頭） |
|---|---:|---|
| `__init__()` | 23 | config インスタンスを与えると、cfg_name はいらない |
| `load_log()` | 79 | log ファイルが存在するなら読み込み、 |
| `set_cfg_name()` | 114 | — |
| `get_cfg_name()` | 124 | — |
| `is_finished()` | 536 | ログの「最後の RMC パート」が正常終了しているかを判定する。 |
| `get_num_rmc_block()` | 567 | ログ中に出現した RMC パートの個数（開始ブロックの個数）を返す。 |
| `get_num_rmc_loop()` | 575 | RMC ブロック内での loop 数の数 |
| `get_generated()` | 599 | — |
| `get_tried()` | 609 | — |
| `get_accepted()` | 619 | — |
| `get_chi2_tot()` | 629 | Hst 側に合わせて golbal -> tot に名前を変える |
| `get_chi2_dataset()` | 651 | Golobal に対して、データーセット別の意味で dataset |
| `get_rw()` | 672 | — |
| `get_tried_per_generated()` | 678 | — |
| `get_accepted_per_tried()` | 692 | — |
| `clear()` | 710 | rmc_pot の出力ファイルを消す |
| `remove_file()` | 755 | 現在の作業ディレクトリ（スクリプト実行フォルダ）にある指定ファイルを削除する。 |
| `collect_result()` | 774 | — |
| `backup_result()` | 777 | Copy RMC log files to the specified directory. |

## 引数・戻り値の型注釈

### `RmcPotLog.__init__`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `config` | `Optional[Config]` |
| `logger` | `Optional[XLogger]` |
| `cfg_name` | `Optional[str]` |
| `log_filename` | `Optional[str]` |

戻り値の型注釈: `None`。定義位置: `src/rmc_util/rmc_pot_log.py:23`。

### `RmcPotLog.load_log`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `log_filename` | `str` |

戻り値の型注釈: `None`。定義位置: `src/rmc_util/rmc_pot_log.py:79`。

### `RmcPotLog.set_cfg_name`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `cfg_name` | `str` |

戻り値の型注釈: `None`。定義位置: `src/rmc_util/rmc_pot_log.py:114`。

### `RmcPotLog.get_cfg_name`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `str`。定義位置: `src/rmc_util/rmc_pot_log.py:124`。

### `RmcPotLog.is_finished`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `src/rmc_util/rmc_pot_log.py:536`。

### `RmcPotLog.get_num_rmc_block`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `src/rmc_util/rmc_pot_log.py:567`。

### `RmcPotLog.get_num_rmc_loop`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `block_index` | `int` |

戻り値の型注釈: `int`。定義位置: `src/rmc_util/rmc_pot_log.py:575`。

### `RmcPotLog.get_generated`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `block` | `int` |
| `loop` | `int` |

戻り値の型注釈: `Optional[int]`。定義位置: `src/rmc_util/rmc_pot_log.py:599`。

### `RmcPotLog.get_tried`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `block` | `int` |
| `loop` | `int` |

戻り値の型注釈: `Optional[int]`。定義位置: `src/rmc_util/rmc_pot_log.py:609`。

### `RmcPotLog.get_accepted`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `block` | `int` |
| `loop` | `int` |

戻り値の型注釈: `Optional[int]`。定義位置: `src/rmc_util/rmc_pot_log.py:619`。

### `RmcPotLog.get_chi2_tot`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `block` | `int` |
| `loop` | `int` |

戻り値の型注釈: `Optional[float]`。定義位置: `src/rmc_util/rmc_pot_log.py:629`。

### `RmcPotLog.get_chi2_dataset`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `block` | `int` |
| `loop` | `int` |

戻り値の型注釈: `Optional[float]`。定義位置: `src/rmc_util/rmc_pot_log.py:651`。

### `RmcPotLog.get_rw`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `block` | `int` |
| `loop` | `int` |

戻り値の型注釈: `Optional[float]`。定義位置: `src/rmc_util/rmc_pot_log.py:672`。

### `RmcPotLog.get_tried_per_generated`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `block` | `int` |
| `loop` | `int` |

戻り値の型注釈: `Optional[float]`。定義位置: `src/rmc_util/rmc_pot_log.py:678`。

### `RmcPotLog.get_accepted_per_tried`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `block` | `int` |
| `loop` | `int` |

戻り値の型注釈: `Optional[float]`。定義位置: `src/rmc_util/rmc_pot_log.py:692`。

### `RmcPotLog.clear`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `cfg_name` | `str` |

戻り値の型注釈: `None`。定義位置: `src/rmc_util/rmc_pot_log.py:710`。

### `RmcPotLog.remove_file`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `filename` | `str` |

戻り値の型注釈: `bool`。定義位置: `src/rmc_util/rmc_pot_log.py:755`。

### `RmcPotLog.collect_result`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `src/rmc_util/rmc_pot_log.py:774`。

### `RmcPotLog.backup_result`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `log_dir` | `Optional[str]` |
| `cfg_name` | `Optional[str]` |

戻り値の型注釈: `指定なし`。定義位置: `src/rmc_util/rmc_pot_log.py:777`。

