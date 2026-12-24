<p align="center">
  <img src="assets/spec-card-stone-r48.svg" alt="DeepSeek V4.1-Flash 1214 · Round 48 · 58.6 tok/s C1 prose · 5,000 tok/s 64K cold prefill · 50.7 s cold startup · 2× NVIDIA DGX Spark" width="100%">
</p>

# spark-recipes

**One-command recipes for frontier open-weight models on 1× and 2× NVIDIA DGX Spark (GB10).**

Clone, `./run.sh`, serve. Every recipe pins its image and weights, refuses settings that were measured to fail on this hardware, and publishes the evidence behind every number.

## Recipes

| Model | Hardware | Engine | Quant | C1 decode | Weights |
|---|---|---|---|---:|---|
| [DeepSeek-V4.1-Flash-1214](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM + vllm-exl3 | 2.780 bpw per-expert mixed-K MCG EXL3 | 58.61 tok/s C1 canonical prose (5-run median) · 4,999.5 tok/s 64K cold prefill | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3) |
| [DeepSeek-V4.1-Flash-1017](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1017-EXL3-2.7bpw-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM + vllm-exl3 | 2.70 bpw mixed-K MCG EXL3 | 53.9 tok/s greedy prose | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-1017-EXL3) |
| [DeepSeek-V4.1-Flash](https://github.com/sfxnz/DeepSeek-V4.1-Flash-EXL3-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM + vllm-exl3 | 2.0 bpw MCG EXL3 (Viterbi re-encode) | 43.73 tok/s prose_long | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-EXL3) |
| [DeepSeek-V4.1-Flash (TensorFold)](https://github.com/sfxnz/DeepSeek-V4.1-Flash-EXL3-TensorFold-2x-DGX-Spark) | 2× Spark, TP=2 | TensorFold | 2.0 bpw MCG EXL3 (Viterbi re-encode) | 59.3 tok/s prose | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-EXL3) |
| [GLM-5.3-Flash EXL3 4bpw](https://github.com/sfxnz/GLM-5.3-Flash-EXL3-4bpw-TensorFold-2x-DGX-Spark) | 2× Spark, TP=2 | TensorFold (patched) | 4.00 bpw MCG EXL3 | 40.30 tok/s prose (strict T=1.0) | [HF](https://huggingface.co/sfxnz/GLM-5.3-Flash-EXL3-4bpw) |
| [GLM-5.3-Flash NVFP4](https://github.com/sfxnz/GLM-5.3-Flash-NVFP4-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM | NVFP4 | 30.04 tok/s prose | [nvidia](https://huggingface.co/nvidia/GLM-5.3-Flash-NVFP4) |
| [DeepSeek-V4-Flash-Vision-Exp](https://github.com/sfxnz/DeepSeek-V4-Flash-Vision-Exp-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM (B12X) | MXFP4 experts, FP8 attention | 26.2 tok/s prose | upstream |
| [Qwen3.8-Flash-Next (vLLM)](https://github.com/sfxnz/Qwen3.8-Flash-Next-NVFP4-vLLM-2x-DGX-Spark) | 2× Spark, TP=2 | vLLM | NVFP4 | 56.9 tok/s prose | upstream |
| [Qwen3.8-Flash-Next (TensorFold)](https://github.com/sfxnz/Qwen3.8-Flash-Next-TensorFold-2x-DGX-Spark) | 2× Spark, TP=2 | TensorFold | MLX affine 4-bit | 69.6 tok/s prose | upstream |
| [Qwen4-35B-A3B-FP8](https://github.com/sfxnz/Qwen4-35B-A3B-FP8-vLLM-DGX-Spark) | 1× Spark | vLLM | FP8 | 66.63 tok/s greedy prose (native MTP k=1) | upstream |
| [Nemotron 3.5 Lightning 30B-A3B](https://github.com/sfxnz/Nemotron-3.5-Lightning-vLLM-DGX-Spark) | 1× Spark | vLLM (stock) | NVFP4 | ~93 tok/s (c=1 median decode bench) | upstream |
| [Nemotron 3.5 Super VL 120B-A12B](https://github.com/sfxnz/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4-DGX-SPARK) | 1× Spark | vLLM | NVFP4 | 48 tok/s per user, 1 user (`vllm bench serve`) | upstream |
| [Ornith-1.5-35B-A3B](https://github.com/sfxnz/Ornith-1.5-35B-A3B-NVFP4-DGX-Spark) | 1× Spark | vLLM | NVFP4 | N/A (vllm bench serve tables only) | upstream |
| [Inkling-2-Mini](https://github.com/sfxnz/Inkling-2-Mini-TensorFold-DGX-Spark) | 1× Spark | TensorFold (patched) | NVFP4/MXFP8 | 56.95 tok/s greedy prose | upstream |

C1 decode is the single-stream prose figure each recipe README publishes. Harnesses differ slightly between recipes; see each repo before comparing across rows.

## Latest: DeepSeek-V4.1-Flash-1214, Round 48

The Round 48 Blackwell `sm_121a` optimizations are now the default preset in the [1214 recipe](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark). Same weight pack, same image tag `e23-1214`; the gains come from serving kernels and memory defaults. Receipts: [docs/ROUND48_BREAKTHROUGH.md](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark/blob/main/docs/ROUND48_BREAKTHROUGH.md).

| Metric | Stock `e23-1214` | Round 48 default | Delta |
|---|---:|---:|---:|
| C1 canonical prose (`:8000`, 5-run median / peak) | 49.28 tok/s | **58.61 / 61.95 tok/s** | +18.9% / +25.7% |
| C1 prose_long / code / structured | 41.63 / 67.19 / 122.22 tok/s | **48.67 / 75.95 / 132.43 tok/s** | +16.9% / +13.0% / +8.4% |
| C4 code / structured aggregate | 135.60 / 288.71 tok/s | **162.43 / 295.49 tok/s** | +19.8% / +2.3% |
| Cold prefill 4K / 16K / 64K (`pp_novel`) | 2,711.1 / 3,721.0 / 4,272.8 tok/s | **2,951.2 / 4,398.4 / 4,999.5 tok/s** | +8.9% / +18.2% / +17.0% |
| Cold prefill 128K | N/A | **4,960.8 tok/s** | N/A |
| Decode at 64K context | 51.4 tok/s | **58.7 tok/s** | +14.2% |
| Cold startup (full warmup incl. vision) | 100.1 s | **50.70–54.82 s** | −46.9% |
| Packed KV pool for 4×500K | 6.0 GiB | **3.50–3.75 GiB**, `swap=0` | −2.5 GiB UMA |
| Short-prompt TTFT (`:8000`) | 138–170 ms | 172.5 ms median | parity |

What changed: native `sm_121a` MXFP6 dense GEMV on target dense layers and `lm_head`, MXFP4 on the DSpark draft; a zero-split-K CUDA warp router GEMV (1.06 ms vs 2.84 ms Triton for `M<=8`); cuDNN `M=2048` subtiling for long prefills; TP-symmetric SWA FP8 AllGather that halves RoCE payload across 26 SWA layers; hybrid `gu64+gu128` MoE prefill with MLA fast mode; and UMA-safe post-load KV preallocation.

Quality gates on the new default: quick eval PASS (`nll=0.147926`, tools 24/24, needle 6/6, vision PASS), 70/70 live gateway checks PASS, and 4/4 exact retrieval on four concurrent 65K needles.

## Quick start

```bash
git clone https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark
cd DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark
./run.sh      # builds the image, downloads the pack on both nodes, starts TP=2 vLLM + the DeepSeek API gateway
./stop.sh
```

## How numbers are measured

- Primary recipe benchmarking and cluster verification use [Sparkline](https://github.com/sfxnz/sparkline) (decode concurrency sweeps, salted cold prefill context ladders, TTFT, unified memory headroom, and GPU clock/swap telemetry).
- Per-recipe inner-loop decode sweeps also use each repo's frozen `bench_decode.py`; published evidence lives in each repo's `evidence/` or `results/`.
- Knobs are changed one at a time against the frozen table and reverted when they do not beat noise.
- `run.sh` refuses settings measured to fail, rather than documenting them as footnotes.
- Unified memory is read with `free -h`, not `nvidia-smi`.

## Hardware

Two DGX Sparks on the QSFP RoCE link (stock `10.100.8.1` / `10.100.8.2`), tensor-parallel 2, head `spark1`, worker `spark2`. Pin `NCCL_IB_HCA`: GB10 exposes four HCAs and two are DOWN.

## Related

- [Sparkline](https://github.com/sfxnz/sparkline): primary benchmark suite, capacity planner, and self-hosted telemetry console for DGX Spark clusters.
- [spark-recipe-template](https://github.com/sfxnz/spark-recipe-template): recipe skeleton.
- [X @sfxnz](https://x.com/sfxnz) · [Hugging Face](https://huggingface.co/sfxnz)
