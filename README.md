<p align="center">
  <img src="assets/hero-obsidian-r48.svg" alt="DeepSeek V4.1-Flash 1214, Round 48: 39.6 tok/s C1 prose decode (T=0.8, Thinking On), 5,000 tok/s 64K cold prefill, 50.7 s cold startup, 3.5 GiB 4x500K packed KV on 2x NVIDIA DGX Spark" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Hardware-1x_%26_2x_DGX_Spark_GB10-1C1917?style=flat-square" alt="Hardware: 1x and 2x DGX Spark GB10">
  <a href="https://github.com/sfxnz/sparkline"><img src="https://img.shields.io/badge/Benchmarks-Sparkline-EA580C?style=flat-square" alt="Benchmarks: Sparkline"></a>
  <img src="https://img.shields.io/badge/License-Pinned_%26_Audited-57534E?style=flat-square" alt="License: Pinned and Audited">
  <img src="https://img.shields.io/badge/Catalog-14_Verified_Recipes-1C1917?style=flat-square" alt="Catalog: 14 Verified Recipes">
</p>

# spark-recipes

**One-command recipes for frontier open-weight models on 1x and 2x NVIDIA DGX Spark (GB10).**

Clone a repo and run `./run.sh` to serve. Every recipe pins its container image and weight revision, rejects settings measured to fail on GB10 unified memory, and publishes raw benchmark receipts.

## Pick Your Stack

