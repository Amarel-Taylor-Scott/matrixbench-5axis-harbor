#!/usr/bin/env python3
"""Unified open-source CLI (`matrixbench`) for compiling, verifying, and link-auditing 5-axis Harbor benchmarks."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from universal_matrix_engine import UniversalMatrixGrid, compile_matrix_harbor_suite  # noqa: E402


def cmd_compile() -> int:
    grid = UniversalMatrixGrid.from_file(ROOT / "config" / "matrix_benchmark_grid.json")
    manifest = compile_matrix_harbor_suite(
        grid_path=ROOT / "config" / "matrix_benchmark_grid.json",
        payloads_path=ROOT / "config" / "matrix_families_payload.json",
        output_dir=ROOT / "tasks",
    )
    print(
        json.dumps(
            {"status": "compiled", "suite_id": manifest["suite_id"], "total_tasks": manifest["total_tasks"]},
            indent=int(grid.runtime["json_indent"]),
        )
    )
    return 0


def cmd_verify() -> int:
    r = subprocess.run([sys.executable, "-m", "pytest", "-v", str(ROOT / "tests" / "test_matrix_benchmark_gates.py")])
    return r.returncode


def cmd_audit_links(target: str) -> int:
    grid = UniversalMatrixGrid.from_file(ROOT / "config" / "matrix_benchmark_grid.json")
    rt = grid.runtime
    ok_code = int(rt["http_ok_code"])
    timeout_s = int(rt["link_audit_timeout_sec"])
    read_n = int(rt["link_audit_read_bytes"])
    workers = int(rt["link_audit_workers"])

    p = Path(target)
    if p.suffix.lower() == ".pdf":
        raw = subprocess.check_output(["pdftotext", str(p), "-"], text=True)
        raw_bytes = p.read_bytes()
        pdf_uris = [u.decode("utf-8", "replace") for u in re.findall(rb"/URI\s*\((https://[^)]+)\)", raw_bytes)]
        urls = sorted(set(pdf_uris + re.findall(r"https://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]+", raw)))
    else:
        raw = p.read_text(encoding="utf-8", errors="replace")
        urls = sorted(set(re.findall(r"https://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]+", raw)))
    cleaned = sorted(set(u.rstrip('.,;:)"\'<>]*') for u in urls if "w3.org" not in u and "img.shields.io" not in u))
    ctx = ssl.create_default_context()

    def probe(u: str) -> tuple[int, str]:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (MatrixBenchLinkAudit/1.0)"})
        try:
            with urllib.request.urlopen(req, timeout=timeout_s, context=ctx) as resp:
                resp.read(read_n)
                return (resp.getcode(), u)
        except urllib.error.HTTPError as e:
            return (e.code, u)
        except Exception as e:
            return (-1, f"{u} ({type(e).__name__})")

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(probe, cleaned))
    bad = [x for x in results if x[0] != ok_code]
    for code, u in results:
        print(f"  [{'OK' if code == ok_code else 'FAIL'} {code}] {u}")
    print(f"LINK AUDIT SUMMARY: {len(results) - len(bad)}/{len(results)} HTTP {ok_code} OK")
    return 0 if not bad else 1


def main() -> int:
    ap = argparse.ArgumentParser(prog="matrixbench", description="5-Axis Harbor 0.20.0 Matrix Benchmark CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("compile", help="Compile all 5-axis multi-file Harbor 0.20.0 tasks")
    sub.add_parser("verify", help="Run Harbor schema, noop=0%%, ref=100%%, AST, and domain-agnostic CI gates")
    al = sub.add_parser("audit-links", help="Verify live HTTP 200 status for every URL in a Markdown/HTML/PDF file")
    al.add_argument("target", help="Path to Markdown, HTML, or PDF file")
    args = ap.parse_args()
    if args.cmd == "compile":
        return cmd_compile()
    if args.cmd == "verify":
        return cmd_verify()
    if args.cmd == "audit-links":
        return cmd_audit_links(args.target)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
