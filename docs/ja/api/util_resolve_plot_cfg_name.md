# `rmc_util.util.resolve_plot_cfg_name`

<!-- K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## `resolve_plot_cfg_name(result_suffix: str) -> str`

作図スクリプトで計算名を省略したときに、現在のフォルダーにある出力の
拡張子を指定し、計算名を取得します。`plot_fit.py` は `.fit`、`plot_hst.py` は
`.hst`、`plot_ppcf.py` と `plot_ppcf2.py` は `.ppcf` を渡します。
計算名を明示したときはその名前を使います。

```python
from rmc_util.util.resolve_plot_cfg_name import resolve_plot_cfg_name

cfg_name = resolve_plot_cfg_name(".fit")
```

例えば、`sample.dat` と `sample.fit` があり、次の1、2に該当せず、
同名の出力がある DAT がほかになければ、`"sample"` を返します。
ファイル名だけを照合し、DAT の内容は読み書きしません。

1. 指定の拡張子を持つ `aaa` の出力があれば、`"aaa"` を返します。
2. `config.yml` に `cfg_name` が明記され、対応する出力があれば、その名前を返します。
3. 同じ計算名の DAT と出力が一組だけあれば、その名前を返します。
4. 対象の出力が一つだけなら、拡張子を除いた名前を返します。

出力がなければ `FileNotFoundError`、複数残れば候補を添えた `ValueError` になります。
複数の候補から選ぶ方法は[作図スクリプトの使い方](../guide/installation.md)を参照してください。
