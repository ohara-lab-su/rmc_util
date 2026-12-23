# `rmc_util.rmc_pot_dat_free`

ソース: `src/rmc_util/rmc_pot_dat_free.py`

## クラス `RmcPotDatFree`

RMC_POT の自由形式 DAT をセクションとキーの単位で編集します。同名タグの物理ブロックは出現順に保持し、`get()` や `get_all()` では番号で指定できます。多重度 1 のタグの専用 getter は分割されたブロックを一つの設定として読みます。実験・制約はタグごとに扱い、繰り返し可能な値は出現順を保ちます。

用途別の設定メソッドと、`get()` による読込と `add()` による値の追記を使えます。直接操作はメモリ上で行い、DAT に反映するには `write()` を呼び出します。getter が返す未設定時の値は、このクラスの戻り値です。DAT にキーがない場合、計算時には使用する RMC_POT の既定値が適用されます。

高度な幾何学的制約に対応する実行ファイルは [ビルドガイド](../guide/installation.md#rmc-pot-build-options) を参照してください。

`set_puremd_potential(enabled=True, *, force_field=None, sigma=None, total_charge=0.0, auto_write=None)` は C++ 対応版が読む `[GENERAL]` の PuReMD 設定を書きます。係数は外部ファイルで、総電荷は 0 e、σ² は kcal/mol。 [設定と復元手順](../puremd.md)

<!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

`set_puremd_qeq_failure(policy, *, auto_write=None)` は `[GENERAL]` に
`PUREMD-QEQ-FAILURE` を書きます。警告を受けたときの動作は対応する
実行ファイルが選択値に従って決めます。
{ref}`QEq 警告時の設定 <puremd-qeq-failure-ja>`

`set_puremd_charge_model(model, *, auto_write=None)` は `[GENERAL]` に
`PUREMD-REAXFF-CHARGE-MODEL` を単一値で設定します。`QEQ`、`EE`、`ACKS2`
を受け付け、それ以外は `ValueError` になります。`auto_write=None` は
インスタンスの保存設定に従います。

{ref}`電荷モデルの設定 <puremd-charge-model-ja>`

### `__init__(self, config: Optional[Config]=None, logger: Optional[XLogger]=None, *, cfg_name: Optional[str]=None, auto_write: bool=True, version: str='#003', prefer_existing: bool=False)`

既存の自由形式 DAT を読み込むか、新規作成する。

新規作成時はメモリ上のテンプレートに Config の初期値を適用する。
`auto_write=True` では初期化時に保存し、`False` では `write()` で保存する。

Args:
    config: 新規 DAT の初期値を持つ設定。省略時は Config を作成する。
    logger: ログ出力先。省略時は XLogger を作成する。
    cfg_name: 拡張子を除いた DAT のパス。省略時は ``config.cfg_name``。
    auto_write: 各メソッドの ``auto_write`` に ``None`` を渡した場合の保存設定。
    version: 新規 DAT の形式識別子。``"#002"`` または ``"#003"``。
        既存ファイルを開く場合は、ファイルに記録された識別子を使う。
    prefer_existing: 表ポテンシャル登録時、True なら既存の DAT 設定と参照表を
        検証し、False なら指定された設定を適用する。

Raises:
    ValueError: DAT の形式識別子または内容が不正な場合。

COS、COORD、SNC、BVS、CONC の setter で新規追加するときは次の連続した番号を指定します。既存の制約は番号を指定して更新できます。表ポテンシャルを登録した後に元素順を変える場合は、`clear_pair_potential()` で参照を解除してから新しい型順で登録し直します。

### `create_dat_file(self, basename: str)`

テンプレートから自由形式 DAT を新規作成する。

テンプレートは ``FNC-TYPE = NONE`` を持ち、``[ BPOT ]`` を含まない。

Args:
    basename: 出力先のパス。末尾の ``.dat`` は省く。

Returns:
    作成した場合は True。同名のファイルが存在する場合は False。

### `load(self)`

現在の構成名に対応する自由形式 DAT を読み込む。

セクション名とキー名は大文字にそろえ、同じキーの値を出現順に保持する。
同名タグのブロックは、番号を指定する操作のために出現順で保持する。
空行と ``!`` 以降のコメントを除き、継続行は直前の値に空白で連結する。
``[ END ]`` があれば、その位置で読み込みを終える。

Returns:
    読み込めた場合は True。対象ファイルが存在しない場合は False。

Raises:
    ValueError: ファイルが空、先頭行の識別子が不正、またはセクションと
        キーの記述順が不正な場合。

### `write(self, out_name: Optional[str]=None)`

自由形式 DAT を検証して保存し、出力を同じオブジェクトに読み戻す。別名に保存した場合も、次回の既定の保存先は構成名に従う。

Args:
    out_name: 出力先のパス。末尾の ``.dat`` は省く。
        None の場合は現在の構成名を使う。

Raises:
    ValueError: FNC、トポロジー、AENET の設定が不正または競合する場合。

### `add(self, section: str, key: str, value: Any, index: int=0)`

指定のキーに値を追加する。

対象の位置まで同名のセクションを追加する。値は既存の値の後ろに追加する。
変更をファイルへ反映するには ``write()`` を呼び出す。

Args:
    section: セクション名。大文字小文字は区別しない。
    key: キー名。大文字小文字は区別しない。
    value: 文字列、数値、数値列、または真偽値。
    index: 同名セクション内の 0 始まりの番号。

### `get(self, section: str, key: str, index: int=0, default: Optional[str]=None)`

自由形式の指定キーから最初の値を取得する。

Args:
    section: セクション名。
    key: キー名。
    index: 同名セクションが複数ある場合の 0 始まり位置。
    default: セクションまたはキーが存在しない場合の戻り値。

Returns:
    最初の値、または ``default``。

### `get_all(self, section: str, key: str, index: int=0)`

自由形式の指定キーに登録された全値を取得する。

Args:
    section: セクション名。
    key: キー名。
    index: 同名セクションが複数ある場合の 0 始まり位置。

Returns:
    登録順を維持した値リスト。対象が存在しない場合は空リスト。

### `initialize_sections(self, section: str, *, auto_write: Optional[bool]=None)`

指定名のセクションをすべて削除する。

Args:
    section: 削除するセクション名。前後の空白と大文字小文字は区別しない。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: セクション名が空の場合。

### `initialize_qn_constraints(self, *, auto_write: Optional[bool]=None)`

既存の Qn 制約をすべて削除する。

``clear_qn_constraints()`` と同じ操作を行う互換メソッド。

Args:
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `add_section(self, section: str)`

空のセクションをメモリ上で末尾に追加する。

追加したセクションは専用の setter や ``add()`` で編集できる。

Args:
    section: 追加するセクション名。

Returns:
    追加したセクションの同名セクション内での 0 始まりの番号。

### `remove_section(self, section: str, index: int=0)`

指定位置の自由形式セクションを削除する。

Args:
    section: セクション名。
    index: 同名セクションが複数ある場合の 0 始まり位置。

Raises:
    IndexError: 指定したセクション位置が存在しない場合。

### `remove(self, section: str, key: str, index: int=0)`

指定セクションからキーと全値を削除する。

Args:
    section: セクション名。
    key: 削除するキー名。
    index: 同名セクションが複数ある場合の 0 始まり位置。

Notes:
    対象セクションまたはキーが存在しない場合は何も変更しない。

### `section_count(self, section: str)`

指定名の自由形式セクション数を返す。

Args:
    section: セクション名。

Returns:
    同名セクションの件数。

### `set_cfg_name(self, cfg_name: str)`

DAT の読み書きに使う構成名を変更する。

共有する Config にも新しい構成名を設定する。現在編集中の内容は保持する。

Args:
    cfg_name: 拡張子を除いた DAT のパス。

### `set_element_info(self, element_info: Sequence[str], *, auto_write: Optional[bool]=None)`

原子タイプ順に元素記号を設定する。

Args:
    element_info: CFG の原子タイプ順に並べた ``CHEMICAL-SYMBOLS``。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 元素記号が空、または登録済みの表ポテンシャルの元素順を変更する場合。

### `get_comment(self)`

試料タイトル ``TITLE`` を取得する。

Returns:
    タイトルの文字列。未設定の場合は空文字列。

### `set_comment(self, comment: str, *, auto_write: Optional[bool]=None)`

試料タイトル ``TITLE`` を設定する。

Args:
    comment: DAT に記録する試料タイトル。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_density(self)`

数密度 ``NDENS`` を取得する。

Returns:
    数密度 [Å⁻³]。未設定の場合や数値に変換できない場合は False。

### `set_density(self, rho: Union[int, float], *, auto_write: Optional[bool]=None)`

数密度 ``NDENS`` を明示的に設定する。

全 ``[ GENERAL ]`` から競合する ``HALFBOX`` を削除し、
先頭の ``[ GENERAL ]`` にだけ ``NDENS`` を残す。

Args:
    rho: 原子数密度 [Å⁻³]。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_cutoffs(self)`

原子タイプ対の最小距離 ``CUT-OFF`` を取得する。

Returns:
    DAT に記載された順の値。数値は int または float、その他は文字列。
    未設定の場合は空リスト。

### `set_cutoffs(self, values: Union[str, Sequence[Union[int, float]]], *, auto_write: Optional[bool]=None)`

原子タイプ対の最小距離 ``CUT-OFF`` を設定する。

RMC_POT 2.3 以降では ``MIN`` または ``MIN-ALL`` を指定すると、
初期配置から最小距離を求める。

Args:
    values: RMC_POT の部分対の順に並べた距離 [Å]、または自由形式の指定文字列。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_max_moves(self)`

原子タイプごとの最大移動距離 ``MAX-MOVES`` を取得する。

Returns:
    原子タイプ順の距離 [Å]。未設定の場合や数値に変換できない場合は空リスト。

### `set_maximum_moves(self, values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None)`

原子タイプごとの最大移動距離 ``MAX-MOVES`` を設定する。

Args:
    values: CFG の原子タイプ順に並べた最大移動距離 [Å]。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_r_spacing(self)`

動径分布のビン幅 ``R-SPACING`` を取得する。

Returns:
    ビン幅 [Å]。未設定の場合は 0.0。

Raises:
    ValueError: ビン幅を数値に変換できない場合。

### `set_r_spacing(self, dr: Union[int, float], *, auto_write: Optional[bool]=None)`

動径分布のビン幅 ``R-SPACING`` を設定する。

Args:
    dr: ビン幅 [Å]。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_moveout_option(self)`

移動先に関する ``MOVEOUT`` オプションを取得する。

このオプションは、初期配置にカットオフ距離より近い原子対がある場合に、
その原子対を離す試行を促す。

Returns:
    有効なら True。無効または未設定なら False。

### `set_moveout_option(self, use_moveout: bool, *, auto_write: Optional[bool]=None)`

``MOVEOUT`` オプションの有効・無効を設定する。

Args:
    use_moveout: 有効にする場合は True、無効にする場合は False。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_num_config_to_collect(self)`

通常の計算時間終了後に収集する原子配置の数 ``COLL-NUMBER`` を取得する。

Returns:
    収集する配置数。未設定の場合は 0。

### `set_num_config_to_collect(self, num_config: int, *, auto_write: Optional[bool]=None)`

通常の計算時間終了後に収集する原子配置の数 ``COLL-NUMBER`` を設定する。

Args:
    num_config: 収集する配置数。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_print_interval(self)`

進捗の表示間隔 ``PRINT-STEP`` を取得する。

Returns:
    表示間隔のステップ数。未設定の場合は 0。

### `set_print_interval(self, interval_step: int, *, auto_write: Optional[bool]=None)`

進捗の表示間隔 ``PRINT-STEP`` を設定する。

Args:
    interval_step: 表示間隔のステップ数。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_time_and_save(self)`

実行時間と途中保存の間隔を取得する。

Returns:
    ``(実行時間, 保存間隔)``。いずれも分単位で、未設定の値は 0。
    実行時間は float、保存間隔は int で返す。

### `set_time_and_save(self, time_limit_min: float, save_interval_step: float, *, auto_write: Optional[bool]=None)`

実行時間 ``RUN-TIME`` と保存間隔 ``SAVE-TIME`` を設定する。

Args:
    time_limit_min: 実行時間の上限 [分]。
    save_interval_step: 途中保存の間隔 [分]。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_data_flags(self)`

実験データの件数を種別ごとに取得する。

Returns:
    GR、ND、XRD、EXAFS の順の件数を格納したタプル。

### `set_data_flags(self, flags: Sequence[int], *, auto_write: Optional[bool]=None)`

使用する実験データ種別を選ぶ。

有効な種別ごとに、最初の既存 ``[ EXP ]`` を使う。該当するセクションが
ない場合は ``TYPE`` だけを持つセクションを作成する。各種別を 1 件に
そろえ、無効な種別のセクションを削除する。

Args:
    flags: GR、ND、XRD、EXAFS の順の 4 要素。有効なら 1、無効なら 0。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    更新した場合は True。要素数またはフラグ値が不正な場合は False。

### `get_exp_filename(self, *, exp_index: int=0)`

指定した実験セクションのファイル名を取得する。

Args:
    exp_index: 全 ``[ EXP ]`` 内の 0 始まりの番号。

Returns:
    有効な ``DATAFILE`` の値。セクションがない場合や、ファイル名が空または
    未設定の場合は False。

### `set_exp_filename(self, path: Union[str, Path], *, exp_index: int=0, auto_write: Optional[bool]=None)`

指定した実験セクションの ``DATAFILE`` を更新する。

Args:
    path: 実験データファイルのパス。
    exp_index: 全 ``[ EXP ]`` 内の 0 始まりの番号。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    更新した場合は True。対象のセクションが存在しないか空の場合は False。

### `get_exp_range(self)`

最初の実験セクションの使用点範囲を取得する。

Returns:
    1 始まりの ``(開始点番号, 終了点番号)``。``POINT-RANGE`` が未設定か
    不正の場合は False。

### `set_exp_range(self, start: int, end: int, *, exp_index: int=0, auto_write: Optional[bool]=None)`

指定した実験セクションの使用点範囲を設定する。

``POINT-RANGE`` を設定し、同じセクションの別形式の範囲指定を削除する。

Args:
    start: 1 始まりの開始点番号。
    end: 範囲に含める最後の点番号。開始点番号以上を指定する。
    exp_index: 全 ``[ EXP ]`` 内の 0 始まりの番号。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    更新した場合は True。範囲が不正、または対象のセクションが
    存在しないか空の場合は False。

### `get_scale_factor(self)`

最初の実験データから引く定数 ``CONST-SUBTRACT`` を取得する。

Returns:
    差し引く定数。キーが未設定の場合は 0.0。対象セクションがない場合や
    数値に変換できない場合は False。

### `set_scale_factor(self, value: float, *, auto_write: Optional[bool]=None)`

最初の実験データから引く定数 ``CONST-SUBTRACT`` を設定する。

Args:
    value: 実験値から差し引く定数。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    更新した場合は True。先頭の ``[ EXP ]`` が存在しないか空の場合は False。

### `get_sigma_factor(self)`

最初の実験データの重みパラメーター ``SIGMA`` を取得する。

Returns:
    先頭の sigma 値。未設定または数値に変換できない場合は False。

### `set_sigma_factor(self, sigma: float, *, auto_write: Optional[bool]=None)`

最初の実験データの重みパラメーター ``SIGMA`` を設定する。

Args:
    sigma: 実験データの重みを定める sigma 値。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    更新した場合は True。先頭の ``[ EXP ]`` が存在しないか空の場合は False。

### `get_amplitude_scaling(self)`

最初の実験曲線の振幅倍率をフィットするか ``RENORM`` から取得する。

Returns:
    振幅倍率のフィットが有効なら True。無効または未設定なら False。

互換名は `get_renorm()` です。

### `set_amplitude_scaling(self, value: bool, *, auto_write: Optional[bool]=None)`

RMC_POT が最初の実験曲線に掛ける振幅倍率をフィットするか設定する。

最初の ``[ EXP ]`` の ``RENORM`` を更新する。

Args:
    value: 振幅倍率をフィットする場合は True。通常の F(Q) フィットでは
        False にすると倍率を 1 に固定する。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    更新した場合は True。先頭の ``[ EXP ]`` が存在しないか空の場合は False。

互換名は `set_renorm()` です。

### `get_constant_background(self)`

最初の実験データの定数項補正フラグを取得する。

Returns:
    補正が有効なら True。無効または未設定なら False。

### `set_constant_background(self, value: bool, *, auto_write: Optional[bool]=None)`

最初の実験データの定数項補正フラグを設定する。

`POLY-BACK-FLAGS` の対象項を更新する。

Args:
    value: 対象の補正を有効にする場合は True。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    更新した場合は True。先頭の `[ EXP ]` が存在しないか空の場合は False。

### `get_linear_background(self)`

最初の実験データの一次項補正フラグを取得する。

Returns:
    補正が有効なら True。無効または未設定なら False。

### `set_linear_background(self, value: bool, *, auto_write: Optional[bool]=None)`

最初の実験データの一次項補正フラグを設定する。

`POLY-BACK-FLAGS` の対象項を更新する。

Args:
    value: 対象の補正を有効にする場合は True。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    更新した場合は True。先頭の `[ EXP ]` が存在しないか空の場合は False。

### `get_quadratic_background(self)`

最初の実験データの二次項補正フラグを取得する。

Returns:
    補正が有効なら True。無効または未設定なら False。

### `set_quadratic_background(self, value: bool, *, auto_write: Optional[bool]=None)`

最初の実験データの二次項補正フラグを設定する。

`POLY-BACK-FLAGS` の対象項を更新する。

Args:
    value: 対象の補正を有効にする場合は True。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    更新した場合は True。先頭の `[ EXP ]` が存在しないか空の場合は False。

### `get_angle_constraint_count(self)`

``[ COS ]`` の結合角分布制約の件数を取得する。

Returns:
    ``[ COS ]`` のセクション数。

### `set_angle_constraint_count(self, value: int, *, auto_write: Optional[bool]=None)`

固定形式互換の API で結合角分布制約の件数を扱う。

Args:
    value: 0 は全 ``[ COS ]`` の削除。正の値は現在の件数との一致を確認する。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    削除した場合または正の件数が一致した場合は True。
    正の件数が一致しない場合は False。

Raises:
    ValueError: 件数が負の場合。

### `get_coord_constraint_count(self)`

``[ COORD ]`` の通常配位数制約の件数を取得する。

Returns:
    ``[ COORD ]`` のセクション数。

### `set_coord_constraint_count(self, value: int, *, auto_write: Optional[bool]=None)`

固定形式互換の API で通常配位数制約の件数を扱う。

Args:
    value: 0 は全 ``[ COORD ]`` の削除。正の値は現在の件数との一致を確認する。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    削除した場合または正の件数が一致した場合は True。
    正の件数が一致しない場合は False。

Raises:
    ValueError: 件数が負の場合。

### `get_avg_coord_constraint_count(self)`

``[ AVCOORD ]`` の平均配位数制約の件数を取得する。

Returns:
    ``[ AVCOORD ]`` のセクション数。

### `set_avg_coord_constraint_count(self, value: int, *, auto_write: Optional[bool]=None)`

固定形式互換の API で平均配位数制約の件数を扱う。

Args:
    value: 0 は全 ``[ AVCOORD ]`` の削除。正の値は現在の件数との一致を確認する。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    削除した場合または正の件数が一致した場合は True。
    正の件数が一致しない場合は False。

Raises:
    ValueError: 件数が負の場合。

### `get_potential_flag(self)`

ポテンシャル設定の有無を取得する。

Returns:
    ``[ NBPOT ]``、``[ BPOT ]``、``[ AENET ]``、``[ TABPOT ]`` のうち
    いずれかがあれば 1、なければ 0。

### `set_potential_flag(self, value: int, *, auto_write: Optional[bool]=None)`

固定形式互換の API でポテンシャルの有無を扱う。

Args:
    value: 0 は ``[ NBPOT ]``、``[ BPOT ]``、``[ AENET ]``、``[ TABPOT ]``
        の削除。正の値は既存設定の有無を確認する。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    削除した場合、または正の値を指定したときに設定があれば True。
    正の値を指定したときに設定がなければ False。

Raises:
    ValueError: フラグが負の場合。

### `get_fnc_switch(self)`

FNC またはトポロジーの設定を番号で取得する。

モード 1 は初期配置が距離範囲を満たすことを要求する。2 は初期配置に
合わせて範囲を調整し、3 は範囲外の距離が範囲に近づく移動を許す。
1～3 は対応する ``.fnc`` を使い、4 は柔軟分子用の ``.top`` を使う。

Returns:
    ``[ BPOT ]`` があれば 4。それ以外は ``FNC-TYPE`` に従い、
    ``NONE`` または未設定なら 0、``NORMAL`` は 1、``ADJUST`` は 2、
    ``MOVE_IN`` または ``MOVE-IN`` は 3。

Raises:
    ValueError: 未対応の ``FNC-TYPE`` が設定されている場合。

### `get_fnc_options(self)`

FNC またはトポロジーの追加オプションを取得する。

Returns:
    トポロジーでは ``[ BPOT ]`` の ``COMP-OPTION`` の値の列。
    各キーの値を 1 要素として返す。例は ``["_FF_OPLS", "ORI_ANGLE"]``。
    それ以外では ``FNC-TYPE`` のモード名に続くトークンの列。
    追加オプションが未設定の場合は空リスト。

Raises:
    ValueError: 未対応の ``FNC-TYPE`` が設定されている場合。

### `set_fnc_switch(self, value: Union[bool, int], *, opt: Optional[Union[str, Sequence[str]]]=None, keep_existing_opt: bool=True, auto_write: Optional[bool]=None)`

FNC またはトポロジーの使用方法を設定する。

0 を指定すると ``[ BPOT ]`` を削除する。4 では ``FNC-TYPE = NONE``
を設定し、``[ BPOT ]`` を用意する。
4 から 1～3 に切り替える場合は、先に 0 を指定して ``[ BPOT ]`` を
解除する。このメソッドはモードを設定する。必要な ``.fnc`` または
``.top`` は別途用意する。

Args:
    value: 0 は無効、1 は NORMAL、2 は ADJUST、3 は MOVE_IN、4 は
        トポロジー。False は 0、True は 1 として扱う。
    opt: 追加オプションの空白区切り文字列または文字列の列。4 では空でない
        指定を ``COMP-OPTION`` に設定する。例は ``["_FF_OPLS", "ORI_ANGLE"]``。
        既存の ``[ BPOT ]`` に対して空の指定を渡すと、既存値を保持する。
    keep_existing_opt: ``opt=None`` かつ ``value`` が整数の場合に、現在の
        追加オプションを新しい指定に引き継ぐかどうか。既存の
        ``COMP-OPTION`` を削除する指定にはならない。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: モード番号が範囲外、FNC 1～3 と ``[ BPOT ]`` の併用、
        または他の設定と競合する場合。

### `validate_mode_configuration(self, *, check_input_files: bool=False)`

FNC、トポロジー、AENET の設定を検証する。

自由形式 DAT の検証メソッド。FNC 1～3 と ``[ BPOT ]`` の併用や
AENET と競合するセクションを検査する。

Args:
    check_input_files: True の場合、構成名と同名の ``.fnc`` または ``.top``
        が必要な設定では、そのパスの存在も確認する。

Raises:
    ValueError: 未対応の FNC モード、または併用できない設定がある場合。
    FileNotFoundError: ``check_input_files=True`` で必要な入力がない場合。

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

ヒストグラムの初期ビンシフト ``BIN-SHIFT`` を取得する。

Returns:
    先頭から除外するビン数。小数部は切り捨て、未設定の場合は 0。

### `set_initial_bin_shift(self, value: int, *, auto_write: Optional[bool]=None)`

ヒストグラムの初期ビンシフト ``BIN-SHIFT`` を設定する。

Args:
    value: ヒストグラムの先頭から除外するビン数を整数で指定する。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_xmax_used(self)`

ヒストグラムの最大距離係数 ``XMAX-FACTOR`` を取得する。

Returns:
    箱の半辺長を 1 とした換算単位での最大距離。未設定の場合は 1.0。

### `set_xmax_used(self, value: float, *, auto_write: Optional[bool]=None)`

ヒストグラムの最大距離係数 ``XMAX-FACTOR`` を設定する。

Args:
    value: 箱の半辺長を 1 とした換算単位での最大距離。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_num_atoms_per_move(self)`

1 回の試行で動かす原子数を取得する。

Returns:
    ``[ CUSTMOVE ]`` の ``NMOVED-ATOMS``。未設定の場合は 1。

### `set_num_atoms_per_move(self, value: int, *, auto_write: Optional[bool]=None)`

1 回の試行で動かす原子数を設定する。

``[ CUSTMOVE ]`` が空または未設定で、移動原子数が 1 の場合は、
Config だけに原子数を記録する。

Args:
    value: 1 回に動かす原子数。1 以上を指定する。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    更新が完了した場合は True。

Raises:
    ValueError: 原子数が 1 未満の場合。

### `get_history_buffer_size(self)`

履歴バッファの大きさ ``HST_BUFFSIZE`` を取得する。

Returns:
    バッファに蓄える履歴の件数。未設定の場合は 0。

### `set_history_buffer_size(self, value: int, *, auto_write: Optional[bool]=None)`

履歴バッファの大きさ ``HST_BUFFSIZE`` を設定する。

Args:
    value: バッファに蓄える履歴の件数。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_display_update_interval(self)`

履歴のバッファリング間隔 ``HST-STEP-FACTOR`` を取得する。

Returns:
    ``SAVE-TIME`` に対する倍率。未設定の場合は 1。

### `set_display_update_interval(self, value: int, *, auto_write: Optional[bool]=None)`

履歴のバッファリング間隔 ``HST-STEP-FACTOR`` を設定する。

Args:
    value: 履歴をバッファに追加するまでのディスク保存回数。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_custom_move_flag(self)`

カスタム移動セクションの有無を取得する。

Returns:
    ``[ CUSTMOVE ]`` があれば 1、なければ 0。

### `set_custom_move_flag(self, value: int, *, auto_write: Optional[bool]=None)`

カスタム移動を有効または無効にする。

有効化時に ``[ CUSTMOVE ]`` がなければ、Config の移動原子数を使って
作成する。Config でも原子数が未設定の場合は 1 を使う。

Args:
    value: 0 で全 ``[ CUSTMOVE ]`` を削除し、1 で有効にする。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    設定が完了した場合は True。

Raises:
    ValueError: フラグが 0 または 1 以外の場合。

### `get_load_histogram_flag(self)`

保存済みヒストグラムの読込フラグ ``RELOAD`` を取得する。

Returns:
    DAT のフラグ値を整数で返す。未設定の場合は 0。

### `set_load_histogram_flag(self, value: int, *, auto_write: Optional[bool]=None)`

保存済みヒストグラムの読込フラグ ``RELOAD`` を設定する。

Args:
    value: 保存済みヒストグラムの読込を指定する場合は 1、無効にする場合は 0。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_max_atoms_per_cell(self)`

グリッドセル当たりの最大原子数を取得する。

Returns:
    ``ATOMS-IN-GRIDCELL`` の値。未設定の場合は 5。

### `set_max_atoms_per_cell(self, value: int, *, auto_write: Optional[bool]=None)`

グリッドセル当たりの最大原子数を設定する。

Args:
    value: ``ATOMS-IN-GRIDCELL`` に設定する 1 以上の原子数。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    更新が完了した場合は True。

Raises:
    ValueError: 原子数が 1 未満の場合。

### `get_swap_settings(self)`

原子タイプ交換の割合と有効フラグを取得する。

Returns:
    ``(交換試行の割合, 有効フラグ)``。``[ SWAP ]`` が存在しないか
    空の場合は ``(0.0, 0)``、それ以外は ``(FRACT の値, 1)``。

### `set_swap_settings(self, fraction: float, allow_flag: int, *, auto_write: Optional[bool]=None)`

全原子タイプ対の交換試行を設定する。

Args:
    fraction: 交換試行の割合。0 以上 1 以下で、0 は無効。
    allow_flag: 1 で有効、0 で全 ``[ SWAP ]`` を削除する。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 割合が範囲外、またはフラグが 0 または 1 以外の場合。

### `get_thread_count(self)`

使用するスレッド数 ``THREADS`` を取得する。

Returns:
    スレッド数。未設定の場合は 1。

### `set_thread_count(self, value: int, *, auto_write: Optional[bool]=None)`

使用するスレッド数 ``THREADS`` を設定する。

Args:
    value: RMC_POT が使用するスレッド数。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_angle_constraints(self)`

結合角分布制約 ``[ COS ]`` を取得する。

Returns:
    セクション順の辞書のリスト。各辞書に中心タイプ ``central_type``、
    近接条件 ``neighbor1`` と ``neighbor2``、``distribution_type``、
    ``angle_degrees``、``distribution_width``、``dcosth``、``sigma``、
    ``sigma_mode`` を格納する。各近接条件は ``atom_type`` と距離範囲
    ``minimum``、``maximum`` [Å] の辞書。省略された角度、幅、ビン幅は None。

Raises:
    ValueError: 必須キーがないか、キーの行数・値の個数・数値表記が不正な場合。

### `set_angle_constraint(self, central_type: int, neighbor1: Tuple[int, Union[int, float], Union[int, float]], neighbor2: Tuple[int, Union[int, float], Union[int, float]], *, distribution_type: str='GAUSSIAN', angle_degrees: Optional[Union[int, float]]=None, distribution_width: Optional[Union[int, float]]=None, dcosth: Optional[Union[int, float]]=None, sigma: Union[int, float], sigma_mode: str='normal', index: int=0, auto_write: Optional[bool]=None)`

結合角分布制約 ``[ COS ]`` を設定する。

指定番号のセクションを置き換える。新規追加には次の連続した番号を指定する。

Args:
    central_type: 中心原子の 1 始まりの RMC タイプ番号。
    neighbor1: 一方の近接原子の ``(タイプ番号, 距離下限, 距離上限)`` [Å]。
    neighbor2: もう一方の近接原子の ``(タイプ番号, 距離下限, 距離上限)`` [Å]。
    distribution_type: ``GAUSSIAN``、``UNIFORM``、``ABSENT`` または分布ファイル名。
    angle_degrees: 目標結合角 [度]。組み込み分布では 0～180 の値が必須。
        分布ファイルを使う場合は None。
    distribution_width: 正の分布幅。UNIFORM では角度の半幅 [度]、
        GAUSSIAN と ABSENT では余弦空間での sigma。
        分布ファイルを使う場合は None。
    dcosth: 余弦空間のビン幅。指定する場合は 0 より大きく 2 以下。
        組み込み分布を使う制約間では共通の値を使う。
    sigma: 制約の重みを定める正の値。
    sigma_mode: ``normal``、``master``、``scalable`` のいずれか。
    index: 対象となる ``[ COS ]`` の 0 始まりの番号。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    設定したセクションの 0 始まりの番号。

Raises:
    ValueError: 番号、近接条件、分布の指定、または重みが不正な場合。

### `remove_angle_constraint(self, index: int, *, auto_write: Optional[bool]=None)`

指定した結合角分布制約を削除する。

Args:
    index: 削除する ``[ COS ]`` の 0 始まりの番号。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    IndexError: 指定番号のセクションが存在しない場合。

### `clear_angle_constraints(self, *, auto_write: Optional[bool]=None)`

すべての結合角分布制約 ``[ COS ]`` を削除する。

Args:
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_coord_constraints(self)`

通常配位数制約 ``[ COORD ]`` を取得する。

Returns:
    セクション順の辞書のリスト。各辞書に ``central_type``、`neighbors`、
    ``subconstraints``、``write_cnc_detail`` を格納する。近接条件の各辞書は
    ``atom_type``、``minimum``、``maximum`` [Å] を持つ。各サブ制約は
    ``coordination_number``、``fraction``、``sigma``、``sigma_mode`` を持つ。

Raises:
    ValueError: 必須キーがないか、キーの行数・値の個数・数値表記が不正な場合。

### `add_coord_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], subconstraints: Sequence[Tuple[int, Union[int, float], Union[int, float]]], *, sigma_mode: str='normal', write_cnc_detail: bool=False, auto_write: Optional[bool]=None)`

通常配位数制約 ``[ COORD ]`` を末尾に追加する。

既存の制約は保持する。特定のセクションを更新する場合は
``set_coord_constraint(index=...)`` を使う。

Args:
    central_type: 中心原子の 1 始まりの RMC タイプ番号。
    neighbors: 近接条件の列。各要素は ``(タイプ番号, 距離下限, 距離上限)`` [Å]。
    subconstraints: ``(目標配位数, 中心原子の目標割合, sigma)`` の列。
        配位数は 0 以上、割合は 0～1、sigma は正の値を指定する。
    sigma_mode: 全サブ制約に使う ``normal``、``master``、``scalable`` のいずれか。
    write_cnc_detail: True の場合、配位数制約の詳細出力を有効にする。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    追加したセクションの 0 始まりの番号。

Raises:
    ValueError: 番号、近接条件、目標配位数、割合、または重みが不正な場合。

### `set_coord_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], subconstraints: Sequence[Tuple[int, Union[int, float], Union[int, float]]], *, index: int=0, sigma_mode: str='normal', write_cnc_detail: bool=False, auto_write: Optional[bool]=None)`

通常配位数制約 ``[ COORD ]`` を設定する。

指定番号のセクションを置き換える。新規追加には次の連続した番号を指定する。

Args:
    central_type: 中心原子の 1 始まりの RMC タイプ番号。
    neighbors: 近接条件の列。各要素は ``(タイプ番号, 距離下限, 距離上限)`` [Å]。
    subconstraints: ``(目標配位数, 中心原子の目標割合, sigma)`` の列。
        配位数は 0 以上、割合は 0～1、sigma は正の値を指定する。
    index: 対象となる ``[ COORD ]`` の 0 始まりの番号。
    sigma_mode: 全サブ制約に使う ``normal``、``master``、``scalable`` のいずれか。
    write_cnc_detail: True の場合、配位数制約の詳細出力を有効にする。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    設定したセクションの 0 始まりの番号。

Raises:
    ValueError: 番号、近接条件、目標配位数、割合、または重みが不正な場合。

### `remove_coord_constraint(self, index: int, *, auto_write: Optional[bool]=None)`

指定した通常配位数制約を削除する。

Args:
    index: 削除する ``[ COORD ]`` の 0 始まりの番号。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    IndexError: 指定番号のセクションが存在しない場合。

### `clear_coord_constraints(self, *, auto_write: Optional[bool]=None)`

すべての通常配位数制約 ``[ COORD ]`` を削除する。

Args:
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_qn_constraints(self)`

第二近接制約 ``[ SNC ]`` を取得する。

Returns:
    セクション順の辞書のリスト。各辞書に ``central_type``、
    ``first_neighbor_type``、``first_neighbor_range`` [Å]、
    ``second_neighbors``、``coordination_number``、``fraction``、``sigma``、
    ``sigma_mode`` を格納する。第二近接条件は ``atom_type``、``minimum``、
    ``maximum`` [Å] を持つ辞書のリスト。

Raises:
    ValueError: 必須キーがないか、キーの行数・値の個数・数値表記が不正な場合。

### `remove_qn_constraint(self, index: int, *, auto_write: Optional[bool]=None)`

指定した第二近接制約を削除する。

Args:
    index: 削除する ``[ SNC ]`` の 0 始まりの番号。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    IndexError: 指定番号のセクションが存在しない場合。

### `add_qn_constraint(self, central_type: int, first_neighbor_type: int, first_neighbor_minimum: Union[int, float], first_neighbor_maximum: Union[int, float], second_neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float], *, sigma_mode: str='normal', auto_write: Optional[bool]=None)`

第二近接制約 ``[ SNC ]`` を末尾に追加する。

既存の制約は保持する。特定のセクションを更新する場合は
``set_qn_constraint(index=...)`` を使う。

Args:
    central_type: 中心原子の 1 始まりの RMC タイプ番号。
    first_neighbor_type: 第一近接原子の 1 始まりの RMC タイプ番号。
    first_neighbor_minimum: 中心原子から第一近接原子までの距離下限 [Å]。
    first_neighbor_maximum: 中心原子から第一近接原子までの距離上限 [Å]。
    second_neighbors: 第二近接条件の列。各要素は第二近接原子のタイプ番号、
        第一近接原子からの距離下限 [Å]、距離上限 [Å] のタプル。
    coordination_number: 目標 Qn の n。0 以上を指定する。
    fraction: 制約を満たす中心原子の目標割合。0～1 の値を指定する。
    sigma: 制約の重みを定める正の値。
    sigma_mode: ``normal``、``master``、``scalable`` のいずれか。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    追加したセクションの 0 始まりの番号。

Raises:
    ValueError: 番号、近接条件、目標配位数、割合、または重みが不正な場合。

### `set_qn_constraint(self, central_type: int, first_neighbor_type: int, first_neighbor_minimum: Union[int, float], first_neighbor_maximum: Union[int, float], second_neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float], *, index: int=0, sigma_mode: str='normal', auto_write: Optional[bool]=None)`

第二近接制約 ``[ SNC ]`` を設定する。

指定割合の中心原子について、指定数の第一近接原子がそれぞれ距離範囲内に
少なくとも 1 個の第二近接原子を持つように制約する。指定番号のセクションは
置き換える。新規追加には次の連続した番号を指定する。

Args:
    central_type: 中心原子の 1 始まりの RMC タイプ番号。
    first_neighbor_type: 第一近接原子の 1 始まりの RMC タイプ番号。
    first_neighbor_minimum: 中心原子から第一近接原子までの距離下限 [Å]。
    first_neighbor_maximum: 中心原子から第一近接原子までの距離上限 [Å]。
    second_neighbors: 第二近接条件の列。各要素は第二近接原子のタイプ番号、
        第一近接原子からの距離下限 [Å]、距離上限 [Å] のタプル。
    coordination_number: 目標 Qn の n。0 以上を指定する。
    fraction: 制約を満たす中心原子の目標割合。0～1 の値を指定する。
    sigma: 制約の重みを定める正の値。
    index: 対象となる ``[ SNC ]`` の 0 始まりの番号。
    sigma_mode: ``normal``、``master``、``scalable`` のいずれか。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    設定したセクションの 0 始まりの番号。

Raises:
    ValueError: 番号、近接条件、目標配位数、割合、または重みが不正な場合。

### `clear_qn_constraints(self, *, auto_write: Optional[bool]=None)`

すべての第二近接制約 ``[ SNC ]`` を削除する。

Args:
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_bvs_constraints(self)`

