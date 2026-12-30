# API リファレンス

RMC_UTIL の公開クラス、関数、メソッドの仕様を示します。引数の既定値と型注釈は各 API の定義に従います。

```{toctree}
:maxdepth: 2

Python API（自動生成） <generated/modules>

implementation_index

config
install
rmc_pot
rmc_pot_dat
dat_methods
rmc_pot_dat_fixed
rmc_pot_dat_free
rmc_pot_dat_fnc
rmc_pot_dat_top
rmc_pot_fit
rmc_pot_hst
rmc_pot_log
rmc_pot_ppcf
rmc_pot_snc
runners_run_rmc
util_zeolite
util_poscar2cfg
util_cfg2poscar
util_ensure_vasp5_format
util_find_next_log_index
util_resolve_plot_cfg_name
util_gromacs_top_to_rmc_top
```

## API の読み方

`rmc.py` から使う場合は、[DAT の用途別 API](dat_methods.md) から目的を選びます。
`rmc_init.py` が受け取る [RmcPotDat](rmc_pot_dat.md) に対し、`init()` で形式を
選んでから条件を設定します。例えば、配位数ごとの割合を指定する呼び出しは共通です。
[同じ条件を二つの形式で書いた例](../guide/constraints.md)では、中心原子と近接範囲、
配位数の分布が DAT のどの値になるかを確認できます。

自動生成 API には Python 内の説明が掲載されます。[固定形式](rmc_pot_dat_fixed.md)
の `get_time_and_save()` と `get_exp_filename()` の説明には旧記述が残っています。
RMC_POT v2023.1 マニュアル II.C で、9行目の保存間隔は**分**です。10行目の先頭4値は
実験系列の件数です。1件の長さは GR 6行、ND 9行、XRD 8行、EXAFS 10行です。
[自由形式](rmc_pot_dat_free.md)では実験ごとに `[ EXP ]` を使います。

[RmcPot](rmc_pot.md) は実行と前後処理を、[run_rmc()](runners_run_rmc.md) は
反復と退避の選択を扱います。結果の読み方は [ログ](rmc_pot_log.md)、
[履歴](rmc_pot_hst.md)、[フィット](rmc_pot_fit.md)、
[部分対相関](rmc_pot_ppcf.md) を参照してください。
