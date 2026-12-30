# `rmc_util.rmc_pot_dat_fnc`

ソース: `src/rmc_util/rmc_pot_dat_fnc.py`

距離制約用の FNC ファイルは固定・自由 DAT で共通です。モード 1～3 で使う距離範囲と原子別の近接リストを扱います。DAT のモードを選ぶには共通の `RmcPotDat.set_fnc_switch()` を使います。 [DAT 側の設定](../guide/constraints.md#fnc-dat-api)

## クラス `FncNeighbour`

FNC に記録する近接原子 1 件を表す。

Attributes:
    atom_index: 相手原子の 1 始まり RMC index。
    constraint_type: 距離範囲表を参照する 1 始まりの制約タイプ番号。

## クラス `RmcPotDatFnc`

RMC_POT ``*.fnc`` ファイルを生成・編集する独立クラス。

低水準メソッドは最終構造の 1 始まり RMC 原子 index を直接扱う。
テンプレート用メソッドはローカル原子番号から RMC index への対応表を
明示的に展開するだけであり、元素名や原子間距離から結合を推定しない。

### `__init__(self, name: str, *, atom_count: Optional[int]=None, auto_write: bool=True, logger: Optional[XLogger]=None)`

既存の FNC ファイルを読み込むか、新規編集を準備する。

既存ファイルがある場合は、ファイルに記録された原子数を使う。新規で
原子数を指定し、``auto_write=True`` の場合は初期状態を直ちに保存する。

Args:
    name: 入出力先のパス。拡張子 ``.fnc`` は省略できる。
    atom_count: 新規 FNC が対応する CFG の総原子数。省略時は新規ファイルを
        初期化しない。
    auto_write: 編集後に自動保存するかどうか。
    logger: ログ出力先。省略時は XLogger を作成する。

Raises:
    ValueError: 新規の原子数が 1 未満、または既存 FNC が不正な場合。

### `path(self)`

現在の FNC の入出力パスを取得する。

Returns:
    コンストラクタで決まった入出力先のパス。

### `initialize(self, atom_count: int, *, title: Optional[str]=None, auto_write: Optional[bool]=None)`

制約を持たない原子表から編集を開始する。

距離範囲表を空にし、1 番から総原子数までの各原子に空の近接リストを作る。

Args:
    atom_count: 対応する CFG の総原子数。1 以上を指定する。
    title: ファイルの先頭行。None なら現在のタイトルを保持する。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 原子数が 1 未満の場合。

### `load(self)`

既存ファイルを読み込む。

タイトル、制約タイプごとの距離範囲、総原子数、原子別の近接情報を読み、
相互登録も含めて ``validate()`` で検証する。

Raises:
    FileNotFoundError: 読み込み対象のファイルが存在しない場合。
    ValueError: 必須レコードがない、値の並びが不正、または検証に失敗した場合。

### `write(self, out_name: Optional[str]=None)`

現在の内部状態をファイルへ書き出す。

相互登録も含めて ``validate()`` を実行し、全原子を番号順に出力する。
近接制約のない原子についても、原子番号と近接数 0 を記録する。

Args:
    out_name: 出力先のパス。拡張子 ``.fnc`` は省略できる。None なら現在の
        入出力先に保存する。

Raises:
    ValueError: 原子番号、制約タイプ、またはペアの相互登録が不正な場合。

### `set_title(self, title: str, *, auto_write: Optional[bool]=None)`

FNC ファイルの先頭行を設定する。

Args:
    title: ファイルの先頭行に書くタイトル。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

### `get_title(self)`

FNC のタイトルを取得する。

Returns:
    ファイルの先頭行に対応するタイトル文字列。

### `get_atom_count(self)`

FNC に設定された総原子数を取得する。

Returns:
    制約のない原子も含めた総原子数。初期化も読み込みもしていない場合は 0。

### `set_distance_range(self, constraint_type: int, rmin: float, rmax: float, *, auto_write: Optional[bool]=None)`

1 種類の制約タイプに距離範囲を設定する。

Args:
    constraint_type: 1 始まりの制約タイプ番号。新しい番号は末尾に連番で追加する。
    rmin: 許容距離の下限 [Å]。
    rmax: 許容距離の上限 [Å]。下限より大きい値を指定する。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 制約タイプ番号が 1 未満、連番を飛ばした追加、または下限が
        上限以上の場合。

### `set_distance_ranges(self, ranges: Union[Mapping[int, Tuple[float, float]], Sequence[Tuple[float, float]]], *, auto_write: Optional[bool]=None)`

距離範囲表全体を置き換える。

原子別の近接レコードは保持する。既存ペアが参照するタイプを含む範囲表を指定する。

Args:
    ranges: 1 始まりの連番をキーとする ``{制約タイプ番号: (下限, 上限)}``、
        または制約タイプ順に並べた ``(下限, 上限)`` の列。距離の単位は Å。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 番号が 1 からの連番でない、下限が上限以上、または自動保存時の
        検証で未定義の制約タイプを参照するペアがある場合。

### `get_distance_ranges(self)`

制約タイプごとの距離範囲を取得する。

Returns:
    1 始まりの制約タイプ番号をキー、``(下限, 上限)`` [Å] を値とする辞書のコピー。

### `set_atom_neighbours(self, atom_index: int, neighbours: Iterable[Union[FncNeighbour, Tuple[int, int]]], *, auto_write: Optional[bool]=None)`

指定原子の近接リストを置き換える。

同じ相手原子と制約タイプの組は 1 件にまとめる。相手側の近接リストは
この操作では更新されない。相互登録が揃ってから保存する。

Args:
    atom_index: 対象原子の 1 始まりの RMC 原子番号。
    neighbours: ``FncNeighbour`` または ``(相手原子番号, 制約タイプ番号)`` の列。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 原子番号が範囲外、制約タイプが未定義、または自動保存時の
        検証で相互登録が揃っていない場合。

### `get_atom_neighbours(self, atom_index: int)`

指定原子の近接リストを取得する。

Args:
    atom_index: 対象原子の 1 始まりの RMC 原子番号。

Returns:
    ``FncNeighbour`` のリストのコピー。登録がない場合は空リスト。

Raises:
    ValueError: 原子番号が範囲外の場合。

### `add_neighbour(self, atom_index: int, neighbour_index: int, constraint_type: int, *, reciprocal: bool=False, auto_write: Optional[bool]=None)`

指定原子の近接リストに相手原子を追加する。

片方向の追加を使う場合は ``auto_write=False`` で編集中の状態を保持し、
相互登録を揃えてから保存する。

Args:
    atom_index: 登録元原子の 1 始まりの RMC 原子番号。
    neighbour_index: 相手原子の 1 始まりの RMC 原子番号。
    constraint_type: あらかじめ定義した制約タイプ番号。
    reciprocal: True なら相手原子側にも同じ制約タイプで逆向きの登録を追加する。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 原子番号が範囲外、自己参照、制約タイプが未定義、同じ向きに
        異なるタイプで登録済み、または自動保存時の検証に失敗した場合。

### `add_pair(self, atom_index1: int, atom_index2: int, constraint_type: int, *, auto_write: Optional[bool]=None)`

原子対を両方向に登録する。

Args:
    atom_index1: 一方の原子の 1 始まりの RMC 原子番号。
    atom_index2: もう一方の原子の 1 始まりの RMC 原子番号。
    constraint_type: あらかじめ定義した制約タイプ番号。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 原子番号、制約タイプ、または既存ペアとの関係が不正な場合。

### `add_pairs(self, pairs: Iterable[Tuple[int, int, int]], *, auto_write: Optional[bool]=None)`

複数の原子対を両方向に登録する。

自動保存は全ペアの登録後に行う。途中の追加でエラーになった場合も、
それまでに追加したペアはメモリ上に残る。

Args:
    pairs: ``(RMC 原子番号1, RMC 原子番号2, 制約タイプ番号)`` の列。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: ペアに不正な原子番号や制約タイプがある場合。

### `remove_pair(self, atom_index1: int, atom_index2: int, *, reciprocal: bool=True, auto_write: Optional[bool]=None)`

指定した原子対の近接登録を削除する。

Args:
    atom_index1: 登録元原子の 1 始まりの RMC 原子番号。
    atom_index2: 相手原子の 1 始まりの RMC 原子番号。
    reciprocal: True なら相手原子側の逆向きの登録も削除する。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 原子番号が範囲外、または自動保存時の検証に失敗した場合。

### `clear_atom_neighbours(self, atom_index: int, *, reciprocal: bool=True, auto_write: Optional[bool]=None)`

指定原子の近接リストを空にする。

Args:
    atom_index: 対象原子の 1 始まりの RMC 原子番号。
    reciprocal: True なら、削除した近接リストにある相手原子側の逆向き登録も削除する。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 原子番号が範囲外、または自動保存時の検証に失敗した場合。

### `add_template_instance(self, local_pairs: Iterable[Tuple[int, int, int]], local_to_rmc: Mapping[int, int], *, auto_write: Optional[bool]=None)`

分子 1 個分の制約を CFG の原子番号に展開する。

Args:
    local_pairs: ``(分子内原子番号1, 分子内原子番号2, 制約タイプ番号)`` の列。
    local_to_rmc: 分子内原子番号から CFG の 1 始まりの RMC 原子番号への対応表。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 対応表に必要な原子がない、または展開先のペアが不正な場合。

### `add_template_instances(self, local_pairs: Iterable[Tuple[int, int, int]], instances: Iterable[Mapping[int, int]], *, auto_write: Optional[bool]=None)`

同じ分子内制約を複数の分子に展開する。

Args:
    local_pairs: 各分子に共通の ``(分子内原子番号1, 分子内原子番号2, 制約タイプ番号)`` の列。
    instances: 分子ごとの、分子内番号から RMC 原子番号への対応表の列。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 対応表に必要な原子がない、または展開先のペアが不正な場合。

### `add_group_complete_graph(self, atom_indices: Sequence[int], constraint_type: int, *, auto_write: Optional[bool]=None)`

指定された原子グループの全組合せに同じ距離制約を加える。

原子番号の組合せごとに両方向の近接登録を行う。

Args:
    atom_indices: グループ内の 1 始まりの RMC 原子番号の列。
    constraint_type: すべてのペアに使う、定義済みの制約タイプ番号。
    auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 原子番号が範囲外、同じ原子番号の重複により自己参照が生じる、
        または指定した制約タイプを登録できない場合。

### `validate(self, *, require_reciprocal: bool=True)`

現在の設定内容を検証する。

総原子数と全原子のレコード、制約タイプの連番、各近接原子番号と制約タイプの
参照、および原子ごとの同一近接登録の重複を検査する。

Args:
    require_reciprocal: True なら同じ制約タイプで逆向きにも登録されていることを確認する。

Raises:
    ValueError: 原子数が未設定、原子や制約タイプの番号が不正、
        または検証条件を満たさない近接登録がある場合。

### `as_pairs(self, *, unique: bool=True)`

登録済みの近接関係を原子対のリストとして取得する。

Args:
    unique: True なら、登録元の原子番号が相手より大きいレコードを除く。
        相互登録したペアは小さい原子番号からの向きだけが返る。

Returns:
    各要素が ``(登録元原子番号, 相手原子番号, 制約タイプ番号)`` のリスト。

## `main()`

SiO2 の小さな例を用いて ``sample.fnc`` を生成する。

実運用では、``atom_count`` と RMC 原子 index の組を対象構造に合わせて
置き換える。ここでは 1--2 と 1--3 を同じ距離制約タイプで相互登録する。


## 実装に基づく API 一覧


### `FncNeighbour` のメソッド

| メソッド | 定義位置 | 説明（docstring 冒頭） |
|---|---:|---|
| （公開メソッドなし） | — | — |

### `RmcPotDatFnc` のメソッド

| メソッド | 定義位置 | 説明（docstring 冒頭） |
|---|---:|---|
| `__init__()` | 42 | 既存の FNC ファイルを読み込むか、新規編集を準備する。 |
| `path()` | 94 | 現在の FNC の入出力パスを取得する。 |
| `initialize()` | 102 | 制約を持たない原子表から編集を開始する。 |
| `load()` | 131 | 既存ファイルを読み込む。 |
| `write()` | 208 | 現在の内部状態をファイルへ書き出す。 |
| `set_title()` | 257 | FNC ファイルの先頭行を設定する。 |
| `get_title()` | 267 | FNC のタイトルを取得する。 |
| `get_atom_count()` | 275 | FNC に設定された総原子数を取得する。 |
| `set_distance_range()` | 283 | 1 種類の制約タイプに距離範囲を設定する。 |
| `set_distance_ranges()` | 315 | 距離範囲表全体を置き換える。 |
| `get_distance_ranges()` | 349 | 制約タイプごとの距離範囲を取得する。 |
| `set_atom_neighbours()` | 357 | 指定原子の近接リストを置き換える。 |
| `get_atom_neighbours()` | 388 | 指定原子の近接リストを取得する。 |
| `add_neighbour()` | 403 | 指定原子の近接リストに相手原子を追加する。 |
| `add_pair()` | 438 | 原子対を両方向に登録する。 |
| `add_pairs()` | 465 | 複数の原子対を両方向に登録する。 |
| `remove_pair()` | 487 | 指定した原子対の近接登録を削除する。 |
| `clear_atom_neighbours()` | 513 | 指定原子の近接リストを空にする。 |
| `add_template_instance()` | 541 | 分子 1 個分の制約を CFG の原子番号に展開する。 |
| `add_template_instances()` | 569 | 同じ分子内制約を複数の分子に展開する。 |
| `add_group_complete_graph()` | 591 | 指定された原子グループの全組合せに同じ距離制約を加える。 |
| `validate()` | 617 | 現在の設定内容を検証する。 |
| `as_pairs()` | 653 | 登録済みの近接関係を原子対のリストとして取得する。 |

### モジュール関数 `main()`

- 定義位置：757 行
- 説明：SiO2 の小さな例を用いて ``sample.fnc`` を生成する。

## ソースコードに基づく引数・戻り値一覧


### `RmcPotDatFnc.__init__`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `name` | `str` |
| `atom_count` | `Optional[int]` |
| `auto_write` | `bool` |
| `logger` | `Optional[XLogger]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:39`。

### `RmcPotDatFnc.path`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Path`。定義位置: `rmc_pot_dat_fnc(10).py:84`。

### `RmcPotDatFnc.initialize`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `atom_count` | `int` |
| `title` | `Optional[str]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:92`。

### `RmcPotDatFnc.load`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:116`。

### `RmcPotDatFnc.write`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `out_name` | `Optional[str]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:186`。

### `RmcPotDatFnc.set_title`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `title` | `str` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:228`。

### `RmcPotDatFnc.get_title`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `str`。定義位置: `rmc_pot_dat_fnc(10).py:238`。

### `RmcPotDatFnc.get_atom_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fnc(10).py:246`。

### `RmcPotDatFnc.set_distance_range`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `constraint_type` | `int` |
| `rmin` | `float` |
| `rmax` | `float` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:254`。

### `RmcPotDatFnc.set_distance_ranges`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `ranges` | `Union[Mapping[int, Tuple[float, float]], Sequence[Tuple[float, float]]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:282`。

### `RmcPotDatFnc.get_distance_ranges`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Dict[int, Tuple[float, float]]`。定義位置: `rmc_pot_dat_fnc(10).py:309`。

### `RmcPotDatFnc.set_atom_neighbours`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `atom_index` | `int` |
| `neighbours` | `Iterable[Union[FncNeighbour, Tuple[int, int]]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:317`。

### `RmcPotDatFnc.get_atom_neighbours`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `atom_index` | `int` |

戻り値の型注釈: `List[FncNeighbour]`。定義位置: `rmc_pot_dat_fnc(10).py:341`。

### `RmcPotDatFnc.add_neighbour`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `atom_index` | `int` |
| `neighbour_index` | `int` |
| `constraint_type` | `int` |
| `reciprocal` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:353`。

### `RmcPotDatFnc.add_pair`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `atom_index1` | `int` |
| `atom_index2` | `int` |
| `constraint_type` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:381`。

### `RmcPotDatFnc.add_pairs`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `pairs` | `Iterable[Tuple[int, int, int]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:405`。

### `RmcPotDatFnc.remove_pair`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `atom_index1` | `int` |
| `atom_index2` | `int` |
| `reciprocal` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:421`。

### `RmcPotDatFnc.clear_atom_neighbours`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `atom_index` | `int` |
| `reciprocal` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:444`。

### `RmcPotDatFnc.add_template_instance`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `local_pairs` | `Iterable[Tuple[int, int, int]]` |
| `local_to_rmc` | `Mapping[int, int]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:469`。

### `RmcPotDatFnc.add_template_instances`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `local_pairs` | `Iterable[Tuple[int, int, int]]` |
| `instances` | `Iterable[Mapping[int, int]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:488`。

### `RmcPotDatFnc.add_group_complete_graph`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `atom_indices` | `Sequence[int]` |
| `constraint_type` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:507`。

### `RmcPotDatFnc.validate`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `require_reciprocal` | `bool` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:521`。

### `RmcPotDatFnc.as_pairs`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `unique` | `bool` |

戻り値の型注釈: `List[Tuple[int, int, int]]`。定義位置: `rmc_pot_dat_fnc(10).py:550`。

### `main`

| 引数 | 型注釈 |
|---|---|
| （なし） | — |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fnc(10).py:644`。