結合原子価和制約 ``[ BVS ]`` を取得する。

Returns:
    セクション順の辞書のリスト。各辞書に ``central_type``、
    ``central_charge``、``neighbors``、``valence``、``sigma``、
    ``sigma_mode`` を格納する。各近接条件は ``atom_type``、``rmax``、
    ``r0``、``b`` [Å]、``charge`` を持つ。省略された任意項目は None。

Raises:
    ValueError: 必須キーがないか、キーの行数・値の個数・数値表記が不正な場合。

### `set_bvs_constraint(self, central_type: int, neighbors: Sequence[Tuple[int, Union[int, float], Optional[Union[int, float]], Optional[Union[int, float]], Optional[int]]], valence: Union[int, float], sigma: Union[int, float], *, central_charge: Optional[int]=None, sigma_mode: str='normal', index: int=0, auto_write: Optional[bool]=None)`

結合原子価和制約 ``[ BVS ]`` を設定する。

RMC_POT 2023.1 では ``_ADVANCED_GEOM_CONST`` を有効にした原子系用の
実行ファイルで使用する。FNC またはトポロジーが有効な場合は設定時にエラーとなる。

Args:
    central_type: 中心原子の 1 始まりの RMC タイプ番号。
    neighbors: ``(atom_type, rmax, r0, b, charge)`` の列。タイプ番号は
        1 始まりで、距離上限 ``rmax``、結合原子価パラメーター ``r0`` と
        ``b`` の単位は Å。``r0`` と ``b`` は None または -1 で RMC_POT
        の既定値を使う。既定の ``r0`` を使う場合は近接原子の形式電荷も指定する。
    valence: 中心原子の目標結合原子価和。0 以上を指定する。
    sigma: 制約の重みを定める正の値。
    central_charge: 中心原子の形式電荷。既定の ``r0`` を使う場合に指定する。
    sigma_mode: ``normal``、``master``、``scalable`` のいずれか。
    index: 対象となる ``[ BVS ]`` の 0 始まりの番号。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Returns:
    設定したセクションの 0 始まりの番号。

