# `rmc_util.runners.run_rmc`

ソース: `src/rmc_util/runners/run_rmc.py`（定義行は `v0.3.0` 基準）

## `run_rmc(config: Config, *, rmc_log: Optional[RmcPotLog]=None, rmc_dat: Optional[RmcPotDat]=None, rmc_pot: Optional[RmcPot]=None, auto_converge: Optional[bool]=False, postprocess: Optional[bool]=False, msg: Optional[str]=None, logger: Optional[Any]=None, log_dir_rmc: Optional[str]=None)`

`run_rmc()` は、呼び出し側が用意した `rmc_dat` の入力を確認し、RMC_POT を実行します。
`rmc_dat` を渡さない場合、入力検査や実行の失敗を検出した場合は `False` を返します。
正常終了時は `True` です。実行中の `KeyboardInterrupt` は呼び出し側に伝わります。

`rmc_pot` を渡すとその計算名を使います。省略すると、初期化した `rmc_dat` の
現在の計算名で [RmcPot](rmc_pot.md) を作ります。入力検査、実行、退避、HST の
読込みは同じ計算名で行います。`Config` は初期設定のままです。

既定では出力を作業ディレクトリに残します。`postprocess=True` で退避を有効にし、
`log_dir_rmc` を省くとログ履歴から次の番号を選びます。退避と自動収束を併用するときに
固定の退避先を指定すると `ValueError` になります。
## Python から 1 回計算し、結果を番号付きフォルダーに残す

[初回の計算](../tutorial/first_run.md)で入力を揃えた作業フォルダーで、
`python rmc.py` の代わりに次の例を実行できます。`rmc_init.py` はこのフォルダーのものを使います。
新規作成の設定では既存の DAT が作り直されます。[継続計算](../tutorial/workflow.md)では
既存 DAT を読む設定を先に選んでください。

```python
from x_logger import XLogger
from rmc_util import Config, RmcPotDat
from rmc_util.runners.run_rmc import run_rmc
from rmc_init import run_rmc_init

logger = XLogger(log_level="info", logger_name="rmc")
config = Config("config.yml")
rmc_dat = RmcPotDat(config=config, logger=logger, auto_write=config.auto_write)
run_rmc_init(config=config, rmc_dat=rmc_dat, logger=logger)
ok = run_rmc(
    config=config,
    rmc_dat=rmc_dat,
    postprocess=True,
    logger=logger,
)
if not ok:
    raise SystemExit(1)
```

条件設定に使った `rmc_dat` をそのまま渡します。`rmc_log` と `rmc_pot` は省略すると
内部で作られます。初回の保存先は `log0_rmc` です。`True` は実行の成功を示します。
この例では自動収束判定を行わないため、[結果解析](../tutorial/analysis.md)で
フィットと構造を確認してください。


## 実装に基づく API 一覧


### モジュール関数 `run_rmc()`

- 定義位置：12 行
- 説明：入力を検査し、計算を実行して、指定があれば出力を退避する。

## ソースコードに基づく引数・戻り値一覧


### `run_rmc`

| 引数 | 型注釈 |
|---|---|
| `config` | `Config` |
| `rmc_log` | `Optional[RmcPotLog]` |
| `rmc_dat` | `Optional[RmcPotDat]` |
| `rmc_pot` | `Optional[RmcPot]` |
| `auto_converge` | `Optional[bool]` |
| `postprocess` | `Optional[bool]` |
| `msg` | `Optional[str]` |
| `logger` | `Optional[Any]` |
| `log_dir_rmc` | `Optional[str]` |

戻り値の型注釈: `bool`。定義位置: `run_rmc.py:12`。

