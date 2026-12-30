#!/usr/bin/env python
"""
K.NAKADA, kengo.nakada@gmail.com
RMC_POT *.dat の固定形式 / 自由形式 自動切替ラッパークラス。
"""

import time
import shutil
from dataclasses import dataclass
from itertools import islice
from math import isfinite, pi, sqrt
from pathlib import Path
from typing import Any, Dict, List, Optional, Union, Tuple, Callable, Sequence

# from rmc_dft.config import Config
# from rmc_dft.rmc_pot.rmc_pot_dat_free import RmcPotDatFree
# from rmc_dft.rmc_pot.rmc_pot_dat_fixed import RmcPotDatFixed
from rmc_util.config import Config
from rmc_util.rmc_pot_dat_free import RmcPotDatFree
from rmc_util.rmc_pot_dat_fixed import RmcPotDatFixed
from x_logger import XLogger


class RmcPotDat:
    """固定形式と自由形式の RmcPotDat を統一して扱う透明なラッパークラス。

    FNC のモードと追加オプションは ``get_fnc_switch()``、
    ``set_fnc_switch()``、``get_fnc_options()`` で扱う。これらは固定形式と
    自由形式で同じシグネチャを持つ。DAT に書くオプション表記やモードの
    切替条件は形式によって異なる。

    モード 1～3 で使う ``.fnc`` の距離範囲は
    ``get_fnc_distance_ranges()`` と ``set_fnc_distance_ranges()`` で、
    DAT の形式に関係なく同じように読み書きできる。

    Notes:
        既定の ``auto_write=True`` で設定用 setter を使うと、変更した DAT を
        その場で保存し、同じオブジェクトに読み戻す。最後の ``write()`` は不要。
        ``auto_write=False`` の設定は、
        ``write()`` でまとめて保存する。

        自由形式の複数の実験・制約は、既存の番号を指定して個別に更新できる。
        実験ファイルの指定には対象の実験セクションが、外部重みの選択には
        対応する実験ファイルが必要。同じ X 線データの係数を内部計算と
        ファイル読み込みで切り替える場合は、最後の指定が有効になる。
    """

    def __init__(
        self,
        config: Optional[Config] = None,
        logger: Optional[XLogger] = None,
        *,
        cfg_name: Optional[str] = None,
        auto_write: bool = True,
        use_free_format: Optional[bool] = None,
    ) -> None:
        """RmcPotDat ラッパーを生成する。

        Args:
            config: Config インスタンス。
            logger: XLogger インスタンス。
            cfg_name: *.dat の拡張子を除いたファイル名。
            auto_write: DAT の即時保存。各 setter で個別の指定を省略した場合に
                適用する。True（既定）なら最後の write() は不要。False なら
                最後に write() で保存する。
            use_free_format: 新規 *.dat 作成時に使う既定形式。
                True は自由形式、False は固定形式、None は自由形式を既定とする。

        Notes:
            コンストラクタでは *.dat の読込み・生成を行わない。
            実際の初期化は init() で行う。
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
        if use_free_format is None:
            self._use_free_format = True
        else:
            self._use_free_format = use_free_format
        self._impl: Optional[Union[RmcPotDatFree, RmcPotDatFixed]] = None

    def set_free_format(self, use_free_format: bool) -> None:
        """新規 ``*.dat`` 作成時に使用する形式を設定する。

        初期化前は保持中の形式指定を更新する。初期化後は現在の ``*.dat`` の
        形式を変更せず、実際に使用している形式をログへ出力する。
        """
        if self._impl is None:
            self._use_free_format = use_free_format
            return

        if self.is_free_format:
            format_name = "自由形式"
        else:
            format_name = "固定形式"
        self._logger.info(
            f"[rmc_pot_dat] 初期化済みの {self._cfg_name}.dat を使用します。"
            f"形式は {format_name} です。"
        )

    def set_cfg_name(self, cfg_name: str) -> None:
        """読み書き対象の構成名を変更する。

        初期化前はラッパーが保持する名前だけを変更する。初期化後は内部実装にも
        同じ名前を反映する。
        """
        self._cfg_name = cfg_name
        self._config.cfg_name = cfg_name
        if self._impl is not None:
            self._impl.set_cfg_name(cfg_name)

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def init(
        self,
        *,
        use_free_format: Optional[bool] = None,
        prefer_existing: bool = True,
        use_template: bool = True,
    ) -> None:
        """*.dat を読み込むか、各形式クラスの初期値から新規作成する。

        Args:
            use_free_format: 明示する形式。既存 DAT と異なる場合は ValueError。
                None なら、既存の形式または新規作成時の既定形式を使う。
            prefer_existing: 既存 *.dat がある場合に既存ファイルを優先する。
                既存 DAT を開いて表ポテンシャルを登録するときは、True で
                保存済みの表設定と参照ファイルが必要。False の場合は既存ファイルを
                バックアップし、指定形式の初期値で作り直す。
            use_template: 自由形式を新規生成する際に既定の設定を格納する。
                False は設定項目を持たない自由形式 DAT を準備する。

        Notes:
            Config は新規 DAT の初期値として使う。既存 DAT は読み込んだ値を保持し、
            開くだけでは保存しない。新規作成でも auto_write=False の場合は
            メモリ上で初期化し、write() まで保存先の DAT を変更しない。
        """
        # 初期化済みなら編集中の内容を維持する。形式が明示された場合は、
        # 読込み済みの形式と一致することを確認してから戻る。
        if self._impl is not None:
            if use_free_format is not None and use_free_format != self.is_free_format:
                raise ValueError(
                    f"指定形式が初期化済みの {self._cfg_name}.dat と異なります。"
                )
            if self.is_free_format:
                format_name = "自由形式"
            else:
                format_name = "固定形式"
            self._logger.info(
                f"[rmc_pot_dat] {self._cfg_name}.dat は初期化済みです。"
                f"形式は {format_name} です。"
            )
            return

        target_path = Path(f"{self._cfg_name}.dat")

        # 既存 DAT を使う経路では、ファイルから判定した形式で編集クラスを選ぶ。
        # 明示指定と食い違う場合は、編集クラスにファイルを渡す前に止める。
        if target_path.exists() and prefer_existing:
            is_free = self._detect_if_free_format(target_path)
            if use_free_format is not None and use_free_format != is_free:
                raise ValueError(f"指定形式が既存の {target_path.name} と異なります。")
            if is_free:
                format_name = "自由形式"
            else:
                format_name = "固定形式"
            self._logger.info(
                f"[rmc_pot_dat] 既存 {target_path.name} を使用します。形式は {format_name} です。"
            )
        else:
            # 新規作成の形式には、今回の明示指定を既定形式より優先する。
            if use_free_format is not None:
                self._use_free_format = use_free_format
            is_free = self._use_free_format
            if target_path.exists():
                backup_path = target_path.with_suffix(target_path.suffix + ".bak_init")
                shutil.copy2(target_path, backup_path)
                self._logger.info(
                    f"[rmc_pot_dat] 既存 {target_path.name} を {backup_path.name} に退避しました。"
                )
            if is_free:
                format_name = "自由形式"
            else:
                format_name = "固定形式"
            self._logger.info(
                f"[rmc_pot_dat] {target_path.name} を {format_name} の初期値から作成します。"
            )

        if is_free:
            self._impl = RmcPotDatFree(
                config=self._config,
                logger=self._logger,
                cfg_name=self._cfg_name,
                auto_write=self._auto_write,
                prefer_existing=prefer_existing and target_path.exists(),
                _create_new=not prefer_existing,
                _use_template=use_template,
            )
        else:
            if not use_template:
                self._logger.warning(
                    f"[rmc_pot_dat] The fixed format requires its initial records: {target_path}"
                )
            self._impl = RmcPotDatFixed(
                config=self._config,
                logger=self._logger,
                cfg_name=self._cfg_name,
                auto_write=self._auto_write,
                prefer_existing=prefer_existing and target_path.exists(),
                _create_new=not prefer_existing,
            )

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def set_last_gen(
        self,
        last_gen: int,
        *,
        save_time: Optional[float] = None,
        auto_write: Optional[bool] = None,
    ) -> None:
        """候補の生成回数で停止条件を設定する。

        Args:
            last_gen: 生成する候補の回数。後で棄却された候補も含む。
            save_time: 途中保存の間隔（分）。省略時は現在の値を維持する。
            auto_write: 即時保存の指定。省略時はインスタンス設定に従う。
        """
        if type(last_gen) is not int or last_gen <= 0:
            raise ValueError("last_gen は正の整数を指定してください。")
        if save_time is not None and (not isfinite(save_time) or save_time < 0):
            raise ValueError("save_time は 0 以上の有限な値を指定してください。")
        self._ensure_initialized()._set_last_gen(
            last_gen,
            save_time=save_time,
            auto_write=auto_write,
        )

    def set_exp_filename(
        self,
        path: Union[str, Path],
        *,
        columns: Optional[Sequence[int]] = None,
        point_range: Optional[Tuple[int, int]] = None,
        exp_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> Optional[bool]:
        """DAT の実験ファイルを選び、必要に応じて列順を指定する。

        Args:
            path: 実験ファイル。相対パスは計算ディレクトリを基準とする。
            columns: 元ファイルの1始まりの列番号を出力順に並べる。
                省略時は元ファイルをそのまま参照する。
            point_range: 1 始まりで両端を含む使用点範囲。通常は set_exp_range()
                で指定する。省略時は既存の範囲を保持する。
            exp_index: 全 [ EXP ] 中の0始まりの番号。固定形式は先頭（0）。
            auto_write: DAT の即時保存。省略時はインスタンスの既定に従う。

        Notes:
            列を指定すると、元ファイルは保持し、計算ディレクトリに列順を
            反映した別ファイルを書いて DAT の参照先にする。点番号は変えない。
            auto_write は DAT の保存を制御する。変換した実験ファイルはその場で保存する。
        """
        if columns is None and point_range is None:
            return self._ensure_initialized().set_exp_filename(
                path,
                exp_index=exp_index,
                auto_write=auto_write,
            )

        filename = Path(path)
        title, rows = self._read_exp_file(filename)
        # 使用点は通常 set_exp_range() で指定する。従来の呼び出しも同じ setter へ渡す。
        if point_range is not None:
            first, last = point_range
            if type(first) is not int or type(last) is not int:
                raise ValueError("point_range は1始まりの整数で指定してください。")
            if first < 1 or last < first or last > len(rows):
                raise ValueError(f"point_range は1から{len(rows)}までの昇順で指定してください。")
        editor = self._ensure_initialized()
        editor._check_exp_index(exp_index)

        if columns is not None:
            rows = self._select_exp_columns(rows, columns)
            filename = self._write_exp_columns(filename, title, rows, "columns")

        result = editor.set_exp_filename(
            filename,
            exp_index=exp_index,
            auto_write=False,
        )
        if point_range is not None:
            editor.set_exp_range(first, last, exp_index=exp_index, auto_write=False)
        if auto_write is None:
            auto_write = self._auto_write
        if auto_write:
            editor.write()
        return result

    def set_xray_weights(
        self,
        path: Optional[Union[str, Path]] = None,
        *,
        weight_columns: Optional[Sequence[int]] = None,
        number_of_types: Optional[int] = None,
        xrd_index: int = 0,
        sum_tolerance: float = 1e-5,
        auto_write: Optional[bool] = None,
    ) -> None:
        """登録済みの X 線 F(Q) データの右列を部分散乱重みとして使う。

        Args:
            path: v0.1.19 の互換引数。通常は set_exp_filename() でファイルを指定する。
            weight_columns: 現在のファイルの右列だけを1から数え、使う順に指定する。
                Q と実験値の2列は維持する。省略時は現在の係数列をそのまま使う。
            number_of_types: 検証する原子型数。省略時は右列の数が上三角のペア数か確認する。
            xrd_index: XRD セットだけを数えた 0 始まりの番号。固定形式は先頭のみ。
            sum_tolerance: 各 Q で係数の合計が 1 となる絶対許容差。
            auto_write: 即時保存の指定。省略時はインスタンスの既定に従う。

        Notes:
            通常は set_exp_filename() で対象の実験ファイルを先に指定する。
            ファイルは全点・全列を読み、右列を検証する。係数の型順は CFG と揃える。
            列順を変える場合は別ファイルを作る。
        """
        if type(xrd_index) is not int or xrd_index < 0:
            raise ValueError("xrd_index は 0 以上の整数を指定してください。")

        # v0.1.19 の呼び出しでは、元ファイルを DAT 初期化前に読む。
        filename = None
        if path is not None:
            filename = Path(path)
            invalid_filename = "!" in str(filename)
            if not invalid_filename:
                for char in str(filename):
                    if char.isspace():
                        invalid_filename = True
                        break
            if invalid_filename:
                raise ValueError(f"DAT に書く実験ファイル名に空白または ! を使えません: {path}")
            title, rows = self._read_exp_file(filename)
            if weight_columns is None:
                    self._set_xray_weights_validate_rows(rows, number_of_types, sum_tolerance)

        editor = self._ensure_initialized()
        exp_index = editor._xray_exp_index(xrd_index, read_coeffs=True)
        if filename is None:
            current = editor.get_exp_filename(exp_index=exp_index)
            if not current:
                raise ValueError("DAT に実験ファイル名を設定してください。")
            filename = Path(current)
            title, rows = self._read_exp_file(filename)
        if weight_columns is not None:
            # 係数の1列目は実験ファイルの3列目。現在の Q と実験値を先頭に残す。
            self._validate_column_numbers(weight_columns, minimum_count=1)
            columns = [1, 2]
            for column in weight_columns:
                columns.append(column + 2)
            rows = self._select_exp_columns(rows, columns)
        if path is None or weight_columns is not None:
            self._set_xray_weights_validate_rows(rows, number_of_types, sum_tolerance)
        if weight_columns is not None:
            filename = self._write_exp_columns(filename, title, rows, "weights")

        filename_changed = path is not None or weight_columns is not None
        if filename_changed:
            editor.set_exp_filename(filename, exp_index=exp_index, auto_write=False)
        if isinstance(editor, RmcPotDatFree):
            editor._set_xray_read_coeffs(exp_index, read_coeffs=True)
        elif not filename_changed:
            # 固定形式は係数モードのレコードがない。参照先を変えない場合は検証だけを行う。
            return
        if auto_write is None:
            auto_write = self._auto_write
        if auto_write:
            editor.write()

    def set_calculated_xray_weights(
        self,
        cal: bool = False,
        *,
        xrd_index: int = 0,
        auto_write: Optional[bool] = None,
    ) -> None:
        """X 線 F(Q) の部分散乱重みを RMC_POT で計算するか設定する。

        Args:
            cal: 第1引数。True で RMC_POT が計算する。
                False（既定）で実験ファイルの右列を使う。
            xrd_index: XRD セットだけを数えた 0 始まりの番号。
            auto_write: 即時保存の指定。省略時はインスタンスの既定に従う。

        Notes:
            このメソッドは係数の取得方法を DAT に設定する。係数は RMC_POT の
            実行時に、原子散乱因子と CFG の型別濃度から計算される。
            自由形式の元素記号と CFG の型順を揃える。実験ファイル名と内容は
            保持する。set_calculated_xray_weights(True) は、set_xray_weights() で
            ファイルの係数を指定済みの場合にも RMC_POT の計算に切り替える。
            固定形式で呼ぶと警告を出して設定を維持する。
        """
        if type(xrd_index) is not int or xrd_index < 0:
            raise ValueError("xrd_index は 0 以上の整数を指定してください。")

        editor = self._ensure_initialized()
        if isinstance(editor, RmcPotDatFixed):
            self._logger.warning("[rmc_pot_dat] Fixed-format XRD always reads scattering weights.")
            return

        read_coeffs = not cal
        exp_index = editor._xray_exp_index(xrd_index, read_coeffs=read_coeffs)
        # 明示された係数モードを適用する。実験ファイルの右列はそのまま残す。
        editor._set_xray_read_coeffs(exp_index, read_coeffs=read_coeffs)
        if auto_write is None:
            auto_write = self._auto_write
        if auto_write:
            editor.write()

    @staticmethod
    def _read_exp_file(path: Path) -> Tuple[str, List[Tuple[float, ...]]]:
        """実験ファイルの点数と全数値列を読み込む。"""
        lines = path.read_text(encoding="utf-8").splitlines()
        try:
            point_count = int(lines[0].split("!", 1)[0].split()[0])
        except (ValueError, IndexError) as error:
            raise ValueError(f"{path}: 1行目に正の実験点数が必要です。") from error
        if point_count < 1:
            raise ValueError(f"{path}: 1行目の実験点数は正の値が必要です。")
        if len(lines) < 2:
            raise ValueError(f"{path}: 2行目にタイトル行が必要です。")

        while len(lines) > 2 and not lines[-1].strip():
            lines.pop()
        if len(lines) - 2 != point_count:
            raise ValueError(
                f"{path}: 1行目の点数 {point_count} と実データ {len(lines) - 2} 行が一致しません。"
            )

        rows = []
        for line_number, line in enumerate(lines[2:], start=3):
            tokens = line.split("!", 1)[0].split()
            try:
                values_items = []
                for token in tokens:
                    values_items.append(float(token))
                values = tuple(values_items)
            except ValueError as error:
                raise ValueError(f"{path}:{line_number}: 数値を読み込めません。") from error
            invalid_row = len(values) < 2
            if not invalid_row:
                for value in values:
                    if not isfinite(value):
                        invalid_row = True
                        break
            if invalid_row:
                raise ValueError(f"{path}:{line_number}: 有限の数値が2列以上必要です。")
            rows.append(values)
        return lines[1], rows

    @staticmethod
    def _validate_column_numbers(columns: Sequence[int], minimum_count: int) -> None:
        """出力列に使う1始まりの番号を検証する。"""
        if len(columns) < minimum_count:
            raise ValueError(f"列番号は{minimum_count}件以上指定してください。")
        for column in columns:
            if type(column) is not int or column < 1:
                raise ValueError("列番号は1始まりの整数を指定してください。")
        if len(set(columns)) != len(columns):
            raise ValueError("同じ列番号は複数指定できません。")

    @classmethod
    def _select_exp_columns(
        cls,
        rows: List[Tuple[float, ...]],
        columns: Sequence[int],
    ) -> List[Tuple[float, ...]]:
        """指定した列だけを指定順に並べる。"""
        cls._validate_column_numbers(columns, minimum_count=2)
        last_column = max(columns)
        selected_rows = []
        for line_number, row in enumerate(rows, start=3):
            if len(row) < last_column:
                raise ValueError(f"{line_number}行目に指定した{last_column}列目がありません。")
            selected_values = []
            for column in columns:
                selected_values.append(row[column - 1])
            selected_rows.append(tuple(selected_values))
        return selected_rows

    @staticmethod
    def _write_exp_columns(
        source: Path,
        title: str,
        rows: List[Tuple[float, ...]],
        role: str,
    ) -> Path:
        """元データと既存ファイルを保持し、変換済みの実験ファイルを用意する。"""
        lines = [str(len(rows)), title]
        for row in rows:
            fields = []
            for value in row:
                fields.append(str(value))
            lines.append(" ".join(fields))
        data = "\n".join(lines) + "\n"
        stem = "".join(source.stem.split()).replace("!", "_")
        target = Path(f"{stem}_{role}{source.suffix}")
        copy_number = 1
        while True:
            try:
                stream = target.open("x", encoding="utf-8")
                break
            except FileExistsError:
                if target.is_file() and target.read_bytes() == data.encode("utf-8"):
                    return target
                copy_number += 1
                target = Path(f"{stem}_{role}_{copy_number}{source.suffix}")
        try:
            try:
                stream.write(data)
            finally:
                stream.close()
        except OSError:
            target.unlink()
            raise
        return target

    @staticmethod
    def _set_xray_weights_validate_rows(
        rows: List[Tuple[float, ...]],
        number_of_types: Optional[int],
        sum_tolerance: float,
    ) -> None:
        """外部重みとして使うときに、Q と上三角係数を検証する。"""
        if not isfinite(sum_tolerance) or sum_tolerance < 0:
            raise ValueError("sum_tolerance は有限の非負値を指定してください。")
        if number_of_types is None:
            # t(t+1)/2 を逆算し、下の列数チェックで過不足を判定する。
            coefficient_count = len(rows[0]) - 2
            number_of_types = (int(sqrt(8 * coefficient_count + 1)) - 1) // 2
        if type(number_of_types) is not int or number_of_types < 1:
            raise ValueError("外部重みには原子型順で部分散乱係数の列が必要です。")

        column_count = 2 + number_of_types * (number_of_types + 1) // 2
        previous_q = 0.0
        for line_number, values in enumerate(rows, start=3):
            if len(values) != column_count:
                raise ValueError(
                    f"{line_number}行目: {column_count} 列が必要です（実際は {len(values)} 列）。"
                )
            q = values[0]
            if q <= previous_q:
                raise ValueError(f"{line_number}行目: Q は正で昇順にしてください（Q={q}）。")
            weight_sum = sum(values[2:])
            if not isfinite(weight_sum) or abs(weight_sum - 1.0) > sum_tolerance:
                raise ValueError(
                    f"{line_number}行目: Q={q} の部分重みの和は {weight_sum:.8g} です。"
                )
            previous_q = q

    def set_density_from_sphere_radius(
        self,
        sphere_radius_angstrom: float,
        *,
        auto_write: Optional[bool] = None,
    ) -> None:
        """原子系 CFG v3 の総原子数と指定球半径から、DAT の数密度だけを設定する。

        Args:
            sphere_radius_angstrom: 密度を求める球半径 [Å]。
            auto_write: 即時保存の指定。省略時はインスタンスの既定に従う。

        Notes:
            DAT の半径欄は保持する。RMC_POT v2023.1 では数密度と半径の
            不一致が許容差を超えると、実行時に数密度から有効半径を決め直す。
        """
        density = self._sphere_number_density(sphere_radius_angstrom)
        self._ensure_initialized().set_density(density, auto_write=auto_write)

    def set_sphere_radius(
        self,
        sphere_radius_angstrom: float,
        *,
        recentre: bool = False,
        auto_write: Optional[bool] = None,
    ) -> None:
        """固定・自由の DAT に球半径と対応する数密度を設定する。

        Args:
            sphere_radius_angstrom: 書き込む球半径 [Å]。
            recentre: 初期配置の中心合わせを指定する。
            auto_write: 即時保存の指定。省略時はインスタンスの既定に従う。

        Notes:
            密度は原子系 CFG v3 の総原子数と指定球半径から求める。
            原子座標を読むのは RMC_POT の実行時。球に収まらない場合は、
            RMC_POT が有効半径を保って全原子の座標を一律に縮める。
            固定形式の自動配置は、追加の拘束レコードがない実験0件または
            標準の X 線1件の入力に対応する。
            数密度を別途明示する場合は、このメソッドの後に set_density() を呼ぶ。
            実行には NOPER ビルドを選び、動径ビン幅・シフト・xmax を別途設定する。
        """
        density = self._sphere_number_density(sphere_radius_angstrom)
        editor = self._ensure_initialized()
        if isinstance(editor, RmcPotDatFixed):
            editor._set_sphere_radius(sphere_radius_angstrom, recentre=recentre)
        else:
            editor.set_non_periodic(
                sphere_radius_angstrom,
                recentre=recentre,
                auto_write=False,
            )
        # 形式別の半径レコードと数密度が揃ってから保存する。
        editor.set_density(density, auto_write=auto_write)

    def _sphere_number_density(self, sphere_radius_angstrom: float) -> float:
        """原子系 CFG v3 の総原子数と指定球半径から数密度 [Å⁻³] を求める。"""
        radius = float(sphere_radius_angstrom)
        if not isfinite(radius) or radius <= 0:
            raise ValueError("球半径は有限の正の値 [Å] を指定してください。")

        # CFG の箱寸法は使わない。原子系ではヘッダー8行目の総数を N とする。
        cfg_path = Path(f"{self._cfg_name}.cfg")
        stream = cfg_path.open(encoding="utf-8")
        try:
            header = list(islice(stream, 10))
        finally:
            stream.close()
        try:
            if "Version 3 format configuration file" not in header[0]:
                raise ValueError("CFG v3 が必要です。")
            if int(header[9].split()[0]) != 1:
                raise ValueError("1サイトの原子系 CFG が必要です。")
            atom_count = int(header[7].split()[0])
            if atom_count <= 0:
                raise ValueError("原子数は正である必要があります。")
            volume = (4.0 / 3.0) * pi * radius**3
            if not isfinite(volume) or volume <= 0:
                raise ValueError("球体積が数値範囲外です。")
            density = atom_count / volume
            if not isfinite(density) or density <= 0:
                raise ValueError("数密度が数値範囲外です。")
            return density
        except (IndexError, ValueError, OverflowError) as error:
            raise ValueError(f"{cfg_path}: {error}") from error

    @staticmethod
    def _detect_if_free_format(path: Path) -> bool:
        """ファイル先頭行を見て自由形式(#002/#003)かどうか判定する。"""
        try:
            with open(path, "r", encoding="utf-8") as f:
                first_line = f.readline().strip()
                return first_line in {"#002", "#003"}
        except Exception:
            return False

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    @classmethod
    def validate_lammps_shik_input_file(
        cls,
        cfg_name: str,
        logger: Optional[XLogger] = None,
    ) -> None:
        """起動対象の自由形式 DAT を読み、選択した SHIK の係数ファイルを確認する。"""
        if cls._detect_if_free_format(Path(f"{cfg_name}.dat")):
            editor = RmcPotDatFree(cfg_name=cfg_name, logger=logger, auto_write=False)
            editor.validate_lammps_shik_input()

    @property
    def is_free_format(self) -> bool:
        """現在使用中の実体が自由形式かどうかを返す。

        未初期化の場合は、既存 ``*.dat`` の読込みまたは初期ファイル生成を
        遅延実行してから判定する。
        """
        return isinstance(self._ensure_initialized(), RmcPotDatFree)

    def _ensure_initialized(self) -> Union[RmcPotDatFree, RmcPotDatFixed]:
        """必要な場合だけ初期化して、形式別の編集オブジェクトを返す。"""
        if self._impl is None:
            self.init()
        if self._impl is None:
            raise RuntimeError("RmcPotDat の初期化に失敗しました。")
        return self._impl

    # modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
    def __getattr__(self, name: str) -> Any:
        """未定義の公開属性・メソッドを形式別の実装へ転送する。

        ``init()`` が明示的に呼ばれていない場合は、最初の getter/setter 等の
        呼出時に遅延初期化する。
        """
        if name.startswith("_"):
            raise AttributeError(name)
        # 廃止した名前へのアクセスで DAT を遅延生成しない。
        if not hasattr(RmcPotDatFree, name) and not hasattr(RmcPotDatFixed, name):
            raise AttributeError(name)
        return getattr(self._ensure_initialized(), name)


def main() -> None:
    """SiO₂ の基本設定を書き込む利用例。

    Notes:
        ``sample_dat.dat`` が存在しない場合は固定形式で作成する。
        既存 DAT がある場合はその形式を引き継ぐ。
    """
    dat = RmcPotDat(
        cfg_name="sample_dat",
        auto_write=False,
        use_free_format=False,  # 新規 DAT は固定形式。
    )
    dat.set_comment("SiO2 sample", auto_write=False)
    dat.set_density(0.0665715652, auto_write=False)
    dat.set_cutoffs([1.9, 1.1, 1.9], auto_write=False)
    dat.write()
    print("generated: sample_dat.dat")


if __name__ == "__main__":
    main()