Raises:
    ValueError: FNC またはトポロジーが有効、もしくは制約の指定が不正な場合。

### `remove_bvs_constraint(self, index: int, *, auto_write: Optional[bool]=None)`

指定した結合原子価和制約を削除する。

Args:
    index: 削除する ``[ BVS ]`` の 0 始まりの番号。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    IndexError: 指定番号のセクションが存在しない場合。

### `clear_bvs_constraints(self, *, auto_write: Optional[bool]=None)`

すべての結合原子価和制約 ``[ BVS ]`` を削除する。

Args:
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

### `get_pair_potential_settings(self)`

表形式の非結合二体ポテンシャルの参照設定を取得する。

Returns:
    設定辞書。``type``、``cutoff``、``temperature``、``partials`` を格納する。
    各部分対には番号 ``partial_index``、ファイル名 ``filename``、数値の
    ``sigma``、元の ``sigma_token``、``sigma_prefix``、``sigma_mode`` が入る。
    TABULATED の ``[ NBPOT ]`` がなければ None。

Raises:
    ValueError: 表の参照設定が欠落または不正な場合。

(tabulated-pair-potential)=
### `set_pair_potential(self, partials: Optional[Sequence[Tuple[int, str, Union[int, float, str], str]]]=None, *, tables: Optional[Mapping[Tuple[str, str], Sequence[Tuple[float, float]]]]=None, sigma: Optional[float]=None, energy_scale: Optional[float]=None, cutoff: Optional[Union[int, float]]=None, temperature: Union[int, float]=298.0, auto_write: Optional[bool]=None) -> None`

