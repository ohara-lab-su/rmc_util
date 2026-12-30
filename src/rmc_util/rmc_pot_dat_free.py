#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""RMC_POT の自由形式 DAT を読み書きする。

K.NAKADA, kengo.nakada@gmail.com

Returns:
    先頭行が ``#002`` または ``#003`` の入力を、セクションとキーの単位で扱う。
"""

from hashlib import sha256
from itertools import combinations_with_replacement
from math import floor, isfinite
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple, Union

# from rmc_dft.config import Config
from rmc_util.config import Config
from rmc_util.potential_shik import ShikPotential
from x_logger import XLogger

FREE_DAT_TEMPLATE: str = """{version}

[ GENERAL ]
TITLE = FeSiB
NDENS = 0.0915
CUT-OFF = 2.3 2.1 2 2.3 2.1 2
MAX-MOVES = 0.1 0.1 0.1
R-SPACING = 0.025
MOVEOUT = 0
COLL-NUMBER = 0
PRINT-STEP = 5000
RUN-TIME = 0.2
SAVE-TIME = 0
FNC-TYPE = NONE
BIN-SHIFT = 0
XMAX-FACTOR = 1
HST_BUFFSIZE = 200
HST-STEP-FACTOR = 10
RELOAD = 0
ATOMS-IN-GRIDCELL = 5
THREADS = 4

