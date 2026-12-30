# 計算結果の解析

RMC_UTIL では、RMC_POT の出力ファイルを種類ごとのクラスで読み取ります。ファイルの存在と読込み可否、計算の終了状態、実験データへの適合度、構造制約の充足はそれぞれ別に確認します。

| クラス | 対象ファイル | 解析内容 |
| --- | --- | --- |
| `RmcPotLog` | ログ | 計算ブロック、移動の生成・試行・受理回数、χ²、Rw、終了状態 |
| `RmcPotHst` | `.hst` | χ²履歴、移動受理率、停滞に基づく収束判定 |
| `RmcPotFit` | `.fit` | 計算・実験プロファイルと散乱関数 |
| `RmcPotPpcf` | `.ppcf` | 距離軸と原子種対ごとの部分二体分布関数 |
| `RmcPotSnc` | `.snc` | Second Neighbour Constraint の中心原子ごとの配位数と Qn 分布 |

## 2 回の計算でフィットが改善したかを調べる

[継続計算の例](workflow.md)で保存した 2 回の `aaa.log` で正常終了を確認し、
両方の HST に履歴があることを確かめます。次のコードは `ao40` で実行します。
最大移動幅の比較なら、2 つのフォルダーがある親ディレクトリで、
`folders` を `("move_001", "move_002")` に変更して実行します。

```python
from rmc_util import RmcPotHst

folders = ("log0_rmc", "log1_rmc")
for folder in folders:
    hst = RmcPotHst(hst_name=f"{folder}/aaa.hst")
    print(folder)
    print("tried", hst.get_tried(-1))
    print("chi2/data_point", hst.get_chi2_tot(0), hst.get_chi2_tot(-1))
    print("accepted/tried", hst.get_accepted_per_tried(-1))
```

各回の最終記録の試行回数、最初と最後の 1 点当たりの χ²、最終記録の受理率を表示します。
χ² は実験の点範囲や重みを揃えて比較します。例えば 2 回目に χ² の変化が小さくても、
`aaa.fit` で同じピークにずれが残る場合は、その Q 付近の残差や
`aaa.ppcf` の原子間距離、配位環境を調べます。ログの Rw も併せて確認します。

## 履歴のどこから探索が停滞したかを調べる

次は作業フォルダーの `aaa.hst` で、改善率と受理率がしきい値を下回る状態が
3 回続くかを確認する例です。自動反復の停止判定は 2 回連続です。

```python
from rmc_util import RmcPotHst

hst = RmcPotHst(cfg_name="aaa")
loop = hst.detect_convergence(
    rel_tol=1.0e-2,
    acc_tol=1.0e-3,
    min_consecutive=3,
)
print(loop)
```

この例で履歴が 4 件未満なら `-1`、十分な記録があっても条件を満たさなければ
`None`、満たせば最初の該当区間の開始位置が 0 始まりで表示されます。
改善率は前の χ² から今回の χ² を引き、前の値で割ります。前の値が 0 以下の比較は省きます。
χ² が増えた場合も改善率は 1% 未満になるため、停滞の判定だけで構造の妥当性は判断できません。

## SNCによるQn分布の確認

`.snc` の解析にはファイルパスを指定します。`get_qn_counts()` は指定した制約ブロックのQn別中心原子数を辞書で返します。複数の制約ブロックで同じ中心原子の配位数が記録されている場合は、`get_common_qn_counts()` で共通の分布を取得できます。一致しない場合は `ValueError` になります。

```python
from rmc_util.rmc_pot_snc import RmcPotSnc

snc = RmcPotSnc("sample.snc")
qn_counts = snc.get_qn_counts(constraint_index=0)
```

Qnの意味は対象のネットワークと制約の定義に依存します。制約ブロックごとの中心原子・第二近接原子の指定と対応させて解釈します。

各クラスのメソッドは [APIリファレンス](../api/index.md)、出力データの形式は [RMC_POT出力ファイル](../reference/rmcpot_output_explained.md) を参照してください。