表形式の非結合二体ポテンシャルを ``[ NBPOT ]`` に設定する。

原子系の自由形式入力向け。RMC_POT の設定は ``FNC-TYPE = NONE``
とし、``[ BPOT ]`` や ``[ AENET ]`` との併用はできない。

Args:
    partials: ``(partial_index, filename, sigma, sigma_mode)`` の列。
        ``partial_index`` は RMC_POT の 1 始まりの部分対番号。
        ``sigma_mode`` は ``normal``、``master``、``scalable`` のいずれか。
        ``sigma`` は数値、または接頭辞 ``m``、``s``、``ms`` を付けた
        文字列（例 ``"ms0.5"``）で指定できる。
    tables: 計算済みの (距離 [Å], エネルギー [eV]) の点列を、
        辞書順の元素ペアごとに指定する。距離は昇順で等間隔の 2 点以上。
        ペア番号は ``CHEMICAL-SYMBOLS`` の原子種順で決まる。
        継続計算以外で未設定なら、Config の ``element_info`` を使う。
        ``partials`` または ``tables`` のいずれかを指定する。
    sigma: ``tables`` を使用する場合に必須。全ペアに共通する有限の
        正数で、出力する表のエネルギースケールに対応した重み。
    energy_scale: ``tables`` を使用する場合に必須。第2列の eV 値に
        掛ける有限の正数。eV のまま出力するときは 1.0。
        表の値を c 倍して同じ重みを保つには sigma を sqrt(c) 倍する。
    cutoff: ``[ NBPOT ]`` の ``CUTOFF-TAB`` [Å]。省略時は RMC_POT
        の既定値。実際の上限は各表の最終距離との小さい方。表の値や
        シフトは変更せず、上限以上の寄与を評価対象から外す。
    temperature: U/kT の表示に使う温度 [K]。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 表や参照設定が不正、併用できない設定が存在する、
        または継続計算で保存済みの設定と今回の指定が一致しない場合。
    FileNotFoundError: 継続計算で参照表が存在しないか空の場合。

Notes:
    ``tables`` の ``.tabpot`` は ``auto_write=False`` でも DAT と同じ
    ディレクトリに出力する。``auto_write`` は DAT の保存だけを制御する。
    ``partials`` で既存ファイルを参照する場合は単位換算を行わない。
    ``prefer_existing=False`` で ``tables`` を指定すると、
    表を書き出して編集中の DAT の参照設定を置き換える。
    ``prefer_existing=True`` の場合は、保存済みの設定との一致と
    参照表の存在・ファイルサイズを確認し、既存の入力を使う。

References:
    RMC_POT Linux v2023.1 のマニュアル I.Q.1.3 および II.I
    に外部の距離・エネルギー表の形式がある。
    Source/RunParams.cpp:6896–6900 が ``CUTOFF-TAB`` を読み、
    Source/FNC_POT.cpp:2765 が表ごとの実効上限を決める。
    Source/HistoSet.cpp:3502–3525 は有効範囲内だけを評価する。
    Source/FNC_POT.cpp:2757–2759, 2813–2821 は第2列を無換算で
    読み込み、補間する。Source/HistoSet.cpp:3502–3525 と
    Source/units.h:74–75 は絶対値が 1e-10 より小さい値を
    別配列に入れる。Source/RMC_POT.cpp:2322–2342 の試行時の
    合算は LJ 用で、TABULATED の U / sigma² は
    Source/ChiSquared.cpp:3453–3460 で主配列から計算される。
    v0.1.13 の原子ペアあたりの kJ 換算では SHIK の試行値が
    この下限を下回る。振り分けは U / sigma² の評価より前なので、
    sigma だけを変更しても試行差は受理判定に反映されない。
    Source/RunParams.cpp:2445 と
    Source/units.h:11 の E/kT 表示は原子ペアあたりの kJ を仮定する
    （1 eV = 1.602176634e-22 kJ）。eV や kJ/mol の表では、
    この表示から物理的な E/kT は得られない。

    O. Gereben and L. Pusztai, “RMC_POT: A computer code for reverse
    monte carlo modeling the structure of disordered systems containing
    molecules of arbitrary complexity,” Journal of Computational
    Chemistry 33, 2285–2291 (2012). DOI: 10.1002/jcc.23058.
    p. 2287 のポテンシャル受理確率に用いる U / sigma² の出典。
    液体ジメチルトリスルフィドの精密化には OPLS-AA の
    結合・非結合項を用いる。

    同著者の “Conformational analysis of bis(methylthio)methane
    and diethyl sulfide molecules in the liquid phase: reverse Monte
    Carlo studies using classical interatomic potential functions,”
    Journal of Physics: Condensed Matter 25, 454201 (2013).
    DOI: 10.1088/0953-8984/25/45/454201.
    EncadS と OPLS-AA の結合・非結合項を用いた RMC の応用例。
    マニュアル I.Q.1.3 には bis(methylthio)methane のエネルギーを
    外部表から評価した例がある。

