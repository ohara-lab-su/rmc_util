# rmc_util

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/rmc_util/en/)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/rmc_util/ja/)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Frmc_util-181717?logo=github)](https://github.com/ohara-lab-su/rmc_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/rmc_util/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.ja.html)

`rmc_util` は、**統合計算ツール RMC–DFT の RMC_POT 側を担う Python パッケージ**です。RMC–DFT は、実験データに基づく RMC 構造モデリングを、DFT による構造緩和、機械学習ポテンシャル、古典分子動力学（MD）と組み合わせることを目指します。

現在は `rmc_dft` が RMC_POT と VASP を交互に実行し、`rmc_util` は RMC 側の入力、実行、解析と単独用の CFG 読み込みを担います。相互変換は `rmc_dft` が接続します。RMC_POT の単独計算にも使えます。 [目的・設計と実装範囲](guide/architecture.md#rmc-dft-design)

連成を制御する `rmc_dft` と、VASP 側を分離した `vasp_util` も公開しています。 [rmc_dft（PyPI）](https://pypi.org/project/rmc-dft/) · [vasp_util（PyPI）](https://pypi.org/project/vasp-util/) · [尾原研究室のソフトウェア](https://ohara-lab-su.github.io/index.ja.html)

v0.1.28 では、固定・自由 DAT の即時保存と一括保存を揃えました。 {ref}`DAT の保存と設定順 <rmc-dat-save-order>`

v0.1.27 では、CIF→POSCAR 変換の既定の元素順を CIF の原子サイトでの初出順に変更しました。従来の英字順は `--sort` で指定できます。 [構造変換コマンド](guide/installation.md#structure-conversion)

[構造変換](guide/installation.md#structure-conversion) · {ref}`X 線の設定例 <xray-weights>` · [FNC の設定](guide/constraints.md#fnc-dat-api) · [非周期の計算例](guide/input.md#noper-calculation)

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

**v0.2.4** では、PuReMD の QEq 警告を受けたときの動作を自由形式 DAT で選べます。
[対応する実行ファイルと設定方法](puremd.md)

**v0.2.1** `rmc_util` に xreac 0.10.0 を使う周期系の ReaxFF 評価器と常駐 worker を追加しました。試行中に全系エネルギーを評価できるよう、RMC_POT++ v2023.1 の C++ ソースを変更し、`rmc_util` 対応版を作成しました。 [xreac の選定・実装・再現手順](xreac.md)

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
