# `rmc_util.util.cfg2poscar`

ソース: `src/rmc_util/util/cfg2poscar.py`（定義行は `v0.3.0` 基準）

## `parse_elements(element_info: Optional[Union[str, Sequence[str]]]=None)`

この関数には docstring がありません。動作の詳細は実装を参照してください。

## `make_vasp_elements_line(elements: List[str])`

この関数には docstring がありません。動作の詳細は実装を参照してください。

## `cfg2poscar(cfg_name: str, vasp_name: Optional[str]=None, element_info: Optional[Union[str, Sequence[str]]]=None, logger: Optional[Any]=None)`

RMCPOT cfg 形式を poscar 形式にする
SAE を使わない独立版(noLIB)

Args:
    cfg_name (str):
    vasp_name (str):
    element_info (str or Sequence[str]):
    logger (Any):
Returns:
    bool:


## 実装に基づく API 一覧


### モジュール関数 `parse_elements()`

- 定義位置：45 行
- 説明：ソース内に説明なし

### モジュール関数 `make_vasp_elements_line()`

- 定義位置：100 行
- 説明：ソース内に説明なし

### モジュール関数 `cfg2poscar()`

- 定義位置：175 行
- 説明：RMCPOT cfg 形式を poscar 形式にする

## ソースコードに基づく引数・戻り値一覧


### `parse_elements`

| 引数 | 型注釈 |
|---|---|
| `element_info` | `Optional[Union[str, Sequence[str]]]` |

戻り値の型注釈: `Optional[List[str]]`。定義位置: `cfg2poscar.py:45`。

### `make_vasp_elements_line`

| 引数 | 型注釈 |
|---|---|
| `elements` | `List[str]` |

戻り値の型注釈: `str`。定義位置: `cfg2poscar.py:100`。

### `cfg2poscar`

| 引数 | 型注釈 |
|---|---|
| `cfg_name` | `str` |
| `vasp_name` | `Optional[str]` |
| `element_info` | `Optional[Union[str, Sequence[str]]]` |
| `logger` | `Optional[Any]` |

戻り値の型注釈: `bool`。定義位置: `cfg2poscar.py:175`。

(cif2vasp)=

## `rmc_util.util.cif2vasp.cif2vasp(cif_name, vasp_name=None, element_info=None, logger=None, *, sort_elements=False)`

CIF の格子と配置を読み、元素を指定順にまとめた VASP 5 形式の分率座標を書きます。

- `cif_name` は CIF の基底名または `.cif` 付きのファイル名です。
- `vasp_name` は出力基底名または `.vasp` 付きのファイル名です。省略時は入力と同じディレクトリと基底名を使います。
- `element_info` は元素記号のリスト、カンマ区切り文字列、または元素順を記したファイル名です。省略時は CIF の原子サイトで各元素が最初に現れる順です。原子数と座標は対称操作を適用して展開した単位胞から得ます。
- `sort_elements=True` は従来の元素記号の英字順を使います。`element_info` と併用すると `ValueError` を送出します。
- CIF のサイトから元素順を一意に決められない場合は、`element_info` または `sort_elements=True` を指定します。サイト占有率が 1 でない場合、同じ位置に複数のサイトがある場合、または元素指定が構造と一致しない場合は `ValueError` を送出し、出力前に止まります。正常に書き出した場合は `True` を返します。

```python
from rmc_util.util.cif2vasp import cif2vasp

cif2vasp("sample.cif", "aaa.vasp", element_info=["Ni", "Fe", "O"])
```