### `clear_pair_potential(self, *, auto_write: Optional[bool]=None)`

表形式の非結合二体ポテンシャル設定を削除する。

``[ NBPOT ]`` がなければ何も変更しない。参照先の表ファイルは残す。

Args:
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: ``[ NBPOT ]`` が TABULATED 形式でない場合。

### `write_pair_potential_file(cls, filename: Union[str, Path], points: Sequence[Tuple[Union[int, float], Union[int, float]]], *, comment: str='')`

距離とエネルギーの表を RMC_POT の形式で保存する。

1 行目に点数、2 行目にコメント、3 行目以降に距離とエネルギーを
書き出す。エネルギーの単位換算は行わない。

Args:
    filename: 出力先のファイルパス。
    points: ``(距離 [Å], エネルギー)`` の列。昇順かつ等間隔の距離で 2 点以上。
    comment: 表の 2 行目に書き出すコメント。

Raises:
    ValueError: 点数が不足しているか、距離が昇順かつ等間隔でない場合。

### `get_cos_constraints(self)`

結合角分布制約を取得する。

戻り値と例外は ``get_angle_constraints()`` と同じ。

### `set_cos_constraint(self, *args: Any, **kwargs: Any)`

結合角分布制約を設定する。

Args:
    *args: ``set_angle_constraint()`` に渡す位置引数。
    **kwargs: ``set_angle_constraint()`` に渡すキーワード引数。

Returns:
    設定したセクションの 0 始まりの番号。

Raises:
    ValueError: 番号、近接条件、分布の指定、または重みが不正な場合。

### `get_snc_constraints(self)`

第二近接制約を取得する。

戻り値と例外は ``get_qn_constraints()`` と同じ。

### `set_snc_constraint(self, *args: Any, **kwargs: Any)`

第二近接制約を設定する。

Args:
    *args: ``set_qn_constraint()`` に渡す位置引数。
    **kwargs: ``set_qn_constraint()`` に渡すキーワード引数。

Returns:
    設定したセクションの 0 始まりの番号。

Raises:
    ValueError: 番号、近接条件、目標配位数、割合、または重みが不正な場合。

### `get_lj_potential(self)`

Lennard-Jones 非結合ポテンシャルの設定を取得する。

Returns:
    ``[ NBPOT ]`` の各キーを文字列のリストに対応付けた辞書。
    対象のセクションがないか、``NB-TYPE`` が LJ 以外の場合は None。

### `set_lj_potential(self, ngr_types: int, lj_sigma: Sequence[Union[int, float]], lj_epsilon: Sequence[Union[int, float]], *, cutoff_vdw: Union[int, float]=1.0, cutoff_coul: Optional[Union[int, float]]=None, vdw_sigma: Union[int, float, str]=1.0, coul_sigma: Optional[Union[int, float, str]]=None, lj_power: int=12, scale_14_vdw: Union[int, float]=1.0, scale_14_coul: Optional[Union[int, float]]=None, chi_lowlimit_ratio: Optional[Union[int, float]]=None, sigma_mixing: str="geometric", overall_sigma: Optional[Union[int, float, str]]=None, auto_write: Optional[bool]=None)`

Lennard-Jones および Coulomb の非結合項を設定する。

既存の ``[ NBPOT ]`` を ``NB-TYPE = LJ`` のセクションに置き換える。

Args:
    ngr_types: GROMACS の力場タイプ数。1 以上を指定する。
    lj_sigma: 力場タイプ順の LJ 距離パラメーター [Å]。
    lj_epsilon: 力場タイプ順の LJ 井戸の深さ [kJ/mol]。タイプ間は幾何平均。
    cutoff_vdw: van der Waals 項のカットオフ。自由形式では Å で指定する。
    cutoff_coul: Coulomb 項のカットオフ。None なら ``cutoff_vdw`` を使う。
    vdw_sigma: van der Waals 項の重みを定める sigma。
    coul_sigma: Coulomb 項の重みを定める sigma。None なら ``vdw_sigma`` を使う。
    lj_power: LJ の斥力項の指数。
    scale_14_vdw: 1–4 van der Waals 相互作用に掛ける倍率。
    scale_14_coul: 1–4 Coulomb 相互作用に掛ける倍率。None なら
        ``scale_14_vdw`` を使う。
    chi_lowlimit_ratio: ポテンシャル項の初期 χ² に対する下限の比率。
        None なら下限を指定しない。
    sigma_mixing: LJ 距離パラメーターの混合則。``arithmetic`` は算術平均、
        ``geometric`` は幾何平均。
    overall_sigma: 結合・非結合のポテンシャル項に共通の重み。
        指定する場合は ``vdw_sigma=1.0`` と ``coul_sigma=None`` を使う。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 混合則が未対応、重みの指定が競合、力場タイプ数が 1 未満、
        または LJ パラメーターの個数が力場タイプ数と異なる場合。

### `get_custom_move(self)`

カスタム移動設定 ``[ CUSTMOVE ]`` を取得する。

Returns:
    ``nmoved_atoms`` と ``custom_lines`` を持つ辞書。それぞれ移動原子数と
    ``CUSTOM-LINE`` の文字列リストを表す。セクションがなければ None。

### `set_custom_move(self, nmoved_atoms: int, custom_lines: Sequence[Union[str, int, float]], *, auto_write: Optional[bool]=None)`

カスタム移動設定 ``[ CUSTMOVE ]`` を置き換える。

Args:
    nmoved_atoms: 1 回の試行で動かす原子数。1 以上を指定する。
    custom_lines: 移動パラメーターを対象のカスタム移動が要求する順に並べた列。
        各要素を 1 行の ``CUSTOM-LINE`` として書き出す。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 移動原子数が 1 未満、またはパラメーターが空の場合。

### `get_local_invariance(self)`

局所不変性設定 ``[ LOCINV ]`` を取得する。

Returns:
    ``mode``、``r_spacing`` [Å]、``intervals``、``end`` を持つ辞書。
    区間は開始点と sigma を含む DAT の値を ``(キー, 値の文字列)`` として返す。
    セクションがなければ None。

### `set_local_invariance(self, mode: str, intervals: Sequence[Tuple[Union[int, float], Union[int, float, str], str]], *, r_spacing: Optional[Union[int, float]]=None, end: Optional[Union[int, float]]=None, auto_write: Optional[bool]=None)`

局所不変性設定 ``[ LOCINV ]`` を置き換える。

実行には RMC_POT の ``_LOCAL_INV`` ビルドが必要。

Args:
    mode: ``BIN-BASED`` または ``DISTANCE-BASED``。
    intervals: ``(開始点, sigma, sigma_mode)`` の列。``BIN-BASED`` では
        1 区間を指定し、開始点は換算距離。``DISTANCE-BASED`` では
        近接原子の割合を指定する。sigma_mode は ``normal``、``master``、
        ``scalable`` のいずれか。
    r_spacing: 局所ヒストグラムのビン幅 [Å]。None ならキーを省略する。
    end: 最終区間の終点。開始点と同じ単位で指定する。
        None なら ``LOC-INT-TO`` を出力しない。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 計算モードや sigma の指定方式が未対応、区間が空、または
        ``BIN-BASED`` に複数区間を指定した場合。

### `get_non_periodic(self)`

非周期球状試料の設定 ``[ NOPER ]`` を取得する。

Returns:
    ``(球半径 [Å], 中心合わせの有効フラグ)``。セクションがなければ None。

Raises:
    KeyError: セクションがあるが ``SAMPLE-RADIUS`` が未設定の場合。
    ValueError: 球半径を数値に変換できない場合。

### `set_non_periodic(self, sample_radius: Union[int, float], *, recentre: bool=False, auto_write: Optional[bool]=None)`

非周期球状試料の設定 ``[ NOPER ]`` を置き換える。

実行には RMC_POT の ``_NO_PERIODIC`` ビルドが必要。球体積に対応する
数密度も設定する場合は、共通 API の ``RmcPotDat.set_sphere_radius()`` を使う。

Args:
    sample_radius: 球半径 [Å]。正の値を指定する。
    recentre: 試料を計算箱の中心に移す場合は True。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 球半径が 0 以下の場合。

### `get_vibrational_amplitudes(self)`

振動振幅補正に用いるガウス分布の幅を取得する。

Returns:
    ``[ VIBRAMP ]`` の ``GAUSSIAN-SIGMA`` を原子タイプ順に並べた
    リスト [Å]。未設定なら空リスト。

Raises:
    ValueError: 幅を数値に変換できない場合。

### `set_vibrational_amplitudes(self, sigma_values: Sequence[Union[int, float]], *, auto_write: Optional[bool]=None)`

振動振幅補正の設定 ``[ VIBRAMP ]`` を置き換える。

実行には RMC_POT の ``_VIBR_AMP`` ビルドが必要。

Args:
    sigma_values: 原子タイプ順に並べたガウス分布の標準偏差 [Å]。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 幅の列が空の場合。

### `get_common_neighbor_constraints(self)`

共通近接原子の制約 ``[ CONC ]`` を取得する。

Returns:
    セクション順の辞書のリスト。各辞書は DAT のキーを値の文字列リストに
    対応付ける。未設定の場合は空リスト。

### `set_common_neighbor_constraint(self, index: int, primary_type1: int, primary_type2: int, primary_minimum: Union[int, float], primary_maximum: Union[int, float], secondary: Sequence[Tuple[int, Union[int, float], Union[int, float], Union[int, float], Union[int, float]]], coordination_number: int, fraction: Union[int, float], sigma: Union[int, float, str], *, sigma_mode: str='normal', auto_write: Optional[bool]=None)`

共通近接原子の制約 ``[ CONC ]`` を設定する。

指定の距離で離れた主原子対について、両方の距離条件を満たす近接原子の数を
制約する。実行には ``_ADVANCED_GEOM_CONST`` ビルドが必要。

Args:
    index: 対象となる ``[ CONC ]`` の 0 始まりの番号。
    primary_type1: 一方の主原子の 1 始まりの RMC タイプ番号。
    primary_type2: もう一方の主原子の 1 始まりの RMC タイプ番号。
    primary_minimum: 主原子対の距離下限 [Å]。
    primary_maximum: 主原子対の距離上限 [Å]。
    secondary: ``(タイプ番号, 下限1, 上限1, 下限2, 上限2)`` の列。
        距離範囲 [Å] は順に 1 番目と 2 番目の主原子からの距離。
    coordination_number: 共通近接原子の目標数。
    fraction: 制約を満たす主原子対の目標割合。
    sigma: 制約の重みを定める値。
    sigma_mode: ``normal``、``master``、``scalable`` のいずれか。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 番号が負、近接条件が空、または sigma の指定方式が未対応の場合。

### `get_ann_potential_settings(self)`

学習済み ANN ポテンシャルの設定を取得する。

戻り値と例外は ``get_aenet_settings()`` と同じ。

### `set_ann_potential(self, *args: Any, **kwargs: Any)`

学習済み ANN ポテンシャルを登録する。

Args:
    *args: ``set_aenet_potential()`` に渡す位置引数。
    **kwargs: ``set_aenet_potential()`` に渡すキーワード引数。

Raises:
    ValueError: 併用できないセクションがある、原子タイプが重複している、
        またはポテンシャルの設定値が不正な場合。

### `get_aenet_settings(self)`

学習済み ANN ポテンシャルの設定 ``[ AENET ]`` を取得する。

Returns:
    ``potentials``、``cutoff``、``write_atomic_energy``、``aenet_step``、
    ``sigma``、``sigma_mode`` を格納した辞書。各ポテンシャルは
    ``atom_type``、``filename``、``type_name`` を格納する。
    セクションがなければ None。

Raises:
    ValueError: ポテンシャル参照や重みの指定が
        欠落もしくは不正な場合。

