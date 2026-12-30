# `rmc_util.rmc_pot_dat_fixed`

ソース: `src/rmc_util/rmc_pot_dat_fixed.py`（定義行は `v0.3.0` 基準）

## クラス `RmcPotDatFixed`

RMC_POT の .dat ファイルを行番号ベースで編集するためのクラス。

通常のスクリプトからは `RmcPotDat` を使います。以下の物理行番号は XRD 1件、
追加の拘束やポテンシャルなしの標準テンプレートが基準です。10行目の GR、ND、XRD、
EXAFS の件数を `g, n, x, e` とすると、三次背景なしの角度制約件数は
`11 + 6g + 9n + 8x + 10e` 行目です。三次背景を指定した系列ごとに GR は4行、
ND と XRD は各1行加えます。
配位数、平均配位数、ポテンシャル、FNC、移動条件の位置も先行するレコード数に応じて変わります。

固定形式を直接扱う例（通常は形式共通の `RmcPotDat` を使用します）:

```python
from rmc_util.rmc_pot_dat_fixed import RmcPotDatFixed

dat = RmcPotDatFixed(cfg_name="sample", auto_write=False)
if dat.load():
    density = dat.get_density()
    dat.set_density(0.0915)
    dat.write()
```

`cfg_name` は拡張子 `.dat` を付けない基底名です。`load()` は対象ファイルが存在しない場合 `False` を返します。`auto_write=False` の場合、変更をファイルに反映するには `write()` が必要です。既存ファイルを変更する例のため、実行前に対象ファイルを確認してください。

注意:
    - 行番号は 1 始まり。内部処理では 0 始まりのリストに対応付け
    - 既存コメントは保持します。コメント無しの行へ値を設定した場合はコメント無しで書き出し

既定の `auto_write=True` は設定を即時に保存します。`False` では、新規ファイルも明示的な `write()` で保存します。保存後は書き出した DAT が同じオブジェクトの編集内容に反映されます。

固定形式では `set_puremd_potential()` による有効化で警告し、DAT は変更しません。PuReMD の入力には自由形式を選択します。 [設定と復元手順](../puremd.md)

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

`set_puremd_qeq_failure()` は固定形式 DAT では警告を出します。DAT の内容は
変更しません。{ref}`QEq 警告時の設定 <puremd-qeq-failure-ja>`

<!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

対応する標準固定形式では `set_pair_potential()` で任意の二体表を
番号 `10` のレコードに登録します。SHIK の表を生成して設定するには
`set_tabulated_shik_potential(atom_counts=..., sigma=...)` を使います。
固定 DAT で `set_lammps_shik_potential()` による有効化を指定すると、
警告を出して設定は保持します。 [外部表と SHIK の設定例](../potentials.md)

`set_puremd_charge_model(model, *, auto_write=None)` は警告を出し、
固定形式 DAT を変更しません。{ref}`電荷モデルの設定 <puremd-charge-model-ja>`

### `__init__(self, config: Optional[Config]=None, logger: Optional[XLogger]=None, *, cfg_name: Optional[str]=None, auto_write: bool=True, prefer_existing: bool=False)`

既存の固定 DAT は保存された内容を読みます。新規作成時に限り、テンプレートに
`config` の初期値を適用します。編集した値はこの DAT に保持します。
数密度、距離の刻み、moveout、実験系列数、実験ファイル名、使用点の範囲、σ、
移動原子数を取得する際、対象の値が欠けていても設定の初期値で補いません。

`cfg_name` は拡張子を除いたパスで、省略時は `config.cfg_name` を使います。`logger` は
ログ出力先です。`auto_write=True` で新規入力と変更を保存します。`prefer_existing` は
二体表の登録時に既存設定と参照表を確認するかを指定します。

### `set_cfg_name(self, cfg_name: str)`

`cfg_name` に拡張子を除いた計算名を渡します。編集中の内容と `Config` の初期値を保ち、
以後の読み書きに新しい名前を使います。

### `create_dat_file(self, basename: str)`

与えられたベース名から <basename>.dat を作成し、
デフォルトの RMC_POT 用 dat 内容を書き込む。

### `load(self)`

ファイルを読み込んで内部行リストを構築。

### `write(self, out_name: Optional[str]=None)`

現在の内容を書き出す (.dat は自動付加される)

Args:
    out_name (str): 出力先。未指定なら self._cfg_name に上書き保存。

### `set_element_info(self, element_info: Sequence[str], *, auto_write: Optional[bool]=None)`

固定形式には元素記号を保持する欄がないため設定できない。

自由形式と同じ起動スクリプトから呼ばれた場合に、黙って無視せず
固定形式では非対応であることを明示する互換メソッド。

### `get_comment(self)`

1 行目の試料タイトルを取得する。

Returns:
    先頭の空白区切りの語。

Raises:
    IndexError: 1 行目がないか、タイトルが空の場合。

### `set_comment(self, comment: str, *, auto_write: Optional[bool]=None)`

1 行目 comment を更新。

### `get_density(self)`

2 行目 density を float で返す。

Notes:
    例)
    0.0842566414       ! number densit

    - 系の数密度（number density） 単位は原子数 / Å^3。
    - cfg ファイル中の原子数とシミュレーションボックス体積の
      関係で一致させる必要がある（二重定義）

### `set_density(self, rho: Union[int, float], *, auto_write: Optional[bool]=None)`

2 行目 density を更新。

### `get_cutoffs(self)`

3 行目の原子タイプ対の最小距離を取得する。

例)
1 1 1 1 1 1 ! cut offs

- 説明: 原子タイプ対ごとの最小許容距離 [Å] を指定するフィールド。
- 実務上: 多くの実装では「最低許容距離（min separation）」や「ペアごとの距離カットオフ」を指定。
         型の数 (ntypes) に応じた個数を並べる必要がある
- 並びは3元型の場合、11,12,13,22,23,33となっている
- n元型の場合、11,12,13,14, ... , 1n, 22, 23,...,2n, 33, 34, ..., 3n, ..., nn となる

Returns:
    3 行目を空白で分割した文字列のリスト。数値として利用する場合は
    呼び出し側で変換する。

### `set_cutoffs(self, values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None)`

3 行目 cut offs を更新。可変長対応。
それ以上原子同士が近づかない距離

Notes:
    Fe Si B の３つのときは 6つのパターンが生まれる

    Fe–Fe
    Fe–Si
    Fe–B
    Si–Si
    Si–B
    B–B

    6つが必要

    cutoff の与え方（固定フォーマット版 RMC_POT の厳密仕様）:

        cutoff は「原子種の組み合わせごと」に 1 つずつ値を並べる。
        原子種数を ntypes とすると、必要となる cutoff の数は

            ntypes * (ntypes + 1) / 2

        である。

        並べる順序は RMC_POT 固定フォーマットの既定順で、以下のように
        “11, 12, 13, …, 22, 23, …, 33, …” のような三角行列形式で並べる。

    例1:
        3 元系（Fe, Si, B）の場合（ntypes = 3）

        必要な cutoff は 6 個：
            11, 12, 13, 22, 23, 33

        set_cutoffs へ渡すリストは次のように 6 要素で指定する：

            set_cutoffs([c11, c12, c13, c22, c23, c33])

        実際の実行例：

            set_cutoffs([2.3, 2.1, 2.0, 2.3, 2.1, 2.0])

    例2:
        2 元系（A, B）の場合（ntypes = 2）

        必要な cutoff は 3 個：
            11, 12, 22

        set_cutoffs([c11, c12, c22])

    注意:
        - cutoff の個数は必ず ntypes*(ntypes+1)/2 と一致させること。
        - 固定フォーマット版 RMC_POT ではこの並びと個数が崩れると、
          直後の行（maximum moves 等）の読み込み位置がずれ、実行時エラーになる。
        - 可変長の free-format (#003) ではこの限りではないが、
          本クラスは固定フォーマット互換を前提としている。

Args:
    values (Sequence[Union[int|float]]):
        上記の定義に従い、原子種組み合わせごとの cutoff を並べたリスト。
        原子種ごとのカットオフ距離リストを指定する。
        要素数は ntypes に応じて可変（3 要素に限定しない）

    auto_write (bool | None):
        True の場合は即時書き出し。None はインスタンス既定値に従う。

### `get_maximum_moves(self)`

4 行目 maximum moves を (m1, m2) で返す。

Notes:
    例)
    0.01 0.01 0.01   ! maximum moves

    - 説明: 原子移動の最大振幅（1 回の move での最大変位）を指定します。複数値が並んでいる場合はタイプごと、
           または移動タイプごとの設定になっていることがある。単位は Å。
    - 備考: 値が小さいほど受理率が高くなるがサンプリング効率は落ちます
           調整して受理率を 20–50% 程度に保つのが一般的

