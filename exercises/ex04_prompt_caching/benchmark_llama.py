"""Chạy từ exercises với llama-server riêng, một slot và không lưu nhiều phiên.

    llama-server -m Qwen3-0.6B-Q4_K_M.gguf -c 4096 -np 1 --cache-ram 0 --port 8080 -ngl 0 -t 4
    python ex04_prompt_caching/benchmark_llama.py
"""

import csv
import json
from http.client import HTTPConnection
from statistics import median
from time import perf_counter

from caching import build_prompt

ORDERS = ["A1", "B2", "C3", "A1", "B2", "D4", "E5", "F6", "G7", "H8"]


def prompt_for(order_id, stable_first):
    segments, _ = build_prompt(order_id, stable_first)
    # Mở rộng policy mẫu để phần dùng chung đủ dài cho phép đo.
    return "\n".join(text * (32 if name == "policy" else 1)
                     for name, text, _ in segments)


def measure(prompt):
    payload = json.dumps(dict(prompt=prompt, cache_prompt=True, stream=True,
                              n_predict=8, temperature=0, id_slot=0))
    conn = HTTPConnection("127.0.0.1", 8080, timeout=180)
    first = timings = None
    try:
        start = perf_counter()
        conn.request("POST", "/completion", payload, {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(response.read().decode())
        for line in response:
            if not line.startswith(b"data:"):
                continue
            data = line[5:].strip()
            if data == b"[DONE]":
                break
            event = json.loads(data)
            if "error" in event:
                raise RuntimeError(event["error"])
            if first is None and event.get("content"):
                first = (perf_counter() - start) * 1000
            if event.get("stop"):
                timings = event.get("timings")
                break
    finally:
        conn.close()
    if first is None or not timings or "cache_n" not in timings:
        raise RuntimeError("Thiếu nội dung hoặc timings.cache_n từ llama-server.")
    cached = timings["cache_n"]
    total = cached + timings["prompt_n"]
    return dict(cached=cached, total=total, hit=cached >= total / 2, ttft_ms=first)


def main():
    rows = []
    for run in range(4):
        for stable in (run % 2 == 0, run % 2 != 0):
            # Thay nội dung slot trước mỗi lượt, không tính request làm nóng.
            measure("Warm up. Count from one to five.")
            for order in ORDERS:
                result = measure(prompt_for(order, stable))
                rows.append(dict(run=run + 1, stable_first=stable, order=order, **result))
    with open("llama_cache.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for stable in (True, False):
        group = [r for r in rows if r["stable_first"] == stable]
        hits = sum(r["hit"] for r in group)
        reuse = sum(r["cached"] for r in group) / sum(r["total"] for r in group)
        ttft = median(r["ttft_ms"] for r in group)
        print(f"stable_first={stable}: {hits}/{len(group)} hits ({hits/len(group):.1%}), "
              f"token reuse {reuse:.1%}, median TTFT {ttft:.2f} ms")


if __name__ == "__main__":
    main()
