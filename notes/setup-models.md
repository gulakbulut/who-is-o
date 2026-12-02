# Model setup

The main run (prompting) and the training test (before / after) ran in two different setups.

| | Main run (baseline, tell, show) | Training (before / after) |
|---|---|---|
| Where | my Mac, Ollama 0.40.16 | Kaggle notebook, 1 × NVIDIA T4 |
| Gemma | `gemma3:4b`, 3.9B parameters, GGUF Q4_K_M | `unsloth/gemma-3-4b-it`, 4-bit (bitsandbytes), computed in float32 |
| Qwen | `qwen3:4b-instruct`, 4.0B parameters, GGUF Q4_K_M (context 262,144 = the Instruct-2507 version) | `unsloth/Qwen3-4B-Instruct-2507`, 4-bit (bitsandbytes) |
| Decoding | temperature 0, thinking off (`scripts/ask_model.py`) | greedy (`do_sample = False`), at most 64 new tokens |
| Prompt wrapper | Gemma: Ollama's own template; Qwen: the template stored in the model file | Unsloth chat templates "gemma-3" and "qwen3-instruct" |
| Software | Ollama 0.40.16 | Unsloth (version not recorded) |

Source for the Ollama rows: `ollama show gemma3:4b`, `ollama show qwen3:4b-instruct`, `ollama --version` (2 Dec 2026).
The model defaults that `ollama show` lists (temperature, top_k, top_p) do not apply: the script sets temperature 0,
so the top-scoring word is always taken.

## Why the two setups give slightly different answers

Same prompt, same 720 sentences, baseline: Gemma gives the same English text in 371 of 720 sentences and a different
pronoun in 110; Qwen 346 and 41. The differences are mostly in unknown-gender and non-binary sentences, where the
model is unsure; known-gender answers almost never change.

Reasons: two different 4-bit versions of the same model (GGUF Q4_K_M vs bitsandbytes), different engines and
hardware (Apple GPU vs NVIDIA T4), and at temperature 0 a tiny difference decides between two nearly tied words.
For Gemma, more differs than for Qwen (Ollama's own prompt template, float32 on Kaggle), which may explain why Gemma
changes more.

So results are only compared within one setup: baseline / tell / show on the Mac, before / after on Kaggle (D10).