Returns:
    先頭 2 要素の最大移動距離 [Å]。3 要素目以降は返さない。

Raises:
    ValueError: 要素が 2 個未満、または先頭 2 要素が数値でない場合。

`get_max_moves()` は `get_maximum_moves()` に委譲する廃止予定の互換名です。

### `set_maximum_moves(self, values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None)`

4 行目 maximum moves を可変長で更新する。

Args:
    values (Sequence[Union[int, float]]):
        任意個数の maximum move 値。順序はそのまま書き込み。

    auto_write (bool | None):
        True の場合即時保存。None の場合はインスタンス既定に従う。

### `get_r_spacing(self)`

5 行目 r spacing を float で返す。
近接分布関数 g(r) のビン幅（r の刻み幅）。単位は Å。
RMC の g(r) や部分 g(r) を計算する際、距離 r の空間を等間隔に区切ってヒストグラムを作成します。
この ビン間隔（dr） を指定するのが R-SPACING

Notes:
    例:
        0.025        ! r spacing

        - 備考: 小さいほど解像度は上がるが計算負荷が増える

### `set_r_spacing(self, dr: Union[int, float], *, auto_write: Optional[bool]=None)`

5 行目 r spacing を更新。

### `get_moveout_option(self)`

6 行目（whether to use moveout option）を取得する。

Notes:
    内容:
        - RMC 計算において「moveout オプション」を使用するかどうかを指定するブール値。
          moveout オプションは、原子のランダム移動試行時に追加的な処理を行う機能であり、
          一般的には「移動後の局所最適化」や「過大な変位の制限」を目的とする

    マニュアル定義:
        - ラベル: “whether to use moveout option”
        - 型: 論理値（.true. / .false.）
        - 意味:
            - .true.  : moveout 処理を有効化。
                        → 原子移動試行のたびに補助的な判定・制約が加わる。
            - .false. : moveout 処理を無効化。
                        → 通常の RMC 移動アルゴリズムを使用。
        - 挙動の詳細は実装依存（例: moveout モジュール内で距離閾値チェックを行うなど）。

    例:
        .true.   ! whether to use moveout option
            → moveout 処理を有効化（制約付き移動を実施）。
        .false.  ! whether to use moveout option
            → 通常のランダム移動。

Returns:
    bool: moveout オプションを有効化している場合は True、無効なら False。

### `set_moveout_option(self, use_moveout: bool, *, auto_write: Optional[bool]=None)`

6 行目（whether to use moveout option）を更新する。

Notes:
    内容:
        - moveout オプションを有効化するかどうかを設定する。
          moveout は RMC における原子移動の特殊処理オプションであり、
          一般には「移動後の拘束条件」「局所最適化ステップ」「排他領域判定」などを伴う。

    指定方法:
        - True  → .true. を書き込み、有効化。
        - False → .false. を書き込み、無効化。

    例:
        set_moveout_option(True)
            → moveout 処理を有効にする。
        set_moveout_option(False)
            → moveout 処理を無効にする。

Args:
    use_moveout (bool):
        moveout オプションを有効化する場合は True、無効化する場合は False。
    auto_write (bool | None):
        True なら即時保存、None の場合はインスタンス既定に従う。

### `get_num_config_to_collect(self)`

7 行目（number of configuration to collect）を取得する。

Notes:
    内容:
        - RMC 実行中に「構成（configuration）」をどの程度の頻度で収集するかを指定する。
          ここでいう configuration とは、特定ステップ時点の原子配置を指す。
          解析や平均化、統計処理に利用するため、指定回数ぶんを記録できる。

    マニュアル定義:
        - ラベル: “number of configuration to collect”
        - 単位: 個数（整数）
        - 意味:
            RMC 計算中に「収集用構成」を保存する数。
            この値が 0 の場合、多くの実装では「構成を収集しない」または
            「最終構成のみを保存」として扱われる。

    典型的な設定例:
        0     ! number of configuration to collect
            → 構成を収集せず、最終結果のみを出力。
        10    ! number of configuration to collect
            → 全実行中に 10 構成を等間隔で保存。
        100   ! number of configuration to collect
            → 100 構成を収集（より細かい統計解析に利用）。

    備考:
        - 保存間隔は RMC_POT 内部で自動的に均等分配される。
        - このパラメータは出力用ヒストグラムや g(r) 平均化などに影響を与える。

Returns:
    int: 収集する構成数。

### `set_num_config_to_collect(self, num_config: int, *, auto_write: Optional[bool]=None)`

7 行目（number of configuration to collect）を更新する。

Notes:
    内容:
        - RMC 実行中にどのくらいの頻度で「構成（configuration）」を保存するかを指定する。
          これは構造平均化や g(r) 平均などの統計解析に使う複数構成を得るための設定。

    指定方法:
        - 0 の場合:
            → 構成を収集しないか、最終構成のみを保存。
        - 正の整数値:
            → 指定数の構成を収集。
              RMC_POT はシミュレーション全体を等間隔に分割して収集ステップを決定する。

    例:
        set_num_config_to_collect(0)
            → 収集しない（最終構成のみ）。
        set_num_config_to_collect(20)
            → 全体で 20 構成を等間隔で保存。

Args:
    num_config (int):
        収集する構成数（0 以上の整数）
    auto_write (bool | None):
        True の場合は即時保存。None の場合はインスタンス既定に従う。

### `get_print_interval(self)`

8 行目（step for printing）を取得する。

Notes:
    内容:
        - RMC_POT の計算進行中、標準出力やログファイルに
          エネルギー・受理率・コスト関数などの経過情報を
          どの間隔で出力するかを指定するステップ数。

    マニュアル定義:
        - ラベル: “step for printing”
        - 意味: RMC の実行ループ中で何ステップごとに
                計算状況（χ²値、受理率、平均変位など）を表示するか。
        - 値の単位: ステップ数（整数）
        - 0 または負値: 無効（出力を行わない、もしくは既定間隔を使用）

    例:
        5000  ! step for printing
        → 5000 ステップごとに進行情報を出力。
        100   ! step for printing
        → 100 ステップごとに頻繁に出力。
        0     ! step for printing
        → 出力を抑止または既定間隔に従う。

Returns:
    int: ログ出力間隔（ステップ数単位）

### `set_print_interval(self, interval_step: int, *, auto_write: Optional[bool]=None)`

8 行目（step for printing）を更新する。

Notes:
    内容:
        - 計算経過を標準出力やログに記録する間隔を指定する。
          値は「ステップ数」で指定し、0 の場合は無効または既定値使用。

    例:
        5000 → 5000 ステップごとに出力。
        100  → 100 ステップごとに出力。
        0    → 出力を抑止。

Args:
    interval_step (int):
        出力間隔（ステップ数単位）
    auto_write (bool | None):
        True の場合は即時保存。None の場合はインスタンス既定値に従う。

### `get_time_and_save(self)`

