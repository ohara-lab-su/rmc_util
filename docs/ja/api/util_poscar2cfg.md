# `rmc_util.util.poscar2cfg`

ソース: `src/rmc_util/util/poscar2cfg.py`

Direct と Cartesian の POSCAR をそのまま入力できます。変換時は `rmc_dft` が `VaspPoscar` に POSCAR の読み込みと分率座標への変換を任せ、`rmc_dft` の `poscar2cfg()` が従来の換算式と書式で CFG を書き出します。

## `contcar2cfg(cfg_name: str, logger: Optional[Any]=None)`

2025.10.29 update CONTCAR タイプ対応
コア部分を分離

Args:
    cfg_name (str):  CFG 保存用の名前
    logger (str):

Returns:

## `poscar2cfg(cfg_name: str, poscar_name: Optional[str]=None, logger: Optional[Any]=None)`

2025.10.29 update CONTCAR タイプ対応
コア部分を分離

Args:
    cfg_name (str): CFG 保存用の名前
    poscar_name (str):
    logger (Any):

Returns:

## `vasp2cfg(vasp_name: str, cfg_name: str=None, logger: Optional[Any]=None)`

2025.10.29 update CONTCAR タイプ対応

*) poscar2cfg ではなく vasp2cfg にしているのは
   poscar --> xxx.cfg ではなく
   xxx.vasp --> xxx.cfg を意図しているから

Args:
    cfg_name (str): cfg_name.vasp ファイルを読み込む(POSCAR相当)
                    もし、cfg_name.vasp ファイルが存在しなければ
                    CONTCAR を読み込む
    vasp_name (str):
    logger:

Returns:

## 実装に基づく API 一覧


### モジュール関数 `contcar2cfg()`

- 定義位置：42 行
- 説明：2025.10.29 update CONTCAR タイプ対応

### モジュール関数 `poscar2cfg()`

- 定義位置：67 行
- 説明：2025.10.29 update CONTCAR タイプ対応

### モジュール関数 `vasp2cfg()`

- 定義位置：98 行
- 説明：2025.10.29 update CONTCAR タイプ対応

## ソースコードに基づく引数・戻り値一覧


### `contcar2cfg`

| 引数 | 型注釈 |
|---|---|
| `cfg_name` | `str` |
| `logger` | `Optional[Any]` |

戻り値の型注釈: `指定なし`。定義位置: `poscar2cfg(8).py:42`。

### `poscar2cfg`

| 引数 | 型注釈 |
|---|---|
| `cfg_name` | `str` |
| `poscar_name` | `Optional[str]` |
| `logger` | `Optional[Any]` |

戻り値の型注釈: `bool`。定義位置: `poscar2cfg(8).py:67`。

### `vasp2cfg`

| 引数 | 型注釈 |
|---|---|
| `vasp_name` | `str` |
| `cfg_name` | `str` |
| `logger` | `Optional[Any]` |

戻り値の型注釈: `指定なし`。定義位置: `poscar2cfg(8).py:98`。
