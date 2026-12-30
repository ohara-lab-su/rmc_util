#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""
K.NAKADA, kengo.nakada@gmail.com

RmcPotDat: RMC_POT の .dat 入力ファイル編集クラス

- 本クラスは「タグ名ではなく行番号に意味がある」RMC_POT の .dat 形式を前提
- 各行は「値 [任意空白] ! コメント」の構造で、コメントは保持したまま値のみ更新
- 代表的に編集頻度の高い行:
    2行目: number density (float)
    3行目: cut offs (float×3)
    4行目: maximum moves (float×2)
    5行目: r spacing (float)
- 真偽値は .true. / .false. に正規化して出力
- 行の取得と更新には内部の _get_line() と _set_line() を使用
"""

import time
from math import isfinite
from typing import Any, Dict, List, Mapping, Optional, Union, Tuple, Callable, Sequence
from pathlib import Path

# from rmc_dft.config import Config
from rmc_util.config import Config
from rmc_util.potential_shik import ShikPotential
from rmc_util.rmc_pot_dat_free import RmcPotTabulatedTable
from x_logger import XLogger


from pathlib import Path
from typing import List

DAT_TEMPLATE: str = """FeSiB
0.0915 ! number density
2.3 2.1 2 2.3 2.1 2 ! cut offs (FeSiB)
0.1 0.1 0.1 ! maximum moves
0.025 ! r spacing
.false. ! whether to use moveout option
0 ! number of configurration to collect
5000 ! step for printing
0.2 0 ! time limit, step for saving
0 0 1 0 ! g(r), neutron, x-ray, EXAFS
test.xsq
1 290
1.0
5E-3
.false.
.true.
.false.
.false.
0 ! number of cos. distr of bond angles constraint, dcos_theta (spacing in cos(theta) space
0 1 1 4 1 ! no of coord. constr.
0 ! no of av. coord. contsr.
0 ! potential
0 ! FNC switch
0 ! initial bin shift;
1 ! xmax used in the run.
1 ! number of atoms moved in a single move
200 ! size of the history buffer
10 ! number of display update beteen each history buffering
0 ! indicator of custom move
0 ! whether to load the histgram form file, if posible [0:no 1:yes]
5 ! maximum number of atoms in a gridcell
0 0 ! frction of swaps, ntypes*(ntypes-1)/2 0 not allowded or 1 allowed for the possible mixed part
4 ! total number of threads to use
"""


class RmcPotDatFixed:
    """
    RMC_POT の .dat ファイルを行番号ベースで編集するためのクラス。

    使い方:
        dat = RmcPotDat("/abs/path/to/aaa.dat", auto_write=True)
        rho = dat.get_density()
        dat.set_cutoffs((2.5, 2.2, 2.0))  # auto_write=True なら即時保存
        dat.write()  # 明示保存も可能

    注意:
        - 行番号は 1 始まり。内部処理では 0 始まりのリストに対応付け
        - 既存コメントは保持します。コメント無しの行へ値を設定した場合はコメント無しで書き出し
    """

    def __init__(
        self,
        config: Optional[Config] = None,  # Config(),  # instance
        logger: Optional[XLogger] = None,  # XLogger(),  # instance
        *,
        cfg_name: Optional[str] = None,
        auto_write: bool = True,
        _create_new: bool = False,
        prefer_existing: bool = False,
    ) -> None:
        """
        config インスタンスを与えると、_cfg_name はいらない

        Args:
            config (Config): 全てのインスタンが同じ Config()
            logger (XLogger): 全てインスタンスが同じ XLogger()
            cfg_name (str): xxxx.dat の絶対パス、基本名前（拡張子は付けない）
            auto_write (bool): True（既定）の場合、設定変更を即時保存して
                読み戻す。False の場合、新規 DAT も最後の write() で保存する。
        """
        if logger:
            self._logger = logger
        else:
            self._logger = XLogger()
        if config:
            self._config = config
        else:
            self._config = Config()
        self._cfg_name: Optional[str]
        if cfg_name:
            self._cfg_name = cfg_name
        else:
            self._cfg_name = self._config.cfg_name
        self._logger.info("[rmc_pot_data] == Create RmcPotDat()")

        # コメントなしの None と、区切り記号だけがある空文字列を区別する。
        self._lines: List[Tuple[str, Optional[str]]] = []
        self._auto_write: bool = auto_write
        self._prefer_existing_pair_potential = prefer_existing

        # 既存 DAT は物理行の内容をそのまま読む。実験データが0件なら
        # 11行目は拘束件数なので、新規用の実験ファイル名をここに書かない。
        p = Path(f"{self._cfg_name}.dat")
        if p.exists() and not _create_new:
            self._logger.info(f"[rmc_pot_dat] load {self._cfg_name}.dat")
            self.load()
            return

        self._load_path(p, template=DAT_TEMPLATE)

        # Config は新規 DAT の初期値として適用する。
        if self._config.rmc_comment is not None:
            self.set_comment(self._config.rmc_comment, auto_write=False)

        if self._config.number_density_A3 is not None:
            self.set_density(self._config.number_density_A3, auto_write=False)

        if self._config.rmc_cutoffs is not None:
            self.set_cutoffs(self._config.rmc_cutoffs, auto_write=False)

        if self._config.rmc_max_moves is not None:
            self.set_maximum_moves(self._config.rmc_max_moves, auto_write=False)

        if self._config.rmc_r_spacing is not None:
            self.set_r_spacing(self._config.rmc_r_spacing, auto_write=False)

        if self._config.rmc_moveout_option is not None:
            self.set_moveout_option(self._config.rmc_moveout_option, auto_write=False)

        if self._config.rmc_time_and_save is not None:
            self.set_time_and_save(
                self._config.rmc_time_and_save[0],
                self._config.rmc_time_and_save[1],
                auto_write=False,
            )

        if self._config.rmc_data_flags is not None:
            self.set_data_flags(self._config.rmc_data_flags, auto_write=False)

        if self._config.rmc_exp_filename is not None:
            self.set_exp_filename(self._config.rmc_exp_filename, auto_write=False)

        if self._config.rmc_exp_range is not None:
            self.set_exp_range(
                self._config.rmc_exp_range[0],
                self._config.rmc_exp_range[1],
                auto_write=False,
            )

        if self._config.rmc_sigma_factor is not None:
            self.set_sigma_factor(self._config.rmc_sigma_factor, auto_write=False)

        if self._config.rmc_num_atoms_per_move is not None:
            self.set_num_atoms_per_move(
                self._config.rmc_num_atoms_per_move,
                auto_write=False,
            )

        if self._auto_write:
            self.write()

    def set_cfg_name(self, cfg_name: str) -> None:
        """読み書き対象の構成名を変更する。

        Args:
            cfg_name: cfg_name に指定する値。
        """
        self._cfg_name = cfg_name
        self._config.cfg_name = cfg_name

    def create_dat_file(self, basename: str) -> bool:
        """
        与えられたベース名から <basename>.dat を作成し、
        デフォルトの RMC_POT 用 dat 内容を書き込む。
        """
        filename: str = f"{basename}.dat"
        path: Path = Path(filename)

        if path.exists():
            # raise FileExistsError(f'"{filename}" はすでに存在します')
            self._logger.error(f'[rmc_pot_dat] "{filename}" はすでに存在します')
            return False

        path.write_text(DAT_TEMPLATE, encoding="utf-8")
        self._logger.info(f"[rmc_pot_dat] Base cfg file を作成しました: {filename}")
        return True

    @staticmethod
    def _to_bool_token(v: Union[bool, str]) -> str:
        """
        真偽入力を .true. / .false. に正規化する。

        Args:
            v: bool もしくは真偽を表す文字列（大文字小文字は不問）

        Returns:
            ".true." もしくは ".false."
        """
        if isinstance(v, bool):
            if v:
                return ".true."
            return ".false."
        s = str(v).strip().lower()
        if s in (".true.", "true", "t", "1", "yes", "y"):
            return ".true."
        if s in (".false.", "false", "f", "0", "no", "n"):
            return ".false."
        # 不明値はそのまま返さず、明示的に例外
        raise ValueError(f"真偽として解釈できません: {v!r}")

    @staticmethod
    def _fmt_number(
        x: Union[int, float],
    ) -> str:
        """
        数値を .dat に過度な科学表記を使わず整形

        仕様:
          - int はそのまま
          - float は小数点以下の無意味なゼロを取り除く
          - 非常に大きい/小さい値でない限り指数表記は避ける
        """
        if isinstance(x, int) or (isinstance(x, float) and x.is_integer()):
            return str(int(x))
        # 通常の小数表現を優先
        s = f"{float(x):.12g}"  # 12桁で十分に安定
        return s

    @classmethod
    def _fmt_sequence(
        cls,
        seq: Sequence[Union[int, float]],
    ) -> str:
        """数値列を空白区切りで整形。"""
        def formatted_numbers():
            for value in seq:
                yield cls._fmt_number(value)

        return " ".join(formatted_numbers())

    # --------------------
    # 基本 I/O
    # --------------------
    def load(self) -> bool:
        """ファイルを読み込んで内部行リストを構築。"""
        self._logger.info(f"[rmc_pot_dat] == load({self._cfg_name}.dat)")

        p = Path(f"{self._cfg_name}.dat")
        if not p.exists():
            # raise FileNotFoundError(
            #     f".dat ファイルが見つかりません: {p} (.dat は自動付加されます)"
            # )
            self._logger.info(
                "[rmc_pot_dat] .dat ファイルが見つかりません: {p} (.dat は自動付加されます)"
            )
            return False

        self._load_path(p)
        return True

    def _load_path(self, path: Path, *, template: Optional[str] = None) -> None:
        """固定形式のファイルと新規テンプレートを物理行単位で読み込む。"""
        if template is None:
            try:
                template = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                template = path.read_text(encoding="cp1252")
        self._lines.clear()
        for raw in template.splitlines():
            value, separator, comment = raw.partition("!")
            if separator:
                self._lines.append((value.strip(), comment.strip()))
            else:
                self._lines.append((value.strip(), None))

    def write(
        self,
        out_name: Optional[str] = None,
    ) -> None:
        """
        現在の内容を書き出し、同じオブジェクトに読み戻す。

        Args:
            out_name (str): 出力先。未指定なら self._cfg_name に上書き保存。
        """
        if out_name is None:
            output_name = self._cfg_name
        else:
            output_name = out_name
        target = Path(f"{output_name}.dat")
        stream = target.open("w", encoding="utf-8")
        try:
            for value, comment in self._lines:
                if comment is None:
                    stream.write(f"{value.rstrip()}\n")
                else:
                    stream.write(f"{value.rstrip()} ! {comment.strip()}\n")
        finally:
            stream.close()
        self._load_path(target)
        self._logger.info(f"[rmc_pot_dat] == write({target})")

    # --------------------
    # 任意行の get / set
    # --------------------
    def _get_line(self, line_no_1based: int) -> str:
        """
        任意行の値部分を返す（コメントは含めない）
        本来の RMC_POT を編集するための raw メソッド

        Args:
            line_no_1based: 1 始まりの行番号

        Returns:
            値（文字列）
        """
        idx = self._index(line_no_1based)
        value, _ = self._lines[idx]
        return value

    def _set_line(
        self,
        line_no_1based: int,
        value: Union[str, int, float, Sequence[Union[int, float]], bool],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """
        任意行の値部分を更新（コメントは保持）。

        Args:
            line_no_1based (int): 1 始まりの行番号
            value: 置換値（数値/数値列/真偽/文字列）
            auto_write (bool): True 指定で即時保存。None の場合はインスタンス既定(self._auto_write)に従う。

        Raises:
            IndexError: 行番号が範囲外
            ValueError: 真偽解釈など不正値
        """
        idx = self._index(line_no_1based)
        _, comment = self._lines[idx]
        self._lines[idx] = (self._coerce_value(value), comment)

        if self._resolve_auto_write(auto_write):
            self.write()

    def _insert_line(
        self,
        line_no_1based: int,
        value: Union[str, int, float, Sequence[Union[int, float]], bool],
        *,
        comment: str = "",
        auto_write: Optional[bool] = None,
    ) -> None:
        """fixed format の指定物理行へ1行挿入する。"""
        if line_no_1based < 1 or line_no_1based > len(self._lines) + 1:
            raise IndexError(f"行番号が範囲外です: {line_no_1based}")
        record_comment: Optional[str] = None
        if comment:
            record_comment = comment
        self._lines.insert(
            line_no_1based - 1, (self._coerce_value(value), record_comment)
        )
        if self._resolve_auto_write(auto_write):
            self.write()

    def _remove_line(
        self,
        line_no_1based: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """fixed format の指定物理行を削除する。"""
        idx = self._index(line_no_1based)
        del self._lines[idx]
        if self._resolve_auto_write(auto_write):
            self.write()

    # --------------------
    # ヘルパ
    # --------------------
    def _resolve_auto_write(self, auto_write: Optional[bool]) -> bool:
        """呼び出し時の保存指定を優先し、省略時はインスタンスの設定を使う。"""
        if auto_write is None:
            return self._auto_write
        return auto_write

    def _index(self, line_no_1based: int) -> int:
        """
        1 始まり行番号 -> 0 始まりインデックスに変換し、範囲を検証。

        Args:
            line_no_1based (int): 1 始まり

        Returns:

        """
        idx = line_no_1based - 1
        if idx < 0 or idx >= len(self._lines):
            raise IndexError(
                f"行番号が範囲外です: {line_no_1based} (全 {len(self._lines)} 行)"
            )
        return idx

    @classmethod
    def _coerce_value(
        cls,
        value: Union[str, int, float, Sequence[Union[int, float]], bool],
    ) -> str:
        """
        入力値を .dat へ書き込むための文字列に正規化。

        ルール:
            - str: そのまま（前後空白は適宜呼び出し側で制御）
            - bool: .true. / .false.
            - Sequence[Union[int, float]]: 空白区切りで整形
            - Number: 数値フォーマットで整形
        """
        if isinstance(value, str):
            return value.strip()
        if isinstance(value, bool):
            return cls._to_bool_token(value)
        if isinstance(value, (int, float)):
            return cls._fmt_number(value)
        try:
            seq = list(value)  # type: ignore[arg-type]
        except TypeError as exc:
            raise TypeError(f"未対応の型です: {type(value)!r}") from exc
        return cls._fmt_sequence(seq)

    # --------------------
    # 代表フィールド: density / cutoffs / max_moves / r_spacing
    # --------------------
    def set_element_info(
        self,
        element_info: Sequence[str],
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """固定形式には元素記号を保持する欄がないため設定できない。

        自由形式と同じ起動スクリプトから呼ばれた場合に、黙って無視せず
        固定形式では非対応であることを明示する互換メソッド。
        """
        self._logger.warning(
            "[rmc_pot_dat_fixed] CHEMICAL-SYMBOLS requires a free-format DAT."
        )
        return False

    def get_comment(self) -> str:
        """1 行目の試料タイトルを取得する。

        Returns:
            先頭の空白区切りの語。

        Raises:
            IndexError: 1 行目がないか、タイトルが空の場合。
        """
        return str(self._get_line(1).split()[0])

    def set_comment(
        self,
        comment: str,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """1 行目 comment を更新。"""
        self._logger.info(f"[rmc_pot_dat] set_comment = {comment}")
        self._config.rmc_comment = comment
        self._set_line(1, comment, auto_write=auto_write)

    def get_density(self) -> float:
        """
        2 行目 density を float で返す。

        Notes:
            例)
            0.0842566414       ! number densit

            - 系の数密度（number density） 単位は原子数 / Å^3。
            - cfg ファイル中の原子数とシミュレーションボックス体積の
              関係で一致させる必要がある（二重定義）
        """
        # return float(self._get_line(2).split()[0])
        try:
            return float(self._get_line(2).split()[0])

        except (IndexError, ValueError):
            if self._config.number_density_A3 is not None:
                return float(self._config.number_density_A3)

            raise ValueError(
                "number density が未設定です。"
                " .dat の 2 行目にもなく、config.number_density_A3 も None です。"
            )

    def set_density(
        self,
        rho: Union[int, float],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """2 行目 density を更新。"""
        self._logger.info(f"[rmc_pot_dat] set_density = {rho}")
        self._config.number_density_A3 = float(rho)
        self._set_line(2, rho, auto_write=auto_write)

    def get_cutoffs(self) -> List[Union[int, float]]:
        """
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
        """
        toks = self._get_line(3).split()
        try:
            return list(toks)
        except ValueError as exc:
            raise ValueError(f"cut offs 行に数値以外の値があります: {toks!r}") from exc

    def set_cutoffs(
        self,
        values: Sequence[Union[int, float]],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """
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
        """
        seq = list(values)
        self._logger.info(f"[rmc_pot_dat] set_cutoffs = {seq}")
        for v in seq:
            if not isinstance(v, (int, float)):
                raise TypeError(f"cut offs には数値のみを指定してください: {v!r}")

        self._config.rmc_cutoffs = seq

        # set_line はコメントを保持したまま値部を置換する
        self._set_line(3, seq, auto_write=auto_write)

    def get_maximum_moves(self) -> Tuple[float, float]:
        """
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
        """
        toks = self._get_line(4).split()
        if len(toks) < 2:
            raise ValueError(f"maximum moves 行の要素数が不足: {toks!r}")
        return float(toks[0]), float(toks[1])

    def get_max_moves(self) -> Tuple[float, float]:
        """先頭2値の最大移動距離 [Å] を返す互換メソッド。

        廃止予定。代わりに ``get_maximum_moves()`` を使用してください。
        """
        return self.get_maximum_moves()

    def set_maximum_moves(
        self,
        values: Sequence[Union[int, float]],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """
        4 行目 maximum moves を可変長で更新する。

        Args:
            values (Sequence[Union[int, float]]):
                任意個数の maximum move 値。順序はそのまま書き込み。

            auto_write (bool | None):
                True の場合即時保存。None の場合はインスタンス既定に従う。
        """
        seq = list(values)
        self._logger.info(f"[rmc_pot_dat] set_maximu_moves = {seq}")

        # 各要素が数値であることのみ検査する
        for v in seq:
            if not isinstance(v, (int, float)):
                raise ValueError(f"maximum moves には数値のみ指定してください: {v!r}")

        self._config.rmc_max_moves = seq

        # 4 行目へそのまま書き込む
        self._set_line(4, seq, auto_write=auto_write)

    def get_r_spacing(self) -> float:
        """
        5 行目 r spacing を float で返す。i
        近接分布関数 g(r) のビン幅（r の刻み幅）。単位は Å。
        RMC の g(r) や部分 g(r) を計算する際、距離 r の空間を等間隔に区切ってヒストグラムを作成します。
        この ビン間隔（dr） を指定するのが R-SPACING

        Notes:
            例:
                0.025        ! r spacing

                - 備考: 小さいほど解像度は上がるが計算負荷が増える
        """
        try:
            toks = self._get_line(5).split()
            if toks:
                return float(toks[0])
        except (IndexError, ValueError):
            pass

        if self._config.rmc_r_spacing is not None:
            return float(self._config.rmc_r_spacing)

        raise ValueError(
            "r spacing が未設定です。"
            " .dat の 5 行目にもなく、config.rmc_r_spacing も None です。"
        )

    def set_r_spacing(
        self,
        dr: Union[int, float],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """5 行目 r spacing を更新。"""
        self._logger.info(f"[rmc_pot_dat] set_r_spacing = {dr}")
        self._config.rmc_r_spacing = float(dr)
        tokens = self._get_line(5).split()
        self._set_line(5, self._fixed_mixed_record([dr, *tokens[1:]]), auto_write=auto_write)

    def get_moveout_option(self) -> bool:
        """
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
        """
        try:
            token = self._get_line(6).strip().lower()
            if token in (".true.", "true", "t", "1", "yes", "y"):
                return True
            if token in (".false.", "false", "f", "0", "no", "n"):
                return False
        except IndexError:
            pass

        if self._config.rmc_moveout_option is not None:
            return bool(self._config.rmc_moveout_option)

        raise ValueError(
            "moveout option が未設定です。"
            " .dat の 6 行目にもなく、config.rmc_moveout_option も None です。"
        )

    def set_moveout_option(
        self,
        use_moveout: bool,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """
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
        """
        token = self._to_bool_token(use_moveout)
        self._logger.info(f"[rmc_pot_dat] set_moveout_option = {token}")
        self._config.rmc_moveout_option = bool(use_moveout)
        self._set_line(6, token, auto_write=auto_write)

    def get_num_config_to_collect(self) -> int:
        """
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
        """
        tokens = self._get_line(7).split()
        if not tokens:
            raise ValueError("7 行目が空です。")
        try:
            return int(float(tokens[0]))
        except ValueError as exc:
            raise ValueError(f"7 行目に整数以外の値があります: {tokens!r}") from exc

    def set_num_config_to_collect(
        self,
        num_config: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """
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
        """
        if num_config < 0:
            raise ValueError(f"num_config は 0 以上を指定してください: {num_config}")

        values = self._get_line(7).split()
        self._set_line(7, [str(int(num_config)), *values[1:]], auto_write=auto_write)

    def set_collection_step_factor(
        self, factor: int, *, auto_write: Optional[bool] = None
    ) -> None:
        """途中保存の何回ごとに配置を収集するかを設定する。"""
        if type(factor) is not int or factor < 0:
            raise ValueError("配置の収集間隔は 0 以上の整数で指定してください。")
        self._set_line(7, [self.get_num_config_to_collect(), factor], auto_write=auto_write)

    def set_moveout_fraction(
        self, fraction: float, *, auto_write: Optional[bool] = None
    ) -> bool:
        """固定形式で指定できない移動候補の割合について警告する。"""
        self._logger.warning(
            "[rmc_pot_dat_fixed] TOOCLOSE-FRACTION requires a free-format DAT."
        )
        return False

    def get_print_interval(self) -> int:
        """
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
        """
        tokens = self._get_line(8).split()
        if not tokens:
            raise ValueError("8 行目が空です。")
        try:
            return int(float(tokens[0]))
        except ValueError as exc:
            raise ValueError(f"8 行目に整数以外の値があります: {tokens!r}") from exc

    def set_print_interval(
        self,
        interval_step: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """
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
        """
        if interval_step < 0:
            raise ValueError(
                f"interval_step は 0 以上を指定してください: {interval_step}"
            )
        self._set_line(8, str(int(interval_step)), auto_write=auto_write)

    def get_time_and_save(self) -> Tuple[float, int]:
        """
        9 行目（time limit, step for saving）を取得する。

        Notes:
            内容:
                - 9 行目は、計算の停止条件と出力間隔を設定する 2 つの値からなる。
                  RMC_POT マニュアルでは「time limit, step for saving」と定義されている。

                  (1) time limit:
                      - 計算の最大実行時間（単位: 分）
                      - 経過時間がこの値を超えると自動停止する。
                      - 0 の場合は無効（時間制限なし）

                  (2) step for saving:
                      - RMC 計算の進行中、どの間隔で現在構造などをファイルに保存するか。
                      - ステップ数単位で指定（例: 5000 → 5000 ステップごとに保存）
                      - 0 の場合は無効（または既定間隔に従う）

            例:
                0.2 0   ! time limit, step for saving
                → 最大 0.2 分（12 秒）で終了、保存間隔は無効
                60 500  ! time limit, step for saving
                → 60 分で停止、500 ステップごとに保存

        Returns:
            tuple[float, int]:
                (time_limit_min, save_interval_step)
        """
        toks = self._get_line(9).split()
        if len(toks) < 2:
            raise ValueError(f"9 行目の要素数が不足しています: {toks!r}")
        try:
            return float(toks[0]), int(float(toks[1]))
        except ValueError as exc:
            raise ValueError(f"9 行目に数値以外の値があります: {toks!r}") from exc

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_run_time(
        self, time_limit_min: float, *, auto_write: Optional[bool] = None
    ) -> None:
        """実行時間 [分] を設定し、既存の保存間隔を維持する。"""
        _, save_interval = self.get_time_and_save()
        self.set_time_and_save(time_limit_min, save_interval, auto_write=auto_write)

    def set_time_and_save(
        self,
        time_limit_min: float,
        save_interval_step: float,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """
        9 行目（time limit, step for saving）を更新する。

        Notes:
            内容:
                - time limit:
                    0 以上は実行時間（分）、負値の絶対値は候補生成回数。
                - step for saving:
                    結果ファイルを保存する時間間隔（分）。

            例:
                (60, 5)
                → 最大 60 分で停止、5 分ごとに結果保存。
                (-1000, 5)
                → 候補生成1000回で停止、5 分ごとに結果保存。

        Args:
            time_limit_min (float): 最大実行時間（単位: 分）
            save_interval_step (float): 保存間隔（分）。互換性のため引数名は維持。
            auto_write (bool | None): True で即時保存。None は既定に従う。
        """
        if save_interval_step < 0:
            raise ValueError(
                f"save_interval_step は 0 以上を指定してください: {save_interval_step}"
            )

        values = [self._fmt_number(time_limit_min), str(float(save_interval_step))]
        self._config.rmc_time_and_save = (
            float(time_limit_min),
            int(save_interval_step),
        )
        self._set_line(9, values, auto_write=auto_write)

    def _set_last_gen(
        self,
        last_gen: int,
        *,
        save_time: Optional[float],
        auto_write: Optional[bool],
    ) -> None:
        if save_time is not None:
            self.set_time_and_save(-last_gen, save_time, auto_write=auto_write)
            return

        values = self._get_line(9).split()
        self._set_line(9, [str(-last_gen), *values[1:]], auto_write=auto_write)

    def get_data_flags(self) -> Tuple[int, int, int, int]:
        """
        10 行目（g(r), neutron, x-ray, EXAFS の出力フラグ）を取得する。

        Notes:
            各整数は、その物理量の計算・出力を行うかどうかを指定する。

            順序は常に以下で固定される（RMC_POT マニュアル II.E 節より）:
                1. g(r) の計算フラグ
                2. neutron S(Q) の計算フラグ
                3. X-ray F(Q) の計算フラグ
                4. EXAFS χ(k) の計算フラグ

            仕様:
                - 0: 無効（そのデータ種を出力・比較しない）
                - 1: 有効（そのデータ種を出力・比較する）

            例:
                0 0 1 0  ! g(r), neutron, x-ray, EXAFS
                → g(r)=0, neutron=0, x-ray=1, EXAFS=0
                → X線データのみ出力・比較対象とする設定。

        Returns:
            tuple[int, int, int, int]:
                (gr_flag, neutron_flag, xray_flag, exafs_flag)
        """
        def integer_flags(values):
            for value in values:
                yield int(value)

        try:
            tokens = self._get_line(10).split()
            if len(tokens) >= 4:
                return tuple(integer_flags(tokens[:4]))  # type: ignore[return-value]
        except (IndexError, ValueError):
            pass

        if self._config.rmc_data_flags is not None:
            flags = self._config.rmc_data_flags[:4]
            return tuple(integer_flags(flags))  # type: ignore[return-value]

        raise ValueError(
            "data flags が未設定です。"
            " .dat の 10 行目にもなく、config.rmc_data_flags も None です。"
        )

    def set_data_flags(
        self,
        flags: Sequence[int],
        *,
        partial_coeffs: Optional[Sequence[float]] = None,
        auto_write: Optional[bool] = None,
    ) -> Optional[bool]:
        """固定形式 DAT の10行目に各種実験データの件数を設定する。

        g(r)、中性子 S(Q)、X 線 F(Q)、EXAFS χ(k) の順に指定する。
        たとえば (0, 0, 1, 0) は X 線 F(Q) のみを比較対象にする。
        部分係数を指定すると、標準 XRD 1 件を ND 1 件に切り替えるか、
        既存の ND 1 件の係数を更新する。省略時は件数欄を更新する。

        Args:
            flags: データ種ごとの0（なし）または1（1件）を指定した4要素の列。
            auto_write: True で即時保存。None はインスタンスの既定に従う。

        Raises:
            ValueError: 要素数が4でないか、整数の0または1以外が含まれる場合。
        """
        values = list(flags)

        if len(values) != 4:
            raise ValueError(
                f"flags は 4 要素 (g(r), neutron, x-ray, EXAFS) が必要です: {values!r}"
            )

        def valid_flags():
            for flag in values:
                yield isinstance(flag, int) and flag in (0, 1)

        if not all(valid_flags()):
            raise ValueError(f"flags には 0 または 1 のみ指定可能です: {values!r}")

        self._logger.info(f"[rmc_pot_dat] flags: {values!r}")
        if partial_coeffs is not None:
            coeffs = []
            for token in partial_coeffs:
                coeffs.append(float(token))
            invalid_coefficients = not coeffs
            if not invalid_coefficients:
                for token_2 in coeffs:
                    if not isfinite(token_2):
                        invalid_coefficients = True
                        break
            if invalid_coefficients:
                raise ValueError("部分散乱係数には有限な数値列を指定してください。")
            current = self.get_data_flags()
            if values != [0, 1, 0, 0] or current not in ((0, 0, 1, 0), (0, 1, 0, 0)):
                self._logger.warning(
                    "[rmc_pot_dat_fixed] ND coefficients require a single XRD or ND record."
                )
                return False
            if current == (0, 0, 1, 0):
                float(self._get_line(14).split()[0])
                self._insert_line(
                    14,
                    coeffs,
                    comment="partial coefficients",
                    auto_write=False,
                )
            else:
                self.set_partial_coeffs(coeffs, auto_write=False)
        current = self.get_data_flags()
        if values == [0, 0, 0, 0]:
            if current not in ((0, 0, 0, 0), (0, 0, 1, 0)):
                raise ValueError("固定形式の実験レコードを安全に除去できません。")
            if current == (0, 0, 1, 0):
                del self._lines[10:18]
            self._config.rmc_data_flags = values
            self._set_line(10, values, auto_write=auto_write)
            return None
        self._config.rmc_data_flags = values
        tokens = self._get_line(10).split()
        selected_values = []
        for value_3 in values:
            selected_values.append(str(value_3))
        self._set_line(10, selected_values + tokens[4:], auto_write=auto_write)
        if partial_coeffs is not None:
            return True
        return None

    def get_exp_filename(self, *, exp_index: int = 0) -> str:
        """
        11 行目（実験データファイル名）を返す（旧来固定フォーマット）。

        Notes:
            - .dat ファイルの 10 行目には、
              g(r), neutron S(Q), X-ray F(Q), EXAFS χ(k) の順に
              4 つの整数が並びます。これらは各データ種のブロック数を表し、
              0 は「そのデータ種のブロックが無い」ことを意味します。

            - 11 行目以降には、ブロック数が 1 以上のデータ種だけが
              上記の順番で並びます。各データ種について 2 行が 1 ブロックで、
              1 行目が実験データファイル名、
              2 行目が使用点範囲（開始・終了の 2 整数）です。

            - このメソッドは、そのうち最初のブロック（= 11 行目）に書かれている
              実験データファイル名だけを返します。
              例えば 10 行目が ``0 0 1 0`` の場合、11 行目は X-ray F(Q) 用の
              実験データファイル名になります。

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
        """
        if exp_index != 0:
            raise ValueError(
                "固定形式は先頭の実験ブロック（exp_index=0）に対応します。"
            )
        try:
            line = self._get_line(11)
            self._logger.info(f'[rmc_pot_dat] == get_exp_filename: "{line}"')
            tokens = line.split()
            if tokens:
                return tokens[0]
        except IndexError:
            pass

        if self._config.rmc_exp_filename is not None:
            self._logger.info(
                f'[rmc_pot_dat] == get_exp_filename(from config): "{self._config.rmc_exp_filename}"'
            )
            return self._config.rmc_exp_filename

        raise ValueError(
            "実験データファイル名が未設定です。"
            " .dat の 11 行目にもなく、config.rmc_exp_filename も None です。"
        )

    def set_exp_filename(
        self,
        path: Union[str, Path],
        *,
        exp_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> None:
        """
        11 行目（実験データファイル名）を更新する（旧来固定フォーマット）。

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
            exp_index: 先頭の実験ブロックを表す0。
            auto_write: True の場合は即時保存。None の場合はインスタンス既定に従う。
        """
        if exp_index != 0:
            raise ValueError(
                "固定形式は先頭の実験ブロック（exp_index=0）に対応します。"
            )
        self._config.rmc_exp_filename = str(Path(path))
        self._set_line(11, str(Path(path)), auto_write=auto_write)

    def _xray_exp_index(self, xrd_index: int, *, read_coeffs: bool) -> int:
        """先頭の実験ブロックが X 線の場合にその番号を返す。"""
        try:
            counts = []
            for token in self._get_line(10).split():
                counts.append(int(token))
            self._get_line(18)  # 先頭の X 線ブロックは通常8行。
        except (IndexError, ValueError) as error:
            raise ValueError(
                "固定形式の実験件数または X 線ブロックが不正です。"
            ) from error
        # 物理11行目が X 線のデータファイルになるのは、先行データがない場合。
        if xrd_index != 0 or len(counts) < 4 or counts[:2] != [0, 0] or counts[2] < 1:
            raise ValueError(
                "固定形式では先頭の実験ブロックが X 線の場合に指定できます。"
            )
        return 0

    def _check_exp_index(self, exp_index: int) -> None:
        """先頭の実験ファイル名と点範囲の物理行を確認する。"""
        if exp_index != 0 or len(self._lines) < 12:
            raise ValueError(
                "固定形式は先頭の実験ブロック（exp_index=0）に対応します。"
            )
        if not any(self.get_data_flags()):
            raise ValueError("固定 DAT に先頭の実験ブロックを用意してください。")

    def get_exp_range(self) -> Tuple[int, int]:
        """固定形式 DAT の12行目から実験データの使用点範囲を読む。

        11行目は実験データのファイル名。範囲はデータ本体の1始まりで、両端を含む。
        点数行とタイトル行は数えない。たとえば ``1 290`` は先頭から290点を指定する。
        12行目が読めない場合は設定の rmc_exp_range を使う。実データ点数に対する上限は検査しない。

        Returns:
            開始点と終了点の組。

        Raises:
            ValueError: DAT と設定のどちらにも使用点範囲がない場合。
        """
        try:
            toks = self._get_line(12).split()
            # 12 行目は 2 つの整数のみである必要
            if len(toks) == 2:
                start = int(float(toks[0]))
                end = int(float(toks[1]))
                if start >= 1 and end >= start:
                    return start, end

        except (IndexError, ValueError):
            pass

        if self._config.rmc_exp_range is not None:
            return (
                int(self._config.rmc_exp_range[0]),
                int(self._config.rmc_exp_range[1]),
            )

        raise ValueError(
            "実験データ範囲が未設定です。"
            " .dat の 12 行目にもなく、config.rmc_exp_range も None です。"
        )

    def set_exp_range(
        self,
        start: int,
        end: int,
        *,
        exp_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定形式 DAT の12行目に実験データの使用点範囲を設定する。

        範囲はデータ本体の1始まりで、両端を含む。終了点は実験ファイルの1行目にある点数以下に設定する。

        Args:
            start: 1以上の開始点。
            end: start 以上の終了点。
            exp_index: 先頭の実験ブロックを指定する 0。
            auto_write: True で即時保存。None はインスタンスの既定に従う。

        Raises:
            ValueError: 範囲が不正、または exp_index が0以外の場合。
        """
        if exp_index != 0:
            raise ValueError(
                "固定形式は先頭の実験ブロック（exp_index=0）に対応します。"
            )
        if start < 1 or end < start:
            raise ValueError(f"範囲が不正です: start={start}, end={end}")

        # 厳密に「2 トークンのみ」を書き込む
        self._config.rmc_exp_range = (int(start), int(end))
        self._set_line(12, f"{int(start)} {int(end)}", auto_write=auto_write)

    def set_exp_q_range(
        self,
        start: float,
        end: float,
        *,
        exp_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """固定形式では点番号で使用範囲を指定する。"""
        self._logger.warning(
            "[rmc_pot_dat_fixed] Q-RANGE requires a free-format DAT. "
            "Use set_exp_range() to select points in a fixed-format DAT."
        )
        return False

    def _single_nd_record_offset(self) -> int:
        """標準 ND 1 件の追加係数行による後続レコードのずれを返す。"""
        if self.get_data_flags() == (0, 1, 0, 0):
            return 1
        return 0

    def set_exp_r_spacing(
        self,
        spacing: float,
        *,
        exp_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """実験レコード固有の動径ビン幅 [Å] を設定する。 固定形式の制約はログに表示する。"""
        if exp_index != 0 or self.get_data_flags() != (0, 1, 0, 0):
            self._logger.warning(
                "[rmc_pot_dat_fixed] Per-experiment spacing requires a single ND record."
            )
            return False
        if not isfinite(spacing) or spacing <= 0:
            raise ValueError("動径ビン幅は有限な正数で指定してください。")
        points = self._get_line(12).split()
        self._set_line(12, points[:2] + [self._fmt_number(spacing)], auto_write=auto_write)
        return True

    def set_exp_rfactor(
        self,
        enabled: bool,
        *,
        exp_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """実験データの残差の評価に R-factor を使うか指定する。 固定形式の制約はログに表示する。"""
        if exp_index != 0 or self.get_data_flags() not in ((0, 1, 0, 0), (0, 0, 1, 0)):
            self._logger.warning(
                "[rmc_pot_dat_fixed] R-factor requires a single ND or XRD record."
            )
            return False
        line = 14 + self._single_nd_record_offset()
        values = self._get_line(line).split()
        self._set_line(line, [values[0], self._to_bool_token(enabled)], auto_write=auto_write)
        return True

    def set_nonlinear_fit(
        self,
        *,
        damping: float,
        damping_factor: float,
        failure_limit: int,
        max_iterations: int,
        tolerance: float,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """非線形最小二乗法の減衰係数と停止条件を設定する。 固定形式の制約はログに表示する。"""
        self._logger.warning(
            "[rmc_pot_dat_fixed] set_nonlinear_fit requires a free-format DAT."
        )
        return False

    def set_spectral_update_intervals(
        self,
        *,
        exafs_shift: int,
        iq_background: int,
        axs_shift: int,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """EXAFS、I(Q)、AXS の補正を更新する試行間隔を設定する。 固定形式の制約はログに表示する。"""
        self._logger.warning(
            "[rmc_pot_dat_fixed] set_spectral_update_intervals requires a free-format DAT."
        )
        return False

    def set_output_options(
        self,
        *,
        debug: Optional[bool] = None,
        write_log: Optional[bool] = None,
        log_nonlinear_steps: Optional[bool] = None,
        write_exafs_coefficients: Optional[bool] = None,
        create_legacy_out: Optional[bool] = None,
        average_partial_pcf: Optional[bool] = None,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """指定したログ・出力項目の有効化と無効化を設定する。 固定形式の制約はログに表示する。"""
        self._logger.warning(
            "[rmc_pot_dat_fixed] set_output_options requires a free-format DAT."
        )
        return False

    def set_r_switch_power(
        self,
        power: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """対応ビルドで g(r) 補正に使う r の指数を設定する。 固定形式の制約はログに表示する。"""
        self._logger.warning(
            "[rmc_pot_dat_fixed] set_r_switch_power requires a free-format DAT."
        )
        return False

    def get_scale_factor(self) -> float:
        """標準の X 線1件の配置で、物理13行目の実験値から引く定数を返す。"""
        return float(self._get_line(13).split()[0])

    def set_scale_factor(
        self,
        value: float,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """
        標準の X 線1件の配置で、物理13行目の実験値から引く定数を設定する。

        Args:
            value: 実験値から減算する定数。通常ビルドで S(Q) を与えるなら1、
                S(Q)-1 を与えるなら0。
            auto_write (bool | None): True で即時保存。
        """
        self._set_line(13, self._fmt_number(value), auto_write=auto_write)

    def get_sigma_factor(self) -> float:
        """
        標準の X 線または先頭の中性子実験の標準偏差を取得する。

        Notes:
            - メトロポリス法で使用する標準偏差 σ（温度因子）を表す。
            - マニュアルでは “standard deviation” と記載されており、
              サンプルでは「5E-3 0」や「5E-3 1」のように 2 つの値を取る場合がある。
              ここでは先頭値 σ のみを返す。

        Returns:
            float: 標準偏差（σ）。
        """
        try:
            line = 14
            gr_count, nd_count, _, _ = self.get_data_flags()
            if not gr_count and nd_count:
                line = 15
            toks = self._get_line(line).split()
            if toks:
                return float(toks[0])
        except (IndexError, ValueError):
            pass

        if self._config.rmc_sigma_factor is not None:
            return float(self._config.rmc_sigma_factor)

        raise ValueError(
            "sigma factor が未設定です。"
            " .dat の実験レコードにもなく、config.rmc_sigma_factor も None です。"
        )

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_partial_coeffs(
        self,
        coefficients: Sequence[float],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """先頭の実験に CFG の部分対順で定数散乱係数を設定する。"""
        values = []
        for token in coefficients:
            values.append(float(token))
        invalid_coefficients = not values
        if not invalid_coefficients:
            for token_2 in values:
                if not isfinite(token_2):
                    invalid_coefficients = True
                    break
        if invalid_coefficients:
            raise ValueError("部分散乱係数には有限な数値列を指定してください。")
        gr_count, nd_count, _, _ = self.get_data_flags()
        if gr_count or not nd_count:
            raise ValueError("先頭の実験に既存の ND レコードが必要です。")
        line = 14
        # 既存ブロックの sigma を確認してから係数レコードを更新する。
        float(self._get_line(line + 1).split()[0])
        self._set_line(line, values, auto_write=auto_write)

    def set_sigma_factor(
        self,
        sigma: float,
        *,
        sigma_mode: str = "normal",
        auto_write: Optional[bool] = None,
    ) -> Optional[bool]:
        """先頭の標準 XRD または ND の重みと基準系列を設定する。"""
        mode = sigma_mode.strip().lower()
        if mode not in ("normal", "master", "scalable"):
            raise ValueError(f"不明な sigma_mode: {sigma_mode}")
        flags = self.get_data_flags()
        single_record = flags in ((0, 0, 1, 0), (0, 1, 0, 0))
        if mode != "normal" and not single_record:
            self._logger.warning(
                "[rmc_pot_dat_fixed] This sigma mode requires a single XRD or ND record."
            )
            return False
        weight = float(sigma)
        if mode == "master":
            weight = abs(weight)
        elif mode == "scalable":
            weight = -abs(weight)
        line = 14
        if not flags[0] and flags[1]:
            line = 15
        current = self._get_line(line).split()
        if line == 15:
            float(current[0])
        header = self._get_line(10).split()
        if mode == "master":
            self._set_line(10, header[:4] + ["1"], auto_write=False)
        elif single_record and header[4:5] == ["1"]:
            self._set_line(10, header[:4] + ["-1"], auto_write=False)
        self._config.rmc_sigma_factor = weight
        self._set_line(
            line,
            [self._fmt_number(weight), *current[1:]],
            auto_write=auto_write,
        )
        return None

    def get_amplitude_scaling(self) -> bool:
        """標準 XRD・ND で実験曲線の振幅倍率のフィットが有効か返す。

        振幅レコードの先頭値を読む。
        """
        tokens = self._get_line(15 + self._single_nd_record_offset()).lower().split(maxsplit=1)
        if not tokens:
            return False
        return tokens[0] == "1" or tokens[0].startswith(".t")

    def set_amplitude_scaling(
        self,
        value: bool,
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """RMC_POT が実験曲線全体に掛ける振幅倍率をフィットするか設定する。

        標準 XRD・ND の振幅レコードを更新する。
        同じ行に三次背景項の使用指定がある場合は保持する。

        Args:
            value: 振幅倍率をフィットする場合は True。False では倍率は 1。
            auto_write: True なら即時保存。None はインスタンス既定に従う。

        Returns:
            設定を更新した場合は True。
        """
        tokens = self._get_line(15 + self._single_nd_record_offset()).split(maxsplit=1)
        flag = self._to_bool_token(value)
        if len(tokens) == 2:
            flag = f"{flag} {tokens[1]}"
        line = 15 + self._single_nd_record_offset()
        self._set_line(line, flag, auto_write=auto_write)
        return True

    get_renorm = get_amplitude_scaling
    set_renorm = set_amplitude_scaling

    def get_constant_background(self) -> bool:
        """標準 XRD・ND の定数背景補正が有効か返す。

        旧名 ``get_flag_16()`` は固定形式 DAT の物理16行目に由来する。
        """
        line = 16 + self._single_nd_record_offset()
        return self._get_line(line).strip().lower().startswith(".t")

    def set_constant_background(
        self,
        value: bool,
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """実験曲線に加える定数項をフィットするか設定する。

        旧名 ``set_flag_16()`` の番号はX 線1件の標準固定形式 DAT の物理16行目に対応する。
        """
        line = 16 + self._single_nd_record_offset()
        self._set_line(line, self._to_bool_token(value), auto_write=auto_write)
        return True

    def get_linear_background(self) -> bool:
        """標準 XRD・ND の一次背景補正が有効か返す。

        旧名 ``get_flag_17()`` は固定形式 DAT の物理17行目に由来する。
        """
        line = 17 + self._single_nd_record_offset()
        return self._get_line(line).strip().lower().startswith(".t")

    def set_linear_background(
        self,
        value: bool,
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """実験曲線に加える Q の一次項をフィットするか設定する。

        旧名 ``set_flag_17()`` の番号はX 線1件の標準固定形式 DAT の物理17行目に対応する。
        """
        line = 17 + self._single_nd_record_offset()
        self._set_line(line, self._to_bool_token(value), auto_write=auto_write)
        return True

    def get_quadratic_background(self) -> bool:
        """標準 XRD・ND の二次背景補正が有効か返す。

        旧名 ``get_flag_18()`` は固定形式 DAT の物理18行目に由来する。
        """
        line = 18 + self._single_nd_record_offset()
        return self._get_line(line).strip().lower().startswith(".t")

    def set_quadratic_background(
        self,
        value: bool,
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """実験曲線に加える Q の二次項をフィットするか設定する。

        旧名 ``set_flag_18()`` の番号はX 線1件の標準固定形式 DAT の物理18行目に対応する。
        """
        line = 18 + self._single_nd_record_offset()
        self._set_line(line, self._to_bool_token(value), auto_write=auto_write)
        return True

    def add_experiment(
        self, data_type, filename, sigma, *, sigma_mode="normal",
        point_range=None, subtract=0.0, partial_coefficients=None,
        fit_amplitude=False, background_terms=None, histogram_bin_range=None,
        chik_power=None, fit_point_range=None, absorber_type=None,
        backscatter_file=None, auto_write=None,
    ):
        """GR・ND・XRD・EXAFS の実験系列を追加する。点番号は 1 始まり。"""
        kinds = ("GR", "ND", "XRD", "EXAFS")
        kind = data_type.upper()
        if kind not in kinds or not filename or point_range is None:
            raise ValueError("実験の種類、ファイル名、使用点範囲を指定してください。")
        weight = self._fixed_constraint_sigma(sigma, sigma_mode)
        terms = [False, False, False]
        if background_terms is not None:
            if len(background_terms) > 3:
                self._logger.warning("固定形式の背景補正は二次項まで指定できます。")
                return False
            terms[:len(background_terms)] = background_terms

        values = [filename, point_range, subtract]
        if kind in ("GR", "ND"):
            if partial_coefficients is None:
                raise ValueError("GR と ND には部分散乱係数が必要です。")
            values.append(partial_coefficients)
        values.extend((weight, bool(fit_amplitude)))

        def background_flags():
            for term in terms:
                yield bool(term)

        if kind in ("ND", "XRD"):
            values.extend(background_flags())
        if kind == "EXAFS":
            for token in (
                histogram_bin_range,
                chik_power,
                fit_point_range,
                absorber_type,
                backscatter_file,
            ):
                if token is None:
                    raise ValueError(
                        "EXAFS のヒストグラム範囲、フィット範囲、吸収原子、後方散乱を指定してください。"
                    )
            values = [
                histogram_bin_range, chik_power, filename, point_range,
                fit_point_range, absorber_type, backscatter_file, weight,
                bool(fit_amplitude), bool(terms[0]),
            ]

        counts = list(self.get_data_flags())
        kind_index = kinds.index(kind)
        record_lengths = (6, 9, 8, 10)
        index = sum(counts[:kind_index + 1])
        insertion = 10
        for count, length in zip(counts[:kind_index + 1], record_lengths):
            insertion += count * length
        header = self._get_line(10).split()
        if len(header) > 4 and index < int(header[4]):
            header[4] = str(int(header[4]) + 1)
        if sigma_mode == "master":
            header[4:] = [str(index + 1)]
        counts[kind_index] += 1
        selected_values = []
        for token_2 in counts:
            selected_values.append(str(token_2))
        self._set_line(10, selected_values + header[4:], auto_write=False)
        selected_values_2 = []
        for token_3 in values:
            selected_values_2.append((self._coerce_value(token_3), None))
        self._lines[insertion:insertion] = selected_values_2
        self._config.rmc_data_flags = counts
        self._config.rmc_exp_filename = self._get_line(11)
        if self._resolve_auto_write(auto_write):
            self.write()
        return index

    @staticmethod
    def _fixed_constraint_sigma(sigma, mode):
        """固定形式で正値は固定重み、負値は自動スケーリングを表す。"""
        if not isfinite(sigma) or sigma <= 0:
            raise ValueError("sigma は正の有限値を指定してください。")
        if mode == "scalable":
            return -sigma
        if mode in ("normal", "master"):
            return sigma
        raise ValueError(f"不明な sigma_mode です: {mode}")

    def _angle_header_line(self):
        """実験系列の直後にある角度制約ヘッダーの位置を返す。"""
        gr, nd, xrd, exafs = self.get_data_flags()
        return 11 + 6 * gr + 9 * nd + 8 * xrd + 10 * exafs

    def get_angle_constraint_count(self):
        """結合角分布制約の数を返す。"""
        return int(self._get_line(self._angle_header_line()).split()[0])

    def set_angle_constraint_count(self, value, *, auto_write=None):
        """結合角分布制約の件数欄を変更する。"""
        self._set_line(self._angle_header_line(), int(value), auto_write=auto_write)

    def set_angle_constraint(
        self, central_type, neighbor1, neighbor2, *, distribution_type="GAUSSIAN",
        angle_degrees=None, distribution_width=None, dcosth=None,
        sigma, sigma_mode="normal", index=0, auto_write=None,
    ):
        """型番号と近接距離 [Å] を指定して、結合角分布の一件を設定する。"""
        if sigma_mode == "master":
            self._logger.warning("固定形式の角度制約では基準系列を直接設定できません。")
            return False
        header_line = self._angle_header_line()
        header = self._get_line(header_line).split()
        count = int(header[0])
        if not 0 <= index <= count:
            raise ValueError("角度制約の index は既存番号または次の番号を指定してください。")
        methods = {None: 1, "UNIFORM": 0, "GAUSSIAN": 1, "ABSENT": 2}
        method = methods.get(distribution_type, 3)
        type1, min1, max1 = neighbor1
        type2, min2, max2 = neighbor2
        width = 0.1
        if len(header) > 1:
            width = float(header[1])
        if dcosth is not None:
            if count and dcosth != width:
                raise ValueError("固定形式では余弦空間のビン幅を制約間で共有します。")
            width = dcosth
        fields = [method, central_type, type1, type2, min1, min2, max1, max2]
        if method == 3:
            fields.append(distribution_type)
        else:
            if angle_degrees is None or distribution_width is None:
                raise ValueError("目標結合角と分布幅を指定してください。")
            fields.extend((angle_degrees, distribution_width))
        fields.append(self._fixed_constraint_sigma(sigma, sigma_mode))
        record = self._fixed_mixed_record(fields)
        if index == count:
            self._insert_line(header_line + index + 1, record, auto_write=False)
            count += 1
        else:
            self._set_line(header_line + index + 1, record, auto_write=False)
        self._set_line(header_line, [count, width], auto_write=auto_write)
        return index

    def set_angle_bin_width(self, width, *, auto_write=None):
        """角度分布に共通の余弦ビン幅を設定する。"""
        self._set_line(
            self._angle_header_line(), [self.get_angle_constraint_count(), width],
            auto_write=auto_write,
        )

    def _coord_header_line(self):
        return self._angle_header_line() + 1 + self.get_angle_constraint_count()

    def get_coord_constraint_count(self):
        """通常配位数制約の数を返す。"""
        return int(self._get_line(self._coord_header_line()).split()[0])

    def set_coord_constraint_count(self, value, *, auto_write=None):
        """通常配位数制約の件数欄を変更する。"""
        self._set_line(self._coord_header_line(), int(value), auto_write=auto_write)

    def set_coord_constraint(
        self, central_type, neighbors, subconstraints, *, index=0,
        sigma_mode="normal", write_cnc_detail=False, auto_write=None,
    ):
        """近接条件と配位数ごとの目標割合・重みを指定する。"""
        if write_cnc_detail or sigma_mode == "master":
            self._logger.warning("この配位数制約オプションは固定形式で設定できません。")
            return False
        header_line = self._coord_header_line()
        header = self._get_line(header_line).split()
        count = int(header[0])
        if not neighbors or not subconstraints or not 0 <= index <= count:
            raise ValueError("近接条件、配位数条件と連続する制約番号を指定してください。")
        types, minima, maxima = zip(*neighbors)
        targets, fractions, sigmas = zip(*subconstraints)
        weights = []
        for sigma in sigmas:
            weights.append(self._fixed_constraint_sigma(sigma, sigma_mode))
        values = [central_type, *types, *minima, *maxima, *targets, *fractions, *weights]
        sizes = []
        for token in header[1 : 1 + count]:
            sizes.append(int(token))
        subsizes = []
        for token_2 in header[1 + count : 1 + 2 * count]:
            subsizes.append(int(token_2))
        if index == count:
            sizes.append(len(neighbors))
            subsizes.append(len(subconstraints))
            self._insert_line(header_line + 1 + index, values, auto_write=False)
        else:
            sizes[index] = len(neighbors)
            subsizes[index] = len(subconstraints)
            self._set_line(header_line + 1 + index, values, auto_write=False)
        self._set_line(header_line, [len(sizes), *sizes, *subsizes], auto_write=auto_write)
        return index

    def _average_coord_header_line(self):
        return self._coord_header_line() + 1 + self.get_coord_constraint_count()

    def get_avg_coord_constraint_count(self):
        """平均配位数制約の数を返す。"""
        return int(self._get_line(self._average_coord_header_line()).split()[0])

    def set_avg_coord_constraint_count(self, value, *, auto_write=None):
        """平均配位数制約の件数欄を変更する。"""
        self._set_line(self._average_coord_header_line(), int(value), auto_write=auto_write)

    def add_average_coord_constraint(
        self, central_type, neighbors, coordination_number, sigma, *,
        sigma_mode="normal", auto_write=None,
    ):
        """中心・近接タイプ間の平均配位数制約を一件追加する。"""
        if len(neighbors) != 1 or sigma_mode == "master":
            self._logger.warning("固定形式の平均配位数制約には近接タイプを一つ指定してください。")
            return False
        header_line = self._average_coord_header_line()
        count = self.get_avg_coord_constraint_count()
        atom_type, minimum, maximum = neighbors[0]
        weight = self._fixed_constraint_sigma(sigma, sigma_mode)
        values = [central_type, atom_type, minimum, maximum, coordination_number, weight]
        self._insert_line(header_line + count + 1, values, auto_write=False)
        self._set_line(header_line, count + 1, auto_write=auto_write)
        return count

    def _fixed_mixed_record(self, values):
        """ファイル名と数値が混在するレコードを整形する。"""
        def formatted_fields():
            for value in values:
                yield self._coerce_value(value)

        return " ".join(formatted_fields())

    def _potential_record_line(self) -> int:
        """実験と拘束の可変長ブロックの後にあるポテンシャル行を返す。"""
        return self._average_coord_header_line() + 1 + self.get_avg_coord_constraint_count()

    def _tabulated_potential_end(self, flag_line: int) -> int:
        """組み込み二体表のブロックの最終行を返す。"""
        try:
            count = int(self._get_line(flag_line + 3).split()[0])
            end = flag_line + 3 + 3 * count
            if count <= 0 or end >= len(self._lines):
                raise ValueError("不正な表ファイル数です。")
        except (IndexError, ValueError) as exc:
            raise ValueError("固定 DAT の TABULATED ブロックが不完全です。") from exc
        return end

    def _line_after_potential(self, template_line: int) -> int:
        """TABULATED の可変レコードを飛ばして後続の設定行を求める。"""
        flag_line = self._potential_record_line()
        tokens = self._get_line(flag_line).split()
        if tokens[:1] == ["10"]:
            return self._tabulated_potential_end(flag_line) + template_line - 22
        if tokens[:1] == ["1"] and tokens[1:2] in (["0"], ["3"]):
            return flag_line + 6 + template_line - 22
        return flag_line + template_line - 22

    def set_lj_potential(
        self,
        ngr_types: int,
        lj_sigma: Sequence[Union[int, float]],
        lj_epsilon: Sequence[Union[int, float]],
        *,
        cutoff_vdw: Union[int, float] = 1.0,
        cutoff_coul: Optional[Union[int, float]] = None,
        vdw_sigma: Union[int, float, str] = 1.0,
        coul_sigma: Optional[Union[int, float, str]] = None,
        lj_power: int = 12,
        scale_14_vdw: Union[int, float] = 1.0,
        scale_14_coul: Optional[Union[int, float]] = None,
        chi_lowlimit_ratio: Optional[Union[int, float]] = None,
        sigma_mixing: str = "geometric",
        overall_sigma: Optional[Union[int, float, str]] = None,
        use_coulomb: bool = True,
        write_defaults: bool = True,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """固定形式の LJ と Coulomb に個別の重みを指定する。"""
        if not use_coulomb or overall_sigma is not None or chi_lowlimit_ratio is not None:
            self._logger.warning(
                "[rmc_pot_dat_fixed] This fixed-format LJ API requires separate vdW and Coulomb weights."
            )
            return False

        mixing_rules = {"arithmetic": 2, "geometric": 3}
        if sigma_mixing not in mixing_rules:
            raise ValueError("sigma_mixing は arithmetic または geometric を指定してください。")
        if ngr_types < 1 or len(lj_sigma) != ngr_types or len(lj_epsilon) != ngr_types:
            raise ValueError("LJ パラメーターの個数は ngr_types と一致させてください。")
        vdw_weight, vdw_master = self._set_lj_potential_weight(vdw_sigma)
        if coul_sigma is None:
            coul_sigma = vdw_weight
        coul_weight = 0
        coul_master = False
        if coul_sigma != 0:
            coul_weight, coul_master = self._set_lj_potential_weight(coul_sigma)
        if vdw_master and coul_master:
            raise ValueError("基準系列にできるポテンシャル重みは一つです。")
        lead = -1
        if vdw_master:
            lead = 1
        if coul_master:
            lead = 2
        if cutoff_coul is None:
            cutoff_coul = cutoff_vdw
        if scale_14_coul is None:
            scale_14_coul = scale_14_vdw

        flag_line = self._potential_record_line()
        flag = self.get_potential_flag()
        end = flag_line
        if flag == 1:
            if self._get_line(flag_line).split()[1:2] not in (["0"], ["3"]):
                self._logger.warning("[rmc_pot_dat_fixed] Existing LJ weight mode is unsupported.")
                return False
            end = flag_line + 6
        elif flag != 0:
            self._logger.warning("[rmc_pot_dat_fixed] Existing potential is incompatible with LJ.")
            return False

        weight_mode = 0
        if vdw_weight < 0 and coul_weight == 0:
            weight_mode = 3
            lead = 1
        header = [1, weight_mode, mixing_rules[sigma_mixing], scale_14_vdw, scale_14_coul, lead]
        if lj_power != 12:
            header.append(lj_power)
        values = ([cutoff_vdw, cutoff_coul], ngr_types, lj_sigma, lj_epsilon, vdw_weight, coul_weight)
        records = []
        for value in values:
            records.append((self._coerce_value(value), None))
        self._set_line(flag_line, header, auto_write=False)
        self._lines[flag_line:end] = records
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def _set_lj_potential_weight(self, value: Union[int, float, str]) -> Tuple[float, bool]:
        token = str(value).strip().lower()
        numeric = token.lstrip("ms")
        prefix = token[:len(token) - len(numeric)]
        weight = float(numeric)
        if not isfinite(weight) or weight == 0:
            raise ValueError("ポテンシャルの重みには有限かつ非零の値を指定してください。")
        if "s" in prefix:
            weight = -abs(weight)
        return weight, "m" in prefix

    def get_pair_potential_settings(self) -> Optional[Dict[str, Any]]:
        """固定形式の TABULATED ブロックから表・重み・カットオフを取得する。"""
        if self.get_potential_flag() != 10:
            return None
        flag_line = self._potential_record_line()
        end = self._tabulated_potential_end(flag_line)
        partials = []
        for line in range(flag_line + 4, end + 1, 3):
            weight = self._get_line(line + 2).split()[0]
            sigma = float(weight)
            mode = "normal"
            if sigma < 0:
                mode = "scalable"
            partials.append(
                {
                    "partial_index": int(self._get_line(line + 1).split()[0]),
                    "filename": self._get_line(line).split()[0],
                    "sigma": abs(sigma),
                    "sigma_token": weight,
                    "sigma_prefix": "",
                    "sigma_mode": mode,
                },
            )
        return {
            "type": "TABULATED",
            "cutoff": float(self._get_line(flag_line + 1).split()[0]),
            "temperature": float(self._get_line(flag_line + 2).split()[0]),
            "partials": partials,
        }

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_tabulated_shik_potential(
        self,
        *,
        atom_counts: Mapping[str, int],
        sigma: float,
        energy_scale: float = 1.0,
        auto_write: Optional[bool] = None,
    ) -> None:
        """CFG の原子数から SHIK の二体表を作り、固定形式 DAT の番号 10 に登録する。

        原子対の番号には Config に設定した CFG の型順を使う。
        固定形式で表を使うための条件は ``set_pair_potential()`` に従う。

        Args:
            atom_counts: CFG の Na、Si、Al、O の元素別原子数。
            sigma: 全ペア共通の重み。二乗は出力表のエネルギーと同じ単位。
            energy_scale: eV で計算した表のエネルギーに掛ける倍率。
            auto_write: DAT を即時保存するか。表ファイルはその場で書き出す。
        """
        shik = ShikPotential(atom_counts)
        self.set_pair_potential(
            tables=shik.make_potential(),
            cutoff=shik.cutoff,
            sigma=sigma,
            energy_scale=energy_scale,
            auto_write=auto_write,
        )

    def set_pair_potential(
        self,
        partials: Optional[
            Sequence[Tuple[int, str, Union[int, float, str], str]]
        ] = None,
        *,
        tables: Optional[
            Mapping[Tuple[str, str], Sequence[Tuple[float, float]]]
        ] = None,
        sigma: Optional[float] = None,
        energy_scale: Optional[float] = None,
        cutoff: Optional[Union[int, float]] = None,
        temperature: Union[int, float] = 298.0,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定形式 DAT の番号 10 に二体表を登録する。

        実験なしまたは標準 XRD 1 件で、前置拘束レコードを追加しない
        固定形式を対象とする。元素ペア表には CFG 順の Config.element_info、
        正の sigma と energy_scale、および cutoff [Å] を指定する。
        既存表は partials=(部分番号, ファイル名, sigma, mode) の列で登録する。
        固定形式は通常重みと負値による scalable 重みを扱う。
        auto_write は DAT の保存だけを制御する。
        """
        flag_line = self._potential_record_line()
        if self.get_data_flags() not in ((0, 0, 0, 0), (0, 0, 1, 0)):
            raise ValueError(
                "固定形式の TABULATED 設定は実験なしまたは標準の XRD 1 件に対応します。"
            )
        _, comment = self._lines[flag_line - 1]
        flag_comment = ""
        if comment is not None:
            flag_comment = comment.lower()
        if (
            "common" in flag_comment
            or "neighbor" in flag_comment
            or "neighbour" in flag_comment
        ):
            raise ValueError(
                "固定形式の二体表には共通近接レコードのない標準 DAT を使用してください。"
            )
        for line in range(flag_line - 3, flag_line):
            if int(self._get_line(line).split()[0]) != 0:
                raise ValueError(
                    "固定形式の TABULATED 設定では前置拘束レコードを追加できません。"
                )
        flag = self.get_potential_flag()
        if flag not in (0, 10):
            raise ValueError(
                "既存の別形式ポテンシャルを TABULATED で上書きできません。"
            )
        existing = self.get_pair_potential_settings()
        end = flag_line
        if existing is not None:
            end = self._tabulated_potential_end(flag_line)
        if int(self._get_line(end + 1).split()[0]) != 0:
            raise ValueError("固定形式の TABULATED では FNC を無効にしてください。")

        if cutoff is None or not isfinite(cutoff) or cutoff <= 0:
            raise ValueError("固定形式では有限の正の cutoff [Å] を指定してください。")
        if not isfinite(temperature) or temperature <= 0:
            raise ValueError("temperature は有限の正数で指定してください。")
        files = []
        if tables is not None:
            if partials is not None:
                raise ValueError(
                    "partials と tables はどちらか一方を指定してください。"
                )
            order = self._config.element_info
            if not isinstance(order, Sequence) or isinstance(order, str):
                raise ValueError(
                    "Config.element_info に CFG の型順で元素を指定してください。"
                )
            elements = []
            for symbol in order:
                elements.append(str(symbol).strip())
            if not elements or "" in elements or len(set(elements)) != len(elements):
                raise ValueError(
                    "Config.element_info に重複のない CFG の元素順を指定してください。"
                )
            partials, files = RmcPotTabulatedTable.prepare(
                self._cfg_name,
                tables,
                sigma,
                energy_scale,
                elements,
            )
        elif sigma is not None or energy_scale is not None:
            raise ValueError(
                "sigma と energy_scale は tables に対して指定してください。"
            )
        if not partials:
            raise ValueError("部分ポテンシャルは 1 件以上必要です。")

        requested = {}
        cutoff_text = self._fmt_number(float(cutoff))
        temperature_text = self._fmt_number(float(temperature))
        records: List[Tuple[str, Optional[str]]] = [
            (cutoff_text, "tabulated cutoff [A]"),
            (temperature_text, "temperature [K]"),
            (str(len(partials)), "number of tabulated potentials"),
        ]
        for index, filename, weight, mode in partials:
            filename = str(filename)
            if index < 1 or index in requested:
                raise ValueError(
                    "部分対番号は重複のない 1 以上の整数で指定してください。"
                )
            invalid_filename = not filename
            if not invalid_filename:
                for char in filename:
                    if char.isspace() or char == "!":
                        invalid_filename = True
                        break
            if invalid_filename:
                raise ValueError("表ファイル名に空白や ! は使用できません。")
            sigma_value = float(weight)
            if not isfinite(sigma_value) or sigma_value <= 0:
                raise ValueError("表の sigma は有限の正数で指定してください。")
            if mode not in ("normal", "scalable"):
                raise ValueError(
                    "固定形式の表の sigma_mode は normal か scalable です。"
                )
            if mode == "scalable":
                sigma_value = -sigma_value
            token = self._fmt_number(sigma_value)
            requested[index] = (filename, float(token))
            records.extend([(filename, None), (str(index), None), (token, None)])

        if self._prefer_existing_pair_potential:
            if existing is None:
                raise ValueError(
                    "継続計算に必要な固定形式の TABULATED 設定がありません。"
                )
            saved = {}
            for entry in existing["partials"]:
                item_key = entry["partial_index"]
                saved[item_key] = (entry["filename"], float(entry["sigma_token"]))
            if (
                saved != requested
                or existing["cutoff"] != float(cutoff_text)
                or (existing["temperature"] != float(temperature_text))
            ):
                raise ValueError(
                    "継続計算の TABULATED 設定と指定された表が一致しません。"
                )
            for filename, _ in saved.values():
                path = Path(self._cfg_name).parent / filename
                if not path.is_file() or path.stat().st_size == 0:
                    raise FileNotFoundError(f"継続計算に必要な表がありません: {path}")
            return

        for path, points in files:
            RmcPotTabulatedTable.write(path, points, format_number=self._fmt_number)
        lead = "1"
        if existing is not None:
            tokens = self._get_line(flag_line).split()
            if len(tokens) > 1 and 0 < int(tokens[1]) <= len(partials):
                lead = tokens[1]
        self._set_line(flag_line, f"10 {lead}", auto_write=False)
        self._lines[flag_line:end] = records
        self._logger.info(
            f"[rmc_pot_dat_fixed] set_pair_potential: partials={len(partials)}"
        )
        if self._resolve_auto_write(auto_write):
            self.write()

    def clear_pair_potential(self, *, auto_write: Optional[bool] = None) -> None:
        """固定形式の TABULATED レコードを外す。外部の表は保持する。"""
        flag = self.get_potential_flag()
        if flag == 0:
            return
        if flag != 10:
            raise ValueError("現在のポテンシャルは TABULATED ではありません。")
        flag_line = self._potential_record_line()
        end = self._tabulated_potential_end(flag_line)
        del self._lines[flag_line:end]
        self._set_line(flag_line, 0, auto_write=auto_write)

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_lammps_potential(
        self,
        enabled: bool = True,
        *,
        force_field: Optional[Union[str, Path]] = None,
        sigma: Optional[float] = None,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定形式での LAMMPS 有効化要求に警告を出す。"""
        if enabled:
            self._logger.warning(
                "[rmc_pot_dat_fixed] LAMMPS-REAXFF requires free-format DAT."
            )

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_lammps_debug(
        self,
        enabled: bool = True,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定形式での LAMMPS 詳細出力要求に警告を出す。"""
        if enabled:
            self._logger.warning(
                "[rmc_pot_dat_fixed] LAMMPS-REAXFF-DEBUG requires free-format DAT."
            )

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_lammps_shik_potential(
        self,
        enabled: bool = True,
        *,
        force_field: Optional[Union[str, Path]] = None,
        sigma: Optional[float] = None,
        replace_tabulated: bool = False,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定形式での LAMMPS SHIK 有効化要求に警告を出す。"""
        if enabled:
            self._logger.warning(
                "[rmc_pot_dat_fixed] LAMMPS-SHIK requires free-format DAT."
            )

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_lammps_shik_debug(
        self,
        enabled: bool = True,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定形式での LAMMPS SHIK 詳細出力要求に警告を出す。"""
        if enabled:
            self._logger.warning(
                "[rmc_pot_dat_fixed] LAMMPS-SHIK-DEBUG requires free-format DAT."
            )

    def set_puremd_debug(
        self,
        enabled: bool = True,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定形式では PuReMD の詳細出力設定に警告を出す。"""
        if enabled:
            self._logger.warning(
                "[rmc_pot_dat_fixed] PUREMD-DEBUG requires free-format DAT."
            )

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_puremd_qeq_failure(
        self,
        policy: str,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定形式では PuReMD の QEq 警告時の設定に警告を出す。"""
        self._logger.warning(
            "[rmc_pot_dat_fixed] PUREMD-QEQ-FAILURE requires free-format DAT."
        )

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_puremd_charge_model(
        self,
        model: str,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定形式では電荷モデルの指定に警告を出し、DAT を保持する。"""
        self._logger.warning(
            "[rmc_pot_dat_fixed] PUREMD-REAXFF-CHARGE-MODEL requires free-format DAT."
        )

    def set_puremd_potential(
        self,
        enabled: bool = True,
        *,
        force_field: Optional[Union[str, Path]] = None,
        sigma: Optional[float] = None,
        total_charge: float = 0.0,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定形式での PuReMD 有効化要求に警告を出す。

        PuReMD 対応版は自由形式の ``[ GENERAL ]`` から設定を読む。
        固定 DAT への入力は保存せず、無効化要求はそのまま戻る。
        """
        if enabled:
            self._logger.warning(
                "[rmc_pot_dat_fixed] USE-PUREMD requires free-format DAT."
            )

    def get_potential_flag(self) -> int:
        """
        22 行目（potential flag）を取得する。

        Note:
            - ポテンシャル使用のフラグまたは選択番号。
              0 の場合はポテンシャル未使用。

        Returns:
            int: ポテンシャルフラグ。
        """
        value = self._get_line(self._potential_record_line()).split()[0]
        if value.lower() in (".false.", "false", "f"):
            return 0
        if value.lower() in (".true.", "true", "t"):
            return 1
        return int(float(value))

    def set_potential_flag(
        self,
        value: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """22 行目（ポテンシャルフラグ）を設定する。"""
        mode = int(value)
        current = self.get_potential_flag()
        if current != mode and 10 in (current, mode):
            raise ValueError(
                "TABULATED は set_pair_potential() / clear_pair_potential() で設定してください。"
            )
        if current == mode == 10:
            return
        self._set_line(self._potential_record_line(), mode, auto_write=auto_write)

    def get_fnc_switch(self) -> int:
        """FNC またはトポロジーの設定を番号で取得する。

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
            IndexError: 23 行目がないか、値が空の場合。
            ValueError: 先頭の値が数値に変換できない場合。
        """
        return int(float(self._get_line(self._line_after_potential(23)).split()[0]))

    def get_fnc_options(self) -> List[str]:
        """FNC またはトポロジーの追加オプションを取得する。

        配布テンプレートと同じレコード構成で、23 行目の先頭番号に
        続くトークンを読む。

        Returns:
            追加オプションのリスト。例は
            ``["-D_FF_OPLS", "-D_FLEX", "-DORI_ANGLE"]``。未設定なら空リスト。

        Raises:
            IndexError: 23 行目がない場合。
        """
        toks = self._get_line(self._line_after_potential(23)).split()
        return toks[1:]

    @staticmethod
    def _coerce_fnc_switch_value(
        value: Union[bool, int],
    ) -> int:
        """FNC とトポロジーの指定をモード番号に変換する。

        Args:
            value: 真偽値、または 0～4 のモード番号。

        Returns:
            整数のモード番号。False は 0、True は 1。

        Raises:
            ValueError: モード番号が 0～4 の範囲外の場合。
        """
        if isinstance(value, bool):
            if value:
                return 1
            return 0

        mode = int(value)
        if mode < 0 or mode > 4:
            raise ValueError("FNC switch は 0, 1, 2, 3, 4 のいずれかです。")
        return mode

    @staticmethod
    def _coerce_fnc_options(
        opt: Optional[Union[str, Sequence[str]]],
    ) -> List[str]:
        """FNC またはトポロジーの追加オプションを文字列の列に変換する。

        Args:
            opt: 空白で区切った文字列、文字列の列、または None。

        Returns:
            追加オプションのリスト。空の項目を除き、None なら空リストを返す。
        """
        if opt is None:
            return []
        if isinstance(opt, str):
            s = opt.strip()
            if not s:
                return []
            return s.split()
        selected_values = []
        for v in opt:
            if str(v).strip():
                selected_values.append(str(v).strip())
        return selected_values

    def set_fnc_switch(
        self,
        value: Union[bool, int],
        *,
        opt: Optional[Union[str, Sequence[str]]] = None,
        keep_existing_opt: bool = True,
        auto_write: Optional[bool] = None,
    ) -> None:
        """FNC またはトポロジーの使用方法を設定する。

        配布テンプレートと同じレコード構成で、23 行目のモード番号と
        追加オプションを置き換える。必要な ``.fnc`` または ``.top`` は
        別途用意する。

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
            IndexError: 対象の 23 行目が存在しない場合。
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
        """
        is_bool_input = isinstance(value, bool)
        mode = self._coerce_fnc_switch_value(value)
        if mode != 0 and self.get_potential_flag() == 10:
            raise ValueError("固定形式の TABULATED では FNC を無効にしてください。")

        if opt is not None:
            options = self._coerce_fnc_options(opt)
        elif keep_existing_opt and not is_bool_input:
            options = self.get_fnc_options()
        else:
            options = []

        tokens = [str(mode)] + options
        self._set_line(
            self._line_after_potential(23), " ".join(tokens), auto_write=auto_write
        )

    def _resolve_fnc_path(
        self,
        fnc_name: Optional[str] = None,
    ) -> Path:
        """距離範囲を扱う FNC ファイルのパスを決める。

        Args:
            fnc_name: FNC ファイル名。拡張子は省略できる。None の場合は現在の構成名。

        Returns:
            ``.fnc`` 拡張子付きのパス。
        """
        if fnc_name is None:
            return Path(f"{self._cfg_name}.fnc")

        path = Path(fnc_name)
        if path.suffix == ".fnc":
            return path

        return Path(f"{fnc_name}.fnc")

    def _find_fnc_range_header_index(
        self,
        lines: List[str],
        path: Path,
    ) -> int:
        """FNC ファイル内で距離範囲の見出しを探す。

        Args:
            lines: FNC ファイルの物理行。
            path: エラー時に表示するファイルパス。

        Returns:
            最初の ``No. of possible rmin-rmax pairs`` を含む行の 0 始まりの番号。

        Raises:
            ValueError: 見出しが見つからない場合。
        """
        for index, line in enumerate(lines):
            if "No. of possible rmin-rmax pairs" in line:
                return index

        raise ValueError(f"FNC rmin/rmax ヘッダが見つかりません: {path}")

    def get_fnc_distance_ranges(
        self,
        fnc_name: Optional[str] = None,
    ) -> Dict[int, Tuple[float, float]]:
        """FNC ファイルから制約タイプ別の距離範囲を読み取る。

        DAT で選択中のモードに関係なく、指定された距離制約用の
        ``.fnc`` を読み取る。

        Args:
            fnc_name: FNC ファイル名。拡張子は省略できる。None の場合は現在の構成名。

        Returns:
            1 始まりの制約タイプ番号をキー、``(下限, 上限)`` [Å] を値とする辞書。

        Raises:
            FileNotFoundError: 対象ファイルが存在しない場合。
            ValueError: 見出し、タイプ数、または距離の値や個数が不正な場合。
        """
        path = self._resolve_fnc_path(fnc_name)

        if not path.exists():
            raise FileNotFoundError(f"FNC ファイルが見つかりません: {path}")

        with path.open("r", encoding="utf-8") as f:
            lines = f.readlines()

        header_index = self._find_fnc_range_header_index(lines, path)

        if len(lines) <= header_index + 3:
            raise ValueError(f"FNC ファイルのヘッダが短すぎます: {path}")

        try:
            type_count = int(lines[header_index + 1].split()[0])
        except (IndexError, ValueError) as exc:
            raise ValueError(f"FNC type 数を読めません: {path}") from exc

        rmins = []
        for value in lines[header_index + 2].split():
            rmins.append(float(value))
        rmaxs = []
        for value_2 in lines[header_index + 3].split():
            rmaxs.append(float(value_2))

        if len(rmins) != type_count:
            raise ValueError(
                f"FNC rmin 数が type 数と一致しません: "
                f"type_count={type_count}, rmin_count={len(rmins)}"
            )

        if len(rmaxs) != type_count:
            raise ValueError(
                f"FNC rmax 数が type 数と一致しません: "
                f"type_count={type_count}, rmax_count={len(rmaxs)}"
            )

        ranges: Dict[int, Tuple[float, float]] = {}
        type_index = 1
        while type_index <= type_count:
            ranges[type_index] = (
                rmins[type_index - 1],
                rmaxs[type_index - 1],
            )
            type_index = type_index + 1

        return ranges

    def set_fnc_distance_ranges(
        self,
        ranges: Dict[int, Tuple[float, float]],
        fnc_name: Optional[str] = None,
    ) -> None:
        """FNC ファイルのヘッダーにある距離範囲を更新する。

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
        """
        path = self._resolve_fnc_path(fnc_name)

        if not path.exists():
            raise FileNotFoundError(f"FNC ファイルが見つかりません: {path}")

        with path.open("r", encoding="utf-8") as f:
            lines = f.readlines()

        header_index = self._find_fnc_range_header_index(lines, path)

        if len(lines) <= header_index + 3:
            raise ValueError(f"FNC ファイルのヘッダが短すぎます: {path}")

        try:
            type_count = int(lines[header_index + 1].split()[0])
        except (IndexError, ValueError) as exc:
            raise ValueError(f"FNC type 数を読めません: {path}") from exc

        rmins = []
        for value in lines[header_index + 2].split():
            rmins.append(float(value))
        rmaxs = []
        for value_2 in lines[header_index + 3].split():
            rmaxs.append(float(value_2))

        if len(rmins) != type_count:
            raise ValueError(
                f"FNC rmin 数が type 数と一致しません: "
                f"type_count={type_count}, rmin_count={len(rmins)}"
            )

        if len(rmaxs) != type_count:
            raise ValueError(
                f"FNC rmax 数が type 数と一致しません: "
                f"type_count={type_count}, rmax_count={len(rmaxs)}"
            )

        for type_index, distance_range in ranges.items():
            if type_index < 1 or type_index > type_count:
                raise ValueError(
                    f"FNC constraint type が範囲外です: "
                    f"type_index={type_index}, type_count={type_count}"
                )

            rmin = float(distance_range[0])
            rmax = float(distance_range[1])

            if rmin >= rmax:
                raise ValueError(
                    f"FNC rmin は rmax より小さい必要があります: "
                    f"type_index={type_index}, rmin={rmin}, rmax={rmax}"
                )

            rmins[type_index - 1] = rmin
            rmaxs[type_index - 1] = rmax

        def distance_fields(distances):
            for distance in distances:
                yield self._fmt_number(distance)

        lines[header_index + 2] = " ".join(distance_fields(rmins)) + "\n"
        lines[header_index + 3] = " ".join(distance_fields(rmaxs)) + "\n"

        with path.open("w", encoding="utf-8") as f:
            f.writelines(lines)

        self._logger.info(f"[rmc_pot_dat] == set_fnc_distance_ranges({path})")

    def get_initial_bin_shift(self) -> int:
        """
        24 行目（initial bin shift）を取得する。

        Note:
            - g(r) 等のヒストグラム初期シフト値。
              0 はシフトなし。

        Returns:
            int: 初期ビンシフト。
        """
        return int(float(self._get_line(self._line_after_potential(24)).split()[0]))

    def set_initial_bin_shift(
        self,
        value: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """24 行目（initial bin shift）を設定する。"""
        self._set_line(
            self._line_after_potential(24), str(int(value)), auto_write=auto_write
        )

    def get_xmax_used(self) -> float:
        """
        25 行目（xmax used in the run）を取得する。

        Note:
            - g(r) 等の計算に用いる最大 r 値。
              スケール因子的に使われることもある。

        Returns:
            float: xmax の値。
        """
        return float(self._get_line(self._line_after_potential(25)).split()[0])

    def set_xmax_used(
        self,
        value: float,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """25 行目（xmax used in the run）を設定する。"""
        self._set_line(
            self._line_after_potential(25),
            self._fmt_number(value),
            auto_write=auto_write,
        )

    def get_num_atoms_per_move(self) -> int:
        """
        26 行目（number of atoms moved in a single move）を取得する。

        Note:
            - 1 回の move 操作で同時に動かす原子の数。
              通常は 1。

        Returns:
            int: 移動させる原子数。
        """
        try:
            return int(float(self._get_line(self._line_after_potential(26)).split()[0]))

        except (IndexError, ValueError):
            if self._config.rmc_num_atoms_per_move is not None:
                return int(self._config.rmc_num_atoms_per_move)

            raise ValueError(
                "num_atoms_per_move が未設定です。"
                " .dat の 26 行目にもなく、config.rmc_num_atoms_per_move も None です。"
            )

    def set_num_atoms_per_move(
        self,
        value: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """26 行目（number of atoms moved）を設定する。"""
        self._config.rmc_num_atoms_per_move = int(value)
        self._set_line(
            self._line_after_potential(26), str(int(value)), auto_write=auto_write
        )

    def get_history_buffer_size(self) -> int:
        """
        27 行目（size of the history buffer）を取得する。

        Note:
            - 受理率など過去情報を保持する履歴バッファサイズ。
              統計の平滑化に使用される。

        Returns:
            int: バッファサイズ。
        """
        return int(float(self._get_line(self._line_after_potential(27)).split()[0]))

    def set_history_buffer_size(
        self,
        value: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """27 行目（history buffer size）を設定する。"""
        self._set_line(
            self._line_after_potential(27), str(int(value)), auto_write=auto_write
        )

    def get_display_update_interval(self) -> int:
        """
        28 行目（number of display updates between each history buffering）を取得する。

        Returns:
            int: 表示更新の間隔。
        """
        return int(float(self._get_line(self._line_after_potential(28)).split()[0]))

    def set_display_update_interval(
        self,
        value: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """28 行目（display update interval）を設定する。"""
        self._set_line(
            self._line_after_potential(28), str(int(value)), auto_write=auto_write
        )

    def get_custom_move_flag(self) -> int:
        """
        29 行目（indicator of custom move）を取得する。

        Returns:
            int: カスタムムーブ使用フラグ（0/1）。
        """
        return int(float(self._get_line(self._line_after_potential(29)).split()[0]))

    def set_custom_move_flag(
        self,
        value: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """29 行目（custom move flag）を設定する。"""
        self._set_line(
            self._line_after_potential(29), str(int(value)), auto_write=auto_write
        )

    def get_load_histogram_flag(self) -> int:
        """
        30 行目（whether to load the histogram from file）を取得する。

        Returns:
            int: 0 ならロードしない、1 ならロードする。
        """
        return int(float(self._get_line(self._line_after_potential(30)).split()[0]))

    def set_load_histogram_flag(
        self,
        value: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """30 行目（load histogram flag）を設定する。"""
        self._set_line(
            self._line_after_potential(30), str(int(value)), auto_write=auto_write
        )

    def get_max_atoms_per_cell(self) -> int:
        """
        31 行目（maximum number of atoms in a gridcell）を取得する。

        Returns:
            int: グリッドセル内最大原子数。
        """
        return int(float(self._get_line(self._line_after_potential(31)).split()[0]))

    def set_max_atoms_per_cell(
        self,
        value: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """31 行目（max atoms per gridcell）を設定する。"""
        self._set_line(
            self._line_after_potential(31), str(int(value)), auto_write=auto_write
        )

    def get_swap_settings(self) -> Tuple[int, int]:
        """
        32 行目（fraction of swaps, allow flag）を取得する。

        Returns:
            交換試行の割合と最初の原子タイプ対の許可フラグ。
            割合は整数に変換されるため、小数部は保持されない。
        """
        toks = self._get_line(self._line_after_potential(32)).split()
        if len(toks) < 2:
            raise ValueError("32 行目は 2 つの整数が必要です。")
        return int(float(toks[0])), int(float(toks[1]))

    def set_swap_settings(self, fraction, allow_flag=None, *, pairs=None, auto_write=None):
        """異種原子対順の交換許可フラグと交換試行の割合を設定する。"""
        if pairs is None:
            if allow_flag is None:
                raise ValueError("原子対の交換可否を指定してください。")
            pairs = [allow_flag]

        def invalid_flags():
            for flag in pairs:
                yield flag not in (0, 1)

        if not 0 <= fraction <= 1 or any(invalid_flags()):
            raise ValueError("割合は 0～1、原子対の交換可否は 0 または 1 を指定してください。")
        line_number = self._line_after_potential(32)
        swap_flags = [fraction]
        for flag in pairs:
            swap_flags.append(int(flag))
        self._set_line(
            line_number,
            swap_flags,
            auto_write=auto_write,
        )

    def set_bonded_potential(self, topology_defines, *, auto_write=None):
        """結合ポテンシャルを使う TOP と有限の前処理条件を選択する。"""
        self.set_fnc_switch(4, opt=topology_defines, auto_write=auto_write)

    def set_local_invariance_spacing(self, spacing, *, auto_write=None):
        """局所不変性のビン幅 [Å] を設定する。"""
        self._set_line(5, [self.get_r_spacing(), spacing], auto_write=auto_write)

    def get_thread_count(self) -> int:
        """
        33 行目（total number of threads to use）を取得する。

        Returns:
            int: 使用スレッド数。
        """
        return int(float(self._get_line(self._line_after_potential(33)).split()[0]))

    def set_thread_count(
        self,
        value: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """33 行目（スレッド数）を設定する。"""
        self._set_line(
            self._line_after_potential(33), str(int(value)), auto_write=auto_write
        )

    def get_local_invariance(
        self,
        line_no_1based: int,
    ) -> Tuple[int, List[float], int, List[float]]:
        """``_LOCAL_INV`` 有効時の固定形式の局所不変性設定を読む。

        Args:
            line_no_1based: 局所不変性設定を記録した 1 始まりの物理行番号。

        Returns:
            ``(区間数, sigma の列, 計算モード番号, 区間境界の列)``。

        Raises:
            ValueError: 要素数が不足しているか、値を数値に変換できない場合。
        """
        tokens = self._get_line(line_no_1based).split()
        count = int(tokens[0])
        minimum = 2 * count + 3
        if len(tokens) < minimum:
            raise ValueError("local invariance 行の要素数が不足しています。")
        sigma = []
        for token in tokens[1 : count + 1]:
            sigma.append(float(token))
        mode = int(tokens[count + 1])
        ratios = []
        for token_2 in tokens[count + 2 :]:
            ratios.append(float(token_2))
        return count, sigma, mode, ratios

    def set_local_invariance(
        self,
        line_no_1based: int,
        sigma_values: Sequence[Union[int, float]],
        ratios: Sequence[Union[int, float]],
        *,
        mode: int = 1,
        auto_write: Optional[bool] = None,
    ) -> None:
        """``_LOCAL_INV`` 有効時の固定形式の局所不変性設定を書き込む。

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
        """
        sigma = list(sigma_values)
        ratio = list(ratios)
        if not sigma:
            raise ValueError("sigma_values は1件以上必要です。")
        if len(ratio) < len(sigma) + 1:
            raise ValueError("ratios の要素数が不足しています。")
        if int(mode) not in (0, 1):
            raise ValueError("mode は0または1です。")
        values: List[Union[int, float]] = [len(sigma)]
        values.extend(sigma)
        values.append(int(mode))
        values.extend(ratio)
        self._set_line(line_no_1based, values, auto_write=auto_write)

    def set_local_invariance_intervals(self, sigma_values, ratios, *, mode=1, auto_write=None):
        """スレッド数の直後に周期系の局所不変性設定を置く。"""
        line = self._line_after_potential(33) + 1
        if len(self._lines) < line:
            self._insert_line(line, "", comment="local invariance", auto_write=False)
        self.set_local_invariance(line, sigma_values, ratios, mode=mode, auto_write=auto_write)

    def get_non_periodic(
        self,
        line_no_1based: int,
    ) -> Tuple[float, bool]:
        """``_NO_PERIODIC`` 有効時の固定形式の球状試料設定を読む。

        Args:
            line_no_1based: 球状試料の設定を記録した 1 始まりの物理行番号。

        Returns:
            ``(球半径 [Å], 中心合わせの有効フラグ)``。
            行に中心合わせの指定がなければ False。

        Raises:
            ValueError: 要素数または数値表記が不正な場合。
        """
        tokens = self._get_line(line_no_1based).split()
        if len(tokens) < 1 or len(tokens) > 2:
            raise ValueError(
                "non-periodic 行の要素数が fixed-format 規格と一致しません。"
            )
        radius = float(tokens[0])
        recentre = False
        if len(tokens) == 2:
            recentre = int(tokens[1]) != 0
        return radius, recentre

    def set_non_periodic(
        self,
        line_no_1based: int,
        sample_radius: Union[int, float],
        *,
        recentre: bool = False,
        auto_write: Optional[bool] = None,
    ) -> None:
        """``_NO_PERIODIC`` 有効時の固定形式の球状試料設定を書き込む。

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
        """
        self._set_line(
            line_no_1based,
            self._sphere_radius_values(sample_radius, recentre),
            auto_write=auto_write,
        )

    @staticmethod
    def _sphere_radius_values(
        sphere_radius_angstrom: Union[int, float],
        recentre: bool,
    ) -> List[Union[int, float]]:
        """半径行の挿入と更新で共通の値を作る。"""
        radius = float(sphere_radius_angstrom)
        if not isfinite(radius) or radius <= 0:
            raise ValueError("球半径は有限の正の値 [Å] を指定してください。")
        if recentre:
            return [sphere_radius_angstrom, 1]
        return [sphere_radius_angstrom]

    def _set_sphere_radius(
        self,
        sphere_radius_angstrom: float,
        *,
        recentre: bool = False,
    ) -> None:
        """標準固定 DAT のスレッド数の直後に球半径 [Å] を設定する。

        Args:
            sphere_radius_angstrom: 書き込む球半径 [Å]。
            recentre: 初期配置の中心合わせを指定する。

        Notes:
            実験0件または配布テンプレートと同じ X 線1件の形式に対応する。
            このメソッドが追加した半径行は同じ呼び出しで更新できる。
            ほかの末尾レコードや標準外の行配置には物理行の API を使う。
            保存は密度と併せて共通クラスで行う。
        """
        values = self._sphere_radius_values(sphere_radius_angstrom, recentre)

        # 旧来の固定形式 setter と同じテンプレートを基準にする。
        # 実験0件の構成では、配布版の X 線ブロック8行がない。
        thread_line = len(DAT_TEMPLATE.splitlines())
        data_counts = self.get_data_flags()
        if data_counts == (0, 0, 0, 0):
            thread_line -= 8
        elif data_counts != (0, 0, 1, 0):
            raise ValueError(
                "固定形式の球半径設定は、実験0件または標準の X 線1件に対応します。"
            )

        radius_line = thread_line + 1
        radius_comment = "sphere radius [A], recentre flag"
        # 振動振幅もスレッド数の後ろに来る。自身が識別した半径行だけを更新する。
        if (
            len(self._lines) == radius_line
            and self._lines[-1][1] == radius_comment
        ):
            self._set_line(radius_line, values, auto_write=False)
        else:
            if len(self._lines) != thread_line:
                raise ValueError(
                    "標準固定 DAT の末尾に球半径を追加できません。物理行を確認してください。"
                )
            # COS、COORD、AVCOORD、potential、FNC の追加レコードがない配置に限る。
            for line in range(thread_line - 14, thread_line - 9):
                if int(self._get_line(line).split()[0]) != 0:
                    raise ValueError(
                        "球半径の自動追加には制約、ポテンシャル、FNC のない固定入力を使ってください。"
                    )
            if int(self._get_line(thread_line)) < 1:
                raise ValueError("固定 DAT の末尾にスレッド数が必要です。")
            self._insert_line(
                radius_line,
                values,
                comment=radius_comment,
                auto_write=False,
            )

    def get_vibrational_amplitudes(
        self,
        line_no_1based: int,
    ) -> List[float]:
        """振動振幅補正に用いるガウス分布の幅を取得する。

        Args:
            line_no_1based: ``_VIBR_AMP`` 用の設定を記録した 1 始まりの物理行番号。

        Returns:
            原子タイプ順に並べたガウス分布の標準偏差 [Å] のリスト。

        Raises:
            ValueError: 幅を数値に変換できない場合。
        """
        selected_values = []
        for value in self._get_line(line_no_1based).split():
            selected_values.append(float(value))
        return selected_values

    def set_vibrational_amplitudes(
        self,
        line_no_1based: Union[int, Sequence[Union[int, float]]],
        sigma_values: Optional[Sequence[Union[int, float]]] = None,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """振動振幅補正の幅を設定する。

        値だけを渡すと、固定形式 DAT の末尾に置く。

        実行には RMC_POT の ``_VIBR_AMP`` ビルドが必要。

        Args:
            line_no_1based: 設定先の 1 始まりの物理行番号。
            sigma_values: 原子タイプ順に並べたガウス分布の標準偏差 [Å]。
            auto_write: True なら即時保存。None はインスタンス既定に従う。

        Raises:
            ValueError: 幅の列が空の場合。
        """
        if sigma_values is not None:
            if not isinstance(line_no_1based, int):
                raise TypeError("行番号は整数で指定してください。")
            if not sigma_values:
                raise ValueError("sigma_values は1件以上必要です。")
            self._set_line(line_no_1based, list(sigma_values), auto_write=auto_write)
            return
        if isinstance(line_no_1based, int) or not line_no_1based:
            raise ValueError("振動振幅を1件以上指定してください。")
        thread_line = self._line_after_potential(33)
        value_line = thread_line + 1
        comment = "vibrational amplitudes [A]"
        if len(self._lines) > thread_line and self._lines[thread_line][1] in (
            "sphere radius [A], recentre flag", "local invariance",
        ):
            value_line += 1
        if len(self._lines) == value_line - 1:
            self._insert_line(value_line, list(line_no_1based), comment=comment, auto_write=auto_write)
        elif len(self._lines) == value_line and self._lines[-1][1] == comment:
            self._set_line(value_line, list(line_no_1based), auto_write=auto_write)
        else:
            raise ValueError("振動振幅の行を特定できません。")


def main() -> None:
    """固定形式 DAT の基本設定を書き込む利用例。"""
    dat = RmcPotDatFixed(cfg_name="sample_fixed", auto_write=False)
    dat.set_comment("SiO2 fixed-format sample", auto_write=False)
    dat.set_density(0.0665715652, auto_write=False)
    dat.set_cutoffs([1.9, 1.1, 1.9], auto_write=False)
    dat.write()
    print("generated: sample_fixed.dat")


if __name__ == "__main__":
    main()
