# `rmc_util.config`

ソース: `src/rmc_util/config.py`

## クラス `Config`

ソースにクラス説明の docstring はありません。

### `__init__(self, yaml_path: Optional[str]=None, *, logger: Optional[XLogger]=XLogger())`

Args:
    yaml_path (str):
    logger (XLogger):

### `load_yaml(cls, yaml_path=None)`

このメソッドには docstring がありません。動作の詳細は実装を参照してください。


<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

### `resolve_plot_cfg_name(cls, result_suffix: str) -> str`

現在の作業ディレクトリで必要な出力を探し、計算名を返します。
対象拡張子の `aaa.*` を優先します。詳しい選択順は
[インストールガイド](../guide/installation.md) を参照してください。

## 実装に基づく API 一覧


### `Config` のメソッド

| メソッド | 定義位置 | 説明（docstring 冒頭） |
|---|---:|---|
| `resolve_plot_cfg_name()` | 91 | 作図する計算名を選ぶ。 |
| `__init__()` | 132 | Args: |
| `load_yaml()` | 151 | ソース内に説明なし |

## ソースコードに基づく引数・戻り値一覧


### `Config.__init__`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `yaml_path` | `Optional[str]` |
| `logger` | `Optional[XLogger]` |

戻り値の型注釈: `指定なし`。定義位置: `config.py:132`。

### `Config.load_yaml`

| 引数 | 型注釈 |
|---|---|
| `cls` | `指定なし` |
| `yaml_path` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `config.py:151`。

