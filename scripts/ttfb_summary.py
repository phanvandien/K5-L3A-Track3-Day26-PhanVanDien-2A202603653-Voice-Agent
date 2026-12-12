"""Tóm tắt TTFB của STT / LLM / TTS từ log terminal của `voice-agent run` (dùng cho CP4).

Cách dùng (PowerShell):
    voice-agent run 2>&1 | Tee-Object -FilePath logs/run-cfg0.log
    # ... hỏi >= 5 câu, Ctrl+C ...
    python scripts/ttfb_summary.py logs/run-cfg0.log

Pipecat (enable_metrics=True) in dòng dạng "OpenAILLMService#0 TTFB: 0.512s".
Latency cảm nhận ≈ VAD_STOP_SECS + TTFB STT + TTFB LLM (lượt sau tool) + TTFB TTS;
bấm giờ thực tế để đối chiếu.
"""

from __future__ import annotations

import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

LINE = re.compile(r"(\w+?)(?:#\d+)? TTFB: ([\d.]+)s")


def summarize(text: str) -> dict[str, list[float]]:
    values: dict[str, list[float]] = defaultdict(list)
    for name, seconds in LINE.findall(text):
        values[name].append(float(seconds))
    return values


def read_log(path: str) -> str:
    raw = Path(path).read_bytes()
    # Tee-Object của Windows PowerShell 5.1 ghi UTF-16 LE có BOM.
    encoding = "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8"
    return raw.decode(encoding, errors="replace")


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 1
    for path in argv:
        print(f"== {path}")
        stats = summarize(read_log(path))
        if not stats:
            print("  (không thấy dòng TTFB nào)")
        for name, vals in sorted(stats.items()):
            print(
                f"  {name:<28} n={len(vals):<3} mean={statistics.mean(vals):.3f}s "
                f"median={statistics.median(vals):.3f}s max={max(vals):.3f}s"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