| Stack | Recipe | Engine & Quant | Verified Numbers | Weights |
|---|---|---|---|---|
| **2x Spark Frontier (763B MoE)** | [DeepSeek-V4.1-Flash-1214](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark) | vLLM + vllm-exl3, 2.780 bpw per-expert mixed-K MCG EXL3 | **39.6 tok/s** C1 / **73.1 tok/s** C4 prose (T=0.8, Think On), **5,000 tok/s** 64K prefill, **50.7 s** cold boot | [sfxnz/DeepSeek-V4.1-Flash-1214-EXL3](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3) |
| **2x Spark Clean Apache-2.0 / MIT (EXL3 4bpw)** | [GLM-5.3-Flash EXL3 4bpw](https://github.com/sfxnz/GLM-5.3-Flash-EXL3-4bpw-TensorFold-2x-DGX-Spark) | TensorFold (patched), 4.00 bpw MCG EXL3 | **37.9 s** cold startup, MIT / Apache-2.0 stack | [sfxnz/GLM-5.3-Flash-EXL3-4bpw](https://huggingface.co/sfxnz/GLM-5.3-Flash-EXL3-4bpw) |
| **1x Spark Fast Daily Driver (Apache-2.0 / MIT)** | [Qwen4-35B-A3B-FP8](https://github.com/sfxnz/Qwen4-35B-A3B-FP8-vLLM-DGX-Spark) | vLLM, FP8 + native MTP k=1 | **6,109 tok/s** 64K cold prefill, **46.08 s** cold boot, 4.04M+ FP8 KV, 1M context, Apache-2.0 default | [Qwen/Qwen4-35B-A3B-FP8](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8) |
| **1x Spark Compact TensorFold** | [Inkling-2-Mini](https://github.com/sfxnz/Inkling-2-Mini-TensorFold-DGX-Spark) | TensorFold (patched), NVFP4/MXFP8 + DFlash2 | **3,024 tok/s** 16K cold prefill, **4.73M KV**, **17.05 s** cold boot | [thinkingmachines/Inkling-2-Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini) |

## Quick Start

```bash
git clone https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark
cd DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark
./run.sh   # builds image, fetches weights on both nodes, starts TP=2 vLLM + API gateway
```

Stop and drain cleanly with `./stop.sh`.

## Latest Breakthrough: DeepSeek-V4.1-Flash-1214 (Round 48)

The Round 48 Blackwell `sm_121a` optimizations are now the default preset in the [1214 recipe](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark). Same weight pack, same image tag `e23-1214`; the gains come from serving kernels and memory defaults. Receipts: [docs/ROUND48_BREAKTHROUGH.md](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark/blob/main/docs/ROUND48_BREAKTHROUGH.md).

| Metric | Stock `e23-1214` | Round 48 default | Delta |
|---|---:|---:|---:|
| Cold prefill 4K / 16K / 64K (`pp_novel`) | 2,711.1 / 3,721.0 / 4,272.8 tok/s | **2,951.2 / 4,398.4 / 4,999.5 tok/s** | +8.9% / +18.2% / +17.0% |
| Cold prefill 128K | N/A | **4,960.8 tok/s** | N/A |
| Cold startup (full warmup incl. vision) | 100.1 s | **50.70-54.82 s** | -46.9% |
| Packed KV pool for 4x500K | 6.0 GiB | **3.50-3.75 GiB**, `swap=0` | -2.5 GiB UMA |
| Short-prompt TTFT (`:8000`) | 138-170 ms | 172.5 ms median | parity |
| C1 Prose Decode (T=0.8, Thinking On) | N/A | **39.6 tok/s** (TTFT `317.8 ms`, `swap=0`, run `0my1qry287mk`) | Verified |
| C4 Aggregate Decode (T=0.8, Thinking On) | N/A | **73.1 tok/s** (`20.1 tok/s`/stream, `swap=0`, run `0my1qry287mk`) | Verified |

Key `sm_121a` wins: native MXFP6 dense GEMV on all target dense layers and `lm_head` plus MXFP4 on the DSpark draft; a zero-split-K CUDA warp router GEMV (1.06 ms vs 2.84 ms Triton for `M<=8`); cuDNN `M=2048` subtiling for long prefills; TP-symmetric SWA FP8 AllGather that halves RoCE payload across 26 SWA layers; hybrid `gu64+gu128` MoE prefill with MLA fast mode; and UMA-safe post-load KV preallocation.

Quality gates on the default preset: quick eval PASS (`nll=0.147926`, tools 24/24, needle 6/6, vision PASS), 70/70 live gateway checks PASS, and 4/4 exact retrieval on four concurrent 65K needles.

## All Active Recipes

| Model | Hardware | Engine | Quant | C1 Decode | Prefill | Weights |
|---|---|---|---|---:|---:|---|
| [DeepSeek-V4.1-Flash-1214](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark) | 2x Spark, TP=2 | vLLM + vllm-exl3 | 2.780 bpw per-expert mixed-K MCG EXL3 | 39.6 tok/s C1 / 73.1 tok/s C4 (T=0.8, Thinking On, Sparkline) | 4,999.5 tok/s (64K cold) | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3) |
| [GLM-5.3-Flash EXL3 4bpw](https://github.com/sfxnz/GLM-5.3-Flash-EXL3-4bpw-TensorFold-2x-DGX-Spark) | 2x Spark, TP=2 | TensorFold (patched) | 4.00 bpw MCG EXL3 | Pending (T=0.7-1.0, Thinking On) | See repo | [HF](https://huggingface.co/sfxnz/GLM-5.3-Flash-EXL3-4bpw) |
| [Qwen4-35B-A3B-FP8](https://github.com/sfxnz/Qwen4-35B-A3B-FP8-vLLM-DGX-Spark) | 1x Spark | vLLM | FP8 | Pending (T=0.7-1.0, Thinking On) | 6,108.9 tok/s (64K cold) | [upstream](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8) |
| [Inkling-2-Mini](https://github.com/sfxnz/Inkling-2-Mini-TensorFold-DGX-Spark) | 1x Spark | TensorFold (patched) | NVFP4/MXFP8 + DFlash2 | Pending (T=0.7-1.0, Thinking On) | 3,024.4 tok/s (16K cold) | [upstream](https://huggingface.co/thinkingmachines/Inkling-2-Mini) |
| [GLM-5.3-Flash NVFP4](https://github.com/sfxnz/GLM-5.3-Flash-NVFP4-vLLM-2x-DGX-Spark) | 2x Spark, TP=2 | vLLM | NVFP4 | Pending (T=0.7-1.0, Thinking On) | See repo | [nvidia](https://huggingface.co/nvidia/GLM-5.3-Flash-NVFP4) |
| [Nemotron 3.5 Lightning 30B-A3B](https://github.com/sfxnz/Nemotron-3.5-Lightning-vLLM-DGX-Spark) | 1x Spark | vLLM (stock) | NVFP4 | Pending (T=0.7-1.0, Thinking On) | See repo | [upstream](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4) |
| [Nemotron 3.5 Super VL 120B-A12B](https://github.com/sfxnz/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4-DGX-SPARK) | 1x Spark | vLLM | NVFP4 | Pending (T=0.7-1.0, Thinking On) | See repo | [upstream](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4) |

C1 decode requires verified Non-Greedy Prose (T=0.7-1.0, Thinking On) receipts; entries without verified receipts are marked Pending until re-measured.

<details>
<summary>Older checkpoints and archived drops (7 recipes)</summary>

| Model | Hardware | Engine | Quant | C1 Decode | Notes | Weights |
|---|---|---|---|---:|---|---|
| [DeepSeek-V4.1-Flash-1017](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1017-EXL3-2.7bpw-vLLM-2x-DGX-Spark) | 2x Spark, TP=2 | vLLM + vllm-exl3 | 2.70 bpw mixed-K MCG EXL3 | Pending (T=0.7-1.0, Thinking On) | Decode pending Non-Greedy Prose (T=0.7-1.0, Thinking On) re-measurement | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-1017-EXL3) |
| [DeepSeek-V4.1-Flash](https://github.com/sfxnz/DeepSeek-V4.1-Flash-EXL3-vLLM-2x-DGX-Spark) | 2x Spark, TP=2 | vLLM + vllm-exl3 | 2.0 bpw MCG EXL3 (Viterbi re-encode) | Pending (T=0.7-1.0, Thinking On) | Decode pending Non-Greedy Prose (T=0.7-1.0, Thinking On) re-measurement | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-EXL3) |
| [DeepSeek-V4.1-Flash (TensorFold)](https://github.com/sfxnz/DeepSeek-V4.1-Flash-EXL3-TensorFold-2x-DGX-Spark) | 2x Spark, TP=2 | TensorFold | 2.0 bpw MCG EXL3 (Viterbi re-encode) | Pending (T=0.7-1.0, Thinking On) | Decode pending Non-Greedy Prose (T=0.7-1.0, Thinking On) re-measurement | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-EXL3) |
| [DeepSeek-V4-Flash-Vision-Exp](https://github.com/sfxnz/DeepSeek-V4-Flash-Vision-Exp-vLLM-2x-DGX-Spark) | 2x Spark, TP=2 | vLLM (B12X) | MXFP4 experts, FP8 attention | Pending (T=0.7-1.0, Thinking On) | Decode pending Non-Greedy Prose (T=0.7-1.0, Thinking On) re-measurement | upstream |
| [Qwen3.8-Flash-Next (vLLM)](https://github.com/sfxnz/Qwen3.8-Flash-Next-NVFP4-vLLM-2x-DGX-Spark) | 2x Spark, TP=2 | vLLM | NVFP4 | Pending (T=0.7-1.0, Thinking On) | Decode pending Non-Greedy Prose (T=0.7-1.0, Thinking On) re-measurement | [upstream](https://huggingface.co/nvidia/Qwen3.8-Flash-Next-NVFP4) |
| [Qwen3.8-Flash-Next (TensorFold)](https://github.com/sfxnz/Qwen3.8-Flash-Next-TensorFold-2x-DGX-Spark) | 2x Spark, TP=2 | TensorFold | MLX affine 4-bit | Pending (T=0.7-1.0, Thinking On) | Decode pending Non-Greedy Prose (T=0.7-1.0, Thinking On) re-measurement | upstream |
| [Ornith-1.5-35B-A3B](https://github.com/sfxnz/Ornith-1.5-35B-A3B-NVFP4-DGX-Spark) | 1x Spark | vLLM | NVFP4 | Pending (T=0.7-1.0, Thinking On) | Decode pending Non-Greedy Prose (T=0.7-1.0, Thinking On) re-measurement | [upstream](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B-NVFP4) |

</details>

## How Numbers Are Measured

- Primary benchmarking and cluster verification use [Sparkline](https://github.com/sfxnz/sparkline) (decode concurrency sweeps, salted cold prefill context ladders, TTFT, unified memory headroom, and GPU clock/swap telemetry).
- Every recipe pins its container image digest and weight revision; raw receipts live in each repo's `evidence/` or `results/` folder.
- Knobs change one at a time against a frozen baseline and revert when they do not clear noise.
- `run.sh` rejects settings measured to fail on GB10 unified memory instead of burying warnings in footnotes.
- Read unified memory headroom with `free -h`, not `nvidia-smi`.

## Hardware

Two NVIDIA DGX Spark (GB10) nodes over the QSFP RoCE link (`10.100.8.1` / `10.100.8.2`), tensor-parallel 2, head `spark1`, worker `spark2`. Pin `NCCL_IB_HCA` because GB10 exposes four HCAs and two are DOWN.

## Related

- [Sparkline](https://github.com/sfxnz/sparkline): primary benchmark suite, capacity planner, and self-hosted telemetry console for DGX Spark clusters.
- [spark-recipe-template](https://github.com/sfxnz/spark-recipe-template): starter skeleton for new DGX Spark recipes.
- [X @sfxnz](https://x.com/sfxnz) | [Hugging Face](https://huggingface.co/sfxnz)
