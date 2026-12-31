<img src="assets/hero.svg" alt="Spark Recipes by @sfxnz. One-command recipes for NVIDIA DGX Spark." width="100%">

**Open weights. One-command recipes. Real numbers.**

Choose a model for one or two NVIDIA DGX Sparks. Each recipe pins its container and weights. Use `./run.sh` to serve and `./stop.sh` to drain requests.

**[Check memory fit](https://huggingface.co/spaces/sfxnz/dgx-spark-fit-explorer)** · [14 recipes](#recipe-catalog) · [Weights](https://huggingface.co/sfxnz) · [Sparkline](https://github.com/sfxnz/sparkline)

## Pick your stack

| Stack | Recipe | Engine & Quant | Verified Numbers | Weights |
|---|---|---|---|---|
| **2x Spark Frontier (763B MoE)** | [DeepSeek-V4.1-Flash-1214](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark) | vLLM + vllm-exl3, 2.780 bpw per-expert mixed-K MCG EXL3 | Earlier runs measured **39.6 tok/s** C1 and **73.1 tok/s** C4 prose (requested T=0.8, thinking on), **5,000 tok/s** 64K prefill and **50.7 s** startup. | [Weights](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3) |
| **2x Spark Clean Apache-2.0 / MIT (EXL3 4bpw)** | [GLM-5.3-Flash EXL3 4bpw](https://github.com/sfxnz/GLM-5.3-Flash-EXL3-4bpw-TensorFold-2x-DGX-Spark) | TensorFold (patched), 4.00 bpw MCG EXL3 | **37.9 s** cold startup, MIT / Apache-2.0 stack | [Weights](https://huggingface.co/sfxnz/GLM-5.3-Flash-EXL3-4bpw) |
| **1x Spark Fast Daily Driver (Apache-2.0 / MIT)** | [Qwen4-35B-A3B-FP8](https://github.com/sfxnz/Qwen4-35B-A3B-FP8-vLLM-DGX-Spark) | vLLM, FP8 + native MTP k=1 | **6,109 tok/s** 64K cold prefill, **46.08 s** cold boot, 4.04M+ FP8 KV, 1M context, Apache-2.0 default | [Weights](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8) |
| **1x Spark Compact TensorFold** | [Inkling-2-Mini](https://github.com/sfxnz/Inkling-2-Mini-TensorFold-DGX-Spark) | TensorFold (patched), NVFP4/MXFP8 + DFlash2 | **3,024 tok/s** 16K cold prefill, **4.73M KV**, **17.05 s** cold boot | [Weights](https://huggingface.co/thinkingmachines/Inkling-2-Mini) |

## Quick start

Replace `your-worker-ssh-alias` with the SSH destination of the second Spark. If you are upgrading, run `./stop.sh` in the original checkout before updating. [Check the network and memory requirements](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark#quick-start).

```bash
git clone https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark
cd DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark
export WORKER_HOST="your-worker-ssh-alias"
./run.sh   # builds image, fetches weights on both nodes, starts TP=2 vLLM + API gateway
```

## DeepSeek-V4.1-Flash-1214 measurements

The [current recipe](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark) checks both nodes before launch and waits for both to finish before shutdown. It reserves 3.5 GiB of KV cache per node. The [Round 48 tests](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark/blob/5b937ff3b829fdd7c183a32d464491d022f5b911/docs/ROUND48_BREAKTHROUGH.md) and [Sparkline prose run](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark/blob/5b937ff3b829fdd7c183a32d464491d022f5b911/evidence/0my1qry287mk.json) used earlier builds. The prose run requested T=0.8 with thinking on. It did not record the effective temperature.

| Metric | Stock `e23-1214` | Round 48 | Delta |
|---|---:|---:|---:|
| Cold prefill 4K / 16K / 64K (`pp_novel`) | 2,711.1 / 3,721.0 / 4,272.8 tok/s | **2,951.2 / 4,398.4 / 4,999.5 tok/s** | +8.9% / +18.2% / +17.0% |
| Cold prefill 128K | N/A | **4,960.8 tok/s** | N/A |
| Cold startup (full warmup incl. vision) | 100.1 s | **50.70-54.82 s** | 45% to 49% shorter |
| Packed KV cache per node | 6.0 GiB | **3.50 to 3.75 GiB** | 2.25 to 2.50 GiB less |
| Short-prompt TTFT (`:8000`) | 138-170 ms | 172.5 ms median | Separate tests |
| C1 Prose Decode (requested T=0.8, thinking on) | N/A | **39.6 tok/s** (TTFT `317.8 ms`, `swap=0`, run `0my1qry287mk`) | Verified |
| C4 Aggregate Decode (requested T=0.8, thinking on) | N/A | **73.1 tok/s** (`20.1 tok/s`/stream, `swap=0`, run `0my1qry287mk`) | Verified |

<details>
<summary>Kernel changes and quality checks</summary>

Round 48 used native MXFP6 and MXFP4 kernels, reduced router time from 2.84 ms to 1.06 ms and halved the data sent between nodes for 26 attention layers. The current launcher uses 64-row MoE tiles. Hybrid tiles and compact serving are optional.

Round 48 passed 70 of 71 gateway checks. The live vision check failed. Four concurrent requests each retrieved the correct answer from 47,641 input tokens. Four simultaneous 500K sessions remain unverified.

The quick check passed 24/24 tool calls and 6/6 retrieval cases. Its loss of 0.147926 was 0.00206 above the reconstructed reference, outside the current 0.002 limit. The latest development tests also missed the [source quality target](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark/blob/5b937ff3b829fdd7c183a32d464491d022f5b911/docs/PROSE_GATE.md).

</details>

## Recipe catalog

| Model | Hardware | Engine | Quant | C1 Decode | Prefill | Weights |
|---|---|---|---|---:|---:|---|
| [DeepSeek-V4.1-Flash-1214](https://github.com/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3-2.78bpw-vLLM-2x-DGX-Spark) | 2x Spark, TP=2 | vLLM + vllm-exl3 | 2.780 bpw per-expert mixed-K MCG EXL3 | 39.6 tok/s C1 / 73.1 tok/s C4 total (earlier prose run, requested T=0.8, thinking on) | 4,999.5 tok/s (64K cold) | [HF](https://huggingface.co/sfxnz/DeepSeek-V4.1-Flash-1214-EXL3) |
| [GLM-5.3-Flash EXL3 4bpw](https://github.com/sfxnz/GLM-5.3-Flash-EXL3-4bpw-TensorFold-2x-DGX-Spark) | 2x Spark, TP=2 | TensorFold (patched) | 4.00 bpw MCG EXL3 | Pending (T=0.7-1.0, Thinking On) | See repo | [HF](https://huggingface.co/sfxnz/GLM-5.3-Flash-EXL3-4bpw) |
| [Qwen4-35B-A3B-FP8](https://github.com/sfxnz/Qwen4-35B-A3B-FP8-vLLM-DGX-Spark) | 1x Spark | vLLM | FP8 | Pending (T=0.7-1.0, Thinking On) | 6,108.9 tok/s (64K cold) | [upstream](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8) |
| [Inkling-2-Mini](https://github.com/sfxnz/Inkling-2-Mini-TensorFold-DGX-Spark) | 1x Spark | TensorFold (patched) | NVFP4/MXFP8 + DFlash2 | Pending (T=0.7-1.0, Thinking On) | 3,024.4 tok/s (16K cold) | [upstream](https://huggingface.co/thinkingmachines/Inkling-2-Mini) |
| [GLM-5.3-Flash NVFP4](https://github.com/sfxnz/GLM-5.3-Flash-NVFP4-vLLM-2x-DGX-Spark) | 2x Spark, TP=2 | vLLM | NVFP4 | Pending (T=0.7-1.0, Thinking On) | See repo | [nvidia](https://huggingface.co/nvidia/GLM-5.3-Flash-NVFP4) |
| [Nemotron 3.5 Lightning 30B-A3B](https://github.com/sfxnz/Nemotron-3.5-Lightning-vLLM-DGX-Spark) | 1x Spark | vLLM (stock) | NVFP4 | Pending (T=0.7-1.0, Thinking On) | See repo | [upstream](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4) |
| [Nemotron 3.5 Super VL 120B-A12B](https://github.com/sfxnz/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4-DGX-SPARK) | 1x Spark | vLLM | NVFP4 | Pending (T=0.7-1.0, Thinking On) | See repo | [upstream](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4) |

C1 decode requires verified non-greedy prose (T=0.7-1.0, thinking on). Pending entries need a matching measurement.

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

## How we measure performance

- Primary benchmarking and cluster verification use [Sparkline](https://github.com/sfxnz/sparkline) (decode concurrency sweeps, salted cold prefill context ladders, TTFT, unified memory headroom, and GPU clock/swap telemetry).
- Every recipe pins its container image digest and weight revision. Raw receipts live in each repo's `evidence/` or `results/` folder.
- Knobs change one at a time against a frozen baseline and revert when they do not clear noise.
- `run.sh` rejects settings measured to fail on GB10 unified memory instead of burying warnings in footnotes.
- Read unified memory headroom with `free -h`, not `nvidia-smi`.

## Hardware

Two-node recipes use NVIDIA DGX Spark (GB10) over a direct QSFP RoCE link. Set `NCCL_IB_HCA` to the active interfaces on your pair.

## Related

- [Sparkline](https://github.com/sfxnz/sparkline): primary benchmark suite, capacity planner, and self-hosted telemetry console for DGX Spark clusters.
- [spark-recipe-template](https://github.com/sfxnz/spark-recipe-template): starter skeleton for new DGX Spark recipes.
- [X @sfxnz](https://x.com/sfxnz) | [Hugging Face](https://huggingface.co/sfxnz)
