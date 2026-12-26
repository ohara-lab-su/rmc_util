# rmc_util

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/rmc_util/en/)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/rmc_util/ja/)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.ja.html)

`rmc_util` は、RMC_POT の入力を作り、計算を実行して、散乱への適合と
構造を確認する Python パッケージです。RMC_POT の実行ファイルと、
初期配置の CFG、試料に対応する散乱データを用意します。

| 目的 | 使う機能 |
| --- | --- |
| 単独で RMC 計算を行う | `RmcPotDat` で DAT の条件を設定し、`python rmc.py` で実行 |
| 計算結果を調べる | `RmcPotFit` で実験値と計算値を比較し、`RmcPotHst` で評価関数の推移を確認 |
| RMC と DFT を交互に実行する | `rmc_dft` が RMC_POT と VASP を交互に起動し、`rmc_util` と `vasp_util` が各計算を担当 |

最初の一回は[計算の手順](tutorial/first_run.md)に沿って、CFG と DAT の
基底名、実行ファイル、実験データを対応させます。力場を使う場合は
[古典ポテンシャル](potentials.md)で、評価器に必要な入力を確認できます。

## 目的から探す

- [実例から始める](tutorial/dat_cases.md) — CCl₄ と Ar の固定・自由 DAT を Python で生成。
- [用途別 API](api/dat_methods.md) — 条件の設定順、引数と形式による違い。
- [連携手順](guide/integrations.md) — Packmol から初期構造、VASP への受け渡し、RMC–DFT の交互実行。
- [変更履歴](https://github.com/ohara-lab-su/rmc_util/blob/main/CHANGELOG.ja.md)

```{toctree}
:maxdepth: 2

利用ガイド <guide/index>
チュートリアル <tutorial/index>
古典ポテンシャル <potentials>
PuReMD 対応版の実装・復元 <puremd>
xreac の選定・実装・再現手順 <xreac>
API リファレンス <api/index>
RMC 理論・ファイル形式 <reference/index>
```