[ EXP ]
TYPE = XRD
DATAFILE = test.xsq
POINT-RANGE = 1 290
CONST-SUBTRACT = 1.0
SIGMA = 5E-3
USE-RFACTOR = 0
RENORM = 0
POLY-BACK-FLAGS = 1 0 0 0
READ-COEFFS = 1
"""


class RmcPotTabulatedTable:
    """RMC_POT の固定・自由 DAT で共通の外部二体表を準備して保存する。"""

    @staticmethod
    def prepare(
        cfg_name: str,
        tables: Mapping[Tuple[str, str], Sequence[Tuple[float, float]]],
        sigma: Optional[float],
        energy_scale: Optional[float],
        elements: Sequence[str],
    ) -> Tuple[
        List[Tuple[int, str, float, str]],
        List[Tuple[Path, List[Tuple[float, float]]]],
    ]:
        """元素ペア別の表を DAT の部分対番号と出力先に対応付ける。

        Args:
            cfg_name: DAT の基底名。
            tables: 辞書順の元素ペアをキーとする距離 [Å] とエネルギー [eV] の表。
            sigma: 全ペアに共通する有限の正の重みパラメーター。
            energy_scale: エネルギーに掛ける有限の正の倍率。
            elements: CFG の原子タイプ順に並べた元素記号。

        Returns:
            DAT に記録する部分対の設定リストと、出力先パスおよび倍率適用後の点列を
            組にしたリスト。

        Raises:
            ValueError: 重み、倍率、元素ペア、点の値、または構成名が不正な場合。
        """
        if sigma is None or not isfinite(sigma) or sigma <= 0:
            raise ValueError("tables には有限の正数の sigma が必要です。")
        if energy_scale is None:
            raise ValueError("tables には energy_scale を明示してください。")
        if not isfinite(energy_scale) or energy_scale <= 0:
            raise ValueError("energy_scale には有限の正数を指定してください。")

        dat_path = Path(f"{cfg_name}.dat")
        for char in dat_path.stem:
            if char.isspace() or char == "!":
                raise ValueError(
                    "表の名前に使用する cfg_name に空白や ! は指定できません。"
                )

        partials = []
        files = []
        for index, (left, right) in enumerate(
            combinations_with_replacement(elements, 2),
            start=1,
        ):
            pair = (left, right)
            if left > right:
                pair = (right, left)
            if pair not in tables:
                continue
            points = []
            for distance, energy in tables[pair]:
                points.append((float(distance), float(energy) * energy_scale))
            for distance_2, energy_2 in points:
                if not isfinite(distance_2) or not isfinite(energy_2):
                    raise ValueError(
                        f"{pair} の表には有限の距離とエネルギーが必要です。"
                    )
            # 表の内容が変わった場合も保存済みの .dat が参照するファイルを保つ。
            table_id = sha256(repr(points).encode("ascii")).hexdigest()[:12]
            filename = f"{dat_path.stem}_{left}-{right}_{table_id}.tabpot"
            files.append((dat_path.with_name(filename), points))
            partials.append((index, filename, sigma, "normal"))

        if len(partials) != len(tables):
            raise ValueError("tables のキーには元素名を辞書順で指定してください。")
        return partials, files


    @staticmethod
    def write(
        filename: Union[str, Path],
        points: Sequence[Tuple[Union[int, float], Union[int, float]]],
        *,
        format_number: Callable[[float], str],
        comment: str = "",
    ) -> None:
        """等間隔の距離とエネルギーを検証し、RMC_POT の表に書く。"""
        values = []
        for distance, energy in points:
            values.append((float(distance), float(energy)))
        if len(values) < 2:
            raise ValueError("points は 2 点以上必要です。")
        for i in range(1, len(values)):
            if values[i][0] <= values[i - 1][0]:
                raise ValueError("r は単調増加で指定してください。")
        dr = values[1][0] - values[0][0]
        tolerance = max(abs(dr) * 1.0e-8, 1.0e-12)
        for i in range(2, len(values)):
            current_dr = values[i][0] - values[i - 1][0]
            if abs(current_dr - dr) > tolerance:
                raise ValueError(
                    "RMC_POT tabulated potential の r は等間隔が必要です。"
                )

        def formatted_rows():
            for distance, energy in values:
                yield f"{format_number(distance)} {format_number(energy)}"

        lines = [str(len(values)), str(comment)]
        lines.extend(formatted_rows())
        Path(filename).write_text("\n".join(lines) + "\n", encoding="utf-8")


class RmcPotDatFree:
    """RMC_POT の自由形式 DAT を編集する。

    用途別の設定メソッドに加え、``_get()``、``_add()`` で
    セクション内のキーを直接操作できる。これらの直接操作はメモリ上で行い、
    ファイルへ反映するには ``write()`` を呼び出す。

    getter が未設定時に返す値は、このクラスが返す値を示す。DAT にキーが
    ない場合、計算時には使用する RMC_POT の既定値が適用される。

    多重度が 1 のタグが分割されている場合、専用の getter は一つの設定
    として読む。低水準 API では、元のブロックを出現順の番号で指定できる。
    実験・制約はそれぞれのタグを個別に扱い、繰り返し可能なキーの値も保持する。
    """

    _FNC_TO_FREE = {
        0: "NONE",
        1: "NORMAL",
        2: "ADJUST",
        3: "MOVE_IN",
    }
    _FREE_TO_FNC = {}
    for fnc_key, free_key in _FNC_TO_FREE.items():
        _FREE_TO_FNC[free_key] = fnc_key
    del fnc_key, free_key
    _FREE_TO_FNC["MOVE-IN"] = 3  # 旧版の Python が保存した表記も読み取る。

    def __init__(
        self,
        config: Optional[Config] = None,
        logger: Optional[XLogger] = None,
        *,
        cfg_name: Optional[str] = None,
        auto_write: bool = True,
        version: str = "#003",
        prefer_existing: bool = False,
        _create_new: bool = False,
        _use_template: bool = True,
    ) -> None:
        """既存の自由形式 DAT を読み込むか、新規作成する。

        新規作成時はテンプレートに Config の初期値を適用する。テンプレートは
        メモリ上で読み込み、自動保存が有効な場合は初期値を適用した DAT を保存する。

        Args:
            config: 新規 DAT の初期値を持つ設定。省略時は Config を作成する。
            logger: ログ出力先。省略時は XLogger を作成する。
            cfg_name: 拡張子を除いた DAT のパス。省略時は ``config.cfg_name``。
            auto_write: setter の引数を省略した場合の保存設定。True（既定）
                では変更を即時保存して読み戻す。False では write() で保存する。
            version: 新規 DAT の形式識別子。``"#002"`` または ``"#003"``。
                既存ファイルを開く場合は、ファイルに記録された識別子を使う。
            prefer_existing: 表ポテンシャル登録時、True なら既存の DAT 設定と参照表を
                検証し、False なら指定された設定を適用する。

        Raises:
            ValueError: DAT の形式識別子または内容が不正な場合。
        """
        if logger:
            self._logger = logger
        else:
            self._logger = XLogger()
        if config:
            self._config = config
        else:
            self._config = Config()
        if cfg_name:
            self._cfg_name = cfg_name
        else:
            self._cfg_name = self._config.cfg_name
        self._auto_write = auto_write
        self._version = version
        self._prefer_existing_pair_potential = prefer_existing
        self._sections: List[Tuple[str, Dict[str, List[str]]]] = []

        path = Path(f"{self._cfg_name}.dat")
        # 既存 DAT から読んだ密度と実験データ参照を保持する。
        # 新規 DAT にだけ使う Config の初期値と、自動保存には進まない。
        if path.exists() and not _create_new:
            self.load()
            return

        if not _use_template:
            self._load_path(path, template=f"{self._version}\n[ GENERAL ]\n[ END ]\n")
            return

        template = FREE_DAT_TEMPLATE.format(version=self._version)
        self._load_path(path, template=template)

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

    def create_dat_file(self, basename: str) -> bool:
        """テンプレートから自由形式 DAT を新規作成する。

        テンプレートは ``FNC-TYPE = NONE`` を持ち、``[ BPOT ]`` を含まない。

        Args:
            basename: 出力先のパス。末尾の ``.dat`` は省く。

        Returns:
            作成した場合は True。同名のファイルが存在する場合は False。
        """
        path = Path(f"{basename}.dat")
        if path.exists():
            self._logger.error(f'[rmc_pot_dat_free] "{path}" はすでに存在します')
            return False
        default_input = FREE_DAT_TEMPLATE.format(version=self._version)
        path.write_text(default_input, encoding="utf-8")
        self._logger.info(f"[rmc_pot_dat_free] default dat file を作成しました: {path}")
        return True

    def load(self) -> bool:
        """現在の構成名に対応する自由形式 DAT を読み込む。

        セクション名とキー名は大文字にそろえ、同じキーの値を出現順に保持する。
        同名タグのブロックは、番号を指定する操作のために出現順で保持する。
        空行と ``!`` 以降のコメントを除き、継続行は直前の値に空白で連結する。
        ``[ END ]`` があれば、その位置で設定の読み込みを終える。

        Returns:
            読み込めた場合は True。対象ファイルが存在しない場合は False。

        Raises:
            ValueError: ファイルが空、先頭行の識別子が不正、またはセクションと
                キーの記述順が不正な場合。
        """
        path = Path(f"{self._cfg_name}.dat")
        if not path.exists():
            self._logger.info(
                f"[rmc_pot_dat_free] .dat ファイルが見つかりません: {path}"
            )
            return False
        self._load_path(path)
        return True

    def _load_path(self, path: Path, *, template: Optional[str] = None) -> None:
        """DAT ファイルと新規テンプレートを同じ規則で読み込む。"""
        if template is None:
            template = path.read_text(encoding="utf-8")
        raw_lines = template.splitlines()
        if not raw_lines:
            raise ValueError(f"空のファイルです: {path}")
        version = raw_lines[0].strip()
        if version not in {"#002", "#003"}:
            raise ValueError(f"自由形式 *.dat ではありません: {path}")
        sections: List[Tuple[str, Dict[str, List[str]]]] = []
        current = None
        pending_key = None
        for raw in raw_lines[1:]:
            line = raw.split("!", 1)[0].strip()
            if not line:
                continue
            if line.startswith("[") and line.endswith("]"):
                name = line[1:-1].strip().upper()
                current = {}
                sections.append((name, current))
                if name == "END":
                    break
                pending_key = None
                continue
            if current is None:
                raise ValueError(f"セクション外に値があります: {line}")
            if "=" in line:
                key, value = line.split("=", 1)
                key = key.strip().upper()
                value = value.strip()
                current.setdefault(key, []).append(value)
                pending_key = key
            elif pending_key is not None:
                values = current[pending_key]
                values[-1] = (values[-1] + " " + line).strip()
            else:
                raise ValueError(f"KEY = VALUE 形式ではありません: {line}")
        missing_general_section = True
        for name_entry, _ in sections:
            if name_entry == "GENERAL":
                missing_general_section = False
                break
        if missing_general_section:
            sections.insert(0, ("GENERAL", {}))
        self._version = version
        self._sections = sections

    def write(self, out_name: Optional[str] = None) -> None:
        """自由形式 DAT を検証して保存し、出力を同じオブジェクトに読み戻す。

        Args:
            out_name: 出力先のパス。末尾の ``.dat`` は省く。
                None の場合は現在の構成名を使う。別名に保存しても構成名は保持する。

        Raises:
            ValueError: FNC、トポロジー、AENET の設定が不正または競合する場合。
        """
        if out_name is None:
            base = self._cfg_name
        else:
            base = out_name
        self.validate_mode_configuration(
            check_input_files=False,
        )
        path = Path(f"{base}.dat")
        self._write_path(path)
        self._load_path(path)

    def _write_path(self, path: Path) -> None:
        """指定パスへ自由形式データを書き出す。

        Args:
            path: 出力先の ``Path``。

        Notes:
            先頭に形式識別子を出力し、その後へ各セクションと
            ``KEY = VALUE`` を順番に出力する。
        """
        output = [self._version, ""]
        for name, values in self._sections:
            if name == "END":
                continue
            output.append(f"[ {name} ]")
            for key, entries in values.items():
                for value in entries:
                    output.append(f"{key} = {value}")
            output.append("")
        if self._find_sections("END"):
            output.append("[ END ]")
        path.write_text("\n".join(output).rstrip() + "\n", encoding="utf-8")
        self._logger.info(f"[rmc_pot_dat_free] == write({path})")

    def _find_sections(
        self,
        name: str,
        *,
        logical_singleton: bool = False,
    ) -> List[Dict[str, List[str]]]:
        """指定名と一致するセクションを取得する。

        Args:
            name: 大文字小文字を区別しないセクション名。
            logical_singleton: 多重度 1 のタグを型付き getter で読む場合に指定する。
                分割ブロックの値を出現順に集め、物理ブロックは変更しない。

        Returns:
            出現順を維持したセクション辞書のリスト。
        """
        upper = name.upper()
        found: List[Dict[str, List[str]]] = []
        for section_name, values in self._sections:
            if section_name == upper:
                found.append(values)
        if not logical_singleton or len(found) < 2:
            return found

        # II.C.2。単一タグの値を読み取り用に集める。EXP や制約の通し番号には影響しない。
        merged: Dict[str, List[str]] = {}
        for section in found:
            for key, entries in section.items():
                merged.setdefault(key, []).extend(entries)
        return [merged]

    def _ensure_section(self, name: str) -> Dict[str, List[str]]:
        """先頭の物理ブロックを取得し、タグがなければ一つ追加する。"""
        found = self._find_sections(name)
        if found:
            return found[0]
        values: Dict[str, List[str]] = {}
        self._sections.append((name.upper(), values))
        return values

    def _single_value(self, section: str, key: str, default: str = "") -> str:
        """一つの論理セクションに属する単一値キーの有効値を取得する。

        Args:
            section: セクション名。
            key: キー名。
            default: 値が存在しない場合に返す文字列。

        Returns:
            最後に登録された値、または ``default``。
        """
        for values in reversed(self._find_sections(section)):
            entries = values.get(key.upper(), [])
            if entries:
                return entries[-1]
        return default

    def _set_value(self, section: str, key: str, value: Any) -> None:
        """指定セクションのキーを単一値で設定する。

        Args:
            section: セクション名。
            key: キー名。
            value: 保存する値。

        Notes:
            単一の論理セクションに対する操作。既存の先頭ブロックを使い、
            後続ブロックにある同じ単一値キーを取り除く。
        """
        key = key.upper()
        target = self._ensure_section(section)
        target[key] = [str(value)]
        for values in self._find_sections(section)[1:]:
            values.pop(key, None)

    def _first_exp(self, create: bool = False) -> Dict[str, List[str]]:
        """最初の ``[ EXP ]`` セクションを取得する。

        Args:
            create: 存在しない場合に新規作成するかどうか。

        Returns:
            最初の実験データセクション。未存在かつ ``create=False`` の場合は空辞書。
        """
        sections = self._find_sections("EXP")
        if sections:
            return sections[0]
        if not create:
            return {}
        values: Dict[str, List[str]] = {}
        self._sections.append(("EXP", values))
        return values

    def _exp_type_counts(self) -> Tuple[int, int, int, int]:
        """実験データ種別ごとの ``[ EXP ]`` セクション数を数える。

        Returns:
            ``(GR, ND, XRD, EXAFS)`` の順に格納した件数。
        """
        counts = {"GR": 0, "ND": 0, "XRD": 0, "EXAFS": 0}
        for exp in self._find_sections("EXP"):
            exp_type = exp.get("TYPE", [""])[-1].upper()
            if exp_type in counts:
                counts[exp_type] += 1
        return counts["GR"], counts["ND"], counts["XRD"], counts["EXAFS"]

    @staticmethod
    def _bool_int(value: Any) -> str:
        """真偽入力を自由形式で使用する ``0`` または ``1`` へ変換する。

        Args:
            value: 真偽値として解釈する値。

        Returns:
            真と解釈した場合は ``"1"``、それ以外は ``"0"``。
        """
        token = str(value).strip().lower()
        if token in {"1", "true", ".true.", "yes", "y", "t"}:
            return "1"
        return "0"

    @staticmethod
    def _bool_line(value: Any) -> str:
        """自由形式の真偽値を論理トークンへ変換する。

        Args:
            value: ``0``、``1``、または真偽を表す文字列。

        Returns:
            ``".true."`` または ``".false."``。
        """
        bool_value = RmcPotDatFree._bool_int(value)
        if bool_value == "1":
            return ".true."
        return ".false."

    def _fnc_compat_line(self) -> str:
        """自由形式の FNC 状態を数値表現へ変換する。

        Returns:
            FNC 0～4 と option を表す文字列。
        """
        if self._find_sections("BPOT"):
            options = self.get_fnc_options()
            tokens = ["4"]
            tokens.extend(options)
            return " ".join(tokens)

        fnc_value = self._single_value(
            "GENERAL",
            "FNC-TYPE",
            "NONE",
        )
        return self._fnc_free_to_fixed(fnc_value)

    def _fnc_free_to_fixed(self, value: str) -> str:
        """自由形式の ``FNC-TYPE`` を数値表現へ変換する。

        Args:
            value: ``NONE``、``NORMAL``、``ADJUST``、``MOVE_IN`` のいずれかと
                追加オプション。旧版の ``MOVE-IN`` も読み取る。

        Returns:
            FNC 番号と追加オプションを空白で連結した文字列。
        """
        tokens = value.split()
        if tokens:
            mode = self._FREE_TO_FNC.get(tokens[0].upper(), 0)
        else:
            mode = 0
        return " ".join([str(mode)] + tokens[1:])

    def _set(self, section: str, key: str, value: Any, index: int = 0) -> None:
        """指定のセクションにキーを単一の値で設定する。

        対象の位置まで同名のセクションを追加し、対象キーの既存値を置き換える。
        変更をファイルへ反映するには ``write()`` を呼び出す。

        Args:
            section: セクション名。大文字小文字は区別しない。
            key: キー名。大文字小文字は区別しない。
            value: 文字列、数値、数値列、または真偽値。
            index: 同名セクション内の 0 始まりの番号。
        """
        sections = self._find_sections(section)
        while len(sections) <= index:
            values: Dict[str, List[str]] = {}
            self._sections.append((section.upper(), values))
            sections = self._find_sections(section)
        sections[index][key.upper()] = [self._coerce_value(value)]

    def _add(self, section: str, key: str, value: Any, index: int = 0) -> None:
        """指定のキーに値を追加する。

        対象の位置まで同名のセクションを追加する。値は既存の値の後ろに追加する。
        変更をファイルへ反映するには ``write()`` を呼び出す。

        Args:
            section: セクション名。大文字小文字は区別しない。
            key: キー名。大文字小文字は区別しない。
            value: 文字列、数値、数値列、または真偽値。
            index: 同名セクション内の 0 始まりの番号。
        """
        sections = self._find_sections(section)
        while len(sections) <= index:
            values: Dict[str, List[str]] = {}
            self._sections.append((section.upper(), values))
            sections = self._find_sections(section)
        sections[index].setdefault(key.upper(), []).append(self._coerce_value(value))

    def _get(
        self, section: str, key: str, index: int = 0, default: Optional[str] = None
    ) -> Optional[str]:
        """自由形式の指定キーから最初の値を取得する。

        Args:
            section: セクション名。
            key: キー名。
            index: 同名セクションが複数ある場合の 0 始まり位置。
            default: セクションまたはキーが存在しない場合の戻り値。

        Returns:
            最初の値、または ``default``。
        """
        sections = self._find_sections(section)
        if index >= len(sections):
            return default
        values = sections[index].get(key.upper(), [])
        if values:
            return values[0]
        return default

    def _get_all(self, section: str, key: str, index: int = 0) -> List[str]:
        """自由形式の指定キーに登録された全値を取得する。

        Args:
            section: セクション名。
            key: キー名。
            index: 同名セクションが複数ある場合の 0 始まり位置。

        Returns:
            登録順を維持した値リスト。対象が存在しない場合は空リスト。
        """
        sections = self._find_sections(section)
        if index >= len(sections):
            return []
        return list(sections[index].get(key.upper(), []))

    # -------------------------------
    # 個別メソッド
    # -------------------------------

    def _remove_sections(
        self,
        section: str,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """指定名のセクションをすべて削除する。

        Args:
            section: 削除するセクション名。前後の空白と大文字小文字は区別しない。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: セクション名が空の場合。
        """
        section_name = str(section).strip().upper()
        if not section_name:
            raise ValueError("section は空にできません。")

        retained_sections: List[Tuple[str, Dict[str, List[str]]]] = []

        for name, values in self._sections:
            if name != section_name:
                retained_sections.append((name, values))

        self._sections = retained_sections

        self._logger.info(f"[rmc_pot_dat_free] initialize_sections: section={section_name}")

        if self._resolve_auto_write(auto_write):
            self.write()

    def initialize_qn_constraints(
        self,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """既存の Qn 制約をすべて削除する。

        ``clear_qn_constraints()`` と同じ操作を行う互換メソッド。

        Args:
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self.clear_qn_constraints(auto_write=auto_write)

    def _add_section(self, section: str) -> int:
        """空のセクションをメモリ上で末尾に追加する。

        追加したセクションは専用の setter や ``_add()`` で編集できる。

        Args:
            section: 追加するセクション名。

        Returns:
            追加したセクションの同名セクション内での 0 始まりの番号。
        """
        values: Dict[str, List[str]] = {}
        self._sections.append((section.upper(), values))
        return len(self._find_sections(section)) - 1

    def _set_constraint_section(
        self,
        name: str,
        index: int,
        values: Dict[str, List[str]],
    ) -> None:
        """完全な制約を末尾へ追加するか、既存の制約を同じ位置で置き換える。"""
        sections = self._find_sections(name)
        if index > len(sections):
            raise ValueError(
                f"[{name}] の index={index} は欠番です。次の番号は {len(sections)} です。"
            )
        if index == len(sections):
            self._sections.append((name, values))
            return
        section = sections[index]
        section.clear()
        section.update(values)

    def _remove_section(self, section: str, index: int = 0) -> None:
        """指定位置の自由形式セクションを削除する。

        Args:
            section: セクション名。
            index: 同名セクションが複数ある場合の 0 始まり位置。

        Raises:
            IndexError: 指定したセクション位置が存在しない場合。
        """
        count = -1
        for position, (name, _) in enumerate(self._sections):
            if name == section.upper():
                count += 1
                if count == index:
                    del self._sections[position]
                    return
        raise IndexError(f"{section} セクション index={index} は存在しません。")

    def _remove(self, section: str, key: str, index: int = 0) -> None:
        """指定セクションからキーと全値を削除する。

        Args:
            section: セクション名。
            key: 削除するキー名。
            index: 同名セクションが複数ある場合の 0 始まり位置。

        Notes:
            対象セクションまたはキーが存在しない場合は何も変更しない。
        """
        sections = self._find_sections(section)
        if index >= len(sections):
            return
        sections[index].pop(key.upper(), None)

    def _section_count(self, section: str) -> int:
        """指定名の自由形式セクション数を返す。

        Args:
            section: セクション名。

        Returns:
            同名セクションの件数。
        """
        return len(self._find_sections(section))

    def set_cfg_name(self, cfg_name: str) -> None:
        """DAT の読み書きに使う構成名を変更する。

        共有する Config にも新しい構成名を設定する。現在編集中の内容は保持する。

        Args:
            cfg_name: 拡張子を除いた DAT のパス。
        """
        self._cfg_name = cfg_name
        self._config.cfg_name = cfg_name

    def set_element_info(
        self,
        element_info: Sequence[str],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """原子タイプ順に元素記号を設定する。

        Args:
            element_info: CFG の原子タイプ順に並べた ``CHEMICAL-SYMBOLS``。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 元素記号が空、または登録済みの表ポテンシャルの元素順を変更する場合。
        """
        symbols = []
        for element in element_info:
            symbols.append(str(element).strip())

        if not symbols:
            raise ValueError("element_info は1件以上必要です。")

        for symbol in symbols:
            if not symbol:
                raise ValueError("element_info に空の元素記号は指定できません。")

        current = self._single_value("GENERAL", "CHEMICAL-SYMBOLS").split()
        if symbols != current:
            potential_type = self._single_value("NBPOT", "NB-TYPE").upper()
            if potential_type == "TABULATED":
                raise ValueError(
                    "元素順を変更する前に clear_pair_potential() で表の参照設定を解除してください。"
                )

        self._set_value("GENERAL", "CHEMICAL-SYMBOLS", " ".join(symbols))

        if self._resolve_auto_write(auto_write):
            self.write()

    @staticmethod
    def _to_bool_token(v: Union[bool, str]) -> str:
        """真偽入力を RMC_POT の論理トークンに変換する。

        Args:
            v: 真偽値または真偽を表す文字列。例は ``"yes"`` と ``"0"``。

        Returns:
            ``".true."`` または ``".false."``。

        Raises:
            ValueError: 入力を真偽値として解釈できない場合。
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
        """数値を DAT に書き込む文字列に整形する。

        Args:
            x: 整形対象の整数または浮動小数点数。

        Returns:
            整数値は整数表記、それ以外は有効数字 12 桁の文字列。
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
        """数値列を DAT 用の空白区切り文字列に整形する。

        Args:
            seq: 整形する数値の列。

        Returns:
            各要素を ``_fmt_number()`` で整形して連結した文字列。
        """
        def formatted_numbers():
            for value in seq:
                yield cls._fmt_number(value)

        return " ".join(formatted_numbers())

    @classmethod
    def _coerce_value(
        cls,
        value: Union[str, int, float, Sequence[Union[int, float]], bool],
    ) -> str:
        """入力値を DAT のキーに保存する文字列へ変換する。

        Args:
            value: 文字列、数値、数値列、または真偽値。

        Returns:
            前後の空白を除いた文字列、整形済みの数値、空白区切りの数値列、
            または RMC_POT の論理トークン。

        Raises:
            TypeError: 入力を対応する形式に変換できない場合。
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

    def get_comment(self) -> str:
        """試料タイトル ``TITLE`` を取得する。

        Returns:
            タイトルの文字列。未設定の場合は空文字列。
        """
        return self._single_value("GENERAL", "TITLE", "")

    def set_comment(
        self,
        comment: str,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """試料タイトル ``TITLE`` を設定する。

        Args:
            comment: DAT に記録する試料タイトル。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._logger.info(f"[rmc_pot_dat_free] set_comment = {comment}")
        self._config.rmc_comment = comment
        self._set_value("GENERAL", "TITLE", comment)
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_density(self) -> Union[float, bool]:
        """数密度 ``NDENS`` を取得する。

        Returns:
            数密度 [Å⁻³]。未設定の場合や数値に変換できない場合は False。
        """
        value = self._single_value("GENERAL", "NDENS", "")
        if not value:
            self._logger.error("[rmc_pot_dat_free] NDENS が未設定です")
            return False
        try:
            return float(value)
        except ValueError:
            self._logger.error(
                f"[rmc_pot_dat_free] NDENS が数値ではありません: {value}"
            )
            return False

    def set_density(
        self,
        rho: Union[int, float],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """数密度 ``NDENS`` を明示的に設定する。

        全 ``[ GENERAL ]`` から競合する ``HALFBOX`` を削除し、
        先頭の ``[ GENERAL ]`` にだけ ``NDENS`` を残す。

        Args:
            rho: 原子数密度 [Å⁻³]。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        density = float(rho)
        self._logger.info(f"[rmc_pot_dat_free] set_density = {rho}")
        general_count = self._section_count("GENERAL")
        # HALFBOX も本体で密度に変換されるため、明示した NDENS だけを残す。
        for index in range(general_count):
            self._remove("GENERAL", "HALFBOX", index=index)
        self._config.number_density_A3 = density
        self._set_value("GENERAL", "NDENS", repr(density))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_cutoffs(self) -> List[Union[int, float, str]]:
        """原子タイプ対の最小距離 ``CUT-OFF`` を取得する。

        Returns:
            DAT に記載された順の値。数値は int または float、その他は文字列。
            未設定の場合は空リスト。
        """
        value = self._single_value("GENERAL", "CUT-OFF", "")
        if not value:
            return []
        values: List[Union[int, float, str]] = []
        for token in value.split():
            try:
                number = float(token)
            except ValueError:
                values.append(token)
                continue
            if number.is_integer():
                values.append(int(number))
            else:
                values.append(number)
        return values

    def set_cutoffs(
        self,
        values: Union[str, Sequence[Union[int, float]]],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """原子タイプ対の最小距離 ``CUT-OFF`` を設定する。

        RMC_POT 2.3 以降では ``MIN`` または ``MIN-ALL`` を指定すると、
        初期配置から最小距離を求める。

        Args:
            values: RMC_POT の部分対の順に並べた距離 [Å]、または自由形式の指定文字列。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        if isinstance(values, str):
            value_text = values.strip().upper()
        else:
            value_text = self._fmt_sequence(values)
            self._config.rmc_cutoffs = list(values)
        self._logger.info(f"[rmc_pot_dat_free] set_cutoffs = {value_text}")
        self._set_value("GENERAL", "CUT-OFF", value_text)
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_maximum_moves(self) -> List[float]:
        """原子タイプごとの最大移動距離 ``MAX-MOVES`` を取得する。

        Returns:
            原子タイプ順の距離 [Å]。未設定の場合や数値に変換できない場合は空リスト。
        """
        value = self._single_value("GENERAL", "MAX-MOVES", "")
        if not value:
            return []
        try:
            selected_values = []
            for token in value.split():
                selected_values.append(float(token))
            return selected_values
        except ValueError:
            self._logger.error(f"[rmc_pot_dat_free] MAX-MOVES が不正です: {value}")
            return []

    def get_max_moves(self) -> List[float]:
        """原子タイプ順の最大移動距離 [Å] を返す互換メソッド。

        廃止予定。代わりに ``get_maximum_moves()`` を使用してください。
        """
        return self.get_maximum_moves()

    def set_maximum_moves(
        self,
        values: Sequence[Union[int, float]],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """原子タイプごとの最大移動距離 ``MAX-MOVES`` を設定する。

        Args:
            values: CFG の原子タイプ順に並べた最大移動距離 [Å]。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        sequence = list(values)
        self._config.rmc_max_moves = sequence
        self._set_value("GENERAL", "MAX-MOVES", self._fmt_sequence(sequence))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_r_spacing(self) -> float:
        """動径分布のビン幅 ``R-SPACING`` を取得する。

        Returns:
            ビン幅 [Å]。未設定の場合は 0.0。

        Raises:
            ValueError: ビン幅を数値に変換できない場合。
        """
        value = self._single_value("GENERAL", "R-SPACING", "0.0")
        return float(value)

    def set_r_spacing(
        self, dr: Union[int, float], *, auto_write: Optional[bool] = None
    ) -> None:
        """動径分布のビン幅 ``R-SPACING`` を設定する。

        Args:
            dr: ビン幅 [Å]。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._config.rmc_r_spacing = float(dr)
        self._set_value("GENERAL", "R-SPACING", self._fmt_number(dr))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_moveout_option(self) -> bool:
        """移動先に関する ``MOVEOUT`` オプションを取得する。

        このオプションは、初期配置にカットオフ距離より近い原子対がある場合に、
        その原子対を離す試行を促す。

        Returns:
            有効なら True。無効または未設定なら False。
        """
        value = self._single_value("GENERAL", "MOVEOUT", "0")
        return self._bool_int(value) == "1"

    def set_moveout_option(
        self, use_moveout: bool, *, auto_write: Optional[bool] = None
    ) -> None:
        """``MOVEOUT`` オプションの有効・無効を設定する。

        Args:
            use_moveout: 有効にする場合は True、無効にする場合は False。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._config.rmc_moveout_option = bool(use_moveout)
        self._set_value("GENERAL", "MOVEOUT", self._bool_int(use_moveout))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_num_config_to_collect(self) -> int:
        """通常の計算時間終了後に収集する原子配置の数 ``COLL-NUMBER`` を取得する。

        Returns:
            収集する配置数。未設定の場合は 0。
        """
        value = self._single_value("GENERAL", "COLL-NUMBER", "0")
        return int(float(value))

    def set_num_config_to_collect(
        self, num_config: int, *, auto_write: Optional[bool] = None
    ) -> None:
        """通常の計算時間終了後に収集する原子配置の数 ``COLL-NUMBER`` を設定する。

        Args:
            num_config: 収集する配置数。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._set_value("GENERAL", "COLL-NUMBER", str(int(num_config)))
        if self._resolve_auto_write(auto_write):
            self.write()

    def set_collection_step_factor(
        self, factor: int, *, auto_write: Optional[bool] = None
    ) -> None:
        """途中保存の何回ごとに配置を収集するかを設定する。"""
        if type(factor) is not int or factor < 0:
            raise ValueError("配置の収集間隔は 0 以上の整数で指定してください。")
        self._remove("GENERAL", "COLL-SAVE-TIME")
        self._set_value("GENERAL", "COLL-STEP-FACTOR", str(factor))
        if self._resolve_auto_write(auto_write):
            self.write()

    def set_moveout_fraction(
        self, fraction: float, *, auto_write: Optional[bool] = None
    ) -> bool:
        """距離が短すぎる原子を移動候補に選ぶ割合を設定する。"""
        if not 0 <= fraction <= 1:
            raise ValueError("移動候補に選ぶ割合は 0 以上 1 以下で指定してください。")
        self._set_value("GENERAL", "TOOCLOSE-FRACTION", self._fmt_number(fraction))
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def get_print_interval(self) -> int:
        """進捗の表示間隔 ``PRINT-STEP`` を取得する。

        Returns:
            表示間隔のステップ数。未設定の場合は 0。
        """
        value = self._single_value("GENERAL", "PRINT-STEP", "0")
        return int(float(value))

    def set_print_interval(
        self, interval_step: int, *, auto_write: Optional[bool] = None
    ) -> None:
        """進捗の表示間隔 ``PRINT-STEP`` を設定する。

        Args:
            interval_step: 表示間隔のステップ数。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._set_value("GENERAL", "PRINT-STEP", str(int(interval_step)))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_time_and_save(self) -> Tuple[float, int]:
        """実行時間と途中保存の間隔を取得する。

        Returns:
            ``(実行時間, 保存間隔)``。時間・保存間隔は分単位。生成回数指定では第1要素が負値。未設定は 0。
            実行時間は float、保存間隔は int で返す。
        """
        run_time = self._single_value("GENERAL", "RUN-TIME")
        if not run_time:
            last_gen = self._single_value("GENERAL", "LAST-GEN", "0")
            run_time = -float(last_gen)
        save_time = self._single_value("GENERAL", "SAVE-TIME", "0")
        return float(run_time), int(float(save_time))

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_time_and_save(
        self,
        time_limit_min: float,
        save_interval_step: float,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """停止条件と保存間隔 ``SAVE-TIME`` を設定する。

        Args:
            time_limit_min: 0 以上は実行時間（分）、負値の絶対値は候補生成回数。
            save_interval_step: 途中保存の間隔 [分]。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._config.rmc_time_and_save = (
            float(time_limit_min),
            int(save_interval_step),
        )
        if time_limit_min < 0:
            self._set_last_gen(
                floor(-time_limit_min + 0.5),
                save_time=save_interval_step,
                auto_write=auto_write,
            )
            return

        self.set_run_time(time_limit_min, auto_write=False)
        self._set_value("GENERAL", "SAVE-TIME", self._fmt_number(save_interval_step))
        if self._resolve_auto_write(auto_write):
            self.write()

    def set_run_time(
        self, time_limit_min: float, *, auto_write: Optional[bool] = None
    ) -> None:
        """実行時間 [分] を設定し、保存間隔の指定はそのままにする。"""
        self._remove("GENERAL", "LAST-GEN")
        self._remove("GENERAL", "LAST-ACC")
        self._set_value("GENERAL", "RUN-TIME", self._fmt_number(time_limit_min))
        if self._resolve_auto_write(auto_write):
            self.write()

    def _set_last_gen(
        self,
        last_gen: int,
        *,
        save_time: Optional[float],
        auto_write: Optional[bool],
    ) -> None:
        self._remove("GENERAL", "RUN-TIME")
        self._remove("GENERAL", "LAST-ACC")
        self._set_value("GENERAL", "LAST-GEN", str(last_gen))
        if save_time is not None:
            self._set_value("GENERAL", "SAVE-TIME", self._fmt_number(save_time))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_data_flags(self) -> Tuple[int, int, int, int]:
        """実験データの件数を種別ごとに取得する。

        Returns:
            GR、ND、XRD、EXAFS の順の件数を格納したタプル。
        """
        return self._exp_type_counts()

    def set_data_flags(
        self,
        flags: Sequence[int],
        *,
        partial_coeffs: Optional[Sequence[float]] = None,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """使用する実験データ種別を選ぶ。

        有効な種別ごとに、最初の既存 ``[ EXP ]`` を使う。該当するセクションが
        ない場合は ``TYPE`` だけを持つセクションを作成する。各種別を 1 件に
        そろえ、無効な種別のセクションを削除する。

        Args:
            flags: GR、ND、XRD、EXAFS の順の 4 要素。有効なら 1、無効なら 0。
            partial_coeffs: ND 1 件の部分対順の係数。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新した場合は True。要素数またはフラグ値が不正な場合は False。
        """
        values = list(flags)
        if len(values) != 4:
            self._logger.error("[rmc_pot_dat_free] flags は4要素で指定してください")
            return False
        for value in values:
            if value not in (0, 1):
                self._logger.error(
                    "[rmc_pot_dat_free] flags は0または1で指定してください"
                )
                return False
        coeffs = None
        if partial_coeffs is not None:
            if values != [0, 1, 0, 0]:
                self._logger.warning(
                    "[rmc_pot_dat_free] Partial coefficients require a single ND record."
                )
                return False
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
        types = ["GR", "ND", "XRD", "EXAFS"]
        existing = self._find_sections("EXP")
        non_exp_sections = []
        for section_name, section_values in self._sections:
            if section_name != "EXP":
                non_exp_sections.append((section_name, section_values))
        selected_exp_sections = []
        for flag, exp_type in zip(values, types):
            if flag == 0:
                continue
            selected = None
            for exp in existing:
                current_type = exp.get("TYPE", [""])[-1].upper()
                if current_type == exp_type:
                    selected = exp
                    break
            if selected is None:
                selected = {"TYPE": [exp_type]}
            selected_exp_sections.append(("EXP", selected))
        self._sections = non_exp_sections + selected_exp_sections
        if coeffs is not None:
            self.set_partial_coeffs(coeffs, auto_write=False)
        self._config.rmc_data_flags = values
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def add_experiment(
        self,
        data_type: str,
        filename: str,
        sigma: float,
        *,
        sigma_mode: str = "normal",
        q_range: Optional[Tuple[float, float]] = None,
        r_range: Optional[Tuple[float, float]] = None,
        k_range: Optional[Tuple[float, float]] = None,
        r_spacing: Optional[float] = None,
        subtract: Optional[float] = None,
        partial_coefficients: Optional[Sequence[float]] = None,
        use_rfactor: Optional[bool] = None,
        fit_amplitude: Optional[bool] = None,
        background_terms: Optional[Sequence[bool]] = None,
        read_xray_coefficients: Optional[bool] = None,
        xray_intensity: Optional[Sequence[float]] = None,
        compton: Optional[bool] = None,
        iq_background: Optional[Sequence[float]] = None,
        axs_correction: Optional[Sequence[float]] = None,
        fprime_correction: Optional[Sequence[float]] = None,
        compton_suppression: Optional[Sequence[float]] = None,
        absorber_type: Optional[int] = None,
        chik_power: Optional[int] = None,
        backscatter_file: Optional[str] = None,
        energy_shift_grid: Optional[Tuple[float, int]] = None,
        auto_write: Optional[bool] = None,
    ) -> int:
        """同種の既存系列を保ったまま、散乱または EXAFS データを一件登録する。"""
        kind = data_type.strip().upper()
        if kind not in {"GR", "ND", "XRD", "EXAFS"}:
            raise ValueError(f"Unknown experimental data type: {data_type}")
        if not filename.strip() or not isfinite(sigma) or sigma <= 0:
            raise ValueError("実験ファイル名と正の標準偏差を指定してください。")
        entry = {
            "TYPE": [kind],
            "DATAFILE": [filename],
            self._sigma_keyword("SIGMA", sigma_mode): [self._fmt_number(sigma)],
        }
        sequences = (
            ("Q-RANGE", q_range),
            ("R-RANGE", r_range),
            ("K-RANGE", k_range),
            ("PARTIAL-COEFFS", partial_coefficients),
            ("I(Q)_A_B_ALPHA", xray_intensity),
            ("I(Q)BACKG_MU_DMU-MAX", iq_background),
            ("AXS-INDEX_FPRIME_FRACTION", axs_correction),
            ("FPRIME-INDEX_FPRIME", fprime_correction),
            ("COMPTON-SUPR-COEFF", compton_suppression),
            ("DELTAE0_NGRID", energy_shift_grid),
        )
        for key, values in sequences:
            if values is not None:
                entry[key] = [self._fmt_sequence(values)]
        numbers = (
            ("R-SPACING", r_spacing),
            ("CONST-SUBTRACT", subtract),
            ("ABSORBER-TYPE", absorber_type),
            ("CHIK-POWER", chik_power),
        )
        for key, value in numbers:
            if value is not None:
                entry[key] = [self._fmt_number(value)]
        switches = (
            ("USE-RFACTOR", use_rfactor),
            ("RENORM", fit_amplitude),
            ("READ-COEFFS", read_xray_coefficients),
            ("COMPTON", compton),
        )
        for key, value in switches:
            if value is not None:
                entry[key] = [self._bool_int(value)]
        if background_terms is not None:
            terms = []
            for token in background_terms:
                terms.append(self._bool_int(token))
            if not 1 <= len(terms) <= 4:
                raise ValueError("背景補正は定数項から最大 4 項まで指定できます。")
            entry["POLY-BACK-FLAGS"] = [" ".join(terms)]
        if backscatter_file is not None:
            entry["BACKSCATT-FILE"] = [backscatter_file]

        index = self._section_count("EXP")
        self._sections.append(("EXP", entry))
        if index == 0:
            self._config.rmc_exp_filename = filename
        self._config.rmc_data_flags = self.get_data_flags()
        if self._resolve_auto_write(auto_write):
            self.write()
        return index

    def _exp_at_index(self, exp_index: int) -> Dict[str, List[str]]:
        """指定番号の実験セクションを取得する。

        Args:
            exp_index: 全 ``[ EXP ]`` 内の 0 始まりの番号。

        Returns:
            対象セクションの辞書。番号が範囲外なら空辞書。
        """
        sections = self._find_sections("EXP")
        if exp_index < 0 or exp_index >= len(sections):
            return {}
        return sections[exp_index]

    def _check_exp_index(self, exp_index: int) -> None:
        """編集対象の実験セクションを確認する。

        Args:
            exp_index: 全 ``[ EXP ]`` 内の 0 始まりの番号。

        Raises:
            ValueError: 対象のセクションが存在しないか空の場合。
        """
        if not self._exp_at_index(exp_index):
            raise ValueError(f"[ EXP ] {exp_index} がありません（0 始まり）。")

    def get_exp_filename(self, *, exp_index: int = 0) -> Union[str, bool]:
        """指定した実験セクションのファイル名を取得する。

        Args:
            exp_index: 全 ``[ EXP ]`` 内の 0 始まりの番号。

        Returns:
            有効な ``DATAFILE`` の値。セクションがない場合や、ファイル名が空または
            未設定の場合は False。
        """
        exp = self._exp_at_index(exp_index)

        if exp is None:
            self._logger.error("[rmc_pot_dat_free] [ EXP ] section not found.")
            return False

        datafiles = exp.get("DATAFILE")

        if not datafiles:
            self._logger.error("[rmc_pot_dat_free] DATAFILE not found.")
            return False

        filename = datafiles[-1].strip()

        self._logger.info(f'[rmc_pot_dat_free] == get_exp_filename: "{filename}"')

        if not filename:
            self._logger.error("[rmc_pot_dat_free] DATAFILE is empty.")
            return False

        return filename

    def set_exp_filename(
        self,
        path: Union[str, Path],
        *,
        exp_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """指定した実験セクションの ``DATAFILE`` を更新する。

        Args:
            path: 実験データファイルのパス。
            exp_index: 全 ``[ EXP ]`` 内の 0 始まりの番号。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新した場合は True。対象のセクションが存在しないか空の場合は False。
        """
        exp = self._exp_at_index(exp_index)
        if not exp:
            self._logger.error("[rmc_pot_dat_free] [ EXP ] セクションがありません")
            return False
        filename = str(Path(path))
        for marker in ("!", "\n", "\r"):
            if marker in filename:
                raise ValueError("DATAFILE に ! または改行を使うことはできません。")
        exp["DATAFILE"] = [filename]
        if exp_index == 0:
            self._config.rmc_exp_filename = filename
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def _xray_exp_index(self, xrd_index: int, *, read_coeffs: bool) -> int:
        """XRD の番号を全実験セクション内の番号へ変換する。

        Args:
            xrd_index: XRD セットだけを数えた 0 始まりの番号。
            read_coeffs: 実験ファイルの右列から部分散乱重みを読む場合は True。

        Returns:
            全 ``[ EXP ]`` 内の 0 始まりの番号。

        Raises:
            ValueError: 対象の XRD が存在しない、I(Q) の設定がある、または
                外部の部分散乱重みと ``FPRIME-INDEX_FPRIME`` を併用する場合。
        """
        xrd_sections = []
        for index, exp in enumerate(self._find_sections("EXP")):
            if exp.get("TYPE", [""])[-1].upper() == "XRD":
                xrd_sections.append((index, exp))
        if xrd_index >= len(xrd_sections):
            raise ValueError(f"XRD セット {xrd_index} がありません（0 始まり）。")

        exp_index, exp = xrd_sections[xrd_index]
        # I(Q) の右列は部分重みではなく原子散乱因子。本体は F(Q) の外部係数と f' を排他にする。
        setting = exp.get("I(Q)_A_B_ALPHA", ["0"])[-1]
        if setting.split()[:1] != ["0"]:
            raise ValueError("部分散乱重みの登録には F(Q) の XRD セットを使ってください。")
        if read_coeffs and "FPRIME-INDEX_FPRIME" in exp:
            raise ValueError("外部の F(Q) 部分散乱重みと FPRIME-INDEX_FPRIME は併用できません。")

        return exp_index

    def _set_xray_read_coeffs(self, exp_index: int, *, read_coeffs: bool) -> None:
        """指定した XRD の部分散乱重みの取得方法を設定する。

        Args:
            exp_index: 全 ``[ EXP ]`` 内の 0 始まりの番号。
            read_coeffs: True は実験ファイルの右列を使用し、False は RMC_POT で計算する。
        """
        self._set("EXP", "READ-COEFFS", int(read_coeffs), index=exp_index)

    def get_exp_range(self) -> Union[Tuple[int, int], bool]:
        """最初の実験セクションの使用点範囲を取得する。

        Returns:
            1 始まりの ``(開始点番号, 終了点番号)``。``POINT-RANGE`` が未設定か
            不正の場合は False。
        """
        exp = self._first_exp()
        if not exp:
            self._logger.error("[rmc_pot_dat_free] [ EXP ] セクションがありません")
            return False
        values = exp.get("POINT-RANGE", [])
        if not values:
            self._logger.error("[rmc_pot_dat_free] POINT-RANGE がありません")
            return False
        tokens = values[-1].split()
        if len(tokens) != 2:
            self._logger.error(
                f"[rmc_pot_dat_free] POINT-RANGE が不正です: {values[-1]}"
            )
            return False
        try:
            return int(tokens[0]), int(tokens[1])
        except ValueError:
            self._logger.error(
                f"[rmc_pot_dat_free] POINT-RANGE が不正です: {values[-1]}"
            )
            return False

    def set_exp_range(
        self,
        start: int,
        end: int,
        *,
        exp_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """指定した実験セクションの使用点範囲を設定する。

        ``POINT-RANGE`` を設定し、同じセクションの別形式の範囲指定を削除する。

        Args:
            start: 1 始まりの開始点番号。
            end: 範囲に含める最後の点番号。開始点番号以上を指定する。
            exp_index: 全 ``[ EXP ]`` 内の 0 始まりの番号。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新した場合は True。範囲が不正、または対象のセクションが
            存在しないか空の場合は False。
        """
        if start < 1 or end < start:
            self._logger.error(
                f"[rmc_pot_dat_free] POINT-RANGE が不正です: {start} {end}"
            )
            return False
        exp = self._exp_at_index(exp_index)
        if not exp:
            self._logger.error("[rmc_pot_dat_free] [ EXP ] セクションがありません")
            return False
        for key in ("G-RANGE", "K-RANGE", "Q-RANGE", "R-RANGE"):
            exp.pop(key, None)
        exp["POINT-RANGE"] = [f"{int(start)} {int(end)}"]
        if exp_index == 0:
            self._config.rmc_exp_range = (int(start), int(end))
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def set_exp_q_range(
        self,
        start: float,
        end: float,
        *,
        exp_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """中性子または X 線回折の使用範囲を Q [Å⁻¹] で指定する。"""
        if not isfinite(start) or not isfinite(end) or not 0 <= start <= end:
            raise ValueError("Q-RANGE は昇順の有限な非負値で指定してください。")
        exp = self._exp_at_index(exp_index)
        if not exp or exp.get("TYPE", [""])[-1].upper() not in ("ND", "XRD"):
            self._logger.warning("[rmc_pot_dat_free] Q-RANGE requires an ND or XRD record.")
            return False
        for key in ("POINT-RANGE", "G-RANGE", "K-RANGE", "R-RANGE"):
            exp.pop(key, None)
        exp["Q-RANGE"] = [self._fmt_sequence([start, end])]
        if exp_index == 0:
            self._config.rmc_exp_range = None
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def set_exp_r_spacing(
        self,
        spacing: float,
        *,
        exp_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """実験レコード固有の動径ビン幅 [Å] を設定する。"""
        if not isfinite(spacing) or spacing <= 0:
            raise ValueError("動径ビン幅は有限な正数で指定してください。")
        exp = self._exp_at_index(exp_index)
        if not exp:
            return False
        exp["R-SPACING"] = [self._fmt_number(spacing)]
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def set_exp_rfactor(
        self,
        enabled: bool,
        *,
        exp_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """実験データの残差の評価に R-factor を使うか指定する。"""
        exp = self._exp_at_index(exp_index)
        if not exp:
            return False
        exp["USE-RFACTOR"] = [self._bool_int(enabled)]
        if self._resolve_auto_write(auto_write):
            self.write()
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
        """非線形最小二乗法の減衰係数と停止条件を設定する。"""
        def valid_parameters():
            for value in (damping, damping_factor, tolerance):
                yield isfinite(value) and value > 0

        if not all(valid_parameters()):
            raise ValueError(
                "減衰係数、減衰の倍率、収束許容値は有限な正数で指定してください。"
            )
        for token_2 in (failure_limit, max_iterations):
            if type(token_2) is not int or token_2 <= 0:
                raise ValueError("連続失敗と反復の上限は正の整数で指定してください。")
        self._set_value("GENERAL", "LAMBDA-NONLIN", self._fmt_number(damping))
        self._set_value("GENERAL", "FACTOR-NONLIN", self._fmt_number(damping_factor))
        self._set_value("GENERAL", "TERMINATE-NONLIN", str(failure_limit))
        self._set_value("GENERAL", "MAX-NITER-NONLIN", str(max_iterations))
        self._set_value("GENERAL", "EPSILON-NONLIN", self._fmt_number(tolerance))
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def set_spectral_update_intervals(
        self,
        *,
        exafs_shift: int,
        iq_background: int,
        axs_shift: int,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """EXAFS、I(Q)、AXS の補正を更新する試行間隔を設定する。"""
        for value in (exafs_shift, axs_shift):
            if type(value) is not int or value <= 0:
                raise ValueError(
                    "EXAFS と AXS の更新間隔は正の整数で指定してください。"
                )
        if type(iq_background) is not int or iq_background < 0:
            raise ValueError("I(Q) の更新間隔は 0 以上の整数で指定してください。")
        self._set_value("GENERAL", "EXAFS-SHIFTSTEP", str(exafs_shift))
        self._set_value("GENERAL", "I(Q)BACKG-STEP", str(iq_background))
        self._set_value("GENERAL", "AXS-SHIFTSTEP", str(axs_shift))
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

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
        """指定したログ・出力項目の有効化と無効化を設定する。"""
        options = (
            ("DEBUG", debug),
            ("WRITE-LOG", write_log),
            ("LOG-NONLIN-STEPS", log_nonlinear_steps),
            ("WRITE-EXAFS-COEFFS", write_exafs_coefficients),
            ("CREATE-OUT", create_legacy_out),
            ("PPCF-AVERAGE", average_partial_pcf),
        )
        for key, enabled in options:
            if enabled is not None:
                self._set_value("GENERAL", key, self._bool_int(enabled))
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def set_r_switch_power(
        self,
        power: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """対応ビルドで g(r) 補正に使う r の指数を設定する。"""
        if type(power) is not int:
            raise ValueError("r の指数は整数で指定してください。")
        self._set_value("GENERAL", "R-SWITCH-POWER", str(power))
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def get_scale_factor(self) -> Union[float, bool]:
        """最初の実験データから引く定数 ``CONST-SUBTRACT`` を取得する。

        Returns:
            差し引く定数。キーが未設定の場合は 0.0。対象セクションがない場合や
            数値に変換できない場合は False。
        """
        exp = self._first_exp()
        if not exp:
            return False
        values = exp.get("CONST-SUBTRACT", ["0"])
        try:
            return float(values[-1].split()[0])
        except ValueError:
            self._logger.error(
                f"[rmc_pot_dat_free] CONST-SUBTRACT が不正です: {values[-1]}"
            )
            return False

    def set_scale_factor(
        self, value: float, *, auto_write: Optional[bool] = None
    ) -> bool:
        """最初の実験データから引く定数 ``CONST-SUBTRACT`` を設定する。

        Args:
            value: 実験値から差し引く定数。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新した場合は True。先頭の ``[ EXP ]`` が存在しないか空の場合は False。
        """
        exp = self._first_exp()
        if not exp:
            self._logger.error("[rmc_pot_dat_free] [ EXP ] セクションがありません")
            return False
        exp["CONST-SUBTRACT"] = [self._fmt_number(value)]
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def get_sigma_factor(self) -> Union[float, bool]:
        """最初の実験データの重みパラメーター を取得する。

        Returns:
            先頭の sigma 値。未設定または数値に変換できない場合は False。
        """
        exp = self._first_exp()
        if not exp:
            return False
        values = []
        for key, entries in exp.items():
            if key in {"SIGMA", "SIGMA-MASTER", "SIGMA-SCALABLE"} and entries:
                values = entries
        if not values:
            return False
        try:
            return float(values[-1].split()[0])
        except ValueError:
            self._logger.error(f"[rmc_pot_dat_free] SIGMA が不正です: {values[-1]}")
            return False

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
        exp = self._first_exp()
        if exp.get("TYPE", [""])[-1].upper() not in {"GR", "ND"}:
            raise ValueError("先頭の実験に GR または ND を設定してください。")
        exp["PARTIAL-COEFFS"] = [self._fmt_sequence(values)]
        if self._resolve_auto_write(auto_write):
            self.write()

    def set_sigma_factor(
        self,
        sigma: float,
        *,
        sigma_mode: str = "normal",
        auto_write: Optional[bool] = None,
    ) -> bool:
        """最初の実験データの重みパラメーター を設定する。

        Args:
            sigma: 実験データの重みを定める sigma 値。
            sigma_mode: 通常値（normal）、基準系列（master）、相対値（scalable）。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新した場合は True。先頭の ``[ EXP ]`` が存在しないか空の場合は False。
        """
        exp = self._first_exp()
        if not exp:
            self._logger.error("[rmc_pot_dat_free] [ EXP ] セクションがありません")
            return False
        key = self._sigma_keyword("SIGMA", sigma_mode)
        sigma_text = self._fmt_number(sigma)
        for alternate in ("SIGMA", "SIGMA-MASTER", "SIGMA-SCALABLE"):
            exp.pop(alternate, None)
        exp[key] = [sigma_text]
        self._config.rmc_sigma_factor = float(sigma)
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def _get_poly_back_flags(self) -> List[str]:
        """最初の実験データの多項式補正フラグを取得する。

        Returns:
            定数項、一次項、二次項、三次項の順の 4 要素。各要素は ``"0"`` または
            ``"1"`` で、不足する項は ``"0"``。
        """
        exp = self._first_exp()
        if not exp:
            return ["0", "0", "0", "0"]

        values = exp.get("POLY-BACK-FLAGS", ["0 0 0 0"])
        tokens = values[-1].split()
        normalized = []
        for token in tokens[:4]:
            normalized.append(self._bool_int(token))

        while len(normalized) < 4:
            normalized.append("0")

        return normalized

    def _set_poly_back_flag(
        self,
        position: int,
        value: bool,
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """最初の実験データの多項式補正フラグを 1 項だけ更新する。

        Args:
            position: 項の次数。定数項の 0 から三次項の 3 まで。
            value: 対象の項を有効にする場合は True。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新した場合は True。先頭の ``[ EXP ]`` が存在しないか空の場合は False。
        """
        exp = self._first_exp()
        if not exp:
            self._logger.error("[rmc_pot_dat_free] [ EXP ] セクションがありません")
            return False

        flags = self._get_poly_back_flags()
        flags[position] = self._bool_int(value)
        exp["POLY-BACK-FLAGS"] = [" ".join(flags)]

        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def get_amplitude_scaling(self) -> bool:
        """最初の実験曲線の振幅倍率をフィットするか ``RENORM`` から取得する。

        Returns:
            振幅倍率のフィットが有効なら True。無効または未設定なら False。
        """
        exp = self._first_exp()
        if not exp:
            return False
        values = exp.get("RENORM", ["0"])
        return self._bool_int(values[-1]) == "1"

    def set_amplitude_scaling(
        self,
        value: bool,
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """RMC_POT が最初の実験曲線に掛ける振幅倍率をフィットするか設定する。

        最初の ``[ EXP ]`` の ``RENORM`` を更新する。

        Args:
            value: 振幅倍率をフィットする場合は True。通常の F(Q) フィットでは
                False にすると倍率を 1 に固定する。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新した場合は True。先頭の ``[ EXP ]`` が存在しないか空の場合は False。
        """
        exp = self._first_exp()
        if not exp:
            self._logger.error("[rmc_pot_dat_free] [ EXP ] セクションがありません")
            return False
        exp["RENORM"] = [self._bool_int(value)]
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    get_renorm = get_amplitude_scaling
    set_renorm = set_amplitude_scaling

    def get_constant_background(self) -> bool:
        """最初の実験データの定数項補正フラグを取得する。

        Returns:
            補正が有効なら True。無効または未設定なら False。
        """
        return self._get_poly_back_flags()[0] == "1"

    def set_constant_background(
        self,
        value: bool,
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """最初の実験データの定数項補正フラグを設定する。

        `POLY-BACK-FLAGS` の第1値で、実験曲線に加える定数項のフィットを切り替える。

        Args:
            value: 対象の補正を有効にする場合は True。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新した場合は True。先頭の `[ EXP ]` が存在しないか空の場合は False。
        """
        return self._set_poly_back_flag(0, value, auto_write=auto_write)

    def get_linear_background(self) -> bool:
        """最初の実験データの一次項補正フラグを取得する。

        Returns:
            補正が有効なら True。無効または未設定なら False。
        """
        return self._get_poly_back_flags()[1] == "1"

    def set_linear_background(
        self,
        value: bool,
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """最初の実験データの一次項補正フラグを設定する。

        `POLY-BACK-FLAGS` の第2値で、実験曲線に加える一次項のフィットを切り替える。

        Args:
            value: 対象の補正を有効にする場合は True。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新した場合は True。先頭の `[ EXP ]` が存在しないか空の場合は False。
        """
        return self._set_poly_back_flag(1, value, auto_write=auto_write)

    def get_quadratic_background(self) -> bool:
        """最初の実験データの二次項補正フラグを取得する。

        Returns:
            補正が有効なら True。無効または未設定なら False。
        """
        return self._get_poly_back_flags()[2] == "1"

    def set_quadratic_background(
        self,
        value: bool,
        *,
        auto_write: Optional[bool] = None,
    ) -> bool:
        """最初の実験データの二次項補正フラグを設定する。

        `POLY-BACK-FLAGS` の第3値で、実験曲線に加える二次項のフィットを切り替える。

        Args:
            value: 対象の補正を有効にする場合は True。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新した場合は True。先頭の `[ EXP ]` が存在しないか空の場合は False。
        """
        return self._set_poly_back_flag(2, value, auto_write=auto_write)

    def get_angle_constraint_count(self) -> int:
        """``[ COS ]`` の結合角分布制約の件数を取得する。

        Returns:
            ``[ COS ]`` のセクション数。
        """
        return len(self._find_sections("COS"))

    def set_angle_constraint_count(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> bool:
        """固定形式互換の API で結合角分布制約の件数を扱う。

        Args:
            value: 0 は全 ``[ COS ]`` の削除。正の値は現在の件数との一致を確認する。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            削除した場合または正の件数が一致した場合は True。
            正の件数が一致しない場合は False。

        Raises:
            ValueError: 件数が負の場合。
        """
        requested = int(value)
        if requested < 0:
            raise ValueError("angle constraint count は0以上で指定してください")

        current = len(self._find_sections("COS"))
        if requested == 0:
            retained_sections = []
            for item in self._sections:
                if item[0] != "COS":
                    retained_sections.append(item)
            self._sections = retained_sections
            if self._resolve_auto_write(auto_write):
                self.write()
            return True

        if requested == current:
            return True

        self._logger.error(
            "[rmc_pot_dat_free] 正の角度制約数だけでは [ COS ] の内容を生成できません"
        )
        return False

    def get_coord_constraint_count(self) -> int:
        """``[ COORD ]`` の通常配位数制約の件数を取得する。

        Returns:
            ``[ COORD ]`` のセクション数。
        """
        return len(self._find_sections("COORD"))

    def set_coord_constraint_count(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> bool:
        """固定形式互換の API で通常配位数制約の件数を扱う。

        Args:
            value: 0 は全 ``[ COORD ]`` の削除。正の値は現在の件数との一致を確認する。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            削除した場合または正の件数が一致した場合は True。
            正の件数が一致しない場合は False。

        Raises:
            ValueError: 件数が負の場合。
        """
        requested = int(value)
        if requested < 0:
            raise ValueError("coordination constraint count は0以上で指定してください")

        current = len(self._find_sections("COORD"))
        if requested == 0:
            retained_sections = []
            for item in self._sections:
                if item[0] != "COORD":
                    retained_sections.append(item)
            self._sections = retained_sections
            if self._resolve_auto_write(auto_write):
                self.write()
            return True

        if requested == current:
            return True

        self._logger.error(
            "[rmc_pot_dat_free] 正の配位数制約数だけでは [ COORD ] の内容を生成できません"
        )
        return False

    def get_avg_coord_constraint_count(self) -> int:
        """``[ AVCOORD ]`` の平均配位数制約の件数を取得する。

        Returns:
            ``[ AVCOORD ]`` のセクション数。
        """
        return len(self._find_sections("AVCOORD"))

    def set_avg_coord_constraint_count(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> bool:
        """固定形式互換の API で平均配位数制約の件数を扱う。

        Args:
            value: 0 は全 ``[ AVCOORD ]`` の削除。正の値は現在の件数との一致を確認する。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            削除した場合または正の件数が一致した場合は True。
            正の件数が一致しない場合は False。

        Raises:
            ValueError: 件数が負の場合。
        """
        requested = int(value)
        if requested < 0:
            raise ValueError(
                "average coordination constraint count は0以上で指定してください"
            )

        current = len(self._find_sections("AVCOORD"))
        if requested == 0:
            retained_sections = []
            for item in self._sections:
                if item[0] != "AVCOORD":
                    retained_sections.append(item)
            self._sections = retained_sections
            if self._resolve_auto_write(auto_write):
                self.write()
            return True

        if requested == current:
            return True

        self._logger.error(
            "[rmc_pot_dat_free] 正の平均配位数制約数だけでは [ AVCOORD ] の内容を生成できません"
        )
        return False

    def get_potential_flag(self) -> int:
        """ポテンシャル設定の有無を取得する。

        Returns:
            ``[ NBPOT ]``、``[ BPOT ]``、``[ AENET ]``、``[ TABPOT ]`` のうち
            いずれかがあれば 1、なければ 0。
        """
        for section in ("NBPOT", "BPOT", "AENET", "TABPOT"):
            if self._find_sections(section):
                return 1
        return 0

    def set_potential_flag(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> bool:
        """固定形式互換の API でポテンシャルの有無を扱う。

        Args:
            value: 0 は ``[ NBPOT ]``、``[ BPOT ]``、``[ AENET ]``、``[ TABPOT ]``
                の削除。正の値は既存設定の有無を確認する。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            削除した場合、または正の値を指定したときに設定があれば True。
            正の値を指定したときに設定がなければ False。

        Raises:
            ValueError: フラグが負の場合。
        """
        requested = int(value)
        if requested < 0:
            raise ValueError("potential flag は0以上で指定してください")

        potential_sections = {"NBPOT", "BPOT", "AENET", "TABPOT"}
        if requested == 0:
            retained_sections = []
            for item in self._sections:
                if item[0] not in potential_sections:
                    retained_sections.append(item)
            self._sections = retained_sections
            if self._resolve_auto_write(auto_write):
                self.write()
            return True

        if self.get_potential_flag() != 0:
            return True

        self._logger.error(
            "[rmc_pot_dat_free] potential flagだけでは自由形式のpotential内容を生成できません"
        )
        return False

    def get_fnc_switch(self) -> int:
        """FNC またはトポロジーの設定を番号で取得する。

        モード 1 は初期配置が距離範囲を満たすことを要求する。2 は初期配置に
        合わせて範囲を調整し、3 は範囲外の距離が範囲に近づく移動を許す。
        1～3 は対応する ``.fnc`` を使い、4 は柔軟分子用の ``.top`` を使う。

        Returns:
            ``[ BPOT ]`` があれば 4。それ以外は ``FNC-TYPE`` に従い、
            ``NONE`` または未設定なら 0、``NORMAL`` は 1、``ADJUST`` は 2、
            ``MOVE_IN`` または ``MOVE-IN`` は 3。

        Raises:
            ValueError: 未対応の ``FNC-TYPE`` が設定されている場合。
        """
        if self._find_sections("BPOT"):
            return 4

        fnc_type = self._single_value(
            "GENERAL",
            "FNC-TYPE",
            "NONE",
        )
        tokens = fnc_type.split()
        if not tokens:
            return 0

        mode = self._FREE_TO_FNC.get(tokens[0].upper())
        if mode is None:
            raise ValueError("未対応の FNC-TYPE です: " f"{tokens[0]}")
        return mode

    def get_fnc_options(self) -> List[str]:
        """FNC またはトポロジーの追加オプションを取得する。

        Returns:
            トポロジーでは ``[ BPOT ]`` の ``COMP-OPTION`` の値の列。
            各キーの値を 1 要素として返す。例は ``["_FF_OPLS", "ORI_ANGLE"]``。
            それ以外では ``FNC-TYPE`` のモード名に続くトークンの列。
            追加オプションが未設定の場合は空リスト。

        Raises:
            ValueError: 未対応の ``FNC-TYPE`` が設定されている場合。
        """
        mode = self.get_fnc_switch()

        if mode == 4:
            sections = self._find_sections("BPOT", logical_singleton=True)
            return list(sections[0].get("COMP-OPTION", []))

        fnc_type = self._single_value(
            "GENERAL",
            "FNC-TYPE",
            "NONE",
        )
        tokens = fnc_type.split()
        return tokens[1:]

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
        options: List[str] = []
        for value in opt:
            option = str(value).strip()
            if option:
                options.append(option)
        return options

    def set_fnc_switch(
        self,
        value: Union[bool, int],
        *,
        opt: Optional[Union[str, Sequence[str]]] = None,
        keep_existing_opt: bool = True,
        auto_write: Optional[bool] = None,
    ) -> None:
        """FNC またはトポロジーの使用方法を設定する。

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
        """
        is_bool_input = isinstance(value, bool)
        mode = self._coerce_fnc_switch_value(value)

        options: List[str] = []
        if opt is not None:
            options = self._coerce_fnc_options(opt)
        else:
            if keep_existing_opt:
                if not is_bool_input:
                    options = self.get_fnc_options()

        if mode == 4:
            self._validate_aenet_compatibility(adding="BPOT")
            self._set_value(
                "GENERAL",
                "FNC-TYPE",
                "NONE",
            )

            bpot = self._ensure_section("BPOT")
            if options:
                for section in self._find_sections("BPOT"):
                    section.pop("COMP-OPTION", None)
                bpot["COMP-OPTION"] = list(options)

        else:
            if mode in {1, 2, 3}:
                if self._find_sections("BPOT"):
                    raise ValueError(
                        "自由形式では FNC 1～3 と [ BPOT ] topology mode "
                        "を同時に使用できません。"
                    )

            if mode == 0:
                retained_sections = []
                for name, values in self._sections:
                    if name != "BPOT":
                        retained_sections.append((name, values))
                self._sections = retained_sections

            free_mode = self._FNC_TO_FREE[mode]
            tokens = [free_mode]
            tokens.extend(options)
            self._set_value(
                "GENERAL",
                "FNC-TYPE",
                " ".join(tokens),
            )

        self.validate_mode_configuration(
            check_input_files=False,
        )

        if self._resolve_auto_write(auto_write):
            self.write()

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_lammps_potential(
        self,
        enabled: bool = True,
        *,
        force_field: Optional[Union[str, Path]] = None,
        sigma: Optional[float] = None,
        auto_write: Optional[bool] = None,
    ) -> None:
        """自由形式 DAT で LAMMPS ReaxFF を選ぶ。

        係数ファイルと重みを省略すると、既存の LAMMPS 設定を使う。
        相対パスは計算の作業ディレクトリが基準。セルは中性に限る。
        """
        if enabled:
            self._validate_reaxff_compatibility()
            if "PUREMD" in self._active_reaxff_backends():
                raise ValueError("LAMMPS と PuReMD は併用できません。")
            if force_field is None:
                force_field = self._get_reaxff_dat_value(
                    "LAMMPS-REAXFF-FILE",
                    "LAMMPS-FILE",
                )
            weight_value = sigma
            if weight_value is None:
                weight_value = self._get_reaxff_dat_value(
                    "LAMMPS-REAXFF-SIGMA", "LAMMPS-SIGMA", "0",
                )
            filename, weight = self._validate_reaxff_parameters(force_field, weight_value)
            self._set_reaxff_dat_value("LAMMPS-REAXFF-FILE", "LAMMPS-FILE", filename)
            self._set_reaxff_dat_value("LAMMPS-REAXFF-SIGMA", "LAMMPS-SIGMA", repr(weight))
        self._set_reaxff_dat_value("LAMMPS-REAXFF", "USE-LAMMPS", int(enabled))
        if self._resolve_auto_write(auto_write):
            self.write()

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_lammps_debug(
        self,
        enabled: bool = True,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """自由形式 DAT の LAMMPS 試行詳細を切り替える。"""
        self._set_reaxff_dat_value("LAMMPS-REAXFF-DEBUG", "LAMMPS-DEBUG", int(bool(enabled)))
        if self._resolve_auto_write(auto_write):
            self.write()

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
        """自由形式 DAT で LAMMPS の shik/wolf による評価を選ぶ。

        対応する RMC_POT 実行ファイルを ``config.yml`` の ``rmc_bin`` に
        指定する。係数ファイルには ``real`` 単位系のカットオフ、固定電荷と
        元素対別係数を記述する。相対パスの基準は計算の作業ディレクトリ。
        既存の TABULATED から切り替える場合は、その表を確認して
        ``replace_tabulated=True`` を指定する。表ファイルは残す。

        Args:
            enabled: True で使用し、False で選択を解除する。
            force_field: LAMMPS SHIK 係数ファイル。省略時は保存済みの値。
            sigma: エネルギーの重み。二乗は全系エネルギー [kcal/mol] と
                同じ単位。省略時は保存済みの値。
            replace_tabulated: 既存の外部二体表の参照を外して切り替えるか。
            auto_write: 更新直後に保存するか。None はインスタンスの設定。

        Raises:
            ValueError: 係数パスや重みが欠けているか不正、または設定が競合する。
        """
        if enabled:
            nb_type = self._single_value("NBPOT", "NB-TYPE").strip().upper()
            if nb_type == "TABULATED" and not replace_tabulated:
                raise ValueError(
                    "既存の外部二体表を確認し、切り替える場合は replace_tabulated=True を指定してください。"
                )
            if force_field is None:
                force_field = self._single_value("GENERAL", "LAMMPS-SHIK-FILE")
            if sigma is None:
                sigma = self._single_value("GENERAL", "LAMMPS-SHIK-SIGMA", "0")
            filename = str(force_field)
            if not filename or filename != filename.strip():
                raise ValueError("LAMMPS SHIK の係数ファイルのパスを指定してください。")
            for character in "![]\r\n\x00":
                if character in filename:
                        raise ValueError(
                    "LAMMPS SHIK の係数ファイル名に DAT の区切り文字は使えません。"
                )
            weight = float(sigma)
            squared_weight = weight * weight
            if weight <= 0 or squared_weight <= 0 or not isfinite(squared_weight):
                raise ValueError("LAMMPS SHIK の重みの二乗は有限の正数を指定してください。")

        # 切替先の検証と保存が済むまで、現在の設定を復元できるようにする。
        previous_sections = self._sections
        copied_sections = []
        for name, values in previous_sections:
            copied_sections.append((name, values.copy()))
        self._sections = copied_sections
        try:
            if enabled:
                if replace_tabulated:
                    self.clear_pair_potential(auto_write=False)
                self._validate_lammps_shik_compatibility()
                self._set_value("GENERAL", "LAMMPS-SHIK-FILE", filename)
                self._set_value("GENERAL", "LAMMPS-SHIK-SIGMA", repr(weight))
            self._set_value("GENERAL", "LAMMPS-SHIK", int(enabled))
            if self._resolve_auto_write(auto_write):
                self.write()
        except Exception:
            self._sections = previous_sections
            raise
        self._logger.info(f"[rmc_pot_dat_free] LAMMPS SHIK enabled={enabled}")

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_lammps_shik_debug(
        self,
        enabled: bool = True,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """自由形式 DAT の LAMMPS SHIK 試行詳細出力を切り替える。"""
        self._set_value("GENERAL", "LAMMPS-SHIK-DEBUG", int(bool(enabled)))
        if self._resolve_auto_write(auto_write):
            self.write()

    def _get_reaxff_dat_value(self, key: str, alias: str, default: str = "") -> str:
        for values in reversed(self._find_sections("GENERAL")):
            for name, entries in reversed(list(values.items())):
                if name in (key, alias) and entries:
                    return entries[-1]
        return default

    def _set_reaxff_dat_value(self, key: str, alias: str, value: Any) -> None:
        for values in self._find_sections("GENERAL"):
            values.pop(alias, None)
        self._set_value("GENERAL", key, value)

    @staticmethod
    def _validate_reaxff_parameters(force_field, sigma) -> Tuple[str, float]:
        filename = str(force_field)
        if not filename or filename != filename.strip():
            raise ValueError("ReaxFF 係数ファイルのパスを指定してください。")
        for character in "![]\r\n\x00":
            if character in filename:
                raise ValueError(
                    "ReaxFF 係数ファイル名に DAT の区切り文字は使えません。"
                )
        weight = float(sigma)
        squared_weight = weight * weight
        if weight <= 0 or squared_weight <= 0 or not isfinite(squared_weight):
            raise ValueError("ReaxFF の重みの二乗は有限の正数を指定してください。")
        return filename, weight

    def set_puremd_debug(
        self,
        enabled: bool = True,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """自由形式 DAT の PuReMD 試行ごとの詳細出力を切り替える。

        Args:
            enabled: True で詳細行を記録する。False で通常表示に戻す。
            auto_write: 設定後に保存するか。None はインスタンスの既定値。

        Notes:
            PUREMD-DEBUG 対応の PuReMD 実行ファイルで使用する。
            旧開発版の PUREMD-TRACE は DAT から取り除く。
        """
        self._remove("GENERAL", "PUREMD-TRACE")
        self._set_reaxff_dat_value("PUREMD-DEBUG", "PUREMD-REAXFF-DEBUG", int(bool(enabled)))
        if self._resolve_auto_write(auto_write):
            self.write()

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_puremd_qeq_failure(
        self,
        policy: str,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """PuReMD の QEq 未収束警告への対応を自由形式 DAT に設定する。

        Args:
            policy: CONTINUE は続行、RETRY は同一配置を一度再評価し、
                再度の警告で停止、STOP は最初の警告で停止する。
                大文字と小文字は区別しない。
            auto_write: 保存するか。None はインスタンスの既定値。

        Raises:
            ValueError: 対応する選択肢でない場合。
        """
        value = self._normalize_puremd_qeq_failure(policy)
        self._set_reaxff_dat_value("PUREMD-QEQ-FAILURE", "PUREMD-REAXFF-QEQ-FAILURE", value)
        if self._resolve_auto_write(auto_write):
            self.write()

    @staticmethod
    def _normalize_puremd_qeq_failure(policy: str) -> str:
        value = policy.strip().upper()
        if value not in ("CONTINUE", "RETRY", "STOP"):
            raise ValueError(
                "PUREMD-QEQ-FAILURE は CONTINUE、RETRY、STOP のいずれかを指定してください。"
            )
        return value

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_puremd_charge_model(
        self,
        model: str,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """自由形式 DAT に PuReMD の電荷モデルを設定する。

        Args:
            model: QEQ、EE、ACKS2 のいずれか。大文字と小文字は区別しない。
            auto_write: 設定後に保存するか。None はインスタンスの既定値。

        Raises:
            ValueError: 電荷モデルが選択肢にない場合。

        Notes:
            set_puremd_potential() と組み合わせ、電荷モデル選択対応の
            RMC_POT PuReMD 版で使用する。
        """
        value = model.strip().upper()
        if value not in ("QEQ", "EE", "ACKS2"):
            raise ValueError(
                "PUREMD-REAXFF-CHARGE-MODEL は QEQ、EE、ACKS2 から指定してください。"
            )
        self._set_value("GENERAL", "PUREMD-REAXFF-CHARGE-MODEL", value)
        self._logger.info(f"[rmc_pot_dat_free] set_puremd_charge_model = {value}")
        if self._resolve_auto_write(auto_write):
            self.write()

    def set_puremd_potential(
        self,
        enabled: bool = True,
        *,
        force_field: Optional[Union[str, Path]] = None,
        sigma: Optional[float] = None,
        total_charge: float = 0.0,
        auto_write: Optional[bool] = None,
    ) -> None:
        """自由形式 DAT で PuReMD による ReaxFF の評価を選択する。

        ``[ GENERAL ]`` に選択、係数ファイル、重み、総電荷を記録する。
        相対パスは RMC_POT を起動する作業ディレクトリを基準に読む。
        対応版は全座標を PuReMD の C API に渡して評価する。Python 側では
        DAT の設定だけを行う。``config.yml`` の ``rmc_bin`` に対応版を指定する。

        References:
            H. M. Aktulga, S. A. Pandit, A. C. T. van Duin, A. Y. Grama,
            “Reactive Molecular Dynamics: Numerical Methods and Algorithmic
            Techniques,” SIAM J. Sci. Comput. 34, C1–C23 (2012).
            DOI: 10.1137/100808599。ReaxFF と電荷平衡の数値実装の出典。
            ReaxFF のエネルギーと結合次数は van Duin et al. (2001)
            DOI: 10.1021/jp004368u の式 (1)–(5)、電荷平衡は Rappé and
            Goddard (1991) DOI: 10.1021/j100161a070 を参照。
            RMC_POT 対応版の RMC_POT.cpp が −ΔU/(2σ²) を適用し、最終受理時
            のみ基準エネルギーを更新する。ΔU は全系の kcal/mol。

        Args:
            enabled: True で PuReMD を使用。False で選択を解除。
            force_field: 外部 ReaxFF 係数ファイル。省略時は保存済み DAT の値。
            sigma: 正の重み。二乗は全系エネルギー [kcal/mol] と同じ単位。
                省略時は保存済み DAT の値。
            total_charge: セルの総電荷 [e]。現行の PuReMD 対応版では 0。
            auto_write: 設定後に保存するか。None はインスタンスの既定値。

        Raises:
            ValueError: 必須項目の不足、不正なパス・重み・電荷、または設定の競合。
        """
        if enabled:
            self._validate_reaxff_compatibility()
            if "LAMMPS" in self._active_reaxff_backends():
                raise ValueError("PuReMD と LAMMPS は併用できません。")
            if force_field is None:
                force_field = self._get_reaxff_dat_value(
                    "PUREMD-REAXFF-FILE",
                    "PUREMD-FILE",
                )
            if sigma is None:
                sigma = self._get_reaxff_dat_value(
                    "PUREMD-REAXFF-SIGMA",
                    "PUREMD-SIGMA",
                    "0",
                )
            filename, weight = self._validate_reaxff_parameters(force_field, sigma)
            if float(total_charge) != 0.0:
                raise ValueError("PUREMD-TOTAL-CHARGE は 0 を指定してください。")

            self._set_reaxff_dat_value("PUREMD-FILE", "PUREMD-REAXFF-FILE", filename)
            self._set_reaxff_dat_value("PUREMD-SIGMA", "PUREMD-REAXFF-SIGMA", repr(weight))
            self._set_reaxff_dat_value("PUREMD-TOTAL-CHARGE", "PUREMD-REAXFF-TOTAL-CHARGE", 0)

        self._set_reaxff_dat_value("USE-PUREMD", "PUREMD-REAXFF", int(enabled))
        if self._resolve_auto_write(auto_write):
            self.write()

    def _active_reaxff_backends(self) -> List[str]:
        active = []
        for backend in ("PUREMD", "LAMMPS"):
            value = self._get_reaxff_dat_value(
                f"{backend}-REAXFF",
                f"USE-{backend}",
                "0",
            )
            if value.split()[:1] == ["1"]:
                active.append(backend)
        return active

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def _is_lammps_shik_enabled(self) -> bool:
        return self._single_value("GENERAL", "LAMMPS-SHIK").split()[:1] == ["1"]

    def _validate_lammps_shik_compatibility(self) -> None:
        """LAMMPS SHIK と排他的な構成を保存前に検出する。"""
        if self._active_reaxff_backends():
            raise ValueError("LAMMPS SHIK と ReaxFF は併用できません。")
        for name in ("NBPOT", "BPOT", "AENET", "NOPER"):
            if self._find_sections(name):
                raise ValueError(f"LAMMPS SHIK と [{name}] は併用できません。")
        if self.get_swap_settings()[0] != 0:
            raise ValueError("LAMMPS SHIK を使う場合は swap を無効にしてください。")

    def _validate_reaxff_compatibility(self) -> None:
        """ReaxFF と併用できない入力を検出する。"""
        if self._is_lammps_shik_enabled():
            raise ValueError("ReaxFF と LAMMPS SHIK は併用できません。")
        for name in ("NBPOT", "BPOT", "AENET", "NOPER"):
            if self._find_sections(name):
                raise ValueError(f"ReaxFF と [{name}] は併用できません。")
        if self.get_swap_settings()[0] != 0:
            raise ValueError("ReaxFF を使う場合は swap を無効にしてください。")

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def validate_lammps_shik_input(self) -> None:
        """LAMMPS SHIK が有効なら作業ディレクトリから参照する係数を確認する。

        Raises:
            ValueError: 有効な LAMMPS SHIK の係数ファイル名が指定されていない。
            FileNotFoundError: 指定先に係数ファイルが存在しない。
        """
        if not self._is_lammps_shik_enabled():
            return
        filename = self._single_value("GENERAL", "LAMMPS-SHIK-FILE")
        if not filename:
            raise ValueError("LAMMPS-SHIK = 1 には LAMMPS-SHIK-FILE が必要です。")
        field_path = Path(filename)
        if not field_path.is_file():
            raise FileNotFoundError(
                f"LAMMPS SHIK の係数ファイルがありません: {field_path.absolute()}"
            )

    def validate_mode_configuration(
        self,
        *,
        check_input_files: bool = False,
    ) -> None:
        """FNC、トポロジー、AENET の設定を検証する。

        自由形式 DAT の検証メソッド。FNC 1～3 と ``[ BPOT ]`` の併用や
        AENET と競合するセクションを検査する。

        Args:
            check_input_files: True の場合、設定に応じて ``.fnc``、``.top``、
                LAMMPS SHIK の係数ファイルの存在も確認する。

        Raises:
            ValueError: 未対応の FNC モード、または併用できない設定がある場合。
            FileNotFoundError: ``check_input_files=True`` で必要な入力がない場合。
        """
        fnc_type = self._single_value(
            "GENERAL",
            "FNC-TYPE",
            "NONE",
        )
        fnc_tokens = fnc_type.split()

        fnc_mode = "NONE"
        if fnc_tokens:
            fnc_mode = fnc_tokens[0].upper()

        if fnc_mode not in self._FREE_TO_FNC:
            raise ValueError(
                "自由形式の FNC-TYPE は NONE、NORMAL、ADJUST、"
                "MOVE_IN のいずれかです。"
            )

        has_bpot = bool(self._find_sections("BPOT"))
        if has_bpot:
            if fnc_mode != "NONE":
                raise ValueError(
                    "[ BPOT ] topology mode と FNC-TYPE=NORMAL/ADJUST/"
                    "MOVE_IN は同時に使用できません。"
                )

        self._validate_aenet_compatibility()
        backends = self._active_reaxff_backends()
        if len(backends) > 1:
            raise ValueError("PuReMD と LAMMPS は併用できません。")
        if backends:
            self._validate_reaxff_compatibility()
        if self._is_lammps_shik_enabled():
            self._validate_lammps_shik_compatibility()

        if not check_input_files:
            return

        self.validate_lammps_shik_input()

        if fnc_mode != "NONE":
            fnc_path = Path(f"{self._cfg_name}.fnc")
            if not fnc_path.exists():
                raise FileNotFoundError(
                    f"FNC mode に必要なファイルがありません: {fnc_path}"
                )

        if has_bpot:
            top_path = Path(f"{self._cfg_name}.top")
            if not top_path.exists():
                raise FileNotFoundError(
                    "topology mode に必要なファイルがありません: " f"{top_path}"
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

        self._logger.info(f"[rmc_pot_dat_free] == set_fnc_distance_ranges({path})")

    def get_initial_bin_shift(self) -> int:
        """ヒストグラムの初期ビンシフト ``BIN-SHIFT`` を取得する。

        Returns:
            先頭から除外するビン数。小数部は切り捨て、未設定の場合は 0。
        """
        value = self._single_value("GENERAL", "BIN-SHIFT", "0")
        return int(float(value))

    def set_initial_bin_shift(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> None:
        """ヒストグラムの初期ビンシフト ``BIN-SHIFT`` を設定する。

        Args:
            value: ヒストグラムの先頭から除外するビン数を整数で指定する。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._set_value("GENERAL", "BIN-SHIFT", str(int(value)))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_xmax_used(self) -> float:
        """ヒストグラムの最大距離係数 ``XMAX-FACTOR`` を取得する。

        Returns:
            箱の半辺長を 1 とした換算単位での最大距離。未設定の場合は 1.0。
        """
        value = self._single_value("GENERAL", "XMAX-FACTOR", "1.0")
        return float(value)

    def set_xmax_used(self, value: float, *, auto_write: Optional[bool] = None) -> None:
        """ヒストグラムの最大距離係数 ``XMAX-FACTOR`` を設定する。

        Args:
            value: 箱の半辺長を 1 とした換算単位での最大距離。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._set_value("GENERAL", "XMAX-FACTOR", self._fmt_number(value))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_num_atoms_per_move(self) -> int:
        """1 回の試行で動かす原子数を取得する。

        Returns:
            ``[ CUSTMOVE ]`` の ``NMOVED-ATOMS``。未設定の場合は 1。
        """
        value = self._single_value("CUSTMOVE", "NMOVED-ATOMS", "1")
        return int(float(value))

    def set_num_atoms_per_move(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> bool:
        """1 回の試行で動かす原子数を設定する。

        ``[ CUSTMOVE ]`` が空または未設定で、移動原子数が 1 の場合は、
        Config だけに原子数を記録する。

        Args:
            value: 1 回に動かす原子数。1 以上を指定する。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新が完了した場合は True。

        Raises:
            ValueError: 原子数が 1 未満の場合。
        """
        moved_atoms = int(value)
        if moved_atoms < 1:
            raise ValueError("1回の move で動かす原子数は1以上である必要があります")

        self._config.rmc_num_atoms_per_move = moved_atoms
        sections = self._find_sections("CUSTMOVE")
        if any(sections) or moved_atoms != 1:
            self._set_value("CUSTMOVE", "NMOVED-ATOMS", moved_atoms)

        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def get_history_buffer_size(self) -> int:
        """履歴バッファの大きさ ``HST-BUFFSIZE`` を取得する。

        Returns:
            バッファに蓄える履歴の件数。未設定の場合は 0。
        """
        legacy = self._single_value("GENERAL", "HST_BUFFSIZE", "0")
        value = self._single_value("GENERAL", "HST-BUFFSIZE", legacy)
        return int(float(value))

    def set_history_buffer_size(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> None:
        """履歴バッファの大きさ ``HST-BUFFSIZE`` を設定する。

        Args:
            value: バッファに蓄える履歴の件数。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._remove("GENERAL", "HST_BUFFSIZE")
        self._set_value("GENERAL", "HST-BUFFSIZE", str(int(value)))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_display_update_interval(self) -> int:
        """履歴のバッファリング間隔 ``HST-STEP-FACTOR`` を取得する。

        Returns:
            ``SAVE-TIME`` に対する倍率。未設定の場合は 1。
        """
        value = self._single_value("GENERAL", "HST-STEP-FACTOR", "1")
        return int(float(value))

    def set_display_update_interval(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> None:
        """履歴のバッファリング間隔 ``HST-STEP-FACTOR`` を設定する。

        Args:
            value: 履歴をバッファに追加するまでのディスク保存回数。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._set_value("GENERAL", "HST-STEP-FACTOR", str(int(value)))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_custom_move_flag(self) -> int:
        """カスタム移動セクションの有無を取得する。

        Returns:
            ``[ CUSTMOVE ]`` があれば 1、なければ 0。
        """
        if self._find_sections("CUSTMOVE"):
            return 1
        return 0

    def set_custom_move_flag(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> bool:
        """カスタム移動を有効または無効にする。

        有効化時に ``[ CUSTMOVE ]`` がなければ、Config の移動原子数を使って
        作成する。Config でも原子数が未設定の場合は 1 を使う。

        Args:
            value: 0 で全 ``[ CUSTMOVE ]`` を削除し、1 で有効にする。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            設定が完了した場合は True。

        Raises:
            ValueError: フラグが 0 または 1 以外の場合。
        """
        enabled = int(value)
        if enabled not in {0, 1}:
            raise ValueError("custom move flag は0または1で指定してください")

        if enabled == 0:
            retained_sections = []
            for name, values in self._sections:
                if name != "CUSTMOVE":
                    retained_sections.append((name, values))
            self._sections = retained_sections
        elif not self._find_sections("CUSTMOVE"):
            moved_atoms = self._config.rmc_num_atoms_per_move
            if moved_atoms is None:
                moved_atoms = 1
            section = self._ensure_section("CUSTMOVE")
            section["NMOVED-ATOMS"] = [str(int(moved_atoms))]

        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def get_load_histogram_flag(self) -> int:
        """保存済みヒストグラムの読込フラグ ``RELOAD`` を取得する。

        Returns:
            DAT のフラグ値を整数で返す。未設定の場合は 0。
        """
        value = self._single_value("GENERAL", "RELOAD", "0")
        return int(float(value))

    def set_load_histogram_flag(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> None:
        """保存済みヒストグラムの読込フラグ ``RELOAD`` を設定する。

        Args:
            value: 保存済みヒストグラムの読込を指定する場合は 1、無効にする場合は 0。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._set_value("GENERAL", "RELOAD", str(int(value)))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_max_atoms_per_cell(self) -> int:
        """グリッドセル当たりの最大原子数を取得する。

        Returns:
            ``ATOMS-IN-GRIDCELL`` の値。未設定の場合は 5。
        """
        value = self._single_value("GENERAL", "ATOMS-IN-GRIDCELL", "5")
        return int(float(value))

    def set_max_atoms_per_cell(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> bool:
        """グリッドセル当たりの最大原子数を設定する。

        Args:
            value: ``ATOMS-IN-GRIDCELL`` に設定する 1 以上の原子数。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            更新が完了した場合は True。

        Raises:
            ValueError: 原子数が 1 未満の場合。
        """
        atoms = int(value)
        if atoms < 1:
            raise ValueError("grid cell内の最大原子数は1以上である必要があります")
        self._set_value("GENERAL", "ATOMS-IN-GRIDCELL", str(atoms))
        if self._resolve_auto_write(auto_write):
            self.write()
        return True

    def get_swap_settings(self) -> Tuple[float, int]:
        """原子タイプ交換の割合と有効フラグを取得する。

        Returns:
            ``(交換試行の割合, 有効フラグ)``。``[ SWAP ]`` が存在しないか
            空の場合は ``(0.0, 0)``、それ以外は ``(FRACT の値, 1)``。
        """
        if not any(self._find_sections("SWAP")):
            return 0.0, 0
        fraction = self._single_value("SWAP", "FRACT", "0")
        return float(fraction), 1

    def set_swap_settings(
        self,
        fraction: float,
        allow_flag: int,
        *,
        pairs: Optional[Sequence[Tuple[int, int]]] = None,
        auto_write: Optional[bool] = None,
    ) -> None:
        """全タイプ対または指定したタイプ対の交換試行を設定する。

        Args:
            fraction: 交換試行の割合。0 以上 1 以下で、0 は無効。
            allow_flag: 1 で有効、0 で全 ``[ SWAP ]`` を削除する。
            pairs: 交換を許す原子タイプ対。省略時は全タイプ対を使う。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 割合が範囲外、またはフラグが 0 または 1 以外の場合。
        """
        enabled = int(allow_flag)
        swap_fraction = float(fraction)
        if enabled not in {0, 1}:
            raise ValueError("swap allow flag は0または1で指定してください")
        if swap_fraction < 0.0 or swap_fraction > 1.0:
            raise ValueError("swap fraction は0以上1以下で指定してください")

        if enabled == 0 or swap_fraction == 0.0:
            retained_sections = []
            for name, values in self._sections:
                if name != "SWAP":
                    retained_sections.append((name, values))
            self._sections = retained_sections
        else:
            pair_text = "ALL"
            if pairs is not None:
                if not pairs:
                    raise ValueError("交換タイプ対を 1 件以上指定してください。")
                selected = []
                for first, second in pairs:
                    low, high = sorted((first, second))
                    if low < 1 or low == high:
                        raise ValueError("交換タイプ対には異なる正の型番号を指定してください。")
                    selected.append(f"{low}-{high}")
                pair_text = " ".join(dict.fromkeys(selected))
            self._set_value("SWAP", "FRACT", self._fmt_number(swap_fraction))
            self._set_value("SWAP", "PAIRS", pair_text)

        if self._resolve_auto_write(auto_write):
            self.write()

    def get_thread_count(self) -> int:
        """使用するスレッド数 ``THREADS`` を取得する。

        Returns:
            スレッド数。未設定の場合は 1。
        """
        value = self._single_value("GENERAL", "THREADS", "1")
        return int(float(value))

    def set_thread_count(
        self, value: int, *, auto_write: Optional[bool] = None
    ) -> None:
        """使用するスレッド数 ``THREADS`` を設定する。

        Args:
            value: RMC_POT が使用するスレッド数。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._set_value("GENERAL", "THREADS", str(int(value)))
        if self._resolve_auto_write(auto_write):
            self.write()

    def _resolve_auto_write(self, auto_write: Optional[bool]) -> bool:
        """自動書き込みの実行可否を決定する。

        Args:
            auto_write: メソッド呼び出し単位の自動書き込み指定。
                ``None`` の場合はインスタンスの ``auto_write`` 設定を使う。

        Returns:
            書き込みを実行する場合は ``True``、実行しない場合は ``False``。
        """
        if auto_write is None:
            return self._auto_write
        return auto_write

    @staticmethod
    def _normalize_sigma_mode(mode: str) -> str:
        """sigma 指定方式を正規化する。

        Args:
            mode: ``normal``、``master``、``scalable`` のいずれか。

        Returns:
            小文字へ正規化した sigma 指定方式。

        Raises:
            ValueError: 未対応の指定方式が与えられた場合。
        """
        normalized = str(mode).strip().lower()
        allowed = {
            "normal",
            "master",
            "scalable",
        }
        if normalized not in allowed:
            raise ValueError(
                "sigma_mode は 'normal'、'master'、'scalable' "
                "のいずれかで指定してください。"
            )
        return normalized

    @classmethod
    def _sigma_keyword(
        cls,
        base_keyword: str,
        sigma_mode: str,
    ) -> str:
        """sigma 指定方式に対応する自由形式キーワードを返す。

        Args:
            base_keyword: 通常 sigma 用の基本キーワード。
            sigma_mode: ``normal``、``master``、``scalable`` のいずれか。

        Returns:
            自由形式 ``*.dat`` へ書き込むキーワード。

        Raises:
            ValueError: sigma の指定方式が未対応の場合。
        """
        mode = cls._normalize_sigma_mode(sigma_mode)
        if mode == "master":
            return f"{base_keyword}-MASTER"
        if mode == "scalable":
            return f"{base_keyword}-SCALABLE"
        return base_keyword

    @staticmethod
    def _validate_positive_atom_type(
        atom_type: int,
        argument_name: str,
    ) -> int:
        """RMC 原子タイプ番号を検証する。

        Args:
            atom_type: 1 始まりの RMC 原子タイプ番号。
            argument_name: 例外メッセージへ表示する引数名。

        Returns:
            検証済みの整数値。

        Raises:
            ValueError: 原子タイプ番号が 1 未満の場合。
        """
        value = int(atom_type)
        if value < 1:
            raise ValueError(f"{argument_name} は 1 以上で指定してください。")
        return value

    @staticmethod
    def _validate_distance_range(
        minimum: Union[int, float],
        maximum: Union[int, float],
        argument_name: str,
    ) -> Tuple[float, float]:
        """距離範囲を検証する。

        Args:
            minimum: 距離範囲の下限。単位は Å。
            maximum: 距離範囲の上限。単位は Å。
            argument_name: 例外メッセージへ表示する範囲名。

        Returns:
            ``(minimum, maximum)`` の浮動小数点数タプル。

        Raises:
            ValueError: 下限が負、または上限が下限以下の場合。
        """
        minimum_value = float(minimum)
        maximum_value = float(maximum)

        if minimum_value < 0.0:
            raise ValueError(f"{argument_name} の下限は 0 以上で指定してください.")
        if maximum_value <= minimum_value:
            raise ValueError(f"{argument_name} の上限は下限より大きくしてください.")
        return minimum_value, maximum_value

    @staticmethod
    def _normalize_cos_distribution_type(distribution_type: str) -> str:
        """結合角の分布型を DAT 用に整える。

        Args:
            distribution_type: ``GAUSSIAN``、``UNIFORM``、``ABSENT``、または分布ファイル名。

        Returns:
            予約語は大文字にした値、ファイル名は前後の空白を除いた値。

        Raises:
            ValueError: 分布型が空の場合。
        """
        value = str(distribution_type).strip()
        if not value:
            raise ValueError("distribution_type は空文字列にできません。")

        upper = value.upper()
        if upper in {"GAUSSIAN", "UNIFORM", "ABSENT"}:
            return upper
        return value

    def get_angle_constraints(self) -> List[Dict[str, Any]]:
        """結合角分布制約 ``[ COS ]`` を取得する。

        Returns:
            セクション順の辞書のリスト。各辞書に中心タイプ ``central_type``、
            近接条件 ``neighbor1`` と ``neighbor2``、``distribution_type``、
            ``angle_degrees``、``distribution_width``、``dcosth``、``sigma``、
            ``sigma_mode`` を格納する。各近接条件は ``atom_type`` と距離範囲
            ``minimum``、``maximum`` [Å] の辞書。省略された角度、幅、ビン幅は None。

        Raises:
            ValueError: 必須キーがないか、キーの行数・値の個数・数値表記が不正な場合。
        """
        constraints: List[Dict[str, Any]] = []

        for section_index, section in enumerate(self._find_sections("COS")):
            central_values = section.get("CENT-TYPE", [])
            if not central_values:
                raise ValueError(
                    f"[COS] index={section_index}: CENT-TYPE は 1 行必要です。"
                )
            central_tokens = central_values[-1].split()
            if len(central_tokens) != 1:
                raise ValueError(
                    f"[COS] index={section_index}: CENT-TYPE は 1 値必要です。"
                )

            neighbor_values = section.get("NEIGH-TYPE_FROM_TO", [])
            if len(neighbor_values) != 2:
                raise ValueError(
                    f"[COS] index={section_index}: "
                    "NEIGH-TYPE_FROM_TO は neighbour1 / neighbour2 の 2 行必要です。"
                )

            neighbors: List[Dict[str, Any]] = []
            for value in neighbor_values:
                tokens = value.split()
                if len(tokens) != 3:
                    raise ValueError(
                        f"[COS] index={section_index}: "
                        "NEIGH-TYPE_FROM_TO は 3 値必要です。"
                    )
                neighbors.append(
                    {
                        "atom_type": int(tokens[0]),
                        "minimum": float(tokens[1]),
                        "maximum": float(tokens[2]),
                    }
                )

            distribution_values = section.get("DISTRIB-TYPE", [])
            distribution_type = "GAUSSIAN"
            if distribution_values:
                distribution_type = distribution_values[-1].strip()

            degree_values = section.get("DISTRIB-DEGREES", [])
            width_values = section.get("DISTRIB-WIDTH", [])
            dcosth_values = section.get("DCOSTH", [])

            sigma_entries: List[Tuple[str, str]] = []
            for key, mode in (
                ("SIGMA", "normal"),
                ("SIGMA-MASTER", "master"),
                ("SIGMA-SCALABLE", "scalable"),
            ):
                values = section.get(key, [])
                if values:
                    sigma_entries.append((mode, values[-1]))

            if len(sigma_entries) != 1:
                raise ValueError(
                    f"[COS] index={section_index}: "
                    "SIGMA / SIGMA-MASTER / SIGMA-SCALABLE のいずれか 1 行が必要です。"
                )

            sigma_mode, sigma_value = sigma_entries[0]
            sigma_tokens = sigma_value.split()
            if len(sigma_tokens) != 1:
                raise ValueError(
                    f"[COS] index={section_index}: sigma は 1 値必要です。"
                )

            item: Dict[str, Any] = {
                "central_type": int(central_tokens[0]),
                "neighbor1": neighbors[0],
                "neighbor2": neighbors[1],
                "distribution_type": distribution_type,
                "sigma": float(sigma_tokens[0]),
                "sigma_mode": sigma_mode,
            }

            if degree_values:
                if len(degree_values[-1].split()) != 1:
                    raise ValueError(
                        f"[COS] index={section_index}: DISTRIB-DEGREES は 1 値必要です。"
                    )
                item["angle_degrees"] = float(degree_values[-1].split()[0])
            else:
                item["angle_degrees"] = None

            if width_values:
                if len(width_values[-1].split()) != 1:
                    raise ValueError(
                        f"[COS] index={section_index}: DISTRIB-WIDTH は 1 値必要です。"
                    )
                item["distribution_width"] = float(width_values[-1].split()[0])
            else:
                item["distribution_width"] = None

            if dcosth_values:
                if len(dcosth_values[-1].split()) != 1:
                    raise ValueError(
                        f"[COS] index={section_index}: DCOSTH は 1 値必要です。"
                    )
                item["dcosth"] = float(dcosth_values[-1].split()[0])
            else:
                item["dcosth"] = None

            constraints.append(item)

        return constraints

    def set_angle_constraint(
        self,
        central_type: int,
        neighbor1: Tuple[int, Union[int, float], Union[int, float]],
        neighbor2: Tuple[int, Union[int, float], Union[int, float]],
        *,
        distribution_type: Optional[str] = "GAUSSIAN",
        angle_degrees: Optional[Union[int, float]] = None,
        distribution_width: Optional[Union[int, float]] = None,
        dcosth: Optional[Union[int, float]] = None,
        sigma: Union[int, float],
        sigma_mode: str = "normal",
        index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> int:
        """結合角分布制約 ``[ COS ]`` を設定する。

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
        """
        target_index = int(index)
        if target_index < 0:
            raise ValueError("index は 0 以上で指定してください。")

        central_value = self._validate_positive_atom_type(central_type, "central_type")

        def _validate_neighbor(
            value: Tuple[int, Union[int, float], Union[int, float]],
            name: str,
        ) -> Tuple[int, float, float]:
            if len(value) != 3:
                raise ValueError(
                    f"{name} は (atom_type, minimum, maximum) で指定してください。"
                )
            atom_type, minimum, maximum = value
            atom_value = self._validate_positive_atom_type(
                atom_type, f"{name}.atom_type"
            )
            rmin, rmax = self._validate_distance_range(minimum, maximum, name)
            return atom_value, rmin, rmax

        n1 = _validate_neighbor(neighbor1, "neighbor1")
        n2 = _validate_neighbor(neighbor2, "neighbor2")

        distrib_value = "GAUSSIAN"
        if distribution_type is not None:
            distrib_value = self._normalize_cos_distribution_type(distribution_type)
        predefined = distrib_value in {"GAUSSIAN", "UNIFORM", "ABSENT"}

        if predefined:
            if angle_degrees is None:
                raise ValueError(
                    "GAUSSIAN / UNIFORM / ABSENT では angle_degrees が必要です。"
                )
            if distribution_width is None:
                raise ValueError(
                    "GAUSSIAN / UNIFORM / ABSENT では distribution_width が必要です。"
                )
            angle_value = float(angle_degrees)
            if not 0.0 <= angle_value <= 180.0:
                raise ValueError("angle_degrees は 0～180 度で指定してください。")
            width_value = float(distribution_width)
            if width_value <= 0.0:
                raise ValueError(
                    "distribution_width は 0 より大きい値を指定してください。"
                )
        else:
            if angle_degrees is not None or distribution_width is not None:
                raise ValueError(
                    "分布ファイルを DISTRIB-TYPE に指定する場合、"
                    "angle_degrees / distribution_width は指定しません。"
                )
            angle_value = None
            width_value = None

        if dcosth is not None:
            dcosth_value = float(dcosth)
            if not 0.0 < dcosth_value <= 2.0:
                raise ValueError("dcosth は 0 より大きく 2 以下で指定してください。")
        else:
            dcosth_value = None

        sigma_value = float(sigma)
        if sigma_value <= 0.0:
            raise ValueError("sigma は 0 より大きい値を指定してください。")

        new_values: Dict[str, List[str]] = {
            "CENT-TYPE": [self._fmt_sequence([central_value])],
            "NEIGH-TYPE_FROM_TO": [
                self._fmt_sequence(list(n1)),
                self._fmt_sequence(list(n2)),
            ],
        }

        if distribution_type is not None:
            new_values["DISTRIB-TYPE"] = [distrib_value]

        if predefined:
            new_values["DISTRIB-DEGREES"] = [self._fmt_sequence([angle_value])]
            new_values["DISTRIB-WIDTH"] = [self._fmt_sequence([width_value])]

        if dcosth_value is not None:
            new_values["DCOSTH"] = [self._fmt_sequence([dcosth_value])]

        sigma_key = self._sigma_keyword("SIGMA", sigma_mode)
        new_values[sigma_key] = [self._fmt_sequence([sigma_value])]

        self._set_constraint_section("COS", target_index, new_values)

        self._logger.info(
            "[rmc_pot_dat_free] set_angle_constraint: "
            f"index={target_index}, central_type={central_value}, "
            f"neighbor1={n1}, neighbor2={n2}, "
            f"distribution_type={distrib_value}"
        )

        if self._resolve_auto_write(auto_write):
            self.write()

        return target_index

    def remove_angle_constraint(
        self,
        index: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """指定した結合角分布制約を削除する。

        Args:
            index: 削除する ``[ COS ]`` の 0 始まりの番号。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            IndexError: 指定番号のセクションが存在しない場合。
        """
        self._remove_section("COS", index)
        self._logger.info(f"[rmc_pot_dat_free] remove_angle_constraint: index={index}")
        if self._resolve_auto_write(auto_write):
            self.write()

    def clear_angle_constraints(
        self,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """すべての結合角分布制約 ``[ COS ]`` を削除する。

        Args:
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        retained_sections = []
        for name, values in self._sections:
            if name != "COS":
                retained_sections.append((name, values))
        self._sections = retained_sections
        self._logger.info("[rmc_pot_dat_free] clear_angle_constraints")
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_coord_constraints(self) -> List[Dict[str, Any]]:
        """通常配位数制約 ``[ COORD ]`` を取得する。

        Returns:
            セクション順の辞書のリスト。各辞書に ``central_type``、`neighbors`、
            ``subconstraints``、``write_cnc_detail`` を格納する。近接条件の各辞書は
            ``atom_type``、``minimum``、``maximum`` [Å] を持つ。各サブ制約は
            ``coordination_number``、``fraction``、``sigma``、``sigma_mode`` を持つ。

        Raises:
            ValueError: 必須キーがないか、キーの行数・値の個数・数値表記が不正な場合。
        """
        constraints: List[Dict[str, Any]] = []
        for section_index, section in enumerate(self._find_sections("COORD")):
            central_values = section.get("CENT-TYPE", [])
            if not central_values:
                raise ValueError(
                    f"[COORD] index={section_index}: CENT-TYPE は 1 行必要です。"
                )
            central_tokens = central_values[-1].split()
            if len(central_tokens) != 1:
                raise ValueError(
                    f"[COORD] index={section_index}: CENT-TYPE は 1 値必要です。"
                )

            neighbor_values = section.get("NEIGH-TYPE_FROM_TO", [])
            if not neighbor_values:
                raise ValueError(
                    f"[COORD] index={section_index}: NEIGH-TYPE_FROM_TO は 1 行以上必要です。"
                )
            neighbors: List[Dict[str, Any]] = []
            for value in neighbor_values:
                tokens = value.split()
                if len(tokens) != 3:
                    raise ValueError(
                        f"[COORD] index={section_index}: NEIGH-TYPE_FROM_TO は 3 値必要です。"
                    )
                neighbors.append(
                    {
                        "atom_type": int(tokens[0]),
                        "minimum": float(tokens[1]),
                        "maximum": float(tokens[2]),
                    }
                )

            subconstraints: List[Dict[str, Any]] = []
            sigma_keys = [
                ("COORDNUM_FRACT_SIGMA", "normal"),
                ("COORDNUM_FRACT_SIGMA-MASTER", "master"),
                ("COORDNUM_FRACT_SIGMA-SCALABLE", "scalable"),
            ]
            for sigma_key, sigma_mode in sigma_keys:
                for value in section.get(sigma_key, []):
                    tokens = value.split()
                    if len(tokens) != 3:
                        raise ValueError(
                            f"[COORD] index={section_index}: {sigma_key} は 3 値必要です。"
                        )
                    subconstraints.append(
                        {
                            "coordination_number": int(tokens[0]),
                            "fraction": float(tokens[1]),
                            "sigma": float(tokens[2]),
                            "sigma_mode": sigma_mode,
                        }
                    )
            if not subconstraints:
                raise ValueError(
                    f"[COORD] index={section_index}: COORDNUM_FRACT_SIGMA 系が必要です。"
                )

            detail_values = section.get("WRITE-CNC-DETAIL", [])
            write_detail = False
            if detail_values:
                if len(detail_values[-1].split()) != 1:
                    raise ValueError(
                        f"[COORD] index={section_index}: WRITE-CNC-DETAIL は 1 値必要です。"
                    )
                write_detail = bool(int(detail_values[-1].split()[0]))

            constraints.append(
                {
                    "central_type": int(central_tokens[0]),
                    "neighbors": neighbors,
                    "subconstraints": subconstraints,
                    "write_cnc_detail": write_detail,
                }
            )
        return constraints

    def add_coord_constraint(
        self,
        central_type: int,
        neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]],
        subconstraints: Sequence[Tuple[int, Union[int, float], Union[int, float]]],
        *,
        sigma_mode: str = "normal",
        write_cnc_detail: Optional[bool] = None,
        auto_write: Optional[bool] = None,
    ) -> int:
        """通常配位数制約 ``[ COORD ]`` を末尾に追加する。

        既存の制約は保持する。特定のセクションを更新する場合は
        ``set_coord_constraint(index=...)`` を使う。

        Args:
            central_type: 中心原子の 1 始まりの RMC タイプ番号。
            neighbors: 近接条件の列。各要素は ``(タイプ番号, 距離下限, 距離上限)`` [Å]。
            subconstraints: ``(目標配位数, 中心原子の目標割合, sigma)`` の列。
                配位数は 0 以上、割合は 0～1、sigma は正の値を指定する。
            sigma_mode: 全サブ制約に使う ``normal``、``master``、``scalable`` のいずれか。
            write_cnc_detail: 詳細出力の有効・無効。None なら項目を省略する。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            追加したセクションの 0 始まりの番号。

        Raises:
            ValueError: 番号、近接条件、目標配位数、割合、または重みが不正な場合。
        """
        index = self._section_count("COORD")
        return self.set_coord_constraint(
            central_type=central_type,
            neighbors=neighbors,
            subconstraints=subconstraints,
            index=index,
            sigma_mode=sigma_mode,
            write_cnc_detail=write_cnc_detail,
            auto_write=auto_write,
        )

    def set_coord_constraint(
        self,
        central_type: int,
        neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]],
        subconstraints: Sequence[Tuple[int, Union[int, float], Union[int, float]]],
        *,
        index: int = 0,
        sigma_mode: str = "normal",
        write_cnc_detail: Optional[bool] = None,
        auto_write: Optional[bool] = None,
    ) -> int:
        """通常配位数制約 ``[ COORD ]`` を設定する。

        指定番号のセクションを置き換える。新規追加には次の連続した番号を指定する。

        Args:
            central_type: 中心原子の 1 始まりの RMC タイプ番号。
            neighbors: 近接条件の列。各要素は ``(タイプ番号, 距離下限, 距離上限)`` [Å]。
            subconstraints: ``(目標配位数, 中心原子の目標割合, sigma)`` の列。
                配位数は 0 以上、割合は 0～1、sigma は正の値を指定する。
            index: 対象となる ``[ COORD ]`` の 0 始まりの番号。
            sigma_mode: 全サブ制約に使う ``normal``、``master``、``scalable`` のいずれか。
            write_cnc_detail: 詳細出力の有効・無効。None なら項目を省略する。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Returns:
            設定したセクションの 0 始まりの番号。

        Raises:
            ValueError: 番号、近接条件、目標配位数、割合、または重みが不正な場合。
        """
        target_index = int(index)
        if target_index < 0:
            raise ValueError("index は 0 以上で指定してください。")

        central_value = self._validate_positive_atom_type(
            central_type,
            "central_type",
        )
        if not neighbors:
            raise ValueError("neighbors は 1 件以上必要です。")
        if not subconstraints:
            raise ValueError("subconstraints は 1 件以上必要です。")

        validated_neighbors: List[Tuple[int, float, float]] = []
        for atom_type, minimum, maximum in neighbors:
            neighbor_type = self._validate_positive_atom_type(
                atom_type,
                "neighbor atom_type",
            )
            rmin, rmax = self._validate_distance_range(
                minimum,
                maximum,
                "neighbor_range",
            )
            validated_neighbors.append((neighbor_type, rmin, rmax))

        validated_subconstraints: List[Tuple[int, float, float]] = []
        for coordination_number, fraction, sigma in subconstraints:
            coordination_value = int(coordination_number)
            if coordination_value < 0:
                raise ValueError("coordination_number は 0 以上で指定してください。")
            fraction_value = float(fraction)
            if not 0.0 <= fraction_value <= 1.0:
                raise ValueError("fraction は 0 以上 1 以下で指定してください。")
            sigma_value = float(sigma)
            if sigma_value <= 0.0:
                raise ValueError("sigma は 0 より大きい値を指定してください。")
            validated_subconstraints.append(
                (coordination_value, fraction_value, sigma_value)
            )

        central_type_line = self._fmt_sequence([central_value])
        neigh_type_from_to_lines = []
        for atom_type_entry, rmin_entry, rmax_entry in validated_neighbors:
            neigh_type_from_to_lines.append(
                self._fmt_sequence([atom_type_entry, rmin_entry, rmax_entry])
            )
        new_values: Dict[str, List[str]] = {
            "CENT-TYPE": [central_type_line],
            "NEIGH-TYPE_FROM_TO": neigh_type_from_to_lines,
        }

        sigma_key = self._sigma_keyword(
            "COORDNUM_FRACT_SIGMA",
            sigma_mode,
        )
        selected_values = []
        for (
            coordination_number_entry,
            fraction_entry,
            sigma_entry,
        ) in validated_subconstraints:
            selected_values.append(
                self._fmt_sequence(
                    [coordination_number_entry, fraction_entry, sigma_entry]
                )
            )
        new_values[sigma_key] = selected_values

        if write_cnc_detail is not None:
            new_values["WRITE-CNC-DETAIL"] = [self._bool_int(write_cnc_detail)]

        self._set_constraint_section("COORD", target_index, new_values)

        self._logger.info(
            "[rmc_pot_dat_free] set_coord_constraint: "
            f"index={target_index}, central_type={central_value}, "
            f"neighbors={len(validated_neighbors)}, "
            f"subconstraints={len(validated_subconstraints)}"
        )

        if self._resolve_auto_write(auto_write):
            self.write()

        return target_index

    def add_average_coord_constraint(
        self,
        central_type: int,
        neighbors: Sequence[Tuple[int, float, float]],
        coordination_number: float,
        sigma: float,
        *,
        sigma_mode: str = "normal",
        auto_write: Optional[bool] = None,
    ) -> int:
        """中心タイプの平均配位数制約を追加する。距離範囲の単位は Å。"""
        central = self._validate_positive_atom_type(central_type, "central_type")
        if not neighbors:
            raise ValueError("neighbors は 1 件以上必要です。")
        if not isfinite(coordination_number) or coordination_number < 0:
            raise ValueError("平均配位数は 0 以上の有限値を指定してください。")
        if not isfinite(sigma) or sigma <= 0:
            raise ValueError("sigma は正の有限値を指定してください。")

        neighbor_records = []
        for atom_type, minimum, maximum in neighbors:
            neighbor = self._validate_positive_atom_type(atom_type, "neighbor atom_type")
            lower, upper = self._validate_distance_range(minimum, maximum, "neighbor_range")
            neighbor_records.append(self._fmt_sequence((neighbor, lower, upper)))

        index = self._section_count("AVCOORD")
        sigma_key = self._sigma_keyword("COORDNUM_SIGMA", sigma_mode)
        self._set_constraint_section(
            "AVCOORD",
            index,
            {
                "CENT-TYPE": [str(central)],
                "NEIGH-TYPE_FROM_TO": neighbor_records,
                sigma_key: [self._fmt_sequence((coordination_number, sigma))],
            },
        )
        if self._resolve_auto_write(auto_write):
            self.write()
        return index

    def remove_coord_constraint(
        self,
        index: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """指定した通常配位数制約を削除する。

        Args:
            index: 削除する ``[ COORD ]`` の 0 始まりの番号。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            IndexError: 指定番号のセクションが存在しない場合。
        """
        self._remove_section("COORD", index)
        self._logger.info(f"[rmc_pot_dat_free] remove_coord_constraint: index={index}")
        if self._resolve_auto_write(auto_write):
            self.write()

    def clear_coord_constraints(
        self,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """すべての通常配位数制約 ``[ COORD ]`` を削除する。

        Args:
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        retained_sections = []
        for name, values in self._sections:
            if name != "COORD":
                retained_sections.append((name, values))
        self._sections = retained_sections
        self._logger.info("[rmc_pot_dat_free] clear_coord_constraints")
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_qn_constraints(self) -> List[Dict[str, Any]]:
        """第二近接制約 ``[ SNC ]`` を取得する。

        Returns:
            セクション順の辞書のリスト。各辞書に ``central_type``、
            ``first_neighbor_type``、``first_neighbor_range`` [Å]、
            ``second_neighbors``、``coordination_number``、``fraction``、``sigma``、
            ``sigma_mode`` を格納する。第二近接条件は ``atom_type``、``minimum``、
            ``maximum`` [Å] を持つ辞書のリスト。

        Raises:
            ValueError: 必須キーがないか、キーの行数・値の個数・数値表記が不正な場合。
        """
        constraints: List[Dict[str, Any]] = []
        sections = self._find_sections("SNC")

        for section_index, section in enumerate(sections):
            central_values = section.get("CTYPE_FTYPE_FROM_TO", [])
            if not central_values:
                raise ValueError(
                    f"[SNC] index={section_index}: "
                    "CTYPE_FTYPE_FROM_TO は 1 行必要です。"
                )

            central_tokens = central_values[-1].split()
            if len(central_tokens) != 4:
                raise ValueError(
                    f"[SNC] index={section_index}: "
                    "CTYPE_FTYPE_FROM_TO は 4 値必要です。"
                )

            second_values = section.get("STYPE_FROM_TO", [])
            if not second_values:
                raise ValueError(
                    f"[SNC] index={section_index}: "
                    "STYPE_FROM_TO は 1 行以上必要です。"
                )

            second_neighbors: List[Dict[str, Any]] = []
            for second_value in second_values:
                second_tokens = second_value.split()
                if len(second_tokens) != 3:
                    raise ValueError(
                        f"[SNC] index={section_index}: "
                        "STYPE_FROM_TO は 3 値必要です。"
                    )
                second_neighbors.append(
                    {
                        "atom_type": int(second_tokens[0]),
                        "minimum": float(second_tokens[1]),
                        "maximum": float(second_tokens[2]),
                    }
                )

            sigma_key = ""
            sigma_mode = ""
            candidate_keys = [
                ("COORDNUM_FRACT_SIGMA", "normal"),
                ("COORDNUM_FRACT_SIGMA-MASTER", "master"),
                ("COORDNUM_FRACT_SIGMA-SCALABLE", "scalable"),
            ]
            for candidate_key, candidate_mode in candidate_keys:
                values = section.get(candidate_key, [])
                if values:
                    if sigma_key:
                        raise ValueError(
                            f"[SNC] index={section_index}: "
                            "sigma 指定は 1 種類だけ使用してください。"
                        )
                    sigma_key = candidate_key
                    sigma_mode = candidate_mode

            if not sigma_key:
                raise ValueError(
                    f"[SNC] index={section_index}: "
                    "COORDNUM_FRACT_SIGMA 系キーワードが必要です。"
                )

            sigma_tokens = section[sigma_key][-1].split()
            if len(sigma_tokens) != 3:
                raise ValueError(
                    f"[SNC] index={section_index}: " f"{sigma_key} は 3 値必要です。"
                )

            constraint = {
                "central_type": int(central_tokens[0]),
                "first_neighbor_type": int(central_tokens[1]),
                "first_neighbor_range": (
                    float(central_tokens[2]),
                    float(central_tokens[3]),
                ),
                "second_neighbors": second_neighbors,
                "coordination_number": int(sigma_tokens[0]),
                "fraction": float(sigma_tokens[1]),
                "sigma": float(sigma_tokens[2]),
                "sigma_mode": sigma_mode,
            }
            constraints.append(constraint)

        return constraints

    def remove_qn_constraint(
        self,
        index: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """指定した第二近接制約を削除する。

        Args:
            index: 削除する ``[ SNC ]`` の 0 始まりの番号。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            IndexError: 指定番号のセクションが存在しない場合。
        """
        self._remove_section("SNC", index)
        self._logger.info(f"[rmc_pot_dat_free] remove_qn_constraint: index={index}")
        if self._resolve_auto_write(auto_write):
            self.write()

    def add_qn_constraint(
        self,
        central_type: int,
        first_neighbor_type: int,
        first_neighbor_minimum: Union[int, float],
        first_neighbor_maximum: Union[int, float],
        second_neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]],
        coordination_number: int,
        fraction: Union[int, float],
        sigma: Union[int, float],
        *,
        sigma_mode: str = "normal",
        auto_write: Optional[bool] = None,
    ) -> int:
        """第二近接制約 ``[ SNC ]`` を末尾に追加する。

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
        """
        index = self._section_count("SNC")
        return self.set_qn_constraint(
            central_type=central_type,
            first_neighbor_type=first_neighbor_type,
            first_neighbor_minimum=first_neighbor_minimum,
            first_neighbor_maximum=first_neighbor_maximum,
            second_neighbors=second_neighbors,
            coordination_number=coordination_number,
            fraction=fraction,
            sigma=sigma,
            index=index,
            sigma_mode=sigma_mode,
            auto_write=auto_write,
        )

    def set_qn_constraint(
        self,
        central_type: int,
        first_neighbor_type: int,
        first_neighbor_minimum: Union[int, float],
        first_neighbor_maximum: Union[int, float],
        second_neighbors: Sequence[Tuple[int, Union[int, float], Union[int, float]]],
        coordination_number: int,
        fraction: Union[int, float],
        sigma: Union[int, float],
        *,
        index: int = 0,
        sigma_mode: str = "normal",
        auto_write: Optional[bool] = None,
    ) -> int:
        """第二近接制約 ``[ SNC ]`` を設定する。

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
        """
        target_index = int(index)
        if target_index < 0:
            raise ValueError("index は 0 以上で指定してください。")

        central_value = self._validate_positive_atom_type(
            central_type,
            "central_type",
        )
        first_value = self._validate_positive_atom_type(
            first_neighbor_type,
            "first_neighbor_type",
        )
        first_minimum, first_maximum = self._validate_distance_range(
            first_neighbor_minimum,
            first_neighbor_maximum,
            "first_neighbor_range",
        )

        if not second_neighbors:
            raise ValueError("second_neighbors は 1 件以上必要です。")

        validated_second_neighbors: List[Tuple[int, float, float]] = []
        for atom_type, minimum, maximum in second_neighbors:
            second_type = self._validate_positive_atom_type(
                atom_type,
                "second_neighbor atom_type",
            )
            second_minimum, second_maximum = self._validate_distance_range(
                minimum,
                maximum,
                "second_neighbor_range",
            )
            validated_second_neighbors.append(
                (second_type, second_minimum, second_maximum)
            )

        coordination_value = int(coordination_number)
        if coordination_value < 0:
            raise ValueError("coordination_number は 0 以上で指定してください。")

        fraction_value = float(fraction)
        if not 0.0 <= fraction_value <= 1.0:
            raise ValueError("fraction は 0 以上 1 以下で指定してください。")

        sigma_value = float(sigma)
        if sigma_value <= 0.0:
            raise ValueError("sigma は 0 より大きい値を指定してください。")

        sigma_key = self._sigma_keyword(
            "COORDNUM_FRACT_SIGMA",
            sigma_mode,
        )

        section: Dict[str, List[str]] = {}
        section["CTYPE_FTYPE_FROM_TO"] = [
            self._fmt_sequence(
                [
                    central_value,
                    first_value,
                    first_minimum,
                    first_maximum,
                ]
            )
        ]
        selected_values = []
        for atom_type_entry, minimum_entry, maximum_entry in validated_second_neighbors:
            selected_values.append(
                self._fmt_sequence([atom_type_entry, minimum_entry, maximum_entry])
            )
        section["STYPE_FROM_TO"] = selected_values
        section[sigma_key] = [
            self._fmt_sequence(
                [
                    coordination_value,
                    fraction_value,
                    sigma_value,
                ]
            )
        ]

        self._set_constraint_section("SNC", target_index, section)
        self._logger.info(
            "[rmc_pot_dat_free] set_qn_constraint: "
            f"index={target_index}, Q{coordination_value}"
        )

        if self._resolve_auto_write(auto_write):
            self.write()

        return target_index

    def clear_qn_constraints(
        self,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """すべての第二近接制約 ``[ SNC ]`` を削除する。

        Args:
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._remove_sections(
            "SNC",
            auto_write=auto_write,
        )

    def get_bvs_constraints(self) -> List[Dict[str, Any]]:
        """結合原子価和制約 ``[ BVS ]`` を取得する。

        Returns:
            セクション順の辞書のリスト。各辞書に ``central_type``、
            ``central_charge``、``neighbors``、``valence``、``sigma``、
            ``sigma_mode`` を格納する。各近接条件は ``atom_type``、``rmax``、
            ``r0``、``b`` [Å]、``charge`` を持つ。省略された任意項目は None。

        Raises:
            ValueError: 必須キーがないか、キーの行数・値の個数・数値表記が不正な場合。
        """
        constraints: List[Dict[str, Any]] = []
        for section_index, section in enumerate(self._find_sections("BVS")):
            central_values = section.get("CENT-TYPE_CHARGE", [])
            if not central_values:
                raise ValueError(
                    f"[BVS] index={section_index}: CENT-TYPE_CHARGE は 1 行必要です。"
                )
            central_tokens = central_values[-1].split()
            if len(central_tokens) not in (1, 2):
                raise ValueError(
                    f"[BVS] index={section_index}: CENT-TYPE_CHARGE は "
                    "central_type [charge] の形式です。"
                )

            neighbor_values = section.get("NEIGH-TYPE_RMAX_R0_B_CHARGE", [])
            if not neighbor_values:
                raise ValueError(
                    f"[BVS] index={section_index}: "
                    "NEIGH-TYPE_RMAX_R0_B_CHARGE は 1 行以上必要です。"
                )

            neighbors: List[Dict[str, Any]] = []
            for value in neighbor_values:
                tokens = value.split()
                if len(tokens) < 2 or len(tokens) > 5:
                    raise ValueError(
                        f"[BVS] index={section_index}: "
                        "NEIGH-TYPE_RMAX_R0_B_CHARGE は "
                        "type rmax [R0 [b [charge]]] の形式です。"
                    )
                item: Dict[str, Any] = {
                    "atom_type": int(tokens[0]),
                    "rmax": float(tokens[1]),
                    "r0": None,
                    "b": None,
                    "charge": None,
                }
                if len(tokens) >= 3:
                    item["r0"] = float(tokens[2])
                if len(tokens) >= 4:
                    item["b"] = float(tokens[3])
                if len(tokens) >= 5:
                    item["charge"] = int(tokens[4])
                neighbors.append(item)

            sigma_entries: List[Tuple[str, str]] = []
            for key, mode in (
                ("VALENCE_SIGMA", "normal"),
                ("VALENCE_SIGMA-MASTER", "master"),
                ("VALENCE_SIGMA-SCALABLE", "scalable"),
            ):
                values = section.get(key, [])
                if values:
                    sigma_entries.append((mode, values[-1]))

            if len(sigma_entries) != 1:
                raise ValueError(
                    f"[BVS] index={section_index}: VALENCE_SIGMA / "
                    "VALENCE_SIGMA-MASTER / VALENCE_SIGMA-SCALABLE の "
                    "いずれか 1 行が必要です。"
                )

            sigma_mode, sigma_value = sigma_entries[0]
            sigma_tokens = sigma_value.split()
            if len(sigma_tokens) != 2:
                raise ValueError(
                    f"[BVS] index={section_index}: VALENCE_SIGMA 系は "
                    "valence sigma の 2 値が必要です。"
                )

            central_type = int(central_tokens[0])
            if len(central_tokens) == 2:
                central_charge = int(central_tokens[1])
            else:
                central_charge = None
            constraints.append(
                {
                    "central_type": central_type,
                    "central_charge": central_charge,
                    "neighbors": neighbors,
                    "valence": float(sigma_tokens[0]),
                    "sigma": float(sigma_tokens[1]),
                    "sigma_mode": sigma_mode,
                }
            )

        return constraints

    def set_bvs_constraint(
        self,
        central_type: int,
        neighbors: Sequence[
            Tuple[
                int,
                Union[int, float],
                Optional[Union[int, float]],
                Optional[Union[int, float]],
                Optional[int],
            ]
        ],
        valence: Union[int, float],
        sigma: Union[int, float],
        *,
        central_charge: Optional[int] = None,
        sigma_mode: str = "normal",
        index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> int:
        """結合原子価和制約 ``[ BVS ]`` を設定する。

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
        """
        target_index = int(index)
        if target_index < 0:
            raise ValueError("index は 0 以上で指定してください。")

        if self.get_fnc_switch() != 0:
            raise ValueError(
                "BVS は atomic system 用です。FNC / BPOT (localized bonds) とは "
                "併用できません。"
            )

        central_value = self._validate_positive_atom_type(central_type, "central_type")
        if central_charge is not None:
            central_charge_value = int(central_charge)
        else:
            central_charge_value = None

        if not neighbors:
            raise ValueError("neighbors は 1 件以上必要です。")

        neighbor_lines: List[str] = []
        for entry in neighbors:
            if len(entry) != 5:
                raise ValueError(
                    "BVS neighbors は (atom_type, rmax, r0, b, charge) で指定してください。"
                )
            atom_type, rmax, r0, b_value, charge = entry
            atom_type_value = self._validate_positive_atom_type(
                atom_type, "BVS neighbor atom_type"
            )
            rmax_value = float(rmax)
            if rmax_value <= 0.0:
                raise ValueError("BVS neighbour rmax は 0 より大きくしてください。")

            use_default_r0 = r0 is None or float(r0) == -1.0
            use_default_b = b_value is None or float(b_value) == -1.0
            if use_default_r0:
                r0_value = -1.0
            else:
                r0_value = float(r0)
                if r0_value <= 0.0:
                    raise ValueError(
                        "BVS R0 は正値、None、または -1 を指定してください。"
                    )
            if use_default_b:
                b_numeric = -1.0
            else:
                b_numeric = float(b_value)
                if b_numeric <= 0.0:
                    raise ValueError(
                        "BVS b は正値、None、または -1 を指定してください。"
                    )

            if charge is not None:
                charge_value = int(charge)
            else:
                charge_value = None
            if use_default_r0 and (
                central_charge_value is None or charge_value is None
            ):
                raise ValueError(
                    "BVS の既定 R0 を使う場合は central_charge と "
                    "各 neighbour の charge が必要です。"
                )

            values: List[Union[int, float]] = [
                atom_type_value,
                rmax_value,
                r0_value,
                b_numeric,
            ]
            if charge_value is not None:
                values.append(charge_value)
            neighbor_lines.append(self._fmt_sequence(values))

        valence_value = float(valence)
        if valence_value < 0.0:
            raise ValueError("valence は 0 以上で指定してください。")
        sigma_value = float(sigma)
        if sigma_value <= 0.0:
            raise ValueError("sigma は 0 より大きい値を指定してください。")

        central_line: List[Union[int, float]] = [central_value]
        if central_charge_value is not None:
            central_line.append(central_charge_value)

        sigma_key = self._sigma_keyword("VALENCE_SIGMA", sigma_mode)
        section = {
            "CENT-TYPE_CHARGE": [self._fmt_sequence(central_line)],
            "NEIGH-TYPE_RMAX_R0_B_CHARGE": neighbor_lines,
            sigma_key: [self._fmt_sequence([valence_value, sigma_value])],
        }
        self._set_constraint_section("BVS", target_index, section)

        self._logger.info(
            "[rmc_pot_dat_free] set_bvs_constraint: "
            f"index={target_index}, central_type={central_value}, "
            f"neighbors={len(neighbor_lines)}"
        )
        if self._resolve_auto_write(auto_write):
            self.write()
        return target_index

    def remove_bvs_constraint(
        self,
        index: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """指定した結合原子価和制約を削除する。

        Args:
            index: 削除する ``[ BVS ]`` の 0 始まりの番号。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            IndexError: 指定番号のセクションが存在しない場合。
        """
        self._remove_section("BVS", index)
        if self._resolve_auto_write(auto_write):
            self.write()

    def clear_bvs_constraints(
        self,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """すべての結合原子価和制約 ``[ BVS ]`` を削除する。

        Args:
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._remove_sections("BVS", auto_write=auto_write)

    def get_pair_potential_settings(self) -> Optional[Dict[str, Any]]:
        """表形式の非結合二体ポテンシャルの参照設定を取得する。

        Returns:
            設定辞書。``type``、``cutoff``、``temperature``、``partials`` を格納する。
            各部分対には番号 ``partial_index``、ファイル名 ``filename``、数値の
            ``sigma``、元の ``sigma_token``、``sigma_prefix``、``sigma_mode`` が入る。
            TABULATED の ``[ NBPOT ]`` がなければ None。

        Raises:
            ValueError: 表の参照設定が欠落または不正な場合。
        """
        sections = self._find_sections("NBPOT", logical_singleton=True)
        if not sections:
            return None
        section = sections[0]
        nb_type = section.get("NB-TYPE", ["LJ"])[-1].strip().upper()
        if nb_type != "TABULATED":
            return None

        entries: List[Dict[str, Any]] = []
        for key, mode in (
            ("IND_SIGMA_FILE", "normal"),
            ("IND_SIGMA-MASTER_FILE", "master"),
            ("IND_SIGMA-SCALABLE_FILE", "scalable"),
        ):
            for value in section.get(key, []):
                tokens = value.split()
                if len(tokens) != 3:
                    raise ValueError(
                        f"[NBPOT] {key} は partial_index sigma filename の 3 値が必要です。"
                    )
                sigma_token = tokens[1]
                numeric_token = sigma_token.lower()
                prefix = ""
                for candidate in ("ms", "m", "s"):
                    if numeric_token.startswith(candidate):
                        prefix = candidate
                        numeric_token = numeric_token[len(candidate) :]
                        break
                try:
                    sigma_numeric = float(numeric_token)
                except ValueError as exc:
                    raise ValueError(
                        f"[NBPOT] {key}: sigma token を解釈できません: {sigma_token!r}"
                    ) from exc
                entries.append(
                    {
                        "partial_index": int(tokens[0]),
                        "sigma": sigma_numeric,
                        "sigma_token": sigma_token,
                        "sigma_prefix": prefix,
                        "filename": tokens[2],
                        "sigma_mode": mode,
                    }
                )
        if not entries:
            raise ValueError(
                "[NBPOT] TABULATED には IND_SIGMA_FILE 系が 1 行以上必要です。"
            )

        cutoff = None
        if section.get("CUTOFF-TAB"):
            cutoff = float(section["CUTOFF-TAB"][-1].split()[0])
        temperature = 298.0
        if section.get("TEMPERATURE"):
            temperature = float(section["TEMPERATURE"][-1].split()[0])

        return {
            "type": "TABULATED",
            "cutoff": cutoff,
            "temperature": temperature,
            "partials": entries,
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
        """CFG の原子数から SHIK の二体表を作り、自由形式 DAT に登録する。

        既存 DAT の TABULATED を SHIK の表参照に置き換え、LAMMPS SHIK の
        キーを取り除く。LJ を使用している場合はエラーにする。
        原子対の番号には DAT の元素順を使う。未設定なら Config の元素順を使う。

        Args:
            atom_counts: CFG の Na、Si、Al、O の元素別原子数。
            sigma: 全ペア共通の重み。二乗は出力表のエネルギーと同じ単位。
            energy_scale: eV で計算した表のエネルギーに掛ける倍率。
            auto_write: DAT を即時保存するか。表ファイルはその場で書き出す。
        """
        shik = ShikPotential(atom_counts)
        self._check_tabulated_pair_potential()
        previous_sections = self._sections
        copied_sections = []
        for name, values in previous_sections:
            copied_sections.append((name, values.copy()))
        self._sections = copied_sections
        try:
            # 表形式を読む実行ファイル向けに LAMMPS SHIK の設定を解除する。
            for general in self._find_sections("GENERAL"):
                for key in (
                    "LAMMPS-SHIK",
                    "LAMMPS-SHIK-FILE",
                    "LAMMPS-SHIK-SIGMA",
                    "LAMMPS-SHIK-DEBUG",
                ):
                    general.pop(key, None)
            self.validate_mode_configuration()
            self._set_pair_potential(
                tables=shik.make_potential(),
                cutoff=shik.cutoff,
                sigma=sigma,
                energy_scale=energy_scale,
                auto_write=auto_write,
                prefer_existing=False,
            )
        except Exception:
            self._sections = previous_sections
            raise

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_pair_potential(
        self,
        partials: Optional[Sequence[Tuple[int, str, Union[int, float, str], str]]] = None,
        *,
        tables: Optional[Mapping[Tuple[str, str], Sequence[Tuple[float, float]]]] = None,
        sigma: Optional[float] = None,
        energy_scale: Optional[float] = None,
        cutoff: Optional[Union[int, float]] = None,
        temperature: Union[int, float] = 298.0,
        auto_write: Optional[bool] = None,
    ) -> None:
        """表形式の非結合二体ポテンシャルを ``[ NBPOT ]`` に設定する。

        元素対と距離に依存する任意の外部表を編集する。RMC_POT の設定は
        ``FNC-TYPE = NONE``
        とし、``[ BPOT ]`` や ``[ AENET ]`` との併用はできない。

        Args:
            partials: ``(partial_index, filename, sigma, sigma_mode)`` の列。
                ``partial_index`` は RMC_POT の 1 始まりの部分対番号。
                ``sigma_mode`` は ``normal``、``master``、``scalable`` のいずれか。
                ``sigma`` は数値、または接頭辞 ``m``、``s``、``ms`` を付けた
                文字列（例 ``"ms0.5"``）で指定できる。接頭辞を省略すると
                新規登録時に ``sigma_mode`` に応じて補う。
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
        """
        self._set_pair_potential(
            partials,
            tables=tables,
            sigma=sigma,
            energy_scale=energy_scale,
            cutoff=cutoff,
            temperature=temperature,
            auto_write=auto_write,
            prefer_existing=self._prefer_existing_pair_potential,
        )

    def _set_pair_potential(
        self,
        partials: Optional[Sequence[Tuple[int, str, Union[int, float, str], str]]] = None,
        *,
        tables: Optional[Mapping[Tuple[str, str], Sequence[Tuple[float, float]]]] = None,
        sigma: Optional[float] = None,
        energy_scale: Optional[float] = None,
        cutoff: Optional[Union[int, float]] = None,
        temperature: Union[int, float] = 298.0,
        auto_write: Optional[bool] = None,
        prefer_existing: bool,
    ) -> None:
        self._validate_aenet_compatibility(adding="NBPOT")
        if self._active_reaxff_backends():
            raise ValueError("ReaxFF と TABULATED は併用できません。")
        if self._is_lammps_shik_enabled():
            raise ValueError("LAMMPS SHIK と TABULATED は併用できません。")
        if self.get_fnc_switch() != 0:
            raise ValueError(
                "tabulated pair potential は FNC / BPOT と併用しないでください。"
            )
        existing = None
        saved = {}
        if prefer_existing:
            existing = self.get_pair_potential_settings()
            if existing is None:
                raise ValueError("継続計算に必要な [ NBPOT ] TABULATED がありません。")
            for entry in existing["partials"]:
                path = Path(entry["filename"])
                if not path.is_file() or path.stat().st_size == 0:
                    raise FileNotFoundError(f"継続計算に必要な表がありません: {path}")
                saved[entry["partial_index"]] = (
                    entry["sigma_mode"], entry["sigma_prefix"], entry["sigma"], path,
                )

        files = []
        configured_elements = None
        if tables is not None:
            if partials is not None:
                raise ValueError("partials と tables はどちらか一方を指定してください。")
            elements = self._single_value("GENERAL", "CHEMICAL-SYMBOLS").split()
            if not elements and existing is None:
                order = self._config.element_info
                if isinstance(order, Sequence) and not isinstance(order, str):
                    configured_elements = []
                    for symbol in order:
                        configured_elements.append(str(symbol).strip())
                    elements = configured_elements
            if not elements or "" in elements or len(set(elements)) != len(elements):
                raise ValueError(
                    "CHEMICAL-SYMBOLS または Config.element_info に"
                    "重複のない CFG の元素順を指定してください。"
                )
            partials, files = RmcPotTabulatedTable.prepare(
                self._cfg_name,
                tables,
                sigma,
                energy_scale,
                elements,
            )
        elif sigma is not None or energy_scale is not None:
            raise ValueError("sigma と energy_scale は tables に対して指定してください。")
        if not partials:
            raise ValueError("部分ポテンシャルは 1 件以上必要です。")

        cutoff_value: Optional[float] = None
        if cutoff is not None:
            cutoff_value = float(cutoff)
            if not isfinite(cutoff_value) or cutoff_value <= 0.0:
                raise ValueError("cutoff は有限の正数を指定してください。")
        temperature_value = float(temperature)
        if not isfinite(temperature_value) or temperature_value <= 0.0:
            raise ValueError("temperature は有限の正数を指定してください。")

        section: Dict[str, List[str]] = {"NB-TYPE": ["TABULATED"]}
        if cutoff_value is not None:
            section["CUTOFF-TAB"] = [self._fmt_number(cutoff_value)]
        section["TEMPERATURE"] = [self._fmt_number(temperature_value)]

        requested = {}
        for entry in partials:
            if len(entry) != 4:
                raise ValueError(
                    "partials は (partial_index, filename, sigma, sigma_mode) で指定してください。"
                )
            partial_index, filename, sigma, sigma_mode = entry
            partial_value = int(partial_index)
            if partial_value < 1:
                raise ValueError("partial_index は 1 以上で指定してください。")
            if partial_value in requested:
                raise ValueError(f"partial_index は重複指定できません: {partial_value}")

            filename_value = str(filename).strip()
            if not filename_value:
                raise ValueError("pair potential filename は空にできません。")
            for char in filename_value:
                if char.isspace() or char in "![]\x00":
                    raise ValueError(
                        "表ファイル名に空白や DAT の区切り文字は使えません。"
                    )
            mode = self._normalize_sigma_mode(sigma_mode)
            key = {
                "normal": "IND_SIGMA_FILE",
                "master": "IND_SIGMA-MASTER_FILE",
                "scalable": "IND_SIGMA-SCALABLE_FILE",
            }[mode]

            sigma_prefix = ""
            if isinstance(sigma, str):
                sigma_token = sigma.strip()
                if not sigma_token:
                    raise ValueError("sigma は空文字列にできません。")
                numeric_token = sigma_token.lower()
                for candidate in ("ms", "m", "s"):
                    if numeric_token.startswith(candidate):
                        sigma_prefix = candidate
                        numeric_token = numeric_token[len(candidate) :]
                        break
                try:
                    sigma_numeric = float(numeric_token)
                except ValueError as exc:
                    raise ValueError(
                        f"potential sigma を解釈できません: {sigma!r}"
                    ) from exc
            else:
                sigma_numeric = float(sigma)
                sigma_token = self._fmt_number(sigma_numeric)
                sigma_numeric = float(sigma_token)
            if not isfinite(sigma_numeric) or sigma_numeric <= 0.0:
                raise ValueError("sigma は有限の正数を指定してください。")

            # 本体はキー名だけでなく、数値の m または s 接頭辞で重みの方式を決める。
            saved_entry = saved.get(partial_value)
            if not sigma_prefix and (saved_entry is None or saved_entry[1]):
                sigma_prefix = {"normal": "", "master": "m", "scalable": "s"}[mode]
                if sigma_prefix:
                    sigma_token = f"{sigma_prefix}{sigma_token.lstrip('+')}"

            requested[partial_value] = (
                mode, sigma_prefix, sigma_numeric, Path(filename_value),
            )
            section.setdefault(key, []).append(
                f"{partial_value} {sigma_token} {filename_value}"
            )

        if existing is not None:
            if (
                len(saved) != len(existing["partials"])
                or existing["cutoff"] != cutoff_value
                or existing["temperature"] != temperature_value
                or saved != requested
            ):
                raise ValueError("継続計算の [ NBPOT ] 設定と指定された表が一致しません。")
            return

        previous_sections = self._sections
        copied_sections = []
        for name, values in self._sections:
            if name != "NBPOT":
                copied_sections.append((name, values.copy()))
        self._sections = copied_sections
        self._sections.append(("NBPOT", section))

        try:
            if configured_elements is not None:
                self._set_value(
                    "GENERAL",
                    "CHEMICAL-SYMBOLS",
                    " ".join(configured_elements),
                )
            for path, points in files:
                self.write_pair_potential_file(path, points)
            if self._resolve_auto_write(auto_write):
                self.write()
        except Exception:
            self._sections = previous_sections
            raise
        self._logger.info(
            "[rmc_pot_dat_free] set_pair_potential: "
            f"partials={len(partials)}, cutoff={cutoff_value}"
        )

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def clear_pair_potential(
        self,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """表形式の非結合二体ポテンシャル設定を削除する。

        ``[ NBPOT ]`` がなければ何も変更しない。参照先の表ファイルは残す。

        Args:
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: ``[ NBPOT ]`` が TABULATED 形式でない場合。
        """
        sections = self._find_sections("NBPOT")
        if not sections:
            return
        self._check_tabulated_pair_potential()
        retained_sections = []
        for name, values in self._sections:
            if name != "NBPOT":
                retained_sections.append((name, values))
        self._sections = retained_sections
        if self._resolve_auto_write(auto_write):
            self.write()

    def _check_tabulated_pair_potential(self) -> None:
        nb_type = self._single_value("NBPOT", "NB-TYPE", "LJ").strip().upper()
        if self._find_sections("NBPOT") and nb_type != "TABULATED":
            raise ValueError(
                "現在の [NBPOT] は TABULATED ではありません。LJ 設定は削除しません。"
            )

    @classmethod
    def write_pair_potential_file(
        cls,
        filename: Union[str, Path],
        points: Sequence[Tuple[Union[int, float], Union[int, float]]],
        *,
        comment: str = "",
    ) -> None:
        """距離とエネルギーの表を RMC_POT の形式で保存する。

        1 行目に点数、2 行目にコメント、3 行目以降に距離とエネルギーを
        書き出す。エネルギーの単位換算は行わない。

        Args:
            filename: 出力先のファイルパス。
            points: ``(距離 [Å], エネルギー)`` の列。昇順かつ等間隔の距離で 2 点以上。
            comment: 表の 2 行目に書き出すコメント。

        Raises:
            ValueError: 点数が不足しているか、距離が昇順かつ等間隔でない場合。
        """
        RmcPotTabulatedTable.write(
            filename,
            points,
            format_number=cls._fmt_number,
            comment=comment,
        )

    # ------------------------------------------------------------------
    # RMC_POT tag 名に合わせた高水準 alias
    # 実体は既存 API へ委譲し、処理を重複させない。
    # ------------------------------------------------------------------
    def get_cos_constraints(self) -> List[Dict[str, Any]]:
        """結合角分布制約を取得する。

        戻り値と例外は ``get_angle_constraints()`` と同じ。
        """
        return self.get_angle_constraints()

    def set_cos_constraint(self, *args: Any, **kwargs: Any) -> int:
        """結合角分布制約を設定する。

        Args:
            *args: ``set_angle_constraint()`` に渡す位置引数。
            **kwargs: ``set_angle_constraint()`` に渡すキーワード引数。

        Returns:
            設定したセクションの 0 始まりの番号。

        Raises:
            ValueError: 番号、近接条件、分布の指定、または重みが不正な場合。
        """
        return self.set_angle_constraint(*args, **kwargs)

    def get_snc_constraints(self) -> List[Dict[str, Any]]:
        """第二近接制約を取得する。

        戻り値と例外は ``get_qn_constraints()`` と同じ。
        """
        return self.get_qn_constraints()

    def set_snc_constraint(self, *args: Any, **kwargs: Any) -> int:
        """第二近接制約を設定する。

        Args:
            *args: ``set_qn_constraint()`` に渡す位置引数。
            **kwargs: ``set_qn_constraint()`` に渡すキーワード引数。

        Returns:
            設定したセクションの 0 始まりの番号。

        Raises:
            ValueError: 番号、近接条件、目標配位数、割合、または重みが不正な場合。
        """
        return self.set_qn_constraint(*args, **kwargs)

    def get_lj_potential(self) -> Optional[Dict[str, Any]]:
        """Lennard-Jones 非結合ポテンシャルの設定を取得する。

        Returns:
            ``[ NBPOT ]`` の各キーを文字列のリストに対応付けた辞書。
            対象のセクションがないか、``NB-TYPE`` が LJ 以外の場合は None。
        """
        sections = self._find_sections("NBPOT", logical_singleton=True)
        if not sections:
            return None
        section = sections[0]
        nb_type = section.get("NB-TYPE", ["LJ"])[-1].strip().upper()
        if nb_type != "LJ":
            return None
        result: Dict[str, Any] = {}
        for key, values in section.items():
            result[key] = list(values)
        return result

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
    ) -> None:
        """Lennard-Jones および Coulomb の非結合項を設定する。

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
            use_coulomb: False で Coulomb 項の重みを省略する。
            write_defaults: False で本体の既定値と同じ任意項目を省略する。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 混合則が未対応、重みの指定が競合、力場タイプ数が 1 未満、
                または LJ パラメーターの個数が力場タイプ数と異なる場合。
        """
        mixing_keys = {"arithmetic": "LJ-SIG-AMEAN", "geometric": "LJ-SIG-GMEAN"}
        if not use_coulomb and (coul_sigma is not None or overall_sigma is not None):
            raise ValueError("Coulomb 項を省略する場合は個別または共通の重みを指定できません。")
        if sigma_mixing not in mixing_keys:
            raise ValueError("sigma_mixing は arithmetic または geometric を指定してください。")
        if overall_sigma is not None:
            if coul_sigma is not None or vdw_sigma != 1.0:
                raise ValueError("overall_sigma と vdW/Coulomb の個別重みは併用できません。")
        if int(ngr_types) < 1:
            raise ValueError("ngr_types は1以上で指定してください。")
        sigma_values = list(lj_sigma)
        epsilon_values = list(lj_epsilon)
        if len(sigma_values) != int(ngr_types):
            raise ValueError("lj_sigma の要素数は ngr_types と一致させてください。")
        if len(epsilon_values) != int(ngr_types):
            raise ValueError("lj_epsilon の要素数は ngr_types と一致させてください。")
        coul_cutoff_value = cutoff_vdw
        if cutoff_coul is not None:
            coul_cutoff_value = cutoff_coul
        coul_sigma_value: Union[int, float, str] = vdw_sigma
        if coul_sigma is not None:
            coul_sigma_value = coul_sigma
        scale_14_coul_value = scale_14_vdw
        if scale_14_coul is not None:
            scale_14_coul_value = scale_14_coul
        section: Dict[str, List[str]] = {
            "NB-TYPE": ["LJ"],
            "NGR-TYPES": [str(int(ngr_types))],
            "CUTOFF-VDW_COUL": [
                self._fmt_number(cutoff_vdw) + " " + self._fmt_number(coul_cutoff_value)
            ],
            mixing_keys[sigma_mixing]: [self._fmt_sequence(sigma_values)],
            "LJ-EPS-GMEAN": [self._fmt_sequence(epsilon_values)],
        }
        if overall_sigma is None:
            section["VDW-SIGMA"] = [str(vdw_sigma)]
            if use_coulomb:
                section["COUL-SIGMA"] = [str(coul_sigma_value)]
        else:
            section["SIGMA-OVERALLPOT"] = [str(overall_sigma)]
        section["LJ-POW"] = [str(int(lj_power))]
        section["1-4-SCALE-VDW_COUL"] = [
            self._fmt_number(scale_14_vdw) + " " + self._fmt_number(scale_14_coul_value)
        ]
        if chi_lowlimit_ratio is None:
            section["CHI-LOWLIMIT-RATIO"] = ["NONE"]
        else:
            section["CHI-LOWLIMIT-RATIO"] = [self._fmt_number(chi_lowlimit_ratio)]
        if not write_defaults:
            section.pop("NB-TYPE")
            if self._config.element_info and ngr_types == len(self._config.element_info):
                section.pop("NGR-TYPES")
            if cutoff_coul is None:
                section["CUTOFF-VDW_COUL"] = [self._fmt_number(cutoff_vdw)]
            if lj_power == 12:
                section.pop("LJ-POW")
            if scale_14_coul is None:
                section["1-4-SCALE-VDW_COUL"] = [self._fmt_number(scale_14_vdw)]
            if chi_lowlimit_ratio is None:
                section.pop("CHI-LOWLIMIT-RATIO")
        self._validate_aenet_compatibility(adding="NBPOT")
        retained_sections = []
        for name, values in self._sections:
            if name != "NBPOT":
                retained_sections.append((name, values))
        self._sections = retained_sections
        self._sections.append(("NBPOT", section))
        if self._resolve_auto_write(auto_write):
            self.write()

    def set_bonded_potential(
        self,
        topology_defines: Sequence[str],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """柔軟分子の結合項を有効にし、TOP の条件付き定義を指定する。"""
        self._validate_aenet_compatibility(adding="BPOT")
        options = list(topology_defines)
        for entry in options:
            if not entry.isidentifier():
                raise ValueError("TOP 定義名は識別子として指定してください。")
        section = {}
        if options:
            section["COMP-OPTION"] = options
        retained_sections = []
        for name, item in self._sections:
            if name != "BPOT":
                retained_sections.append((name, item))
        self._sections = retained_sections
        self._sections.append(("BPOT", section))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_custom_move(self) -> Optional[Dict[str, Any]]:
        """カスタム移動設定 ``[ CUSTMOVE ]`` を取得する。

        Returns:
            ``nmoved_atoms`` と ``custom_lines`` を持つ辞書。それぞれ移動原子数と
            ``CUSTOM-LINE`` の文字列リストを表す。セクションがなければ None。
        """
        sections = self._find_sections("CUSTMOVE", logical_singleton=True)
        if not sections:
            return None
        section = sections[0]
        moved = int(float(section.get("NMOVED-ATOMS", ["0"])[-1]))
        lines = list(section.get("CUSTOM-LINE", []))
        return {"nmoved_atoms": moved, "custom_lines": lines}

    def set_custom_move(
        self,
        nmoved_atoms: int,
        custom_lines: Sequence[Union[str, int, float]],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """カスタム移動設定 ``[ CUSTMOVE ]`` を置き換える。

        Args:
            nmoved_atoms: 1 回の試行で動かす原子数。1 以上を指定する。
            custom_lines: 移動パラメーターを対象のカスタム移動が要求する順に並べた列。
                各要素を 1 行の ``CUSTOM-LINE`` として書き出す。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 移動原子数が 1 未満、またはパラメーターが空の場合。
        """
        if int(nmoved_atoms) < 1:
            raise ValueError("nmoved_atoms は1以上で指定してください。")
        values = []
        for value in custom_lines:
            values.append(str(value))
        if not values:
            raise ValueError("custom_lines は1件以上必要です。")
        section = {
            "NMOVED-ATOMS": [str(int(nmoved_atoms))],
            "CUSTOM-LINE": values,
        }
        retained_sections = []
        for name, item in self._sections:
            if name != "CUSTMOVE":
                retained_sections.append((name, item))
        self._sections = retained_sections
        self._sections.append(("CUSTMOVE", section))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_local_invariance(self) -> Optional[Dict[str, Any]]:
        """局所不変性設定 ``[ LOCINV ]`` を取得する。

        Returns:
            ``mode``、``r_spacing`` [Å]、``intervals``、``end`` を持つ辞書。
            区間は開始点と sigma を含む DAT の値を ``(キー, 値の文字列)`` として返す。
            セクションがなければ None。
        """
        sections = self._find_sections("LOCINV", logical_singleton=True)
        if not sections:
            return None
        section = sections[0]
        result: Dict[str, Any] = {
            "mode": section.get("LOC-MODE", ["DISTANCE-BASED"])[-1],
            "r_spacing": None,
            "intervals": [],
            "end": None,
        }
        if "LOC-R-SPACING" in section:
            result["r_spacing"] = float(section["LOC-R-SPACING"][-1])
        for key in ("LOC-INT-FROM_SIGMA", "LOC-INT-FROM_SIGMA-MASTER", "LOC-INT-FROM_SIGMA-SCALABLE"):
            for value in section.get(key, []):
                result["intervals"].append((key, value))
        if "LOC-INT-TO" in section:
            result["end"] = float(section["LOC-INT-TO"][-1])
        return result

    def set_local_invariance(
        self,
        mode: Optional[str],
        intervals: Sequence[Tuple[Union[int, float], Union[int, float, str], str]],
        *,
        r_spacing: Optional[Union[int, float]] = None,
        end: Optional[Union[int, float]] = None,
        auto_write: Optional[bool] = None,
    ) -> None:
        """局所不変性設定 ``[ LOCINV ]`` を置き換える。

        実行には RMC_POT の ``_LOCAL_INV`` ビルドが必要。

        Args:
            mode: ``BIN-BASED`` または ``DISTANCE-BASED``。None なら既定の距離基準を使う。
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
        """
        mode_value = "DISTANCE-BASED"
        if mode is not None:
            mode_value = mode.strip().upper()
        if mode_value not in {"BIN-BASED", "DISTANCE-BASED"}:
            raise ValueError("mode は BIN-BASED または DISTANCE-BASED です。")
        if not intervals:
            raise ValueError("intervals は1件以上必要です。")
        if mode_value == "BIN-BASED" and len(intervals) != 1:
            raise ValueError("BIN-BASED の LOCINV interval は1件です。")
        section: Dict[str, List[str]] = {}
        if mode is not None:
            section["LOC-MODE"] = [mode_value]
        if r_spacing is not None:
            section["LOC-R-SPACING"] = [self._fmt_number(r_spacing)]
        for start, sigma, sigma_mode in intervals:
            normalized = self._normalize_sigma_mode(sigma_mode)
            key = "LOC-INT-FROM_SIGMA"
            if normalized == "master":
                key = "LOC-INT-FROM_SIGMA-MASTER"
            if normalized == "scalable":
                key = "LOC-INT-FROM_SIGMA-SCALABLE"
            section.setdefault(key, []).append(self._fmt_number(start) + " " + str(sigma))
        if end is not None:
            section["LOC-INT-TO"] = [self._fmt_number(end)]
        self._validate_aenet_compatibility(adding="LOCINV")
        retained_sections = []
        for name, item in self._sections:
            if name != "LOCINV":
                retained_sections.append((name, item))
        self._sections = retained_sections
        self._sections.append(("LOCINV", section))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_non_periodic(self) -> Optional[Tuple[float, bool]]:
        """非周期球状試料の設定 ``[ NOPER ]`` を取得する。

        Returns:
            ``(球半径 [Å], 中心合わせの有効フラグ)``。セクションがなければ None。

        Raises:
            KeyError: セクションがあるが ``SAMPLE-RADIUS`` が未設定の場合。
            ValueError: 球半径を数値に変換できない場合。
        """
        sections = self._find_sections("NOPER", logical_singleton=True)
        if not sections:
            return None
        section = sections[0]
        radius = float(section["SAMPLE-RADIUS"][-1])
        recentre = self._bool_int(section.get("RECENTRE-SPHERE", ["0"])[-1]) == "1"
        return radius, recentre

    def set_non_periodic(
        self,
        sample_radius: Union[int, float],
        *,
        recentre: bool = False,
        auto_write: Optional[bool] = None,
    ) -> None:
        """非周期球状試料の設定 ``[ NOPER ]`` を置き換える。

        実行には RMC_POT の ``_NO_PERIODIC`` ビルドが必要。球体積に対応する
        数密度も設定する場合は、共通 API の ``RmcPotDat.set_sphere_radius()`` を使う。

        Args:
            sample_radius: 球半径 [Å]。正の値を指定する。
            recentre: 試料を計算箱の中心に移す場合は True。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 球半径が 0 以下の場合。
        """
        if float(sample_radius) <= 0.0:
            raise ValueError("sample_radius は0より大きい値を指定してください。")
        section = {
            "SAMPLE-RADIUS": [self._fmt_number(sample_radius)],
            "RECENTRE-SPHERE": [self._bool_int(recentre)],
        }
        self._validate_aenet_compatibility(adding="NOPER")
        retained_sections = []
        for name, item in self._sections:
            if name != "NOPER":
                retained_sections.append((name, item))
        self._sections = retained_sections
        self._sections.append(("NOPER", section))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_vibrational_amplitudes(self) -> List[float]:
        """振動振幅補正に用いるガウス分布の幅を取得する。

        Returns:
            ``[ VIBRAMP ]`` の ``GAUSSIAN-SIGMA`` を原子タイプ順に並べた
            リスト [Å]。未設定なら空リスト。

        Raises:
            ValueError: 幅を数値に変換できない場合。
        """
        sections = self._find_sections("VIBRAMP", logical_singleton=True)
        if not sections:
            return []
        values = sections[0].get("GAUSSIAN-SIGMA", [])
        if not values:
            return []
        selected_values = []
        for value in values[-1].split():
            selected_values.append(float(value))
        return selected_values

    def set_vibrational_amplitudes(
        self,
        sigma_values: Sequence[Union[int, float]],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """振動振幅補正の設定 ``[ VIBRAMP ]`` を置き換える。

        実行には RMC_POT の ``_VIBR_AMP`` ビルドが必要。

        Args:
            sigma_values: 原子タイプ順に並べたガウス分布の標準偏差 [Å]。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 幅の列が空の場合。
        """
        values = list(sigma_values)
        if not values:
            raise ValueError("sigma_values は1件以上必要です。")
        section = {"GAUSSIAN-SIGMA": [self._fmt_sequence(values)]}
        retained_sections = []
        for name, item in self._sections:
            if name != "VIBRAMP":
                retained_sections.append((name, item))
        self._sections = retained_sections
        self._sections.append(("VIBRAMP", section))
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_common_neighbor_constraints(self) -> List[Dict[str, Any]]:
        """共通近接原子の制約 ``[ CONC ]`` を取得する。

        Returns:
            セクション順の辞書のリスト。各辞書は DAT のキーを値の文字列リストに
            対応付ける。未設定の場合は空リスト。
        """
        result: List[Dict[str, Any]] = []
        for section in self._find_sections("CONC"):
            item: Dict[str, Any] = {}
            for key, values in section.items():
                item[key] = list(values)
            result.append(item)
        return result

    def set_common_neighbor_constraint(
        self,
        index: int,
        primary_type1: int,
        primary_type2: int,
        primary_minimum: Union[int, float],
        primary_maximum: Union[int, float],
        secondary: Sequence[Tuple[int, Union[int, float], Union[int, float], Union[int, float], Union[int, float]]],
        coordination_number: int,
        fraction: Union[int, float],
        sigma: Union[int, float, str],
        *,
        sigma_mode: str = "normal",
        auto_write: Optional[bool] = None,
    ) -> None:
        """共通近接原子の制約 ``[ CONC ]`` を設定する。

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
        """
        if index < 0:
            raise ValueError("index は0以上で指定してください。")
        if not secondary:
            raise ValueError("secondary は1件以上必要です。")
        mode = self._normalize_sigma_mode(sigma_mode)
        sigma_key = "COORDNUM_FRACT_SIGMA"
        if mode == "master":
            sigma_key = "COORDNUM_FRACT_SIGMA-MASTER"
        if mode == "scalable":
            sigma_key = "COORDNUM_FRACT_SIGMA-SCALABLE"
        section: Dict[str, List[str]] = {
            "PTYPE1_PTYPE2_FROM_TO": [
                str(int(primary_type1)) + " " + str(int(primary_type2)) + " "
                + self._fmt_number(primary_minimum) + " " + self._fmt_number(primary_maximum)
            ],
            "STYPE_FROM1_TO1_FROM2_TO2": [],
            sigma_key: [str(int(coordination_number)) + " " + self._fmt_number(fraction) + " " + str(sigma)],
        }
        for atom_type, from1, to1, from2, to2 in secondary:
            section["STYPE_FROM1_TO1_FROM2_TO2"].append(
                str(int(atom_type)) + " " + self._fmt_number(from1) + " " + self._fmt_number(to1)
                + " " + self._fmt_number(from2) + " " + self._fmt_number(to2)
            )
        self._set_constraint_section("CONC", index, section)
        if self._resolve_auto_write(auto_write):
            self.write()

    def get_ann_potential_settings(self) -> Optional[Dict[str, Any]]:
        """学習済み ANN ポテンシャルの設定を取得する。

        戻り値と例外は ``get_aenet_settings()`` と同じ。
        """
        return self.get_aenet_settings()

    def set_ann_potential(self, *args: Any, **kwargs: Any) -> None:
        """学習済み ANN ポテンシャルを登録する。

        Args:
            *args: ``set_aenet_potential()`` に渡す位置引数。
            **kwargs: ``set_aenet_potential()`` に渡すキーワード引数。

        Raises:
            ValueError: 併用できないセクションがある、原子タイプが重複している、
                またはポテンシャルの設定値が不正な場合。
        """
        self.set_aenet_potential(*args, **kwargs)

    def _validate_aenet_compatibility(self, *, adding: Optional[str] = None) -> None:
        """現在のタグと追加予定のタグに AENET と排他的な組み合わせがないか確認する。"""
        sections = set()
        for name_entry, _ in self._sections:
            sections.add(name_entry)
        if adding is not None:
            sections.add(adding)
        if "AENET" not in sections:
            return
        for name in ("NBPOT", "BPOT", "LOCINV", "NOPER"):
            if name in sections:
                raise ValueError(f"AENET と共存できないセクションがあります: [{name}]")

    def get_aenet_settings(self) -> Optional[Dict[str, Any]]:
        """学習済み ANN ポテンシャルの設定 ``[ AENET ]`` を取得する。

        Returns:
            ``potentials``、``cutoff``、``write_atomic_energy``、``aenet_step``、
            ``sigma``、``sigma_mode`` を格納した辞書。各ポテンシャルは
            ``atom_type``、``filename``、``type_name`` を格納する。
            セクションがなければ None。

        Raises:
            ValueError: ポテンシャル参照や重みの指定が
                欠落もしくは不正な場合。
        """
        sections = self._find_sections("AENET", logical_singleton=True)
        if not sections:
            return None
        section = sections[0]
        potential_values = section.get("IND_ANN-FILE_TYPE-NAME", [])
        if not potential_values:
            raise ValueError("[AENET] IND_ANN-FILE_TYPE-NAME は 1 行以上必要です。")

        potentials: List[Dict[str, Any]] = []
        for value in potential_values:
            tokens = value.split()
            if len(tokens) < 2 or len(tokens) > 3:
                raise ValueError(
                    "IND_ANN-FILE_TYPE-NAME は "
                    "atom_type filename [type_name] の形式です。"
                )

            item: Dict[str, Any] = {
                "atom_type": int(tokens[0]),
                "filename": tokens[1],
                "type_name": None,
            }
            if len(tokens) == 3:
                item["type_name"] = tokens[2]
            potentials.append(item)

        sigma_key = ""
        sigma_mode = ""
        candidate_keys = [
            ("SIGMA", "normal"),
            ("SIGMA-MASTER", "master"),
            ("SIGMA-SCALABLE", "scalable"),
        ]
        for candidate_key, candidate_mode in candidate_keys:
            values = section.get(candidate_key, [])
            if values:
                if sigma_key:
                    raise ValueError(
                        "[AENET] sigma 指定は 1 種類だけ使用してください。"
                    )
                sigma_key = candidate_key
                sigma_mode = candidate_mode

        if not sigma_key:
            raise ValueError(
                "[AENET] SIGMA、SIGMA-MASTER、SIGMA-SCALABLE " "のいずれかが必要です。"
            )

        settings: Dict[str, Any] = {
            "potentials": potentials,
            "cutoff": None,
            "write_atomic_energy": False,
            "aenet_step": 5,
            "sigma": float(section[sigma_key][-1].split()[0]),
            "sigma_mode": sigma_mode,
        }

        cutoff_values = section.get("CUTOFF-AENET", [])
        if cutoff_values:
            settings["cutoff"] = float(cutoff_values[-1].split()[0])

        write_values = section.get("WRITE-ATOMIC-ENERGY", [])
        if write_values:
            write_token = self._bool_int(write_values[-1])
            if write_token == "1":
                settings["write_atomic_energy"] = True

        step_values = section.get("AENET-STEP", [])
        if step_values:
            settings["aenet_step"] = int(float(step_values[-1].split()[0]))

        return settings

    def set_aenet_potential(
        self,
        potentials: Sequence[Tuple[int, str, Optional[str]]],
        sigma: Union[int, float],
        *,
        sigma_mode: str = "normal",
        cutoff: Optional[Union[int, float]] = None,
        write_atomic_energy: bool = False,
        aenet_step: int = 5,
        auto_write: Optional[bool] = None,
    ) -> None:
        """学習済み ANN ポテンシャルを ``[ AENET ]`` に登録する。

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
        """
        self._validate_aenet_compatibility(adding="AENET")

        if not potentials:
            raise ValueError("potentials は 1 件以上必要です。")

        sigma_value = float(sigma)
        if sigma_value <= 0.0:
            raise ValueError("sigma は 0 より大きい値を指定してください。")

        step_value = int(aenet_step)
        if step_value < 1:
            raise ValueError("aenet_step は 1 以上で指定してください。")

        cutoff_value: Optional[float] = None
        if cutoff is not None:
            cutoff_value = float(cutoff)
            if cutoff_value <= 0.0:
                raise ValueError("cutoff は 0 より大きい値を指定してください。")

        section: Dict[str, List[str]] = {}
        section["IND_ANN-FILE_TYPE-NAME"] = []

        seen_types = set()
        for atom_type, filename, type_name in potentials:
            atom_type_value = self._validate_positive_atom_type(
                atom_type,
                "AENET atom_type",
            )
            if atom_type_value in seen_types:
                raise ValueError(
                    "AENET の atom_type は重複指定できません: " f"{atom_type_value}"
                )
            seen_types.add(atom_type_value)

            filename_value = str(filename).strip()
            if not filename_value:
                raise ValueError("AENET potential filename は空にできません。")

            tokens = [
                str(atom_type_value),
                filename_value,
            ]
            if type_name is not None:
                type_name_value = str(type_name).strip()
                if not type_name_value:
                    raise ValueError(
                        "type_name は文字列または None で指定してください。"
                    )
                tokens.append(type_name_value)

            section.setdefault("IND_ANN-FILE_TYPE-NAME", []).append(" ".join(tokens))

        if cutoff_value is not None:
            section["CUTOFF-AENET"] = [self._fmt_number(cutoff_value)]

        if write_atomic_energy:
            section["WRITE-ATOMIC-ENERGY"] = ["1"]
        else:
            section["WRITE-ATOMIC-ENERGY"] = ["0"]

        section["AENET-STEP"] = [str(step_value)]

        sigma_key = self._sigma_keyword("SIGMA", sigma_mode)
        section[sigma_key] = [self._fmt_number(sigma_value)]

        retained_sections = []
        for name, values in self._sections:
            if name != "AENET":
                retained_sections.append((name, values))
        self._sections = retained_sections
        self._sections.append(("AENET", section))
        self._logger.info(
            "[rmc_pot_dat_free] set_aenet_potential: "
            f"potential_count={len(potentials)}"
        )

        if self._resolve_auto_write(auto_write):
            self.write()

    def add_aenet_potential_file(
        self,
        atom_type: int,
        filename: str,
        type_name: Optional[str] = None,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """既存の ``[ AENET ]`` へ原子タイプ別 potential ファイルを追加する。

        Args:
            atom_type: 1 始まりの RMC 原子タイプ番号。
            filename: AENET で学習済みの ANN potential ファイル名。
            type_name: AENET へ渡す原子タイプ名または元素記号。
                ``None`` の場合は ``CHEMICAL-SYMBOLS`` から抽出させる。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: ``[ AENET ]`` が未設定、原子タイプが重複、
                または値が不正な場合。
        """
        settings = self.get_aenet_settings()
        if settings is None:
            raise ValueError(
                "AENET が未設定です。先に set_aenet_potential() を実行してください。"
            )

        atom_type_value = self._validate_positive_atom_type(
            atom_type,
            "AENET atom_type",
        )

        for item in settings["potentials"]:
            if item["atom_type"] == atom_type_value:
                raise ValueError(
                    "AENET の atom_type は重複指定できません: " f"{atom_type_value}"
                )

        section = self._find_sections("AENET")[-1]
        filename_value = str(filename).strip()
        if not filename_value:
            raise ValueError("AENET potential filename は空にできません。")

        tokens = [
            str(atom_type_value),
            filename_value,
        ]
        if type_name is not None:
            type_name_value = str(type_name).strip()
            if not type_name_value:
                raise ValueError("type_name は文字列または None で指定してください。")
            tokens.append(type_name_value)

        section.setdefault("IND_ANN-FILE_TYPE-NAME", []).append(" ".join(tokens))
        self._logger.info(
            "[rmc_pot_dat_free] add_aenet_potential_file: "
            f"atom_type={atom_type_value}"
        )

        if self._resolve_auto_write(auto_write):
            self.write()

    def remove_aenet_potential_file(
        self,
        atom_type: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """指定原子タイプの AENET potential ファイル設定を削除する。

        Args:
            atom_type: 削除する RMC 原子タイプ番号。
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: ``[ AENET ]`` が未設定、対象原子タイプが存在しない、
                または削除により必須設定が空になる場合。
        """
        sections = self._find_sections("AENET")
        if not sections:
            raise ValueError("AENET は設定されていません。")

        key = "IND_ANN-FILE_TYPE-NAME"
        atom_type_value = int(atom_type)
        updates: List[Tuple[Dict[str, List[str]], List[str]]] = []
        remaining = 0
        for section in sections:
            values = section.get(key, [])
            retained = []
            for value in values:
                tokens = value.split()
                if tokens and int(tokens[0]) == atom_type_value:
                    continue
                retained.append(value)
            remaining += len(retained)
            if len(retained) != len(values):
                updates.append((section, retained))

        if not updates:
            raise ValueError(
                "指定した AENET atom_type は存在しません: " f"{atom_type_value}"
            )
        if remaining == 0:
            raise ValueError(
                "最後の AENET potential は削除できません。"
                "AENET 全体を削除する場合は clear_aenet_potential() を使用してください。"
            )

        # 対象の参照だけを消し、他のタイプやキーがある物理ブロックは維持する。
        for section, retained in updates:
            if retained:
                section[key] = retained
            else:
                section.pop(key)

        if self._resolve_auto_write(auto_write):
            self.write()

    def clear_aenet_potential(
        self,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """``[ AENET ]`` セクションと ANN potential 設定を削除する。

        Args:
            auto_write: 更新直後に DAT を保存するか。None の場合はインスタンスの設定に従う。
        """
        retained_sections: List[Tuple[str, Dict[str, List[str]]]] = []
        for name, values in self._sections:
            if name != "AENET":
                retained_sections.append((name, values))
        self._sections = retained_sections

        self._logger.info("[rmc_pot_dat_free] clear_aenet_potential")

        if self._resolve_auto_write(auto_write):
            self.write()


def main() -> None:
    """Qn 制約を含む自由形式 DAT の使用例を実行する。

    ``sample_free.dat`` を開くか新規作成し、試料タイトル、数密度、および
    最初の ``[ SNC ]`` の設定を保存する。
    """
    dat = RmcPotDatFree(cfg_name="sample_free", auto_write=False)
    dat.set_comment("SiO2 SNC sample", auto_write=False)
    dat.set_density(0.0665715652, auto_write=False)
    dat.set_qn_constraint(
        central_type=1,
        first_neighbor_type=2,
        first_neighbor_minimum=1.40,
        first_neighbor_maximum=1.90,
        second_neighbors=[(1, 1.40, 1.90)],
        coordination_number=4,
        fraction=0.994,
        sigma=1.0,
        index=0,
        auto_write=False,
    )
    dat.write()
    print("generated: sample_free.dat")


if __name__ == "__main__":
    main()
