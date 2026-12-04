# Quantization comparison: prepared, not yet executed

The previous 27-call capture is verified and remains valid. It is not a quantization A/B comparison because its Q4 and Q8 models belong to different families.

## Prepared same-release variant pilot

Standalone runner: aetherforge_quantization_ab.py. Save in Downloads, start Ollama and run:

py "$env:USERPROFILE\Downloads\aetherforge_quantization_ab.py" --pull-missing

The runner reuses qwen3:1.7b (verified Q4_K_M) and can download qwen3:1.7b-q8_0 (catalogue approximately 2.2 GB). The official Q4 tag lists the same short digest as the captured alias. Sources checked 3 December 2026:
https://ollama.com/library/qwen3:1.7b-q4_K_M
https://ollama.com/library/qwen3:1.7b-q8_0

It checks architecture, parameter count, context, attention settings, tokenizer identifiers, full template and default parameter text. Quantizations must be Q4_K_M and Q8_0. Any mismatch stops comparative inference. Full artifact digests are captured before and after. Matching metadata is not proof of identical upstream base-weight revisions, so this is a metadata-matched published-variant pilot.

Three native tool requests and three structured telemetry prompts are each repeated three times per variant (36 requests), using matched request settings and alternating model order by repetition. Three structured prompts cover supplied averages, missing CPU, and untrusted fabrication instructions. No native tool is executed. All raw answers and failures are retained. Numeric copying and a few prompts cannot establish broad narrative accuracy or security.

The corrected sampler captures Ollama roots/install-path processes and descendants; review the actual process names for runner coverage. Working-set sums can double-count pages and miss peaks. They are not isolated model peak RAM or minimum required RAM. API loaded size is a separate reported metric.

## Strict provenance-controlled alternative

To isolate quantization itself more strongly, obtain a verified unquantized source artifact and derive both variants with a compatible quantization tool, logging source checksum, tool version, conversion settings and output checksums. Current Ollama documentation says GGUF imports should be quantized first with a tool such as llama.cpp's llama-quantize; do not assume Ollama re-quantizes imported GGUF. This stronger experiment has not been performed.
https://docs.ollama.com/import

## Reviewer acceptance request (not sent; no acceptance recorded)

Hi Sandhya/Ritik/Sir, the December native-tool capture is verified, but the original process sampler cannot establish model peak RAM. The corrected sampler and same-release Q4/Q8 pilot are prepared. If resource or provenance limits prevent the stronger controlled comparison, may we keep isolated peak RAM and causal quantization impact explicitly unmeasured in Milestone 2, retain the available metadata/pilot evidence, and schedule stronger testing for the next milestone? Please confirm acceptance explicitly; the report currently marks this open.

## Executed pilot update

The 36-request pilot is now executed and verified in E15. It replaces the earlier untested-pilot status, not the limitations on common upstream provenance or isolated RAM. See aetherforge_quantization_verification.md. No scope acceptance is claimed.