9行目を読み、停止条件と保存間隔を返します。第1値は非負なら時間（分）、負なら
絶対値が候補の生成回数です。第2値の単位は分です。`get_time_and_save()` は
第2値を整数に変換するため、`60 0.5` を読むと `(60.0, 0)` になります。

### `set_time_and_save(self, time_limit_min: float, save_interval_step: float, *, auto_write: Optional[bool]=None)`

9行目の第1値に停止条件、第2値に保存間隔を設定します。RMC_POT v2023.1 の
マニュアル II.C 項目9では、`save_interval_step` の単位は分です。
`set_time_and_save(60, 0.5)` は最大60分、30秒間隔の保存を指定します。
第2値には小数が書かれます。負の保存間隔を渡すと `ValueError` になります。

固定形式の `set_run_time()` は `get_time_and_save()` で取得した整数の間隔を
書き戻します。小数の保存間隔を保つ場合は、時間と間隔を同時に指定してください。
候補の生成回数で停止するには `RmcPotDat.set_last_gen()` を使います。

### `get_data_flags(self)`

10行目の先頭4値を GR（g(r)）、ND（中性子）、XRD（X線）、EXAFS の順に
整数のタプルで返します。これらは実験件数です。`0 0 1 0` は XRD 1件、
`0 2 1 0` は ND 2件と XRD 1件です。0件の種別にはレコードがありません。
実験データの並びはマニュアル II.C、ファイルの列は II.E を参照してください。

### `set_data_flags(self, flags: Sequence[int], *, partial_coeffs: Optional[Sequence[float]]=None, auto_write: Optional[bool]=None)`

GR、ND、XRD、EXAFS の順に0または1を4個、リストまたはタプルで指定します。
`[0, 0, 1, 0]` は XRD 1件です。`auto_write=None` のときはオブジェクトの保存設定に従います。

- XRD 1件を ND 1件に変える場合は `[0, 1, 0, 0]` と `partial_coeffs` を指定します。
  単一の ND では部分係数を更新します。成功は `True`、対象外の構成は警告と `False` です。
- 全て0の場合は、標準 XRD 1件ならその8行を除き、実験0件なら0件を維持します。
  他の構成からの一括除去は `ValueError` になります。
- 件数の指定だけでは付随行は作られません。係数指定なしで成功すると `None` が返ります。

### 複数の実験系列を含む DAT

実験レコードは GR、ND、XRD、EXAFS の順に並びます。追加の三次背景がなければ1件の長さは
6、9、8、10行です。例えば ND 1件と EXAFS 1件なら10行目の先頭4値は
`0 1 0 1` で、11～19行目が ND、20～29行目が EXAFS です。件数だけを変えると、
後続の制約を読み始める位置が実際のレコードと合わなくなります。

### `get_exp_filename(self, *, exp_index: int=0)`

`exp_index` で指定した系列のファイル名を返します。全系列を0から数え、
省略時は先頭を選びます。実験がない場合や範囲外の番号では `ValueError` になります。
同じ番号で使用点、重み、振幅、背景も指定できます。EXAFS は定数背景を持ちますが、
定数減算と一次・二次背景の設定では警告して `False` を返し、入力を保持します。

Notes:
    - .dat ファイルの 10 行目には、
      g(r), neutron S(Q), X-ray F(Q), EXAFS χ(k) の順に
      4 つの整数が並びます。これらは各データ種のブロック数を表し、
      0 は「そのデータ種のブロックが無い」ことを意味します。

    - 標準の実験1件の長さは GR は6行、ND は9行、XRD は8行、EXAFS は10行です。
      10行目が `0 0 1 0` の場合、XRD のレコードは11～18行目を占め、
      11行目がデータファイル名、12行目が使用点の範囲です。

    - 実験データファイル（.dat が参照する外部ファイル）のフォーマットは
      次のように固定されています。
      1 行目: データ点数 N（整数）
      2 行目: タイトル行（任意文字列）
      3 行目以降: データ点列

    - データ点列の列構成はデータ種ごとに次のようになります。
      g(r)        : r, g(r)（2 列）
      neutron S(Q): Q, S(Q)（2 列）
      X-ray F(Q)  : Q, F(Q), c_αβ が M 本（2+M 列）
      EXAFS χ(k)  : k, χ(k)（2 列）

    - X-ray F(Q) の場合、c_αβ の本数 M は
      ``M = ntypes * (ntypes + 1) / 2`` で決まります。
      c_αβ の並び順（いわゆる RMC 順）は
      11, 12, 13, …, 22, 23, …, 33 のような上三角の順序です。

    - 典型的な列構成の例として、
      5 列のファイルは 2 元系（Q, F(Q), c11, c12, c22）、
      8 列のファイルは 3 元系（Q, F(Q), c11, c12, c13, c22, c23, c33）
      に対応します。

### `set_exp_filename(self, path: Union[str, Path], *, exp_index: int=0, auto_write: Optional[bool]=None)`

選択した系列のファイル名を更新します。先頭が EXAFS なら13行目です。
11・12行目のビン範囲と k のべきは変わりません。実験ファイルがあれば、
その先頭の点数で14行目の全点欄を更新し、`N` または `1 N` の書式を保ちます。
ファイルがまだないときは全点欄を保ちます。

Notes:
    .dat 側の決まり（旧来固定）:
        - 10 行目の順序は常に:
            g(r), neutron S(Q), X-ray F(Q), EXAFS χ(k)
        - 11 行目は、上記で有効な最初のブロックが X-ray の場合には
          その「ファイル名行」となる（例: `0 0 1 0`）。
          本メソッドは **11 行目のみ** を対象として文字列を書き換える。

    実験データファイルの中身（確認用の定義）
        - 1 行目: N（整数）
        - 2 行目: タイトル（任意。数値としては読まれない）
        - 3 行目以降（厳密定義）:
          - g(r)        : r, g(r)                                         （2 列）
          - neutron S(Q): Q, S(Q)                                         （2 列）
          - X-ray F(Q)  : Q, F(Q), c_αβ × M（RMC 順, M = ntypes*(ntypes+1)/2）
          - EXAFS χ(k)  : k, χ(k)                                         （2 列）

Args:
    path: 実験データファイルへのパス（相対・絶対いずれも可）。
    auto_write: True の場合は即時保存。None の場合はインスタンス既定に従う。

### `get_exp_range(self, *, exp_index: int=0)`

選択した系列の使用点の範囲を取得します。

Notes:
    - 先頭が GR、ND、XRD の場合は、
      11 行目が実験データファイル名、
      12 行目が読み込み範囲を表す 2 つの整数になっています。

    - 使用点欄の最初の2整数は、
      「開始インデックス」と「終了インデックス」を 1 始まり（inclusive）で指定します。
      対象は実験データファイルの「データ本体行」であり、
      1 行目の点数 N、2 行目のタイトル行は含みません。

    - 範囲指定の例:
      ``1 290`` → データ本体の 1〜290 行を利用
      ``1 991`` → データ本体の 1〜991 行を利用
                  （実データ点数 N を超える指定は推奨されません）

    - 終了インデックスが実データ点数 N を超えた場合の挙動は
      RMC_POT の版に依存する可能性があります。
      このメソッド自身は読み取りのみを行い、範囲の検査や補正は行いません。

### `set_exp_range(self, start: int, end: int, *, exp_index: int=0, auto_write: Optional[bool]=None)`

指定した系列の使用点を更新します。先頭が EXAFS なら15行目が対象です。
同じ行にある動径ビン幅と、別の行にある全点数を保持します。

Notes:
    - 使用点は1始まりで両端を含む2整数です。
      ・start: 開始インデックス（>=1）
      ・end  : 終了インデックス（>= start）

    【推奨運用】
    - 実験データファイル 1 行目の点数 N を参照し、end を N 以下に揃えること。

