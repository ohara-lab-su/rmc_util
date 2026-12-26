# Classical potential API

Call these methods through `RmcPotDat`. The active DAT format determines
the implementation. See [using classical potentials](../potentials.md)
for executable selection and working input examples.

## Free-format DAT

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

## Fixed-format DAT

```{eval-rst}
.. automethod:: rmc_util.rmc_pot_dat_fixed.RmcPotDatFixed.set_tabulated_shik_potential
   :no-index:
```

```{eval-rst}
.. automethod:: rmc_util.rmc_pot_dat_fixed.RmcPotDatFixed.set_pair_potential
   :no-index:
```

## Calculate SHIK pair tables

```{eval-rst}
.. automethod:: rmc_util.potential_shik.ShikPotential.make_potential
   :no-index:
```
