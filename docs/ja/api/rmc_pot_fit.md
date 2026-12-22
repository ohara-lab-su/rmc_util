# `rmc_util.rmc_pot_fit`

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

ソース `src/rmc_util/rmc_pot_fit.py`

## クラス `RmcPotFit`

RMC_POT の `.fit` を読み込み、各表をファイル順に保持します。
`datasets[データセット名][列見出し]` で元の数値列を参照できます。

### `__init__(self, *, fit_name: Optional[str] = None, cfg_name: Optional[str] = None, config: Optional[Config] = None, logger: Optional[Any] = None)`

`fit_name` は拡張子付きのファイル名、`cfg_name` は計算名です。
`config` は計算名の既定値、`logger` は出力先を指定します。

### `read_fit(self, filename: Optional[str] = None) -> bool`

全データセットを読み取り、成功時は `True` を返します。ファイル名を
省略すると初期化時のファイル名を使います。

### `get_column(self, column: Union[str, int] = 2, *, dataset: Optional[str] = None) -> List[float]`

列見出しまたは1から始まる列番号で取り出します。既定は最初の表の第2列です。
`dataset` は `datasets` のキーで指定します。

### `get_S_calc()` / `get_S_exp()` / `get_S_exp_original()` / `as_dict()`

最初の F(Q) 表から従来どおり F(Q) + 1 を返します。F(Q) 表がない場合は
最初の S(Q) 表の対応する計算・実験列を返します。`as_dict()` は
従来のキーで散乱データを返します。