### `set_aenet_potential(self, potentials: Sequence[Tuple[int, str, Optional[str]]], sigma: Union[int, float], *, sigma_mode: str='normal', cutoff: Optional[Union[int, float]]=None, write_atomic_energy: bool=False, aenet_step: int=5, auto_write: Optional[bool]=None)`

学習済み ANN ポテンシャルを ``[ AENET ]`` に登録する。

実行には RMC_POT の ``_AENET`` ビルドが必要。

Args:
    potentials: 原子タイプごとの ``(atom_type, filename, type_name)`` の列。
        番号は 1 始まり。``type_name`` が None の場合、RMC_POT は
        ``CHEMICAL-SYMBOLS`` から元素記号を抽出する。
    sigma: ANN 項の χ² への寄与を重み付けする正の値。
    sigma_mode: ``normal``、``master``、``scalable`` のいずれか。
    cutoff: カットオフ [Å]。None の場合はポテンシャルファイルの値を使う。
    write_atomic_energy: True の場合、原子ごとのエネルギーを ``*.en`` に出力する。
    aenet_step: ポテンシャルを再計算するステップ間隔。1 以上を指定する。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: 併用できないセクションがある、原子タイプが重複している、
        またはポテンシャルの設定値が不正な場合。

### `add_aenet_potential_file(self, atom_type: int, filename: str, type_name: Optional[str]=None, *, auto_write: Optional[bool]=None)`

既存の ``[ AENET ]`` へ原子タイプ別 potential ファイルを追加する。

Args:
    atom_type: 1 始まりの RMC 原子タイプ番号。
    filename: AENET で学習済みの ANN potential ファイル名。
    type_name: AENET へ渡す原子タイプ名または元素記号。
        ``None`` の場合は ``CHEMICAL-SYMBOLS`` から抽出させる。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: ``[ AENET ]`` が未設定、原子タイプが重複、
        または値が不正な場合。

### `remove_aenet_potential_file(self, atom_type: int, *, auto_write: Optional[bool]=None)`

指定原子タイプの AENET potential ファイル設定を削除する。

Args:
    atom_type: 削除する RMC 原子タイプ番号。
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

Raises:
    ValueError: ``[ AENET ]`` が未設定、対象原子タイプが存在しない、
        または削除により必須設定が空になる場合。

### `clear_aenet_potential(self, *, auto_write: Optional[bool]=None)`

``[ AENET ]`` セクションと ANN potential 設定を削除する。

Args:
    auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

## `main()`

Qn 制約を含む自由形式 DAT の使用例を実行する。

``sample_free.dat`` を開くか新規作成し、試料タイトル、数密度、および
最初の ``[ SNC ]`` の設定を保存する。

## 実装に基づく API 一覧


### `RmcPotDatFree` のメソッド

| メソッド | 定義位置 | 説明（docstring 冒頭） |
|---|---:|---|
| `__init__()` | 75 | 既存の自由形式 DAT を読み込むか、新規作成する。 |
| `create_dat_file()` | 173 | テンプレートから自由形式 DAT を新規作成する。 |
| `load()` | 243 | 現在の構成名に対応する自由形式 DAT を読み込む。 |
| `write()` | 299 | 自由形式 DAT を検証して保存し、出力を同じオブジェクトに読み戻す。別名に保存した場合も、次回の既定の保存先は構成名に従う。 |
| `add()` | 520 | 指定のキーに値を追加する。 |
| `get()` | 539 | 自由形式の指定キーから最初の値を取得する。 |
| `get_all()` | 561 | 自由形式の指定キーに登録された全値を取得する。 |
| `initialize_sections()` | 581 | 指定名のセクションをすべて削除する。 |
| `initialize_qn_constraints()` | 615 | 既存の Qn 制約をすべて削除する。 |
| `add_section()` | 629 | 空のセクションをメモリ上で末尾に追加する。 |
| `remove_section()` | 644 | 指定位置の自由形式セクションを削除する。 |
| `remove()` | 663 | 指定セクションからキーと全値を削除する。 |
| `section_count()` | 679 | 指定名の自由形式セクション数を返す。 |
| `set_cfg_name()` | 690 | DAT の読み書きに使う構成名を変更する。 |
| `set_element_info()` | 701 | 原子タイプ順に元素記号を設定する。 |
| `get_comment()` | 820 | 試料タイトル \`\`TITLE\`\` を取得する。 |
| `set_comment()` | 828 | 試料タイトル \`\`TITLE\`\` を設定する。 |
| `get_density()` | 846 | 数密度 \`\`NDENS\`\` を取得する。 |
| `set_density()` | 864 | 数密度 \`\`NDENS\`\` を明示的に設定する。 |
| `get_cutoffs()` | 892 | 原子タイプ対の最小距離 \`\`CUT-OFF\`\` を取得する。 |
| `set_cutoffs()` | 915 | 原子タイプ対の最小距離 \`\`CUT-OFF\`\` を設定する。 |
| `get_max_moves()` | 940 | 原子タイプごとの最大移動距離 \`\`MAX-MOVES\`\` を取得する。 |
| `set_maximum_moves()` | 955 | 原子タイプごとの最大移動距離 \`\`MAX-MOVES\`\` を設定する。 |
| `get_r_spacing()` | 973 | 動径分布のビン幅 \`\`R-SPACING\`\` を取得する。 |
| `set_r_spacing()` | 985 | 動径分布のビン幅 \`\`R-SPACING\`\` を設定する。 |
| `get_moveout_option()` | 999 | 移動先に関する \`\`MOVEOUT\`\` オプションを取得する。 |
| `set_moveout_option()` | 1011 | \`\`MOVEOUT\`\` オプションの有効・無効を設定する。 |
| `get_num_config_to_collect()` | 1025 | 通常の計算時間終了後に収集する原子配置の数 \`\`COLL-NUMBER\`\` を取得する。 |
| `set_num_config_to_collect()` | 1034 | 通常の計算時間終了後に収集する原子配置の数 \`\`COLL-NUMBER\`\` を設定する。 |
| `get_print_interval()` | 1047 | 進捗の表示間隔 \`\`PRINT-STEP\`\` を取得する。 |
| `set_print_interval()` | 1056 | 進捗の表示間隔 \`\`PRINT-STEP\`\` を設定する。 |
| `get_time_and_save()` | 1069 | 実行時間と途中保存の間隔を取得する。 |
| `set_time_and_save()` | 1080 | 実行時間 \`\`RUN-TIME\`\` と保存間隔 \`\`SAVE-TIME\`\` を設定する。 |
| `get_data_flags()` | 1103 | 実験データの件数を種別ごとに取得する。 |
| `set_data_flags()` | 1111 | 使用する実験データ種別を選ぶ。 |
| `get_exp_filename()` | 1188 | 指定した実験セクションのファイル名を取得する。 |
| `set_exp_filename()` | 1220 | 指定した実験セクションの \`\`DATAFILE\`\` を更新する。 |
| `get_exp_range()` | 1289 | 最初の実験セクションの使用点範囲を取得する。 |
| `set_exp_range()` | 1318 | 指定した実験セクションの使用点範囲を設定する。 |
| `get_scale_factor()` | 1357 | 最初の実験データから引く定数 \`\`CONST-SUBTRACT\`\` を取得する。 |
| `set_scale_factor()` | 1376 | 最初の実験データから引く定数 \`\`CONST-SUBTRACT\`\` を設定する。 |
| `get_sigma_factor()` | 1397 | 最初の実験データの重みパラメーター \`\`SIGMA\`\` を取得する。 |
| `set_sigma_factor()` | 1415 | 最初の実験データの重みパラメーター \`\`SIGMA\`\` を設定する。 |
| `get_amplitude_scaling()` | 1487 | 最初の実験曲線の振幅倍率をフィットするか ``RENORM`` から取得する。 |
| `set_amplitude_scaling()` | 1499 | RMC_POT が最初の実験曲線に掛ける振幅倍率をフィットするか設定する。 |
| `get_constant_background()` | 1518 | 最初の実験データの定数項補正フラグを取得する。 |
| `set_constant_background()` | 1526 | 最初の実験データの定数項補正フラグを設定する。 |
| `get_linear_background()` | 1545 | 最初の実験データの一次項補正フラグを取得する。 |
| `set_linear_background()` | 1553 | 最初の実験データの一次項補正フラグを設定する。 |
| `get_quadratic_background()` | 1572 | 最初の実験データの二次項補正フラグを取得する。 |
| `set_quadratic_background()` | 1580 | 最初の実験データの二次項補正フラグを設定する。 |
| `get_angle_constraint_count()` | 1599 | \`\`[ COS ]\`\` の結合角分布制約の件数を取得する。 |
| `set_angle_constraint_count()` | 1607 | 固定形式互換の API で結合角分布制約の件数を扱う。 |
| `get_coord_constraint_count()` | 1642 | \`\`[ COORD ]\`\` の通常配位数制約の件数を取得する。 |
| `set_coord_constraint_count()` | 1650 | 固定形式互換の API で通常配位数制約の件数を扱う。 |
| `get_avg_coord_constraint_count()` | 1685 | \`\`[ AVCOORD ]\`\` の平均配位数制約の件数を取得する。 |
| `set_avg_coord_constraint_count()` | 1693 | 固定形式互換の API で平均配位数制約の件数を扱う。 |
| `get_potential_flag()` | 1730 | ポテンシャル設定の有無を取得する。 |
| `set_potential_flag()` | 1742 | 固定形式互換の API でポテンシャルの有無を扱う。 |
| `get_fnc_switch()` | 1780 | FNC またはトポロジーの設定を番号で取得する。 |
| `get_fnc_options()` | 1812 | FNC またはトポロジーの追加オプションを取得する。 |
| `set_fnc_switch()` | 1889 | FNC またはトポロジーの使用方法を設定する。 |
| `validate_mode_configuration()` | 1976 | FNC、トポロジー、AENET の設定を検証する。 |
| `get_fnc_distance_ranges()` | 2083 | FNC ファイルから制約タイプ別の距離範囲を読み取る。 |
| `set_fnc_distance_ranges()` | 2146 | FNC ファイルのヘッダーにある距離範囲を更新する。 |
| `get_initial_bin_shift()` | 2226 | ヒストグラムの初期ビンシフト \`\`BIN-SHIFT\`\` を取得する。 |
| `set_initial_bin_shift()` | 2235 | ヒストグラムの初期ビンシフト \`\`BIN-SHIFT\`\` を設定する。 |
| `get_xmax_used()` | 2248 | ヒストグラムの最大距離係数 \`\`XMAX-FACTOR\`\` を取得する。 |
| `set_xmax_used()` | 2257 | ヒストグラムの最大距離係数 \`\`XMAX-FACTOR\`\` を設定する。 |
| `get_num_atoms_per_move()` | 2268 | 1 回の試行で動かす原子数を取得する。 |
| `set_num_atoms_per_move()` | 2280 | 1 回の試行で動かす原子数を設定する。 |
| `get_history_buffer_size()` | 2312 | 履歴バッファの大きさ \`\`HST_BUFFSIZE\`\` を取得する。 |
| `set_history_buffer_size()` | 2321 | 履歴バッファの大きさ \`\`HST_BUFFSIZE\`\` を設定する。 |
| `get_display_update_interval()` | 2334 | 履歴のバッファリング間隔 \`\`HST-STEP-FACTOR\`\` を取得する。 |
| `set_display_update_interval()` | 2343 | 履歴のバッファリング間隔 \`\`HST-STEP-FACTOR\`\` を設定する。 |
| `get_custom_move_flag()` | 2356 | カスタム移動セクションの有無を取得する。 |
| `set_custom_move_flag()` | 2366 | カスタム移動を有効または無効にする。 |
| `get_load_histogram_flag()` | 2403 | 保存済みヒストグラムの読込フラグ \`\`RELOAD\`\` を取得する。 |
| `set_load_histogram_flag()` | 2412 | 保存済みヒストグラムの読込フラグ \`\`RELOAD\`\` を設定する。 |
| `get_max_atoms_per_cell()` | 2425 | グリッドセル当たりの最大原子数を取得する。 |
| `set_max_atoms_per_cell()` | 2434 | グリッドセル当たりの最大原子数を設定する。 |
| `get_swap_settings()` | 2457 | 原子タイプ交換の割合と有効フラグを取得する。 |
| `set_swap_settings()` | 2470 | 全原子タイプ対の交換試行を設定する。 |
| `get_thread_count()` | 2502 | 使用するスレッド数 \`\`THREADS\`\` を取得する。 |
| `set_thread_count()` | 2511 | 使用するスレッド数 \`\`THREADS\`\` を設定する。 |
| `get_angle_constraints()` | 2661 | 結合角分布制約 \`\`[ COS ]\`\` を取得する。 |
| `set_angle_constraint()` | 2782 | 結合角分布制約 \`\`[ COS ]\`\` を設定する。 |
| `remove_angle_constraint()` | 2928 | 指定した結合角分布制約を削除する。 |
| `clear_angle_constraints()` | 2948 | すべての結合角分布制約 \`\`[ COS ]\`\` を削除する。 |
| `get_coord_constraints()` | 2965 | 通常配位数制約 \`\`[ COORD ]\`\` を取得する。 |
| `add_coord_constraint()` | 3055 | 通常配位数制約 \`\`[ COORD ]\`\` を末尾に追加する。 |
| `set_coord_constraint()` | 3096 | 通常配位数制約 \`\`[ COORD ]\`\` を設定する。 |
| `remove_coord_constraint()` | 3209 | 指定した通常配位数制約を削除する。 |
| `clear_coord_constraints()` | 3229 | すべての通常配位数制約 \`\`[ COORD ]\`\` を削除する。 |
| `get_qn_constraints()` | 3246 | 第二近接制約 \`\`[ SNC ]\`\` を取得する。 |
| `remove_qn_constraint()` | 3353 | 指定した第二近接制約を削除する。 |
| `add_qn_constraint()` | 3373 | 第二近接制約 \`\`[ SNC ]\`\` を末尾に追加する。 |
| `set_qn_constraint()` | 3426 | 第二近接制約 \`\`[ SNC ]\`\` を設定する。 |
| `clear_qn_constraints()` | 3561 | すべての第二近接制約 \`\`[ SNC ]\`\` を削除する。 |
| `get_bvs_constraints()` | 3576 | 結合原子価和制約 \`\`[ BVS ]\`\` を取得する。 |
| `set_bvs_constraint()` | 3672 | 結合原子価和制約 \`\`[ BVS ]\`\` を設定する。 |
| `remove_bvs_constraint()` | 3819 | 指定した結合原子価和制約を削除する。 |
| `clear_bvs_constraints()` | 3838 | すべての結合原子価和制約 \`\`[ BVS ]\`\` を削除する。 |
| `get_pair_potential_settings()` | 3850 | 表形式の非結合二体ポテンシャルの参照設定を取得する。 |
| `set_pair_potential()` | 3927 | 表形式の非結合二体ポテンシャルを \`\`[ NBPOT ]\`\` に設定する。 |
| `clear_pair_potential()` | 4228 | 表形式の非結合二体ポテンシャル設定を削除する。 |
| `write_pair_potential_file()` | 4258 | 距離とエネルギーの表を RMC_POT の形式で保存する。 |
| `get_cos_constraints()` | 4301 | 結合角分布制約を取得する。 |
| `set_cos_constraint()` | 4308 | 結合角分布制約を設定する。 |
| `get_snc_constraints()` | 4323 | 第二近接制約を取得する。 |
| `set_snc_constraint()` | 4330 | 第二近接制約を設定する。 |
| `get_lj_potential()` | 4345 | Lennard-Jones 非結合ポテンシャルの設定を取得する。 |
| `set_lj_potential()` | 4364 | Lennard-Jones および Coulomb の非結合項を設定する。 |
| `get_custom_move()` | 4460 | カスタム移動設定 \`\`[ CUSTMOVE ]\`\` を取得する。 |
| `set_custom_move()` | 4475 | カスタム移動設定 \`\`[ CUSTMOVE ]\`\` を置き換える。 |
| `get_local_invariance()` | 4507 | 局所不変性設定 \`\`[ LOCINV ]\`\` を取得する。 |
| `set_local_invariance()` | 4534 | 局所不変性設定 \`\`[ LOCINV ]\`\` を置き換える。 |
| `get_non_periodic()` | 4587 | 非周期球状試料の設定 \`\`[ NOPER ]\`\` を取得する。 |
| `set_non_periodic()` | 4605 | 非周期球状試料の設定 \`\`[ NOPER ]\`\` を置き換える。 |
| `get_vibrational_amplitudes()` | 4636 | 振動振幅補正に用いるガウス分布の幅を取得する。 |
| `set_vibrational_amplitudes()` | 4654 | 振動振幅補正の設定 \`\`[ VIBRAMP ]\`\` を置き換える。 |
| `get_common_neighbor_constraints()` | 4680 | 共通近接原子の制約 \`\`[ CONC ]\`\` を取得する。 |
| `set_common_neighbor_constraint()` | 4695 | 共通近接原子の制約 \`\`[ CONC ]\`\` を設定する。 |
| `get_ann_potential_settings()` | 4764 | 学習済み ANN ポテンシャルの設定を取得する。 |
| `set_ann_potential()` | 4771 | 学習済み ANN ポテンシャルを登録する。 |
| `get_aenet_settings()` | 4806 | 学習済み ANN ポテンシャルの設定 \`\`[ AENET ]\`\` を取得する。 |
| `set_aenet_potential()` | 4895 | 学習済み ANN ポテンシャルを \`\`[ AENET ]\`\` に登録する。 |
| `add_aenet_potential_file()` | 5005 | 既存の \`\`[ AENET ]\`\` へ原子タイプ別 potential ファイルを追加する。 |
| `remove_aenet_potential_file()` | 5067 | 指定原子タイプの AENET potential ファイル設定を削除する。 |
| `clear_aenet_potential()` | 5117 | \`\`[ AENET ]\`\` セクションと ANN potential 設定を削除する。 |

### モジュール関数 `main()`

- 定義位置：5139 行
- 説明：Qn 制約を含む自由形式 DAT の使用例を実行する。

## ソースコードに基づく引数・戻り値一覧


### `RmcPotDatFree.__init__`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `config` | `Optional[Config]` |
| `logger` | `Optional[XLogger]` |
| `cfg_name` | `Optional[str]` |
| `auto_write` | `bool` |
| `version` | `str` |
| `prefer_existing` | `bool` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:75`。

