# `rmc_util.util.poscar2cfg`

ソース: `src/rmc_util/util/poscar2cfg.py`

VASP4 と VASP5 の Direct・Cartesian 入力に対応します。型別原子数と
座標ブロックの順が CFG の型順になります。POSCAR の分率座標への変換は
`vasp_util.VaspPoscar`、CFG の書き出しは `rmc_dft` が担当します。

追加依存は [セットアップガイド](../guide/installation.md#structure-conversion)を参照してください。

## 関数

- `contcar2cfg(cfg_name, logger=None)` は作業ディレクトリの `CONTCAR` を読みます。
- `poscar2cfg(cfg_name, poscar_name=None, logger=None)` は指定された入力を読みます。
  入力名を省略すると作業ディレクトリの `POSCAR` を使います。
- `vasp2cfg(vasp_name, cfg_name=None, logger=None)` は `<vasp_name>.vasp` を読みます。
  `cfg_name` を省略すると入力と同じ基底名を使います。

書き出しに成功すると `True`、入力がないか開けない場合は `False` を返します。

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