Args:
    start (int): 1 始まりの開始行（inclusive, >=1）
    end (int):   1 始まりの終了行（inclusive, >=start）
    exp_index: 全実験系列を0から数えた番号。
    auto_write (bool | None): True で即時保存。None はインスタンス既定に従う。

Raises:
    ValueError: 使用点の範囲が不正、または該当する実験系列がない場合。

### `get_scale_factor(self, *, exp_index: int=0)`

指定した系列の実験値から引く定数を返します。EXAFS にはこの欄がないので `False` を返します。

### `set_scale_factor(self, value: float, *, exp_index: int=0, auto_write: Optional[bool]=None)`

標準の X 線1件の配置で、物理13行目に減算定数を設定します。通常ビルドでは、実験ファイルの第2列が `S(Q)` なら `1.0`、`S(Q)-1` なら `0.0` を指定します。`auto_write=True` で即時保存します。

### `get_sigma_factor(self, *, exp_index: int=0)`

指定した系列の重みの欄から σ を取得します。

Notes:
    - メトロポリス法で使用する標準偏差 σ（温度因子）を表す。
    - マニュアルでは “standard deviation” と記載されており、
      サンプルでは「5E-3 0」や「5E-3 1」のように 2 つの値を取る場合がある。
      ここでは先頭値 σ のみを返す。

Returns:
    float: 標準偏差（σ）。対象の欄に値がない場合は `ValueError` になります。

### `set_sigma_factor(self, sigma: float, *, sigma_mode: str='normal', exp_index: int=0, auto_write: Optional[bool]=None)`

指定した系列の σ を更新します。`sigma_mode="normal"` は指定値を保存し、
`"master"` は基準系列の番号を10行目に1始まりで記録します。`"scalable"` は
σ を負の符号で保存します。同じ行にある R-factor の指定は保持されます。

Args:
    sigma (float): 標準偏差（σ）。
    auto_write (bool | None): True で即時保存。

### `get_amplitude_scaling(self, *, exp_index: int=0)`

標準の X 線1件の DAT で実験曲線の振幅倍率のフィットが有効か返す。

指定した実験系列の振幅の欄から先頭値を読みます。

互換名は `get_renorm()` です。

### `set_amplitude_scaling(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None)`

RMC_POT が実験曲線全体に掛ける振幅倍率をフィットするか設定する。

標準の X 線1件の DAT の物理15行目を更新する。
同じ行に三次背景項の使用指定がある場合は保持する。

Args:
    value: 振幅倍率をフィットする場合は True。False では倍率は 1。
    auto_write: True なら即時保存。None はインスタンス既定に従う。

Returns:
    設定を更新した場合は True。

互換名は `set_renorm()` です。

### `get_constant_background(self, *, exp_index: int=0)`

定数背景補正の有効状態を返す。標準の X 線1件の固定形式 DAT では物理16行目に対応する。

### `set_constant_background(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None)`

定数背景補正を設定する。標準の X 線1件の固定形式 DAT では物理16行目に対応する。

### `get_linear_background(self, *, exp_index: int=0)`

一次背景補正の有効状態を返す。標準の X 線1件の固定形式 DAT では物理17行目に対応する。

### `set_linear_background(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None)`

一次背景補正を設定する。標準の X 線1件の固定形式 DAT では物理17行目に対応する。

### `get_quadratic_background(self, *, exp_index: int=0)`

二次背景補正の有効状態を返す。標準の X 線1件の固定形式 DAT では物理18行目に対応する。

### `set_quadratic_background(self, value: bool, *, exp_index: int=0, auto_write: Optional[bool]=None)`

二次背景補正を設定する。標準の X 線1件の固定形式 DAT では物理18行目に対応する。

### `get_angle_constraint_count(self)`

19 行目（number of cos. distr of bond angles constraint）を取得する。

Notes:
    - ボンド角度分布に基づく制約数。
      0 の場合、角度分布制約を適用しない。

Returns:
    int: 角度制約数。

### `set_angle_constraint_count(self, value, *, auto_write=None)`

件数行だけを置き換えます。ビン幅や付随行も設定する場合は `set_angle_constraint()` を使います。

### `set_angle_constraint(self, central_type, neighbor1, neighbor2, *, distribution_type='GAUSSIAN', angle_degrees=None, distribution_width=None, dcosth=None, sigma, sigma_mode='normal', index=0, auto_write=None)`

`central_type` は1始まりの中心型、`neighbor1` と `neighbor2` は `(型番号, 距離下限, 距離上限)`
です。距離は Å です。`sigma` は必須です。`index` は角度ごとに0から数え、既存番号を置換し、
件数と同じ番号で追加します。飛び番号は `ValueError` です。`dcosth` は全角度で共有します。
既存値と異なる指定はエラーです。幅だけを更新するには `set_angle_bin_width(width)` を使います。

角度・配位数・平均配位数の制約を登録すると、成功時は0始まりの番号が返ります。
これらの操作で `sigma_mode="master"` を指定すると警告して `False` を返します。

### `get_coord_constraint_count(self)`

20 行目（number of coordination constraints）を取得する。

Note:
    - 配位数に基づく制約の数。
      0 の場合は適用しない。

Returns:
    int: 配位数制約の数。

### `set_coord_constraint_count(self, value, *, auto_write=None)`

件数行だけを置き換えます。既存の近接種数とサブ制約数も消えるため、
個々の制約を設定する場合は次のメソッドを使います。

### `set_coord_constraint(self, central_type, neighbors, subconstraints, *, index=0, sigma_mode='normal', write_cnc_detail=False, auto_write=None)`

`neighbors` は近接種と距離範囲、`subconstraints` は配位数・割合・σ の組です。
角度とは独立した0始まりの `index` で置換し、現在の配位数制約の件数を指定すると追加します。
件数、各制約の近接種数とサブ制約数、付随行を一緒に更新します。
`write_cnc_detail=True` では警告して `False` を返し、設定を保持します。

### `get_avg_coord_constraint_count(self)`

21 行目（number of average coordination constraints）を取得する。

Note:
    - 平均配位数に関する制約数。
      0 の場合は制約なし。

Returns:
    int: 平均配位数制約の数。

### `set_avg_coord_constraint_count(self, value, *, auto_write=None)`

件数行だけを更新します。平均配位数のレコードも追加する場合は
`add_average_coord_constraint(central_type, neighbors, coordination_number, sigma)`
を使います。固定形式の近接種は1種類です。それ以外は警告して `False` を返します。

### `set_lj_potential()` で個別の重みを設定する