### `RmcPotDatFree.create_dat_file`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `basename` | `str` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:173`。

### `RmcPotDatFree.load`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:243`。

### `RmcPotDatFree.write`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `out_name` | `Optional[str]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:299`。

### `RmcPotDatFree.add`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `section` | `str` |
| `key` | `str` |
| `value` | `Any` |
| `index` | `int` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:520`。

### `RmcPotDatFree.get`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `section` | `str` |
| `key` | `str` |
| `index` | `int` |
| `default` | `Optional[str]` |

戻り値の型注釈: `Optional[str]`。定義位置: `rmc_pot_dat_free.py:539`。

### `RmcPotDatFree.get_all`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `section` | `str` |
| `key` | `str` |
| `index` | `int` |

戻り値の型注釈: `List[str]`。定義位置: `rmc_pot_dat_free.py:561`。

### `RmcPotDatFree.initialize_sections`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `section` | `str` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:581`。

### `RmcPotDatFree.initialize_qn_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:615`。

### `RmcPotDatFree.add_section`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `section` | `str` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:629`。

### `RmcPotDatFree.remove_section`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `section` | `str` |
| `index` | `int` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:644`。

### `RmcPotDatFree.remove`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `section` | `str` |
| `key` | `str` |
| `index` | `int` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:663`。

### `RmcPotDatFree.section_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `section` | `str` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:679`。

### `RmcPotDatFree.set_cfg_name`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `cfg_name` | `str` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:690`。

### `RmcPotDatFree.set_element_info`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `element_info` | `Sequence[str]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:701`。

### `RmcPotDatFree.get_comment`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `str`。定義位置: `rmc_pot_dat_free.py:820`。

### `RmcPotDatFree.set_comment`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `comment` | `str` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:828`。

### `RmcPotDatFree.get_density`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Union[float, bool]`。定義位置: `rmc_pot_dat_free.py:846`。

### `RmcPotDatFree.set_density`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `rho` | `Union[int, float]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:864`。

### `RmcPotDatFree.get_cutoffs`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[Union[int, float, str]]`。定義位置: `rmc_pot_dat_free.py:892`。

### `RmcPotDatFree.set_cutoffs`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `values` | `Union[str, Sequence[Union[int, float]]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:915`。

### `RmcPotDatFree.get_max_moves`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[float]`。定義位置: `rmc_pot_dat_free.py:940`。

### `RmcPotDatFree.set_maximum_moves`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `values` | `Sequence[Union[int, float]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:955`。

### `RmcPotDatFree.get_r_spacing`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `float`。定義位置: `rmc_pot_dat_free.py:973`。

### `RmcPotDatFree.set_r_spacing`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `dr` | `Union[int, float]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:985`。

### `RmcPotDatFree.get_moveout_option`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:999`。

### `RmcPotDatFree.set_moveout_option`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `use_moveout` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:1011`。

### `RmcPotDatFree.get_num_config_to_collect`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:1025`。

### `RmcPotDatFree.set_num_config_to_collect`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `num_config` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:1034`。

### `RmcPotDatFree.get_print_interval`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:1047`。

### `RmcPotDatFree.set_print_interval`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `interval_step` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:1056`。

### `RmcPotDatFree.get_time_and_save`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Tuple[float, int]`。定義位置: `rmc_pot_dat_free.py:1069`。

### `RmcPotDatFree.set_time_and_save`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `time_limit_min` | `float` |
| `save_interval_step` | `float` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:1080`。

### `RmcPotDatFree.get_data_flags`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Tuple[int, int, int, int]`。定義位置: `rmc_pot_dat_free.py:1103`。

### `RmcPotDatFree.set_data_flags`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `flags` | `Sequence[int]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1111`。

### `RmcPotDatFree.get_exp_filename`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `exp_index` | `int` |

戻り値の型注釈: `Union[str, bool]`。定義位置: `rmc_pot_dat_free.py:1188`。

### `RmcPotDatFree.set_exp_filename`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `path` | `Union[str, Path]` |
| `exp_index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1220`。

### `RmcPotDatFree.get_exp_range`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Union[Tuple[int, int], bool]`。定義位置: `rmc_pot_dat_free.py:1289`。

### `RmcPotDatFree.set_exp_range`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `start` | `int` |
| `end` | `int` |
| `exp_index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1318`。

### `RmcPotDatFree.get_scale_factor`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Union[float, bool]`。定義位置: `rmc_pot_dat_free.py:1357`。

### `RmcPotDatFree.set_scale_factor`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `float` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1376`。

### `RmcPotDatFree.get_sigma_factor`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Union[float, bool]`。定義位置: `rmc_pot_dat_free.py:1397`。

### `RmcPotDatFree.set_sigma_factor`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `sigma` | `float` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1415`。

### `RmcPotDatFree.get_amplitude_scaling`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1487`。

### `RmcPotDatFree.set_amplitude_scaling`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1499`。

### `RmcPotDatFree.get_constant_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1518`。

### `RmcPotDatFree.set_constant_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1526`。

### `RmcPotDatFree.get_linear_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1545`。

### `RmcPotDatFree.set_linear_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1553`。

### `RmcPotDatFree.get_quadratic_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1572`。

### `RmcPotDatFree.set_quadratic_background`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1580`。

### `RmcPotDatFree.get_angle_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:1599`。

### `RmcPotDatFree.set_angle_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1607`。

### `RmcPotDatFree.get_coord_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:1642`。

### `RmcPotDatFree.set_coord_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1650`。

