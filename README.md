<p align="center">
  <img src="assets/spec-card-stone.png" alt="DeepSeek V4.1-Flash 1214 · 2.78 bpw EXL3 · 2× NVIDIA DGX Spark" width="100%">
</p>

# spark-recipes

**One-command recipes for frontier open-weight models on 1× and 2× NVIDIA DGX Spark (GB10).**

Clone, `./run.sh`, serve. Every recipe pins its image and weights, refuses settings that were measured to fail on this hardware, and publishes the evidence behind every number.

## Recipes

| Model | Hardware | Engine | Quant | C1 decode | Weights |
|---|---|---|---|---:|---|
| [DeepSeek-V4.1-Flash-1214](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM + vllm-exl3 | 2.780 bpw per-expert mixed-K MCG EXL3 | 49.28 tok/s greedy prose · 100.41 tok/s C4 aggregate | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3) |
| [DeepSeek-V4.1-Flash-1017](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1017-EXL3-2.7bpw-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM + vllm-exl3 | 2.70 bpw mixed-K MCG EXL3 | 53.9 tok/s greedy prose | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-1017-EXL3) |
| [DeepSeek-V4.1-Flash](https://github.com/sfxnz/DeepSeek-V4.1-Flash-EXL3-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM + vllm-exl3 | 2.0 bpw MCG EXL3 (Viterbi re-encode) | 43.73 tok/s prose_long | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-EXL3) |
| [DeepSeek-V4.1-Flash (TensorFold)](https://github.com/sfxnz/DeepSeek-V4.1-Flash-EXL3-TensorFold-2x-DGX-Spark) | 2× Spark, TP=2 | TensorFold | 2.0 bpw MCG EXL3 (Viterbi re-encode) | 59.3 tok/s prose | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-EXL3) |
| [GLM-5.3-Flash EXL3 4bpw](https://github.com/sfxnz/GLM-5.3-Flash-EXL3-4bpw-TensorFold-2x-DGX-Spark) | 2× Spark, TP=2 | TensorFold (patched) | 4.00 bpw MCG EXL3 | 40.30 tok/s prose (strict T=1.0) | [HF](https://huggingface.co/sfxnz/GLM-5.3-Flash-EXL3-4bpw) |
| [GLM-5.3-Flash NVFP4](https://github.com/sfxnz/GLM-5.3-Flash-NVFP4-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM | NVFP4 | 30.04 tok/s prose | [nvidia](https://huggingface.co/nvidia/GLM-5.3-Flash-NVFP4) |
| [DeepSeek-V4-Flash-Vision-Exp](https://github.com/sfxnz/DeepSeek-V4-Flash-Vision-Exp-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM (B12X) | MXFP4 experts, FP8 attention | 26.2 tok/s prose | upstream |
| [Qwen3.8-Flash-Next (vLLM)](https://github.com/sfxnz/Qwen3.8-Flash-Next-NVFP4-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM | NVFP4 | 56.9 tok/s prose | upstream |
| [Qwen3.8-Flash-Next (TensorFold)](https://github.com/sfxnz/Qwen3.8-Flash-Next-TensorFold-2x-DGX-Spark) | 2× Spark, TP=2 | TensorFold | MLX affine 4-bit | 69.6 tok/s prose | upstream |
| [Qwen4-35B-A3B-FP8](https://github.com/sfxnz/Qwen4-35B-A3B-FP8-vLLM-DGX-Spark) | 1× Spark | vLLM | FP8 | 66.63 tok/s greedy prose (native MTP k=1) | upstream |
| [Nemotron 3.5 Lightning 30B-A3B](https://github.com/sfxnz/Nemotron-3.5-Lightning-vLLM-DGX-Spark) | 1× Spark | vLLM (stock) | NVFP4 | ~93 tok/s (L.A.I.L lab bench) | upstream |
| [Nemotron 3.5 Super VL 120B-A12B](https://github.com/sfxnz/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4-DGX-SPARK) | 1× Spark | vLLM | NVFP4 | 48 tok/s per user, 1 user (`vllm bench serve`) | upstream |
| [Ornith-1.5-35B-A3B](https://github.com/sfxnz/Ornith-1.5-35B-A3B-NVFP4-DGX-Spark) | 1× Spark | vLLM | NVFP4 | — (vllm bench serve tables only) | upstream |
| [Inkling-2-Mini](https://github.com/sfxnz/Inkling-2-Mini-TensorFold-DGX-Spark) | 1× Spark | TensorFold (patched) | NVFP4/MXFP8 | 56.95 tok/s greedy prose | upstream |

C1 decode is the single-stream prose figure each recipe README publishes. Harnesses differ slightly between recipes; see each repo before comparing across rows.

## Quick start

```bash
git clone https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark
cd DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark
./run.sh      # builds the image, downloads the pack on both nodes, starts TP=2 vLLM + the DeepSeek API gateway
./stop.sh
```

## How numbers are measured

- Decode comes from the frozen `bench_decode.py` in each recipe; published evidence lives in each repo's `evidence/` or `results/`.
- Knobs are changed one at a time against the frozen table and reverted when they do not beat noise.
- `run.sh` refuses settings measured to fail, rather than documenting them as footnotes.
- Unified memory is read with `free -h`, not `nvidia-smi`.

## Hardware

Two DGX Sparks on the QSFP RoCE link (stock `10.100.8.1` / `10.100.8.2`), tensor-parallel 2, head `spark1`, worker `spark2`. Pin `NCCL_IB_HCA`: GB10 exposes four HCAs and two are DOWN.

## Related

- [sparkline](https://github.com/sfxnz/sparkline): self-hosted telemetry, alerts, and benchmarks for DGX Spark clusters.
- [L.A.I.L](https://github.com/sfxnz/L.A.I.L): serve and eval console.
- [spark-recipe-template](https://github.com/sfxnz/spark-recipe-template): recipe skeleton.
- [X @sfxnz](https://x.com/sfxnz) · [Hugging Face](https://huggingface.co/sfxnz)