[固定形式の Ar](../tutorial/dat_cases.md#ar-lj-fixed)と同じく、LJ と Coulomb の重みを
`vdw_sigma` と `coul_sigma` で指定します。Coulomb の重みをゼロにする指定は
`coul_sigma=0` です。`use_coulomb=False` や、`overall_sigma` または
`chi_lowlimit_ratio` への値の指定は警告となり、DAT を変更せず `False` を返します。
既存のポテンシャルや重みの方式を置き換えられない場合も `False` です。
設定できた場合は `True` を返します。

### `get_potential_flag(self)`

22 行目（potential flag）を取得する。

Note:
    - ポテンシャル使用のフラグまたは選択番号。
      0 の場合はポテンシャル未使用。

Returns:
    int: ポテンシャルフラグ。

### `set_potential_flag(self, value: int, *, auto_write: Optional[bool]=None)`

22 行目（ポテンシャルフラグ）を設定する。

### `get_fnc_switch(self)`

FNC またはトポロジーの設定を番号で取得する。

配布テンプレートと同じレコード構成で、23 行目の先頭番号を読む。

Notes:
    - 0: FNC なし
    - 1: 通常 FNC。初期構造が FNC 距離範囲内にあることを要求する。
    - 2: FNC 距離範囲を初期構造に合わせて調整して開始する。
    - 3: 範囲外ペアを許して開始し、範囲内へ近づく move を受理する。
    - 4: flexible molecule / bonded potential。通常 FNC ではなく topology を使う。

    モード 1～3 は対応する ``.fnc``、モード 4 は柔軟分子用の ``.top``
    を使う。

Returns:
    FNC switch の先頭番号。

Raises:
    IndexError: FNC の行がないか、値が空の場合。
    ValueError: 先頭の値が数値に変換できない場合。

### `get_fnc_options(self)`

FNC またはトポロジーの追加オプションを取得する。

配布テンプレートと同じレコード構成で、23 行目の先頭番号に
続くトークンを読む。

Returns:
    追加オプションのリスト。例は
    ``["-D_FF_OPLS", "-D_FLEX", "-DORI_ANGLE"]``。未設定なら空リスト。

Raises:
    IndexError: FNC の行がない場合。

### `set_fnc_switch(self, value: Union[bool, int], *, opt: Optional[Union[str, Sequence[str]]]=None, keep_existing_opt: bool=True, auto_write: Optional[bool]=None)`

FNC またはトポロジーの使用方法を設定する。

実験・拘束の件数と対応するポテンシャルに従って FNC の位置を求め、モード番号と
追加オプションを置き換えます。標準例では23行目です。必要な `.fnc` または `.top` は
別途用意します。表ポテンシャル（番号10）で0以外のモードを選ぶと `ValueError` になります。

Args:
    value: 0 は無効、1 は NORMAL、2 は ADJUST、3 は MOVE_IN、4 は
        トポロジー。False は 0、True は 1 として扱う。
    opt: モード番号の後ろに付ける追加オプション。空白区切り文字列か
        文字列の列を指定する。空の指定は既存オプションを取り除く。
        例: "-D_FF_OPLS -D_FLEX -DORI_ANGLE -DORI_BOND"
    keep_existing_opt: ``opt=None`` かつ ``value`` が整数の場合に、現在の
        追加オプションを引き継ぐかどうか。
    auto_write: True 指定で即時保存。None の場合はインスタンス既定に従う。

Raises:
    IndexError: 対象の FNC の行が存在しない場合。
    ValueError: モード番号が範囲外の場合。

Examples:
    set_fnc_switch(True)
        -> "1"
    set_fnc_switch(False)
        -> "0"
    set_fnc_switch(3, keep_existing_opt=False)
        -> "3"
    set_fnc_switch(4, opt="-D_FF_OPLS -D_FLEX -DORI_ANGLE -DORI_BOND")
        -> "4 -D_FF_OPLS -D_FLEX -DORI_ANGLE -DORI_BOND"

### `get_fnc_distance_ranges(self, fnc_name: Optional[str]=None)`

FNC ファイルから制約タイプ別の距離範囲を読み取る。

DAT で選択中のモードに関係なく、指定された距離制約用の
``.fnc`` を読み取る。

Args:
    fnc_name: FNC ファイル名。拡張子は省略できる。None の場合は現在の構成名。

Returns:
    1 始まりの制約タイプ番号をキー、``(下限, 上限)`` [Å] を値とする辞書。

Raises:
    FileNotFoundError: 対象ファイルが存在しない場合。
    ValueError: 見出し、タイプ数、または距離の値や個数が不正な場合。

### `set_fnc_distance_ranges(self, ranges: Dict[int, Tuple[float, float]], fnc_name: Optional[str]=None)`

FNC ファイルのヘッダーにある距離範囲を更新する。

指定した制約タイプの下限と上限を更新し、ペアとタイプの対応は保持する。
DAT の自動保存設定に関係なく、その場で既存の ``.fnc`` に書き込む。
DAT のモードや ``.top`` の設定は変わらない。

Args:
    ranges: 1 始まりの制約タイプ番号をキー、``(下限, 上限)`` [Å] を値とする辞書。
    fnc_name: 更新する FNC ファイル名。拡張子は省略できる。
        None の場合は現在の構成名を使う。

Raises:
    FileNotFoundError: 対象ファイルが存在しない場合。
    ValueError: ヘッダーが不正、タイプ番号が範囲外、または下限が上限以上の場合。

### `get_initial_bin_shift(self)`

24 行目（initial bin shift）を取得する。

Note:
    - g(r) 等のヒストグラム初期シフト値。
      0 はシフトなし。

Returns:
    int: 初期ビンシフト。

### `set_initial_bin_shift(self, value: int, *, auto_write: Optional[bool]=None)`

24 行目（initial bin shift）を設定する。

### `get_xmax_used(self)`

25 行目（xmax used in the run）を取得する。

Note:
    - g(r) 等の計算に用いる最大 r 値。
      スケール因子的に使われることもある。

Returns:
    float: xmax の値。

### `set_xmax_used(self, value: float, *, auto_write: Optional[bool]=None)`

25 行目（xmax used in the run）を設定する。

### `get_num_atoms_per_move(self)`

26 行目（number of atoms moved in a single move）を取得する。

Note:
    - 1 回の move 操作で同時に動かす原子の数。
      通常は 1。

Returns:
    int: 移動させる原子数。

### `set_num_atoms_per_move(self, value: int, *, auto_write: Optional[bool]=None)`

26 行目（number of atoms moved）を設定する。

### `get_history_buffer_size(self)`

27 行目（size of the history buffer）を取得する。

Note:
    - 受理率など過去情報を保持する履歴バッファサイズ。
      統計の平滑化に使用される。

Returns:
    int: バッファサイズ。

### `set_history_buffer_size(self, value: int, *, auto_write: Optional[bool]=None)`

27 行目（history buffer size）を設定する。

### `get_display_update_interval(self)`

28 行目（number of display updates between each history buffering）を取得する。

Returns:
    int: 表示更新の間隔。

### `set_display_update_interval(self, value: int, *, auto_write: Optional[bool]=None)`

28 行目（display update interval）を設定する。

### `get_custom_move_flag(self)`

29 行目（indicator of custom move）を取得する。

Returns:
    int: カスタムムーブ使用フラグ（0/1）。

### `set_custom_move_flag(self, value: int, *, auto_write: Optional[bool]=None)`

29 行目（custom move flag）を設定する。

### `get_load_histogram_flag(self)`

30 行目（whether to load the histogram from file）を取得する。

Returns:
    int: 0 ならロードしない、1 ならロードする。

### `set_load_histogram_flag(self, value: int, *, auto_write: Optional[bool]=None)`

30 行目（load histogram flag）を設定する。

### `get_max_atoms_per_cell(self)`

31 行目（maximum number of atoms in a gridcell）を取得する。

Returns:
    int: グリッドセル内最大原子数。

### `set_max_atoms_per_cell(self, value: int, *, auto_write: Optional[bool]=None)`

31 行目（max atoms per gridcell）を設定する。

### `get_swap_settings(self)`

32 行目（fraction of swaps, allow flag）を取得する。

Returns:
    交換試行の割合と最初の原子タイプ対の許可フラグ。
    割合は整数に変換されるため、小数部は保持されない。

### `set_swap_settings(self, fraction, allow_flag=None, *, pairs=None, auto_write=None)`

交換試行の割合を0～1の小数のまま保存します。2型なら `set_swap_settings(0.1, 1)`、
3型で 1–2 だけを許可するなら `set_swap_settings(0.1, pairs=[1, 0, 0])` とします。
`pairs` は異種対の順に0か1を並べた列です。指定すると `allow_flag` より優先されます。
`pairs` を省略したときは `allow_flag` が必要です。`auto_write=None` は保存設定に従います。

### `get_thread_count(self)`

33 行目（total number of threads to use）を取得する。

Returns:
    int: 使用スレッド数。

### `set_thread_count(self, value: int, *, auto_write: Optional[bool]=None)`

33 行目（スレッド数）を設定する。

### `get_local_invariance(self, line_no_1based: int)`

``_LOCAL_INV`` 有効時の固定形式の局所不変性設定を読む。

Args:
    line_no_1based: 局所不変性設定を記録した 1 始まりの物理行番号。

Returns:
    ``(区間数, sigma の列, 計算モード番号, 区間境界の列)``。

Raises:
    ValueError: 要素数が不足しているか、値を数値に変換できない場合。

### `set_local_invariance(self, line_no_1based: int, sigma_values: Sequence[Union[int, float]], ratios: Sequence[Union[int, float]], *, mode: int=1, auto_write: Optional[bool]=None)`

``_LOCAL_INV`` 有効時の固定形式の局所不変性設定を書き込む。

Args:
    line_no_1based: 設定先の 1 始まりの物理行番号。
    sigma_values: 区間ごとの sigma。要素数を区間数として書き込む。
    ratios: 区間の境界。モード 0 では換算距離、1 では近接原子の割合。
        少なくとも区間数より 1 個多い境界を指定する。
    mode: 0 はビン基準、1 は距離順の近接原子割合を基準とする。
        RMC_POT のビン基準で使用できる区間は 1 個。
    auto_write: True なら即時保存。None はインスタンス既定に従う。

Raises:
    ValueError: sigma の列が空、境界の個数が不足、またはモードが不正な場合。

### `get_non_periodic(self, line_no_1based: int)`

``_NO_PERIODIC`` 有効時の固定形式の球状試料設定を読む。

Args:
    line_no_1based: 球状試料の設定を記録した 1 始まりの物理行番号。

Returns:
    ``(球半径 [Å], 中心合わせの有効フラグ)``。
    行に中心合わせの指定がなければ False。

Raises:
    ValueError: 要素数または数値表記が不正な場合。

### `set_non_periodic(self, line_no_1based: int, sample_radius: Union[int, float], *, recentre: bool=False, auto_write: Optional[bool]=None)`

``_NO_PERIODIC`` 有効時の固定形式の球状試料設定を書き込む。

球体積に対応する数密度も設定する場合は、共通 API の
``RmcPotDat.set_sphere_radius()`` を使う。

Args:
    line_no_1based: 球状試料設定を書き込む既存の 1 始まりの物理行番号。
    sample_radius: 球半径 [Å]。有限の正の値を指定する。
    recentre: 試料を計算箱の中心に移す場合は True。
    auto_write: True なら即時保存。None はインスタンス既定に従う。

Raises:
    IndexError: 設定先の行が存在しない場合。
    ValueError: 球半径が有限の正の値でない場合。

### `get_vibrational_amplitudes(self, line_no_1based: int)`

振動振幅補正に用いるガウス分布の幅を取得する。

Args:
    line_no_1based: ``_VIBR_AMP`` 用の設定を記録した 1 始まりの物理行番号。

Returns:
    原子タイプ順に並べたガウス分布の標準偏差 [Å] のリスト。

Raises:
    ValueError: 幅を数値に変換できない場合。

### `set_vibrational_amplitudes(self, line_no_1based: Union[int, Sequence[Union[int, float]]], sigma_values: Optional[Sequence[Union[int, float]]]=None, *, auto_write: Optional[bool]=None)`

指定した物理行に幅を書き込む方法と、型順の幅の列だけを渡す方法があります。
後者ではスレッド数と、識別できる球半径または局所不変性の行に続けて幅を配置します。
行を特定できない場合は `ValueError` になります。

実行には RMC_POT の ``_VIBR_AMP`` ビルドが必要。

Args:
    line_no_1based: 設定先の 1 始まりの物理行番号。
    sigma_values: 原子タイプ順に並べたガウス分布の標準偏差 [Å]。
    auto_write: True なら即時保存。None はインスタンス既定に従う。

Raises:
    ValueError: 幅の列が空の場合。

## `main()`

固定形式 DAT の基本設定を書き込む利用例。


## 主な API 一覧

全体の定義位置は[実装索引](implementation_index.md)を参照してください。
説明中の DAT の行番号は、追加の制約やポテンシャルがない XRD 1 件の例です。


### `RmcPotDatFixed` のメソッド

| メソッド | 定義位置 | 説明 |
|---|---:|---|
| `__init__()` | 84 | 既存 DAT を開く。新規 DAT には Config の初期値を使う。 |
| `set_cfg_name()` | 177 | 読み書き対象の構成名を変更する。 |
| `create_dat_file()` | 185 | 与えられたベース名から `<basename>.dat` を作成する。 |
| `load()` | 260 | ファイルを読み込んで内部行リストを構築。 |
| `write()` | 292 | 現在の内容を書き出す (.dat は自動付加される) |
| `set_element_info()` | 450 | 固定形式には元素記号を保持する欄がないため設定できない。 |
| `get_comment()` | 466 | 1 行目の試料タイトルを取得する。 |
| `set_comment()` | 477 | 1 行目 comment を更新。 |
| `get_density()` | 487 | 2 行目 density を float で返す。 |
| `set_density()` | 506 | 2 行目 density を更新。 |
| `get_cutoffs()` | 516 | 3 行目の原子タイプ対の最小距離を取得する。 |
| `set_cutoffs()` | 539 | 3 行目 cut offs を更新。可変長対応。 |
| `get_maximum_moves()` | 620 | 最大移動距離を取得する。 |
| `get_max_moves()` | 644 | 廃止予定の互換名。 |
| `set_maximum_moves()` | 651 | 4 行目 maximum moves を可変長で更新する。 |
| `get_r_spacing()` | 678 | 5 行目 r spacing を float で返す。 |
| `set_r_spacing()` | 700 | 5 行目 r spacing を更新。 |
| `get_moveout_option()` | 712 | 6 行目（whether to use moveout option）を取得する。 |
| `set_moveout_option()` | 752 | 6 行目（whether to use moveout option）を更新する。 |
| `get_num_config_to_collect()` | 787 | 7 行目（number of configuration to collect）を取得する。 |
| `set_num_config_to_collect()` | 828 | 7 行目（number of configuration to collect）を更新する。 |
| `get_print_interval()` | 884 | 8 行目（step for printing）を取得する。 |
| `set_print_interval()` | 920 | 8 行目（step for printing）を更新する。 |
| `get_time_and_save()` | 951 | 9 行目（time limit, step for saving）を取得する。 |
| `set_time_and_save()` | 995 | 9 行目（time limit, step for saving）を更新する。 |
| `get_data_flags()` | 1045 | 10 行目の実験系列数を GR、ND、XRD、EXAFS 順に取得する。 |
| `set_data_flags()` | 1069 | 各種別の有効・無効を指定する。既存の系列構成によって変更に制限がある。 |
| `get_exp_filename()` | 1213 | 選択した系列の実験ファイル名を取得する。 |
| `set_exp_filename()` | 1252 | 選択した系列の実験ファイル名を設定する。 |
| `get_exp_range()` | 1317 | 使用点の両端を1始まりで取得する。 |
| `set_exp_range()` | 1332 | 使用点を更新し、動径ビン幅を保持する。 |
| `get_scale_factor()` | 1459 | 実験値から引く定数を取得する。 |
| `set_scale_factor()` | 1466 | 実験値から引く定数を設定する。 |
| `get_sigma_factor()` | 1480 | 選択した系列の標準偏差を取得する。 |
| `set_sigma_factor()` | 1515 | 選択した系列の重みを設定する。 |
| `get_amplitude_scaling()` | 1578 | 選択した系列の振幅のフィット指定を取得する。 |
| `set_amplitude_scaling()` | 1582 | RMC_POT が実験曲線全体に掛ける振幅倍率をフィットするか設定する。 |
| `get_constant_background()` | 1595 | 定数背景補正 |
| `set_constant_background()` | 1599 | 定数背景補正 |
| `get_linear_background()` | 1609 | 一次背景補正 |
| `set_linear_background()` | 1613 | 一次背景補正 |
| `get_quadratic_background()` | 1623 | 二次背景補正 |
| `set_quadratic_background()` | 1627 | 二次背景補正 |
| `get_angle_constraint_count()` | 1730 | 19 行目（number of cos. distr of bond angles constraint）を取得する。 |
| `set_angle_constraint_count()` | 1734 | 19 行目（角度制約数）を設定する。 |
| `set_angle_constraint()` | 1738 | 結合角分布制約のレコードを追加または置換する。 |
| `set_angle_bin_width()` | 1780 | 結合角分布制約に共通のビン幅を設定する。 |
| `get_coord_constraint_count()` | 1790 | 20 行目（number of coordination constraints）を取得する。 |
| `set_coord_constraint_count()` | 1794 | 20 行目（配位数制約数）を設定する。 |
| `set_coord_constraint()` | 1798 | 配位数の分布を指定し、制約を追加または置換する。 |
| `get_avg_coord_constraint_count()` | 1837 | 21 行目（number of average coordination constraints）を取得する。 |
| `set_avg_coord_constraint_count()` | 1841 | 21 行目（平均配位数制約数）を設定する。 |
| `add_average_coord_constraint()` | 1845 | 平均配位数の制約を追加する。 |
| `get_potential_flag()` | 2332 | 22 行目（potential flag）を取得する。 |
| `set_potential_flag()` | 2350 | 22 行目（ポテンシャルフラグ）を設定する。 |
| `get_fnc_switch()` | 2367 | FNC またはトポロジーの設定を番号で取得する。 |
| `get_fnc_options()` | 2391 | FNC またはトポロジーの追加オプションを取得する。 |
| `set_fnc_switch()` | 2457 | FNC またはトポロジーの使用方法を設定する。 |
| `get_fnc_distance_ranges()` | 2556 | FNC ファイルから制約タイプ別の距離範囲を読み取る。 |
| `set_fnc_distance_ranges()` | 2623 | FNC ファイルのヘッダーにある距離範囲を更新する。 |
| `get_initial_bin_shift()` | 2707 | 24 行目（initial bin shift）を取得する。 |
| `set_initial_bin_shift()` | 2720 | 24 行目（initial bin shift）を設定する。 |
| `get_xmax_used()` | 2731 | 25 行目（xmax used in the run）を取得する。 |
| `set_xmax_used()` | 2744 | 25 行目（xmax used in the run）を設定する。 |
| `get_num_atoms_per_move()` | 2757 | 26 行目（number of atoms moved in a single move）を取得する。 |
| `set_num_atoms_per_move()` | 2774 | 26 行目（number of atoms moved）を設定する。 |
| `get_history_buffer_size()` | 2785 | 27 行目（size of the history buffer）を取得する。 |
| `set_history_buffer_size()` | 2798 | 27 行目（history buffer size）を設定する。 |
| `get_display_update_interval()` | 2809 | 28 行目（number of display updates between each history buffering）を取得する。 |
| `set_display_update_interval()` | 2818 | 28 行目（display update interval）を設定する。 |
| `get_custom_move_flag()` | 2829 | 29 行目（indicator of custom move）を取得する。 |
| `set_custom_move_flag()` | 2838 | 29 行目（custom move flag）を設定する。 |
| `get_load_histogram_flag()` | 2849 | 30 行目（whether to load the histogram from file）を取得する。 |
| `set_load_histogram_flag()` | 2858 | 30 行目（load histogram flag）を設定する。 |
| `get_max_atoms_per_cell()` | 2869 | 31 行目（maximum number of atoms in a gridcell）を取得する。 |
| `set_max_atoms_per_cell()` | 2878 | 31 行目（max atoms per gridcell）を設定する。 |
| `get_swap_settings()` | 2889 | 交換割合を整数に変換した値と最初の型対のフラグを返す。 |
| `set_swap_settings()` | 2902 | 交換割合と型対ごとの許可フラグを設定する。 |
| `get_thread_count()` | 2935 | 33 行目（total number of threads to use）を取得する。 |
| `set_thread_count()` | 2944 | 33 行目（スレッド数）を設定する。 |
| `get_local_invariance()` | 2955 | \`\`_LOCAL_INV\`\` 有効時の固定形式の局所不変性設定を読む。 |
| `set_local_invariance()` | 2984 | \`\`_LOCAL_INV\`\` 有効時の固定形式の局所不変性設定を書き込む。 |
| `set_local_invariance_intervals()` | 3021 | 局所不変性の区間ごとの重みと境界を設定する。 |
| `get_non_periodic()` | 3028 | \`\`_NO_PERIODIC\`\` 有効時の固定形式の球状試料設定を読む。 |
| `set_non_periodic()` | 3055 | \`\`_NO_PERIODIC\`\` 有効時の固定形式の球状試料設定を書き込む。 |
| `get_vibrational_amplitudes()` | 3156 | 振動振幅補正に用いるガウス分布の幅を取得する。 |
| `set_vibrational_amplitudes()` | 3176 | 振動振幅補正の幅を自動で求めた位置または指定行に書き込む。 |

### 固定形式の行とコメント

`RmcPotDatFixed.write()` が値と既存のコメントから行を組み立てます。

### モジュール関数 `main()`

- 定義位置：3221 行
- 説明：固定形式 DAT の基本設定を書き込む利用例。

## ソースコードに基づく引数・戻り値一覧


### `RmcPotDatFixed.__init__`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `config` | `Optional[Config]` |
| `logger` | `Optional[XLogger]` |
| `cfg_name` | `Optional[str]` |
| `auto_write` | `bool` |
| `prefer_existing` | `bool` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:84`。

### `RmcPotDatFixed.set_cfg_name`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `cfg_name` | `str` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:177`。

### `RmcPotDatFixed.create_dat_file`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `basename` | `str` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:185`。

### `RmcPotDatFixed.load`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:260`。

### `RmcPotDatFixed.write`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `out_name` | `Optional[str]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:292`。

### `RmcPotDatFixed.set_element_info`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `element_info` | `Sequence[str]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:450`。

### `RmcPotDatFixed.get_comment`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `str`。定義位置: `rmc_pot_dat_fixed.py:466`。

### `RmcPotDatFixed.set_comment`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `comment` | `str` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:477`。

### `RmcPotDatFixed.get_density`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `float`。定義位置: `rmc_pot_dat_fixed.py:487`。

### `RmcPotDatFixed.set_density`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `rho` | `Union[int, float]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:506`。

### `RmcPotDatFixed.get_cutoffs`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[Union[int, float]]`。定義位置: `rmc_pot_dat_fixed.py:516`。

### `RmcPotDatFixed.set_cutoffs`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `values` | `Sequence[Union[int, float]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:539`。

### `RmcPotDatFixed.get_maximum_moves`

戻り値の型注釈は `Tuple[float, float]`。定義位置は `rmc_pot_dat_fixed.py:620`。

### `RmcPotDatFixed.get_max_moves`

`get_maximum_moves()` に委譲する廃止予定の互換メソッドです。

### `RmcPotDatFixed.set_maximum_moves`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `values` | `Sequence[Union[int, float]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:651`。

### `RmcPotDatFixed.get_r_spacing`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `float`。定義位置: `rmc_pot_dat_fixed.py:678`。

### `RmcPotDatFixed.set_r_spacing`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `dr` | `Union[int, float]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:700`。

### `RmcPotDatFixed.get_moveout_option`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:712`。

### `RmcPotDatFixed.set_moveout_option`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `use_moveout` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:752`。

### `RmcPotDatFixed.get_num_config_to_collect`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:787`。

### `RmcPotDatFixed.set_num_config_to_collect`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `num_config` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:828`。

### `RmcPotDatFixed.get_print_interval`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:884`。

### `RmcPotDatFixed.set_print_interval`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `interval_step` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:920`。

### `RmcPotDatFixed.get_time_and_save`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Tuple[float, int]`。定義位置: `rmc_pot_dat_fixed.py:951`。

### `RmcPotDatFixed.set_time_and_save`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `time_limit_min` | `float` |
| `save_interval_step` | `float` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:995`。

### `RmcPotDatFixed.get_data_flags`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Tuple[int, int, int, int]`。定義位置: `rmc_pot_dat_fixed.py:1045`。

### `RmcPotDatFixed.set_data_flags`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `flags` | `Sequence[int]` |
| `partial_coeffs` | `Optional[Sequence[float]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `Optional[bool]`。定義位置: `rmc_pot_dat_fixed.py:1069`。

### `RmcPotDatFixed.get_exp_filename`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `exp_index` | `int` |

戻り値の型注釈: `str`。定義位置: `rmc_pot_dat_fixed.py:1213`。

### `RmcPotDatFixed.set_exp_filename`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `path` | `Union[str, Path]` |
| `exp_index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:1252`。

### `RmcPotDatFixed.get_exp_range`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `exp_index` | `int` |

戻り値の型注釈: `Tuple[int, int]`。定義位置: `rmc_pot_dat_fixed.py:1317`。

### `RmcPotDatFixed.set_exp_range`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `start` | `int` |
| `end` | `int` |
| `exp_index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:1332`。

### `RmcPotDatFixed.get_scale_factor`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `exp_index` | `int` |

戻り値の型注釈: `Union[float, bool]`。定義位置: `rmc_pot_dat_fixed.py:1459`。

### `RmcPotDatFixed.set_scale_factor`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `float` |
| `exp_index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `Optional[bool]`。定義位置: `rmc_pot_dat_fixed.py:1466`。

### `RmcPotDatFixed.get_sigma_factor`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `exp_index` | `int` |

戻り値の型注釈: `float`。定義位置: `rmc_pot_dat_fixed.py:1480`。

### `RmcPotDatFixed.set_sigma_factor`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `sigma` | `float` |
| `sigma_mode` | `str` |
| `exp_index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `Optional[bool]`。定義位置: `rmc_pot_dat_fixed.py:1515`。

### `RmcPotDatFixed.get_amplitude_scaling`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `exp_index` | `int` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:1578`。

### `RmcPotDatFixed.set_amplitude_scaling`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `bool` |
| `exp_index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:1582`。

### `RmcPotDatFixed.get_constant_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `exp_index` | `int` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:1595`。

### `RmcPotDatFixed.set_constant_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `bool` |
| `exp_index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:1599`。

### `RmcPotDatFixed.get_linear_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `exp_index` | `int` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:1609`。

### `RmcPotDatFixed.set_linear_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `bool` |
| `exp_index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:1613`。

### `RmcPotDatFixed.get_quadratic_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `exp_index` | `int` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:1623`。

### `RmcPotDatFixed.set_quadratic_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `bool` |
| `exp_index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_fixed.py:1627`。

### `RmcPotDatFixed.get_angle_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `rmc_pot_dat_fixed.py:1730`。

### `RmcPotDatFixed.set_angle_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `指定なし` |
| `auto_write` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `rmc_pot_dat_fixed.py:1734`。

### `RmcPotDatFixed.get_coord_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `rmc_pot_dat_fixed.py:1790`。

### `RmcPotDatFixed.set_coord_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `指定なし` |
| `auto_write` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `rmc_pot_dat_fixed.py:1794`。

### `RmcPotDatFixed.get_avg_coord_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `rmc_pot_dat_fixed.py:1837`。

### `RmcPotDatFixed.set_avg_coord_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `指定なし` |
| `auto_write` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `rmc_pot_dat_fixed.py:1841`。

### `RmcPotDatFixed.get_potential_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:2332`。

### `RmcPotDatFixed.set_potential_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2350`。

### `RmcPotDatFixed.get_fnc_switch`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:2367`。

### `RmcPotDatFixed.get_fnc_options`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[str]`。定義位置: `rmc_pot_dat_fixed.py:2391`。

### `RmcPotDatFixed.set_fnc_switch`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `Union[bool, int]` |
| `opt` | `Optional[Union[str, Sequence[str]]]` |
| `keep_existing_opt` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2457`。

### `RmcPotDatFixed.get_fnc_distance_ranges`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `fnc_name` | `Optional[str]` |

戻り値の型注釈: `Dict[int, Tuple[float, float]]`。定義位置: `rmc_pot_dat_fixed.py:2556`。

### `RmcPotDatFixed.set_fnc_distance_ranges`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `ranges` | `Dict[int, Tuple[float, float]]` |
| `fnc_name` | `Optional[str]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2623`。

### `RmcPotDatFixed.get_initial_bin_shift`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:2707`。

### `RmcPotDatFixed.set_initial_bin_shift`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2720`。

### `RmcPotDatFixed.get_xmax_used`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `float`。定義位置: `rmc_pot_dat_fixed.py:2731`。

### `RmcPotDatFixed.set_xmax_used`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `float` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2744`。

### `RmcPotDatFixed.get_num_atoms_per_move`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:2757`。

### `RmcPotDatFixed.set_num_atoms_per_move`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2774`。

### `RmcPotDatFixed.get_history_buffer_size`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:2785`。

### `RmcPotDatFixed.set_history_buffer_size`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2798`。

### `RmcPotDatFixed.get_display_update_interval`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:2809`。

### `RmcPotDatFixed.set_display_update_interval`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2818`。

### `RmcPotDatFixed.get_custom_move_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:2829`。

### `RmcPotDatFixed.set_custom_move_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2838`。

### `RmcPotDatFixed.get_load_histogram_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:2849`。

### `RmcPotDatFixed.set_load_histogram_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2858`。

### `RmcPotDatFixed.get_max_atoms_per_cell`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:2869`。

### `RmcPotDatFixed.set_max_atoms_per_cell`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2878`。

### `RmcPotDatFixed.get_swap_settings`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Tuple[int, int]`。定義位置: `rmc_pot_dat_fixed.py:2889`。

### `RmcPotDatFixed.set_swap_settings`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `fraction` | `指定なし` |
| `allow_flag` | `指定なし` |
| `pairs` | `指定なし` |
| `auto_write` | `指定なし` |

戻り値の型注釈: `指定なし`。定義位置: `rmc_pot_dat_fixed.py:2902`。

### `RmcPotDatFixed.get_thread_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_fixed.py:2935`。

### `RmcPotDatFixed.set_thread_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2944`。

### `RmcPotDatFixed.get_local_invariance`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `line_no_1based` | `int` |

戻り値の型注釈: `Tuple[int, List[float], int, List[float]]`。定義位置: `rmc_pot_dat_fixed.py:2955`。

### `RmcPotDatFixed.set_local_invariance`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `line_no_1based` | `int` |
| `sigma_values` | `Sequence[Union[int, float]]` |
| `ratios` | `Sequence[Union[int, float]]` |
| `mode` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:2984`。

### `RmcPotDatFixed.get_non_periodic`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `line_no_1based` | `int` |

戻り値の型注釈: `Tuple[float, bool]`。定義位置: `rmc_pot_dat_fixed.py:3028`。

### `RmcPotDatFixed.set_non_periodic`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `line_no_1based` | `int` |
| `sample_radius` | `Union[int, float]` |
| `recentre` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:3055`。

### `RmcPotDatFixed.get_vibrational_amplitudes`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `line_no_1based` | `int` |

戻り値の型注釈: `List[float]`。定義位置: `rmc_pot_dat_fixed.py:3156`。

### `RmcPotDatFixed.set_vibrational_amplitudes`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `line_no_1based` | `Union[int, Sequence[Union[int, float]]]` |
| `sigma_values` | `Optional[Sequence[Union[int, float]]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:3176`。

### 旧版の `_Line.render`

旧版で値とコメントから1行の文字列を返していた内部処理です。現在は
`RmcPotDatFixed.write()` でファイル全体を保存します。

### `main`

| 引数 | 型注釈 |
|---|---|
| （なし） | — |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_fixed.py:3221`。

