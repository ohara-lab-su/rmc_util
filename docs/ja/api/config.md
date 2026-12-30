# `rmc_util.config`

ソース: `src/rmc_util/config.py`

## クラス `Config`

`Config` は計算の初期設定を保持します。配布の `rmc.py` は `Config("config.yml")` を
作り、同じ設定を `RmcPotDat` と `run_rmc_init()` に渡します。`cfg_name` は
入出力に共通の計算名の初期値です。例えば `aaa` なら `aaa.cfg` と `aaa.dat` を使います。
作図時の[出力ファイルの選択](util_resolve_plot_cfg_name.md)は作図スクリプトが行います。

新規 DAT では初期値を適用した後、スクリプトで指定した条件が優先されます。
既存 DAT は保存されている値を読みます。計算名や条件を変更しても `Config` の
初期値は変わりません。変更後の値は[編集中の DAT](dat_methods.md) から取得します。

### `__init__(self, yaml_path: Optional[str]=None, *, logger: Optional[XLogger]=None)`

`yaml_path` を渡すと、UTF-8 の YAML の各項目をこのインスタンスに設定します。
省略時はファイルを読みません。空の YAML では既定値を使います。
`logger` は読み込むファイルの場所を報告します。

### `load_yaml(cls, yaml_path=None)`

クラスメソッドです。YAML の各項目のうち、定義済みの設定項目のクラス既定値を更新します。
未知の項目は `NO SUCH VAR` と表示し、追加しません。引数を省略すると
`RMC_DFT_CONFIG_YAML` のパスを参照し、未設定なら何も読みません。
空の YAML を読み込むと `AttributeError` が発生します。
一つの計算にだけ設定を適用する場合は `Config("config.yml")` を使います。

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## 実装に基づく API 一覧


### `Config` のメソッド

| メソッド | 定義位置 | 説明 |
|---|---:|---|
| `__init__()` | 91 | インスタンスごとの初期設定を読み込む。 |
| `load_yaml()` | 112 | 定義済みの設定項目のクラス既定値を更新する。 |

## ソースコードに基づく引数・戻り値一覧


### `Config.__init__`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `yaml_path` | `Optional[str]` |
| `logger` | `Optional[XLogger]` |

戻り値の型注釈: `指定なし`。定義位置: `config.py:91`。

### `Config.load_yaml`

| 引数 | 型注釈 |
|---|---|
| `cls` | `指定なし` |
| `yaml_path` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `config.py:112`。

