"""Compare local Ollama models using fixed bilingual, non-patient prompts.

Run against a development port-forward. Models must already be pulled.
Each model is unloaded after its turn to conserve RAM.
"""

import argparse
import json
import statistics
import time
import urllib.request
from pathlib import Path


CASES = [
    ("en", "Reply with the number only: what is 2 + 2?", ("4", "four")),
    ("ar", "أجب بالرقم فقط: ما ناتج ٢ + ٢؟", ("4", "٤", "أربعة")),
    ("en", "The API has /health and /predict. Which endpoint returns a prediction?", ("/predict",)),
    ("ar", "واجهة الخدمة فيها /health و /predict. أي مسار يعيد التنبؤ؟", ("/predict",)),
    ("en", "The model labels are Malignant and Benign. Which label means non-cancerous?", ("benign", "حميد")),
    ("ar", "ترجمي كلمة Benign إلى العربية في سياق تصنيف الأورام.", ("حميد", "حميدة")),
]


def request(base_url, path, payload, timeout):
    req = urllib.request.Request(
        base_url.rstrip("/") + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.load(response)


def chat(base_url, model, prompt, timeout):
    start = time.perf_counter()
    response = request(base_url, "/api/chat", {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "keep_alive": "5m",
        "options": {"temperature": 0, "num_predict": 64, "num_ctx": 2048},
    }, timeout)
    elapsed = time.perf_counter() - start
    count = response.get("eval_count", 0)
    duration = response.get("eval_duration", 0)
    return {
        "answer": response.get("message", {}).get("content", ""),
        "latency_seconds": round(elapsed, 3),
        "output_tokens": count,
        "tokens_per_second": round(count * 1e9 / duration, 3) if duration else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:11435")
    parser.add_argument("--models", nargs="+", default=["qwen2.5:1.5b", "qwen2.5:3b"])
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--output", type=Path, default=Path("reports/llm-serving-benchmark.json"))
    args = parser.parse_args()
    results = []
    for model in args.models:
        print(f"Testing {model}", flush=True)
        # The first request includes model loading if it was not already resident.
        warmup = chat(args.base_url, model, "Reply with OK.", args.timeout)
        rows = []
        try:
            for lang, prompt, expected in CASES:
                row = chat(args.base_url, model, prompt, args.timeout)
                row.update(language=lang, prompt=prompt,
                           expected_any=list(expected),
                           keyword_match=any(s.casefold() in row["answer"].casefold() for s in expected))
                rows.append(row)
            results.append({
                "model": model,
                "first_request_seconds": warmup["latency_seconds"],
                "median_latency_seconds": statistics.median(r["latency_seconds"] for r in rows),
                "keyword_match_by_language": {
                    lang: sum(r["keyword_match"] for r in rows if r["language"] == lang)
                    for lang in ("en", "ar")
                },
                "cases_per_language": sum(r["language"] == "en" for r in rows),
                "cases": rows,
            })
        finally:
            request(args.base_url, "/api/generate", {"model": model, "keep_alive": 0}, args.timeout)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({
        "settings": {"temperature": 0, "num_predict": 64, "num_ctx": 2048, "stream": False},
        "results": results,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for result in results:
        print(result["model"], "median seconds:", result["median_latency_seconds"],
              "keyword matches:", result["keyword_match_by_language"],
              "out of", result["cases_per_language"], "per language")
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
