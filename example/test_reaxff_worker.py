#!/usr/bin/env python
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""インストール済みの ReaxFF worker を小さな周期系で単体試験する。

Usage:
    python example/test_reaxff_worker.py /path/to/Zhang-2024-S3.ffield

Zhang らの係数ファイルは原著補足の節 S3 を使う。
Yingchun Zhang, Xiandong Liu, Adri C. T. van Duin, Xiancai Lu,
Evert Jan Meijer, "Development and validation of a general-purpose ReaxFF
reactive force field for earth material modeling", J. Chem. Phys. 160,
094103 (2024), DOI: 10.1063/5.0194486. 式 (1) は全エネルギーの構成を示す。
座標は通信試験用の合成配置。照合先は同じ係数を使う ReaxffPotential。
"""

import argparse
import json
from math import isclose, isfinite
from pathlib import Path
import socket
import subprocess
import sys

import numpy as np


_TIMEOUT_SECONDS = 60
_ENERGY_TOLERANCE = 1e-8  # kcal/mol


def _exchange(connection, responses, request):
    """1件を送り、標準出力から対応する JSON 応答を読む。"""
    message = json.dumps(request, allow_nan=False) + "\n"
    connection.sendall(message.encode("utf-8"))
    line = responses.readline()
    if not line:
        raise RuntimeError("Worker closed the connection before replying")
    reply = json.loads(line)
    if not isinstance(reply, dict):
        raise RuntimeError(f"Unexpected worker reply: {reply!r}")
    if "error" in reply:
        raise RuntimeError(f"Worker returned an error: {reply['error']}")
    return reply


def _worker_energies(settings, configurations):
    """同じ worker に配置を順に送り、EOF で正常に終了させる。"""
    parent, child = socket.socketpair()
    process = None
    responses = None
    try:
        parent.settimeout(_TIMEOUT_SECONDS)
        process = subprocess.Popen(
            [sys.executable, "-X", "utf8", "-m", "rmc_util.runners.reaxff_worker"],
            stdin=child,
            stdout=child,
        )
        child.close()
        responses = parent.makefile("r", encoding="utf-8")
        ready = _exchange(parent, responses, settings)
        if ready != {"status": "ready"}:
            raise RuntimeError(f"Unexpected initialization reply: {ready!r}")

        energies = []
        for positions in configurations:
            reply = _exchange(parent, responses, {"positions": positions.tolist()})
            energy = reply.get("energy_kcal_mol")
            if type(energy) not in (int, float) or not isfinite(energy):
                raise RuntimeError(f"Invalid energy reply: {reply!r}")
            energies.append(float(energy))

        parent.shutdown(socket.SHUT_WR)
        status = process.wait(timeout=_TIMEOUT_SECONDS)
        if status != 0:
            raise RuntimeError(f"Worker exited with status {status}")
        if responses.readline():
            raise RuntimeError("Worker returned an unsolicited reply")
        return energies
    finally:
        if process is not None and process.poll() is None:
            process.kill()
            process.wait()
        if responses is not None:
            responses.close()
        parent.close()
        child.close()


def main() -> int:
    """Si(OH)₄ の2配置を直接評価し、同一 worker の A → B → A と照合する。"""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("ffield", type=Path, help="Zhang らの節 S3 の ReaxFF 係数ファイル")
    args = parser.parse_args()
    if not args.ffield.is_file():
        parser.error(f"ReaxFF parameter file not found: {args.ffield}")

    from rmc_util.potential_reaxff import ReaxffPotential

    force_field = args.ffield.resolve()
    cell = 24.0 * np.eye(3)
    center = np.array([12.0, 12.0, 12.0])
    directions = np.array(
        [[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]],
    ) / np.sqrt(3.0)
    oxygen = center + 1.62 * directions
    hydrogen = oxygen + 0.97 * directions
    positions_a = np.vstack((center, oxygen, hydrogen))
    positions_b = positions_a.copy()
    positions_b[5] += 0.05 * directions[0]  # 最初の O–H を 0.05 Å 伸ばす
    symbols = ["Si"] + ["O"] * 4 + ["H"] * 4
    total_charge = 0.0

    settings = {
        "force_field_path": str(force_field),
        "symbols": symbols,
        "cell": cell.tolist(),
        "total_charge": total_charge,
    }
    worker_a, worker_b, worker_repeat = _worker_energies(
        settings,
        (positions_a, positions_b, positions_a),
    )
    evaluator = ReaxffPotential(force_field)
    direct_a, _ = evaluator.evaluate(
        symbols, positions_a, cell, total_charge=total_charge,
    )
    direct_b, _ = evaluator.evaluate(
        symbols, positions_b, cell, total_charge=total_charge,
    )
    direct_delta = direct_b - direct_a
    worker_delta = worker_b - worker_a
    if not isfinite(direct_delta):
        raise RuntimeError("Direct evaluation returned a non-finite energy difference")
    if abs(direct_delta) <= _ENERGY_TOLERANCE:
        raise RuntimeError(
            "The displacement did not produce a resolvable energy difference",
        )

    for label, actual, expected in (
        ("A", worker_a, direct_a),
        ("B", worker_b, direct_b),
        ("A repeated", worker_repeat, worker_a),
        ("delta U (B - A)", worker_delta, direct_delta),
    ):
        if not isclose(actual, expected, rel_tol=0.0, abs_tol=_ENERGY_TOLERANCE):
            raise RuntimeError(
                f"{label}: worker={actual:.12g}, expected={expected:.12g} kcal/mol",
            )
        print(f"{label}: {actual:.12g} kcal/mol")

    print("ReaxFF worker check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
