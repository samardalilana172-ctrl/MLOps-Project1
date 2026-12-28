# Model-selection memo

## Decision

Use `qwen2.5:1.5b` served by Ollama on CPU for the initial deployment. In the local comparison below it had lower median latency and a smaller model download. The group should revisit the choice after checking Arabic answers and tool selection on the actual agent.

Ollama was chosen for the laptop deployment because the group needs a CPU-friendly service with a simple HTTP API and persistent model cache. The deployment requests 500m CPU and 1 GiB RAM, with limits of 2 CPU and 3 GiB RAM. These are configured limits, not measured usage. The PDF permits Ollama with a reason inside Minikube.

## Candidates

| Model | License | Residency | Cost |
|---|---|---|---|
| Qwen2.5 1.5B | Apache 2.0 | Local Minikube inference; model downloaded from the registry | Local hardware; no hosted inference charge |
| Qwen2.5 3B | Qwen Research License; review its terms before use | Local Minikube inference; model downloaded from the registry | Local hardware; no hosted inference charge |

Local compute still uses electricity and hardware. For an estimated monetary unit cost, use the group's sourced hourly rate and measured throughput in `COST.md`. No cloud account is required for this test. Local inference keeps request data on the machine in this configuration; pulling model files requires network access.

Sources: [Qwen model license overview](https://qwenlm.github.io/blog/qwen2.5/), [1.5B license](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/main/LICENSE), [3B license](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/main/LICENSE), [Ollama model catalog](https://ollama.com/library/qwen2.5).

## Measured comparison

The local Docker comparison used a two-CPU quota and a 4 GiB memory limit, with Minikube stopped. The full results are in `reports/llm-serving-benchmark.json`. The earlier laptop setup used the 3B model. We tested 1.5B as a smaller alternative for the shared cluster.

| Model | First request | Median warm latency | English keyword matches | Arabic keyword matches |
|---|---:|---:|---:|---:|
| Qwen2.5 1.5B | 5.30 s | 4.50 s | 3/3 | 2/3 |
| Qwen2.5 3B | 11.83 s | 8.05 s | 3/3 | 2/3 |

These are six short prompts per model, with temperature zero and a 64-token limit. The 1.5B median was about 44% lower in this run. Keyword matches are a smoke check, and a valid paraphrase can miss the keyword. The 1.5B Arabic translation of “Benign” was incorrect in this sample. Verify Arabic answers and tool selection with the agent before relying on them. Cluster latency may differ from this Docker measurement.

## Cost comparison

Both models run locally without a hosted inference fee. Electricity and hardware still have a cost. Across the six warm requests, 1.5B generated 94 tokens in 32.098 seconds and 3B generated 120 tokens in 72.872 seconds. This is approximately 2.93 and 1.65 output tokens per second respectively, including request time.

At an assumed local machine rate of `R` USD per hour, the corresponding estimates are `94.85 × R` and `168.69 × R` USD per million output tokens. These are extrapolations from a small sequential sample, excluding startup and idle time. Use the group's documented hourly rate and measured workload in `COST.md` for the project cost report.
