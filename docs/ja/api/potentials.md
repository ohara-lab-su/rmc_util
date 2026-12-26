# 古典ポテンシャルの API

`RmcPotDat` から、開いている DAT の形式に応じて以下のメソッドを呼び出せます。
実行ファイルの選択と設定例は[古典ポテンシャルの使い方](../potentials.md)を
参照してください。

## 自由形式 DAT

```{eval-rst}
.. automethod:: rmc_util.rmc_pot_dat_free.RmcPotDatFree.set_puremd_potential
   :no-index:
```

```{eval-rst}
.. automethod:: rmc_util.rmc_pot_dat_free.RmcPotDatFree.set_lammps_potential
   :no-index:
```

```{eval-rst}
.. automethod:: rmc_util.rmc_pot_dat_free.RmcPotDatFree.set_lammps_shik_potential
   :no-index:
```

```{eval-rst}
.. automethod:: rmc_util.rmc_pot_dat_free.RmcPotDatFree.set_lammps_shik_debug
   :no-index:
```

```{eval-rst}
.. automethod:: rmc_util.rmc_pot_dat_free.RmcPotDatFree.set_tabulated_shik_potential
   :no-index:
```

```{eval-rst}
.. automethod:: rmc_util.rmc_pot_dat_free.RmcPotDatFree.set_pair_potential
   :no-index:
```

## 固定形式 DAT

```{eval-rst}
.. automethod:: rmc_util.rmc_pot_dat_fixed.RmcPotDatFixed.set_tabulated_shik_potential
   :no-index:
```

```{eval-rst}
.. automethod:: rmc_util.rmc_pot_dat_fixed.RmcPotDatFixed.set_pair_potential
   :no-index:
```

## SHIK の二体表を計算する

```{eval-rst}
.. automethod:: rmc_util.potential_shik.ShikPotential.make_potential
   :no-index:
```
