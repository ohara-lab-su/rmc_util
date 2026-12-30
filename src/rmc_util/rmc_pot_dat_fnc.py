#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""
K.NAKADA, kengo.nakada@gmail.com

RMC_POT の Fixed Neighbour Constraint（``*.fnc``）を扱う。

このモジュールは距離制約の FNC ファイルを読み込み、編集、検証、保存する。
``*.dat`` の固定形式／自由形式には依存しない。FNC 内の原子番号は、最終的な
``*.cfg`` における 1 始まりの RMC 原子 index である。

RMC_POT で使うモードは DAT の ``RmcPotDat.set_fnc_switch()`` で選ぶ。
モード 1～3 は同名の ``.fnc``、モード 4 は柔軟分子用の ``.top`` を参照する。
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple, Union

from x_logger import XLogger


@dataclass(frozen=True)
class FncNeighbour:
    """FNC に記録する近接原子 1 件を表す。

    Attributes:
        atom_index: 相手原子の 1 始まり RMC index。
        constraint_type: 距離範囲表を参照する 1 始まりの制約タイプ番号。
    """

    atom_index: int
    constraint_type: int


class RmcPotDatFnc:
    """RMC_POT ``*.fnc`` ファイルを生成・編集する独立クラス。

    低水準メソッドは最終構造の 1 始まり RMC 原子 index を直接扱う。
    テンプレート用メソッドはローカル原子番号から RMC index への対応表を
    明示的に展開するだけであり、元素名や原子間距離から結合を推定しない。
    """

    def __init__(
        self,
        name: str,
        *,
        atom_count: Optional[int] = None,
        auto_write: bool = True,
        logger: Optional[XLogger] = None,
    ) -> None:
        """既存の FNC ファイルを読み込むか、新規編集を準備する。

        既存ファイルがある場合は、ファイルに記録された原子数を使う。新規で
        原子数を指定し、``auto_write=True`` の場合は初期状態を直ちに保存する。

        Args:
            name: 入出力先のパス。拡張子 ``.fnc`` は省略できる。
            atom_count: 新規 FNC が対応する CFG の総原子数。省略時は新規ファイルを
                初期化しない。
            auto_write: 編集後に自動保存するかどうか。
            logger: ログ出力先。省略時は XLogger を作成する。

        Raises:
            ValueError: 新規の原子数が 1 未満、または既存 FNC が不正な場合。
        """
        self._path = self._resolve_path(name)
        self._auto_write = bool(auto_write)
        if logger:
            self._logger = logger
        else:
            self._logger = XLogger()
        self._title = "Fixed neighbours constraints (.FNC) file"
        self._ranges: Dict[int, Tuple[float, float]] = {}
        self._atoms: Dict[int, List[FncNeighbour]] = {}
        self._atom_count = 0

        if self._path.exists():
            self.load()
        elif atom_count is not None:
            self.initialize(atom_count, auto_write=auto_write)

    @staticmethod
    def _resolve_path(name: str) -> Path:
        """指定名に必要に応じて FNC の拡張子を補う。

        Args:
            name: 入出力先のパスまたは拡張子を除いた名前。

        Returns:
            拡張子付きのパス。既存の ``.fnc`` 拡張子は大文字小文字を問わず保持する。
        """
        path = Path(name)
        if path.suffix.lower() != ".fnc":
            path = Path(str(path) + ".fnc")
        return path

    @property
    def path(self) -> Path:
        """現在の FNC の入出力パスを取得する。

        Returns:
            コンストラクタで決まった入出力先のパス。
        """
        return self._path

    def initialize(
        self,
        atom_count: int,
        *,
        title: Optional[str] = None,
        auto_write: Optional[bool] = None,
    ) -> None:
        """制約を持たない原子表から編集を開始する。

        距離範囲表を空にし、1 番から総原子数までの各原子に空の近接リストを作る。

        Args:
            atom_count: 対応する CFG の総原子数。1 以上を指定する。
            title: ファイルの先頭行。None なら現在のタイトルを保持する。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 原子数が 1 未満の場合。
        """
        count = int(atom_count)
        if count < 1:
            raise ValueError("atom_count は1以上である必要があります。")
        self._atom_count = count
        values_by_key = {}
        for index in range(1, count + 1):
            values_by_key[index] = []
        self._atoms = values_by_key
        self._ranges = {}
        if title is not None:
            self._title = str(title)
        self._write_if_requested(auto_write)

    def load(self) -> None:
        """既存ファイルを読み込む。

        タイトル、制約タイプごとの距離範囲、総原子数、原子別の近接情報を読み、
        相互登録も含めて ``validate()`` で検証する。

        Raises:
            FileNotFoundError: 読み込み対象のファイルが存在しない場合。
            ValueError: 必須レコードがない、値の並びが不正、または検証に失敗した場合。
        """
        if not self._path.exists():
            raise FileNotFoundError(str(self._path))

        lines = self._path.read_text(encoding="utf-8").splitlines()
        if not lines:
            raise ValueError("FNCファイルが空です。")
        self._title = lines[0].strip()

        marker = None
        for index, line in enumerate(lines):
            if "No. of possible rmin-rmax pairs" in line:
                marker = index
                break
        if marker is None:
            raise ValueError("FNC type header が見つかりません。")

        try:
            type_count = int(lines[marker + 1].split()[0])
            rmins = []
            for token in lines[marker + 2].split():
                rmins.append(float(token))
            rmaxs = []
            for token_2 in lines[marker + 3].split():
                rmaxs.append(float(token_2))
        except (IndexError, ValueError) as exc:
            raise ValueError("FNC type header を読み取れません。") from exc
        if len(rmins) != type_count or len(rmaxs) != type_count:
            raise ValueError("FNC type数とrmin/rmax数が一致しません。")
        values_by_key = {}
        for index_entry in range(1, type_count + 1):
            values_by_key[index_entry] = (
                rmins[index_entry - 1],
                rmaxs[index_entry - 1],
            )
        self._ranges = values_by_key

        cursor = marker + 4
        while cursor < len(lines) and not lines[cursor].strip():
            cursor += 1
        if cursor >= len(lines):
            raise ValueError("FNC atom_count が見つかりません。")
        self._atom_count = int(lines[cursor].split()[0])
        cursor += 1
        self._atoms = {}

        while len(self._atoms) < self._atom_count:
            while cursor < len(lines) and not lines[cursor].strip():
                cursor += 1
            if cursor >= len(lines):
                raise ValueError("FNC atom entry が不足しています。")
            tokens = lines[cursor].split()
            cursor += 1
            if len(tokens) < 2:
                raise ValueError("FNC atom header が不正です。")
            atom_index = int(tokens[0])
            neighbour_count = int(tokens[1])
            neighbours: List[FncNeighbour] = []
            if neighbour_count:
                if cursor + 1 >= len(lines):
                    raise ValueError("FNC neighbour entry が不足しています。")
                indices = []
                for token_3 in lines[cursor].split():
                    indices.append(int(token_3))
                types = []
                for token_4 in lines[cursor + 1].split():
                    types.append(int(token_4))
                cursor += 2
                if len(indices) != neighbour_count or len(types) != neighbour_count:
                    raise ValueError("FNC neighbour数がheaderと一致しません。")
                neighbours = []
                for index_entry_2, constraint_type in zip(indices, types):
                    neighbours.append(FncNeighbour(index_entry_2, constraint_type))
            self._atoms[atom_index] = neighbours

        self.validate()
        self._logger.info("[rmc_pot_dat_fnc] load %s" % self._path)

    def write(self, out_name: Optional[str] = None) -> None:
        """現在の内部状態をファイルへ書き出す。

        相互登録も含めて ``validate()`` を実行し、全原子を番号順に出力する。
        近接制約のない原子についても、原子番号と近接数 0 を記録する。

        Args:
            out_name: 出力先のパス。拡張子 ``.fnc`` は省略できる。None なら現在の
                入出力先に保存する。

        Raises:
            ValueError: 原子番号、制約タイプ、またはペアの相互登録が不正な場合。
        """
        self.validate()
        if out_name is None:
            path = self._path
        else:
            path = self._resolve_path(out_name)
        type_count = len(self._ranges)

        def distance_fields(column: int):
            for index in range(1, type_count + 1):
                yield self._format_float(self._ranges[index][column])

        output = [
            self._title,
            "",
            " No. of possible rmin-rmax pairs:",
            " %d" % type_count,
            " ".join(distance_fields(0)),
            " ".join(distance_fields(1)),
            "",
            " %d" % self._atom_count,
            "",
        ]
        for atom_index in range(1, self._atom_count + 1):
            neighbours = self._atoms[atom_index]
            output.append("%d %d" % (atom_index, len(neighbours)))
            if neighbours:
                fields = []
                for item_entry in neighbours:
                    fields.append(str(item_entry.atom_index))
                output.append(" ".join(fields))
                fields_2 = []
                for item_entry_2 in neighbours:
                    fields_2.append(str(item_entry_2.constraint_type))
                output.append(" ".join(fields_2))
        path.write_text("\n".join(output).rstrip() + "\n", encoding="utf-8")
        self._logger.info("[rmc_pot_dat_fnc] write %s" % path)


    @staticmethod
    def _format_float(value: float) -> str:
        """距離の値を出力用の文字列に整形する。

        Args:
            value: 整形する浮動小数点数。

        Returns:
            有効数字 12 桁で整形した文字列。
        """
        return "%.12g" % float(value)

    def set_title(self, title: str, *, auto_write: Optional[bool] = None) -> None:
        """FNC ファイルの先頭行を設定する。

        Args:
            title: ファイルの先頭行に書くタイトル。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。
        """
        self._title = str(title)
        self._write_if_requested(auto_write)

    def get_title(self) -> str:
        """FNC のタイトルを取得する。

        Returns:
            ファイルの先頭行に対応するタイトル文字列。
        """
        return self._title

    def get_atom_count(self) -> int:
        """FNC に設定された総原子数を取得する。

        Returns:
            制約のない原子も含めた総原子数。初期化も読み込みもしていない場合は 0。
        """
        return self._atom_count

    def set_distance_range(
        self,
        constraint_type: int,
        rmin: float,
        rmax: float,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """1 種類の制約タイプに距離範囲を設定する。

        Args:
            constraint_type: 1 始まりの制約タイプ番号。新しい番号は末尾に連番で追加する。
            rmin: 許容距離の下限 [Å]。
            rmax: 許容距離の上限 [Å]。下限より大きい値を指定する。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 制約タイプ番号が 1 未満、連番を飛ばした追加、または下限が
                上限以上の場合。
        """
        type_id = int(constraint_type)
        if type_id < 1:
            raise ValueError("constraint_type は1以上です。")
        if type_id > len(self._ranges) + 1 and type_id not in self._ranges:
            raise ValueError("constraint_type は1から連番で追加してください。")
        lower = float(rmin)
        upper = float(rmax)
        if lower >= upper:
            raise ValueError("rmin は rmax より小さい必要があります。")
        self._ranges[type_id] = (lower, upper)
        self._write_if_requested(auto_write)

    def set_distance_ranges(
        self,
        ranges: Union[Mapping[int, Tuple[float, float]], Sequence[Tuple[float, float]]],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """距離範囲表全体を置き換える。

        原子別の近接レコードは保持する。既存ペアが参照するタイプを含む範囲表を指定する。

        Args:
            ranges: 1 始まりの連番をキーとする ``{制約タイプ番号: (下限, 上限)}``、
                または制約タイプ順に並べた ``(下限, 上限)`` の列。距離の単位は Å。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 番号が 1 からの連番でない、下限が上限以上、または自動保存時の
                検証で未定義の制約タイプを参照するペアがある場合。
        """
        if isinstance(ranges, Mapping):
            items = ranges.items()
        else:
            items = enumerate(ranges, 1)
        new_ranges: Dict[int, Tuple[float, float]] = {}
        for type_id, pair in items:
            if len(pair) != 2:
                raise ValueError("range は (rmin, rmax) で指定してください。")
            lower = float(pair[0])
            upper = float(pair[1])
            if lower >= upper:
                raise ValueError("rmin は rmax より小さい必要があります。")
            new_ranges[int(type_id)] = (lower, upper)
        if sorted(new_ranges) != list(range(1, len(new_ranges) + 1)):
            raise ValueError("constraint_type は1から連番である必要があります。")
        self._ranges = new_ranges
        self._write_if_requested(auto_write)

    def get_distance_ranges(self) -> Dict[int, Tuple[float, float]]:
        """制約タイプごとの距離範囲を取得する。

        Returns:
            1 始まりの制約タイプ番号をキー、``(下限, 上限)`` [Å] を値とする辞書のコピー。
        """
        return dict(self._ranges)

    def set_atom_neighbours(
        self,
        atom_index: int,
        neighbours: Iterable[Union[FncNeighbour, Tuple[int, int]]],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """指定原子の近接リストを置き換える。

        同じ相手原子と制約タイプの組は 1 件にまとめる。相手側の近接リストは
        この操作では更新されない。相互登録が揃ってから保存する。

        Args:
            atom_index: 対象原子の 1 始まりの RMC 原子番号。
            neighbours: ``FncNeighbour`` または ``(相手原子番号, 制約タイプ番号)`` の列。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 原子番号が範囲外、制約タイプが未定義、または自動保存時の
                検証で相互登録が揃っていない場合。
        """
        atom = self._check_atom_index(atom_index)
        converted: List[FncNeighbour] = []
        for value in neighbours:
            if isinstance(value, FncNeighbour):
                item = value
            else:
                item = FncNeighbour(int(value[0]), int(value[1]))
            self._check_atom_index(item.atom_index)
            self._check_constraint_type(item.constraint_type)
            converted.append(item)
        self._atoms[atom] = self._unique_neighbours(converted)
        self._write_if_requested(auto_write)

    def get_atom_neighbours(self, atom_index: int) -> List[FncNeighbour]:
        """指定原子の近接リストを取得する。

        Args:
            atom_index: 対象原子の 1 始まりの RMC 原子番号。

        Returns:
            ``FncNeighbour`` のリストのコピー。登録がない場合は空リスト。

        Raises:
            ValueError: 原子番号が範囲外の場合。
        """
        atom = self._check_atom_index(atom_index)
        return list(self._atoms[atom])

    def add_neighbour(
        self,
        atom_index: int,
        neighbour_index: int,
        constraint_type: int,
        *,
        reciprocal: bool = False,
        auto_write: Optional[bool] = None,
    ) -> None:
        """指定原子の近接リストに相手原子を追加する。

        片方向の追加を使う場合は ``auto_write=False`` で編集中の状態を保持し、
        相互登録を揃えてから保存する。

        Args:
            atom_index: 登録元原子の 1 始まりの RMC 原子番号。
            neighbour_index: 相手原子の 1 始まりの RMC 原子番号。
            constraint_type: あらかじめ定義した制約タイプ番号。
            reciprocal: True なら相手原子側にも同じ制約タイプで逆向きの登録を追加する。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 原子番号が範囲外、自己参照、制約タイプが未定義、同じ向きに
                異なるタイプで登録済み、または自動保存時の検証に失敗した場合。
        """
        atom = self._check_atom_index(atom_index)
        neighbour = self._check_atom_index(neighbour_index)
        type_id = self._check_constraint_type(constraint_type)
        if atom == neighbour:
            raise ValueError("自己参照FNC pairは指定できません。")
        self._append_unique(atom, FncNeighbour(neighbour, type_id))
        if reciprocal:
            self._append_unique(neighbour, FncNeighbour(atom, type_id))
        self._write_if_requested(auto_write)

    def add_pair(
        self,
        atom_index1: int,
        atom_index2: int,
        constraint_type: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """原子対を両方向に登録する。

        Args:
            atom_index1: 一方の原子の 1 始まりの RMC 原子番号。
            atom_index2: もう一方の原子の 1 始まりの RMC 原子番号。
            constraint_type: あらかじめ定義した制約タイプ番号。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 原子番号、制約タイプ、または既存ペアとの関係が不正な場合。
        """
        self.add_neighbour(
            atom_index1,
            atom_index2,
            constraint_type,
            reciprocal=True,
            auto_write=auto_write,
        )

    def add_pairs(
        self,
        pairs: Iterable[Tuple[int, int, int]],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """複数の原子対を両方向に登録する。

        自動保存は全ペアの登録後に行う。途中の追加でエラーになった場合も、
        それまでに追加したペアはメモリ上に残る。

        Args:
            pairs: ``(RMC 原子番号1, RMC 原子番号2, 制約タイプ番号)`` の列。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: ペアに不正な原子番号や制約タイプがある場合。
        """
        for atom1, atom2, type_id in pairs:
            self.add_pair(atom1, atom2, type_id, auto_write=False)
        self._write_if_requested(auto_write)

    def remove_pair(
        self,
        atom_index1: int,
        atom_index2: int,
        *,
        reciprocal: bool = True,
        auto_write: Optional[bool] = None,
    ) -> None:
        """指定した原子対の近接登録を削除する。

        Args:
            atom_index1: 登録元原子の 1 始まりの RMC 原子番号。
            atom_index2: 相手原子の 1 始まりの RMC 原子番号。
            reciprocal: True なら相手原子側の逆向きの登録も削除する。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 原子番号が範囲外、または自動保存時の検証に失敗した場合。
        """
        atom1 = self._check_atom_index(atom_index1)
        atom2 = self._check_atom_index(atom_index2)
        selected_values = []
        for item_entry in self._atoms[atom1]:
            if item_entry.atom_index != atom2:
                selected_values.append(item_entry)
        self._atoms[atom1] = selected_values
        if reciprocal:
            selected_values_2 = []
            for item_entry_2 in self._atoms[atom2]:
                if item_entry_2.atom_index != atom1:
                    selected_values_2.append(item_entry_2)
            self._atoms[atom2] = selected_values_2
        self._write_if_requested(auto_write)

    def clear_atom_neighbours(
        self,
        atom_index: int,
        *,
        reciprocal: bool = True,
        auto_write: Optional[bool] = None,
    ) -> None:
        """指定原子の近接リストを空にする。

        Args:
            atom_index: 対象原子の 1 始まりの RMC 原子番号。
            reciprocal: True なら、削除した近接リストにある相手原子側の逆向き登録も削除する。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 原子番号が範囲外、または自動保存時の検証に失敗した場合。
        """
        atom = self._check_atom_index(atom_index)
        old = list(self._atoms[atom])
        self._atoms[atom] = []
        if reciprocal:
            for item in old:
                selected_values = []
                for other in self._atoms[item.atom_index]:
                    if other.atom_index != atom:
                        selected_values.append(other)
                self._atoms[item.atom_index] = selected_values
        self._write_if_requested(auto_write)

    def add_template_instance(
        self,
        local_pairs: Iterable[Tuple[int, int, int]],
        local_to_rmc: Mapping[int, int],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """分子 1 個分の制約を CFG の原子番号に展開する。

        Args:
            local_pairs: ``(分子内原子番号1, 分子内原子番号2, 制約タイプ番号)`` の列。
            local_to_rmc: 分子内原子番号から CFG の 1 始まりの RMC 原子番号への対応表。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 対応表に必要な原子がない、または展開先のペアが不正な場合。
        """
        for local1, local2, type_id in local_pairs:
            if int(local1) not in local_to_rmc or int(local2) not in local_to_rmc:
                raise ValueError("local pair に対応するRMC indexがありません。")
            self.add_pair(
                int(local_to_rmc[int(local1)]),
                int(local_to_rmc[int(local2)]),
                int(type_id),
                auto_write=False,
            )
        self._write_if_requested(auto_write)

    def add_template_instances(
        self,
        local_pairs: Iterable[Tuple[int, int, int]],
        instances: Iterable[Mapping[int, int]],
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """同じ分子内制約を複数の分子に展開する。

        Args:
            local_pairs: 各分子に共通の ``(分子内原子番号1, 分子内原子番号2, 制約タイプ番号)`` の列。
            instances: 分子ごとの、分子内番号から RMC 原子番号への対応表の列。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 対応表に必要な原子がない、または展開先のペアが不正な場合。
        """
        pairs = list(local_pairs)
        for mapping in instances:
            self.add_template_instance(pairs, mapping, auto_write=False)
        self._write_if_requested(auto_write)

    def add_group_complete_graph(
        self,
        atom_indices: Sequence[int],
        constraint_type: int,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """指定された原子グループの全組合せに同じ距離制約を加える。

        原子番号の組合せごとに両方向の近接登録を行う。

        Args:
            atom_indices: グループ内の 1 始まりの RMC 原子番号の列。
            constraint_type: すべてのペアに使う、定義済みの制約タイプ番号。
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。

        Raises:
            ValueError: 原子番号が範囲外、同じ原子番号の重複により自己参照が生じる、
                または指定した制約タイプを登録できない場合。
        """
        values = []
        for value in atom_indices:
            values.append(self._check_atom_index(value))
        for i, atom1 in enumerate(values):
            for atom2 in values[i + 1:]:
                self.add_pair(atom1, atom2, constraint_type, auto_write=False)
        self._write_if_requested(auto_write)

    def validate(self, *, require_reciprocal: bool = True) -> None:
        """現在の設定内容を検証する。

        総原子数と全原子のレコード、制約タイプの連番、各近接原子番号と制約タイプの
        参照、および原子ごとの同一近接登録の重複を検査する。

        Args:
            require_reciprocal: True なら同じ制約タイプで逆向きにも登録されていることを確認する。

        Raises:
            ValueError: 原子数が未設定、原子や制約タイプの番号が不正、
                または検証条件を満たさない近接登録がある場合。
        """
        if self._atom_count < 1:
            raise ValueError("atom_count が設定されていません。")
        if sorted(self._ranges) != list(range(1, len(self._ranges) + 1)):
            raise ValueError("constraint_type は1から連番である必要があります。")
        if sorted(self._atoms) != list(range(1, self._atom_count + 1)):
            raise ValueError("FNC atom entry は1からatom_countまで必要です。")
        for atom_index, neighbours in self._atoms.items():
            seen = set()
            for item in neighbours:
                self._check_atom_index(item.atom_index)
                self._check_constraint_type(item.constraint_type)
                key = (item.atom_index, item.constraint_type)
                if key in seen:
                    raise ValueError("FNC neighbourが重複しています: atom=%d" % atom_index)
                seen.add(key)
                if require_reciprocal:
                    reverse = FncNeighbour(atom_index, item.constraint_type)
                    if reverse not in self._atoms[item.atom_index]:
                        raise ValueError(
                            "FNC pairが相互登録されていません: %d-%d type=%d"
                            % (atom_index, item.atom_index, item.constraint_type)
                        )

    def as_pairs(self, *, unique: bool = True) -> List[Tuple[int, int, int]]:
        """登録済みの近接関係を原子対のリストとして取得する。

        Args:
            unique: True なら、登録元の原子番号が相手より大きいレコードを除く。
                相互登録したペアは小さい原子番号からの向きだけが返る。

        Returns:
            各要素が ``(登録元原子番号, 相手原子番号, 制約タイプ番号)`` のリスト。
        """
        result: List[Tuple[int, int, int]] = []
        for atom_index in range(1, self._atom_count + 1):
            for item in self._atoms[atom_index]:
                if unique and atom_index > item.atom_index:
                    continue
                result.append((atom_index, item.atom_index, item.constraint_type))
        return result

    def _check_atom_index(self, atom_index: int) -> int:
        """RMC 原子番号が設定済みの原子範囲に入るか確認する。

        Args:
            atom_index: 1 始まりの RMC 原子番号。

        Returns:
            整数に変換した原子番号。

        Raises:
            ValueError: 原子番号が 1 から総原子数までの範囲外の場合。
        """
        value = int(atom_index)
        if value < 1 or value > self._atom_count:
            raise ValueError("RMC atom indexが範囲外です: %d" % value)
        return value

    def _check_constraint_type(self, constraint_type: int) -> int:
        """距離範囲表に制約タイプが登録済みか確認する。

        Args:
            constraint_type: 検査する 1 始まりの制約タイプ番号。

        Returns:
            整数に変換した制約タイプ番号。

        Raises:
            ValueError: 指定したタイプが未定義の場合。
        """
        value = int(constraint_type)
        if value not in self._ranges:
            raise ValueError("未定義のFNC constraint_typeです: %d" % value)
        return value

    def _append_unique(self, atom_index: int, neighbour: FncNeighbour) -> None:
        """同じ方向の近接登録の重複を避けて追加する。

        Args:
            atom_index: 追加先の RMC 原子番号。
            neighbour: 相手原子番号と制約タイプを持つ近接レコード。

        Raises:
            ValueError: 同じ相手が異なる制約タイプで登録済みの場合。
        """
        from operator import attrgetter

        current = self._atoms[atom_index]
        for item in current:
            if item.atom_index == neighbour.atom_index:
                if item.constraint_type != neighbour.constraint_type:
                    raise ValueError(
                        "同じFNC pairへ異なるconstraint_typeを重複指定しています。"
                    )
                return
        current.append(neighbour)
        current.sort(key=attrgetter("atom_index", "constraint_type"))

    @staticmethod
    def _unique_neighbours(values: Iterable[FncNeighbour]) -> List[FncNeighbour]:
        """同じ原子番号と制約タイプを持つ近接登録をまとめる。

        Args:
            values: 集約する近接レコードの列。

        Returns:
            重複を除き、原子番号と制約タイプの順に整列したリスト。
        """
        from operator import attrgetter

        result: List[FncNeighbour] = []
        seen = set()
        for item in values:
            key = (item.atom_index, item.constraint_type)
            if key not in seen:
                seen.add(key)
                result.append(item)
        result.sort(key=attrgetter("atom_index", "constraint_type"))
        return result

    def _write_if_requested(self, auto_write: Optional[bool]) -> None:
        """自動保存設定に従ってファイルへ書き出す。

        Args:
            auto_write: 直ちに FNC を保存するか。None の場合はインスタンスの設定に従う。
        """
        if auto_write is None:
            enabled = self._auto_write
        else:
            enabled = bool(auto_write)
        if enabled:
            self.write()


def main() -> None:
    """SiO2 の小さな例を用いて ``sample.fnc`` を生成する。

    実運用では、``atom_count`` と RMC 原子 index の組を対象構造に合わせて
    置き換える。ここでは 1--2 と 1--3 を同じ距離制約タイプで相互登録する。
    """
    fnc = RmcPotDatFnc("sample", atom_count=3, auto_write=False)
    fnc.set_title("SiO2 sample FNC", auto_write=False)
    fnc.set_distance_range(1, 1.40, 1.90, auto_write=False)
    fnc.add_pairs([(1, 2, 1), (1, 3, 1)], auto_write=False)
    fnc.write()
    print("generated: sample.fnc")


if __name__ == "__main__":
    main()