### `RmcPotDatFree.get_avg_coord_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:1685`。

### `RmcPotDatFree.set_avg_coord_constraint_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1693`。

### `RmcPotDatFree.get_potential_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:1730`。

### `RmcPotDatFree.set_potential_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:1742`。

### `RmcPotDatFree.get_fnc_switch`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:1780`。

### `RmcPotDatFree.get_fnc_options`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[str]`。定義位置: `rmc_pot_dat_free.py:1812`。

### `RmcPotDatFree.set_fnc_switch`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `Union[bool, int]` |
| `opt` | `Optional[Union[str, Sequence[str]]]` |
| `keep_existing_opt` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:1889`。

### `RmcPotDatFree.validate_mode_configuration`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `check_input_files` | `bool` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:1976`。

### `RmcPotDatFree.get_fnc_distance_ranges`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `fnc_name` | `Optional[str]` |

戻り値の型注釈: `Dict[int, Tuple[float, float]]`。定義位置: `rmc_pot_dat_free.py:2083`。

### `RmcPotDatFree.set_fnc_distance_ranges`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `ranges` | `Dict[int, Tuple[float, float]]` |
| `fnc_name` | `Optional[str]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:2146`。

### `RmcPotDatFree.get_initial_bin_shift`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:2226`。

### `RmcPotDatFree.set_initial_bin_shift`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:2235`。

### `RmcPotDatFree.get_xmax_used`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `float`。定義位置: `rmc_pot_dat_free.py:2248`。

### `RmcPotDatFree.set_xmax_used`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `float` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:2257`。

### `RmcPotDatFree.get_num_atoms_per_move`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:2268`。

### `RmcPotDatFree.set_num_atoms_per_move`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:2280`。

### `RmcPotDatFree.get_history_buffer_size`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:2312`。

### `RmcPotDatFree.set_history_buffer_size`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:2321`。

### `RmcPotDatFree.get_display_update_interval`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:2334`。

### `RmcPotDatFree.set_display_update_interval`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:2343`。

### `RmcPotDatFree.get_custom_move_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:2356`。

### `RmcPotDatFree.set_custom_move_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:2366`。

### `RmcPotDatFree.get_load_histogram_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:2403`。

### `RmcPotDatFree.set_load_histogram_flag`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:2412`。

### `RmcPotDatFree.get_max_atoms_per_cell`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:2425`。

### `RmcPotDatFree.set_max_atoms_per_cell`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `bool`。定義位置: `rmc_pot_dat_free.py:2434`。

### `RmcPotDatFree.get_swap_settings`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Tuple[float, int]`。定義位置: `rmc_pot_dat_free.py:2457`。

### `RmcPotDatFree.set_swap_settings`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `fraction` | `float` |
| `allow_flag` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:2470`。

### `RmcPotDatFree.get_thread_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:2502`。

### `RmcPotDatFree.set_thread_count`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `value` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:2511`。

### `RmcPotDatFree.get_angle_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:2661`。

### `RmcPotDatFree.set_angle_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `central_type` | `int` |
| `neighbor1` | `Tuple[int, Union[int, float], Union[int, float]]` |
| `neighbor2` | `Tuple[int, Union[int, float], Union[int, float]]` |
| `distribution_type` | `str` |
| `angle_degrees` | `Optional[Union[int, float]]` |
| `distribution_width` | `Optional[Union[int, float]]` |
| `dcosth` | `Optional[Union[int, float]]` |
| `sigma` | `Union[int, float]` |
| `sigma_mode` | `str` |
| `index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:2782`。

### `RmcPotDatFree.remove_angle_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:2928`。

### `RmcPotDatFree.clear_angle_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:2948`。

### `RmcPotDatFree.get_coord_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:2965`。

### `RmcPotDatFree.add_coord_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `central_type` | `int` |
| `neighbors` | `Sequence[Tuple[int, Union[int, float], Union[int, float]]]` |
| `subconstraints` | `Sequence[Tuple[int, Union[int, float], Union[int, float]]]` |
| `sigma_mode` | `str` |
| `write_cnc_detail` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:3055`。

### `RmcPotDatFree.set_coord_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `central_type` | `int` |
| `neighbors` | `Sequence[Tuple[int, Union[int, float], Union[int, float]]]` |
| `subconstraints` | `Sequence[Tuple[int, Union[int, float], Union[int, float]]]` |
| `index` | `int` |
| `sigma_mode` | `str` |
| `write_cnc_detail` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:3096`。

### `RmcPotDatFree.remove_coord_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:3209`。

### `RmcPotDatFree.clear_coord_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:3229`。

### `RmcPotDatFree.get_qn_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:3246`。

### `RmcPotDatFree.remove_qn_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:3353`。

### `RmcPotDatFree.add_qn_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `central_type` | `int` |
| `first_neighbor_type` | `int` |
| `first_neighbor_minimum` | `Union[int, float]` |
| `first_neighbor_maximum` | `Union[int, float]` |
| `second_neighbors` | `Sequence[Tuple[int, Union[int, float], Union[int, float]]]` |
| `coordination_number` | `int` |
| `fraction` | `Union[int, float]` |
| `sigma` | `Union[int, float]` |
| `sigma_mode` | `str` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:3373`。

### `RmcPotDatFree.set_qn_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `central_type` | `int` |
| `first_neighbor_type` | `int` |
| `first_neighbor_minimum` | `Union[int, float]` |
| `first_neighbor_maximum` | `Union[int, float]` |
| `second_neighbors` | `Sequence[Tuple[int, Union[int, float], Union[int, float]]]` |
| `coordination_number` | `int` |
| `fraction` | `Union[int, float]` |
| `sigma` | `Union[int, float]` |
| `index` | `int` |
| `sigma_mode` | `str` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:3426`。

### `RmcPotDatFree.clear_qn_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:3561`。

### `RmcPotDatFree.get_bvs_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:3576`。

### `RmcPotDatFree.set_bvs_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `central_type` | `int` |
| `neighbors` | `Sequence[Tuple[int, Union[int, float], Optional[Union[int, float]], Optional[Union[int, float]], Optional[int]]]` |
| `valence` | `Union[int, float]` |
| `sigma` | `Union[int, float]` |
| `central_charge` | `Optional[int]` |
| `sigma_mode` | `str` |
| `index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:3672`。

### `RmcPotDatFree.remove_bvs_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `index` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:3819`。

### `RmcPotDatFree.clear_bvs_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:3838`。

### `RmcPotDatFree.get_pair_potential_settings`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Optional[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:3850`。

### `RmcPotDatFree.set_pair_potential`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `partials` | `Optional[Sequence[Tuple[int, str, Union[int, float, str], str]]]` |
| `tables` | `Optional[Mapping[Tuple[str, str], Sequence[Tuple[float, float]]]]` |
| `sigma` | `Optional[float]` |
| `energy_scale` | `Optional[float]` |
| `cutoff` | `Optional[Union[int, float]]` |
| `temperature` | `Union[int, float]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:3927`。

### `RmcPotDatFree.clear_pair_potential`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:4228`。

### `RmcPotDatFree.write_pair_potential_file`

| 引数 | 型注釈 |
|---|---|
| `cls` | `指定なし` |
| `filename` | `Union[str, Path]` |
| `points` | `Sequence[Tuple[Union[int, float], Union[int, float]]]` |
| `comment` | `str` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:4258`。

### `RmcPotDatFree.get_cos_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:4301`。

### `RmcPotDatFree.set_cos_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `args` | `Any` |
| `kwargs` | `Any` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:4308`。

### `RmcPotDatFree.get_snc_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:4323`。

### `RmcPotDatFree.set_snc_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `args` | `Any` |
| `kwargs` | `Any` |

戻り値の型注釈: `int`。定義位置: `rmc_pot_dat_free.py:4330`。

### `RmcPotDatFree.get_lj_potential`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Optional[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:4345`。

### `RmcPotDatFree.set_lj_potential`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `ngr_types` | `int` |
| `lj_sigma` | `Sequence[Union[int, float]]` |
| `lj_epsilon` | `Sequence[Union[int, float]]` |
| `cutoff_vdw` | `Union[int, float]` |
| `cutoff_coul` | `Optional[Union[int, float]]` |
| `vdw_sigma` | `Union[int, float, str]` |
| `coul_sigma` | `Optional[Union[int, float, str]]` |
| `lj_power` | `int` |
| `scale_14_vdw` | `Union[int, float]` |
| `scale_14_coul` | `Optional[Union[int, float]]` |
| `chi_lowlimit_ratio` | `Optional[Union[int, float]]` |
| `sigma_mixing` | `str` |
| `overall_sigma` | `Optional[Union[int, float, str]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:4364`。

### `RmcPotDatFree.get_custom_move`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Optional[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:4460`。

### `RmcPotDatFree.set_custom_move`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `nmoved_atoms` | `int` |
| `custom_lines` | `Sequence[Union[str, int, float]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:4475`。

### `RmcPotDatFree.get_local_invariance`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Optional[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:4507`。

### `RmcPotDatFree.set_local_invariance`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `mode` | `str` |
| `intervals` | `Sequence[Tuple[Union[int, float], Union[int, float, str], str]]` |
| `r_spacing` | `Optional[Union[int, float]]` |
| `end` | `Optional[Union[int, float]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:4534`。

### `RmcPotDatFree.get_non_periodic`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Optional[Tuple[float, bool]]`。定義位置: `rmc_pot_dat_free.py:4587`。

### `RmcPotDatFree.set_non_periodic`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `sample_radius` | `Union[int, float]` |
| `recentre` | `bool` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:4605`。

### `RmcPotDatFree.get_vibrational_amplitudes`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[float]`。定義位置: `rmc_pot_dat_free.py:4636`。

### `RmcPotDatFree.set_vibrational_amplitudes`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `sigma_values` | `Sequence[Union[int, float]]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:4654`。

### `RmcPotDatFree.get_common_neighbor_constraints`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `List[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:4680`。

### `RmcPotDatFree.set_common_neighbor_constraint`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `index` | `int` |
| `primary_type1` | `int` |
| `primary_type2` | `int` |
| `primary_minimum` | `Union[int, float]` |
| `primary_maximum` | `Union[int, float]` |
| `secondary` | `Sequence[Tuple[int, Union[int, float], Union[int, float], Union[int, float], Union[int, float]]]` |
| `coordination_number` | `int` |
| `fraction` | `Union[int, float]` |
| `sigma` | `Union[int, float, str]` |
| `sigma_mode` | `str` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:4695`。

### `RmcPotDatFree.get_ann_potential_settings`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Optional[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:4764`。

### `RmcPotDatFree.set_ann_potential`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `args` | `Any` |
| `kwargs` | `Any` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:4771`。

### `RmcPotDatFree.get_aenet_settings`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |

戻り値の型注釈: `Optional[Dict[str, Any]]`。定義位置: `rmc_pot_dat_free.py:4806`。

### `RmcPotDatFree.set_aenet_potential`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `potentials` | `Sequence[Tuple[int, str, Optional[str]]]` |
| `sigma` | `Union[int, float]` |
| `sigma_mode` | `str` |
| `cutoff` | `Optional[Union[int, float]]` |
| `write_atomic_energy` | `bool` |
| `aenet_step` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:4895`。

### `RmcPotDatFree.add_aenet_potential_file`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `atom_type` | `int` |
| `filename` | `str` |
| `type_name` | `Optional[str]` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:5005`。

### `RmcPotDatFree.remove_aenet_potential_file`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `atom_type` | `int` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:5067`。

### `RmcPotDatFree.clear_aenet_potential`

| 引数 | 型注釈 |
|---|---|
| `self` | `指定なし` |
| `auto_write` | `Optional[bool]` |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:5117`。

### `main`

| 引数 | 型注釈 |
|---|---|
| （なし） | — |

戻り値の型注釈: `None`。定義位置: `rmc_pot_dat_free.py:5139`。
