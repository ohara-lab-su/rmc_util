# rmc_util

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/rmc_util/en/)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/rmc_util/ja/)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.ja.html)

`rmc_util` は、**統合計算ツール RMC–DFT の RMC_POT 側を担う Python パッケージ**です。RMC–DFT は、実験データに基づく RMC 構造モデリングを、DFT による構造緩和、機械学習ポテンシャル、古典分子動力学（MD）と組み合わせることを目指します。

現在は `rmc_dft` が RMC_POT と VASP を交互に実行し、`rmc_util` は RMC 側の入力、実行、解析と単独用の CFG 読み込みを担います。相互変換は `rmc_dft` が接続します。RMC_POT の単独計算にも使えます。 [目的・設計と実装範囲](guide/architecture.md#rmc-dft-design)

連成を制御する `rmc_dft` と、VASP 側を分離した `vasp_util` も公開しています。 [rmc_dft（PyPI）](https://pypi.org/project/rmc-dft/) · [vasp_util（PyPI）](https://pypi.org/project/vasp-util/) · [尾原研究室のソフトウェア](https://ohara-lab-su.github.io/index.ja.html)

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
