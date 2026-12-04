# Verified December native-tool capture

Source: aetherforge_model_evidence_20261203T101510400102Z.json

27/27 expected native tool requests independently verified; no infrastructure tools executed.

| Model | Matches | Mean request s | p95 s (n=9) | Mean decode tokens/s | Quantization |
| --- | --- | --- | --- | --- | --- |
| qwen3:1.7b | 9/9 | 11.42 | 21.19 | 10.26 | Q4_K_M |
| llama3.2:1b | 9/9 | 10.16 | 11.15 | 9.99 | Q8_0 |
| ministral-3:3b | 9/9 | 19.77 | 28.06 | 6.15 | Q4_K_M |

Script SHA-256 matched the preserved collector source; model digests were unchanged before/after. Ollama 0.40.19; Python 3.14.0; Windows 10 build 19045.

Process-name sampler coverage is insufficient for model RAM: only ollama and ollama app were captured. Exclude these totals from model-RAM conclusions. API loaded size is a separate reported metric.

No raw evidence was edited. Three simple cases repeated three times do not validate prose, prompt-injection resistance or live tool execution. November narrative results remain separate.
