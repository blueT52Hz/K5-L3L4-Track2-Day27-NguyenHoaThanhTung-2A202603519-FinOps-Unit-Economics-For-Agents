"""Chạy từ exercises với một trong hai cấu hình:

llama-server -m Qwen3-0.6B-Q4_K_M.gguf -c 512 -np 1 -b 512 -ub 512 --no-warmup --embedding --pooling mean -ngl 0 -t 4 --port 8081
python ex05_semantic_cache_trap/benchmark_embeddings.py local

Với google-genai và GEMINI_API_KEY:
python ex05_semantic_cache_trap/benchmark_embeddings.py gemini
"""

import argparse
import csv
import json
import os
from http.client import HTTPConnection
from statistics import mean

import numpy as np

from trap import entity_guard, load_pairs, score_pairs, sweep


def local_embedding(text):
    conn = HTTPConnection("127.0.0.1", 8081, timeout=90)
    try:
        conn.request("POST", "/v1/embeddings", json.dumps({"input": text}),
                     {"Content-Type": "application/json"})
        response = conn.getresponse()
        data = json.load(response)
        if response.status != 200:
            raise RuntimeError(data)
        return np.array(data["data"][0]["embedding"])
    finally:
        conn.close()


def get_embedding(text):
    from google import genai

    with genai.Client(api_key=os.environ["GEMINI_API_KEY"]) as client:
        response = client.models.embed_content(model="gemini-embedding-001", contents=text)
    return np.array(response.embeddings[0].values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", choices=["local", "gemini"])
    backend = parser.parse_args().backend
    if backend == "gemini" and not os.getenv("GEMINI_API_KEY"):
        parser.error("Cần đặt GEMINI_API_KEY để chạy Gemini.")
    pairs = load_pairs()
    trigram = score_pairs(pairs)
    model = score_pairs(pairs, embed_fn=get_embedding if backend == "gemini" else local_embedding)
    if not all(np.isfinite(row["similarity"]) for row in model):
        raise ValueError("Điểm tương đồng không hợp lệ.")
    with open(f"embedding_{backend}.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["cached", "incoming", "same_answer", "trigram", backend, "guard_pass"])
        for a, b in zip(trigram, model):
            writer.writerow([a["cached"], a["incoming"], a["same_answer"], a["similarity"],
                             b["similarity"], entity_guard(a["cached"], a["incoming"])])
    for name, scored in [("trigram", trigram), (backend, model)]:
        for label in [True, False]:
            avg = mean(p["similarity"] for p in scored if p["same_answer"] == label)
            print(name, "same_answer", label, round(avg, 5))
        for guard in [None, entity_guard]:
            for r in sweep(scored, [0.8, 0.85, 0.9, 0.95], guard):
                print(name, "guard", bool(guard), r["threshold"], "true", r["true_hits"],
                      "false", r["false_hits"], "false rate", r["false_hit_rate"])


if __name__ == "__main__":
    main()
