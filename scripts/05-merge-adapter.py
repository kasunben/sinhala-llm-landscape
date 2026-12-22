#!/usr/bin/env python3
"""B2, SinLlama study: apply a LoRA adapter to a Llama 3 base model and save the merged model.

Supplement B2 of the paper: supplements/b2-mcq-accuracy/README.md.

The SinLlama adapters (polyglots/SinLlama_v01, polyglots/SinLlama-Instruct-BactrianX)
extend the vocabulary from 128,256 to 139,336 tokens and carry whole embedding and
output layers (PEFT modules_to_save) beside the LoRA weights. So the base model's
embeddings are first resized to the adapter's vocabulary, then the adapter is loaded
and merged.

Checks, after the merge (the run stops if one fails):
  - the vocabulary size of the merged model equals the adapter's;
  - the merged embedding and output layers are exactly the adapter's tensors;
  - at least one layer weight changed (the LoRA part was applied).

Writes <out>/ (safetensors shards, config, the adapter's tokenizer files, the base's
generation_config.json) and <out>/merge.json (inputs, their SHA-256, versions, checks).
Then convert with llama.cpp (convert_hf_to_gguf.py, --outtype q8_0).

Run (PY: a Python with torch, transformers, peft and safetensors; about 24 GB of
memory for the process, CPU only):
    $PY -I 05-merge-adapter.py --base b2/llama3/Meta-Llama-3-8B \
        --adapter b2/sinllama/SinLlama_v01 --out b2/merged/SinLlama
    $PY -I 05-merge-adapter.py --self-test
"""

import argparse
import datetime
import hashlib
import json
import os
import shutil
import sys
import tempfile

TOKENIZER_FILES = ("tokenizer.json", "tokenizer_config.json", "special_tokens_map.json")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def adapter_tensor(adapter, part):
    """The adapter's full tensor for part 'embed_tokens' or 'lm_head' (the trained copy)."""
    from safetensors import safe_open
    with safe_open(os.path.join(adapter, "adapter_model.safetensors"), "pt") as f:
        keys = [k for k in f.keys() if f".{part}." in k + "." and "lora_" not in k and "original_module" not in k]
        pick = [k for k in keys if "modules_to_save" in k] or keys
        if len(pick) != 1:
            sys.exit(f"{adapter}: expected one {part} tensor, found {keys}")
        return f.get_tensor(pick[0])


def merge(base, adapter, out, dtype_name="bfloat16", log=print):
    import torch
    import transformers
    import peft
    from transformers import AutoModelForCausalLM
    from peft import PeftModel

    if os.path.exists(out):
        sys.exit(f"{out} exists; remove it or choose another --out")
    dtype = getattr(torch, dtype_name)
    emb = adapter_tensor(adapter, "embed_tokens")
    head = adapter_tensor(adapter, "lm_head")
    vocab = emb.shape[0]
    log(f"adapter vocabulary {vocab}; loading the base")
    model = AutoModelForCausalLM.from_pretrained(base, dtype=dtype, device_map="cpu")
    probe_name = "model.layers.0.self_attn.q_proj.weight"
    before = dict(model.named_parameters())[probe_name].detach().clone()
    if model.get_input_embeddings().weight.shape[0] != vocab:
        log(f"resizing the embeddings from {model.get_input_embeddings().weight.shape[0]} to {vocab}")
        model.resize_token_embeddings(vocab, mean_resizing=False)
    log("loading and merging the adapter")
    model = PeftModel.from_pretrained(model, adapter).merge_and_unload()
    checks = {
        "vocab_matches": model.get_input_embeddings().weight.shape[0] == vocab == model.get_output_embeddings().weight.shape[0],
        "embeddings_equal_adapter": bool(torch.equal(model.get_input_embeddings().weight.detach().to(emb.dtype), emb)),
        "lm_head_equals_adapter": bool(torch.equal(model.get_output_embeddings().weight.detach().to(head.dtype), head)),
        "lora_changed_layers": not bool(torch.equal(dict(model.named_parameters())[probe_name].detach(), before)),
    }
    log(f"checks: {checks}")
    if not all(checks.values()):
        sys.exit("a check failed: nothing written")
    model.save_pretrained(out, safe_serialization=True, max_shard_size="5GB")
    for f in TOKENIZER_FILES:
        if os.path.exists(os.path.join(adapter, f)):
            shutil.copy2(os.path.join(adapter, f), os.path.join(out, f))
    if os.path.exists(os.path.join(base, "generation_config.json")):
        shutil.copy2(os.path.join(base, "generation_config.json"), os.path.join(out, "generation_config.json"))
    record = {"script": "05-merge-adapter.py", "made": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
              "base": os.path.abspath(base), "adapter": os.path.abspath(adapter), "dtype": dtype_name, "vocab": vocab,
              "adapter_sha256": sha256_file(os.path.join(adapter, "adapter_model.safetensors")),
              "adapter_config_sha256": sha256_file(os.path.join(adapter, "adapter_config.json")),
              "versions": {"torch": torch.__version__, "transformers": transformers.__version__, "peft": peft.__version__},
              "checks": checks}
    with open(os.path.join(out, "merge.json"), "w") as fh:
        json.dump(record, fh, indent=2)
        fh.write("\n")
    log(f"written {out}")
    return record


def self_test():
    """A tiny random Llama, an adapter like SinLlama's (bigger vocabulary, whole embeddings), merged and checked."""
    import torch
    from transformers import LlamaConfig, LlamaForCausalLM
    from peft import LoraConfig, get_peft_model
    torch.manual_seed(0)
    with tempfile.TemporaryDirectory() as d:
        cfg = LlamaConfig(vocab_size=64, hidden_size=16, intermediate_size=32, num_hidden_layers=2,
                          num_attention_heads=2, num_key_value_heads=2, tie_word_embeddings=False)
        base = LlamaForCausalLM(cfg).to(torch.bfloat16)
        base.save_pretrained(os.path.join(d, "base"))
        with open(os.path.join(d, "base", "generation_config.json"), "w") as fh:
            fh.write("{}\n")
        trained = LlamaForCausalLM(cfg).to(torch.bfloat16)
        trained.load_state_dict(base.state_dict())
        trained.resize_token_embeddings(72, mean_resizing=False)
        lcfg = LoraConfig(r=4, lora_alpha=8, target_modules=["q_proj", "v_proj", "up_proj"],
                          modules_to_save=["embed_tokens", "lm_head"], task_type="CAUSAL_LM")
        pm = get_peft_model(trained, lcfg)
        with torch.no_grad():
            for n, p in pm.named_parameters():
                if "lora_B" in n or "modules_to_save" in n:
                    p.normal_(0, 0.5)
        pm.save_pretrained(os.path.join(d, "adapter"))
        with open(os.path.join(d, "adapter", "tokenizer.json"), "w") as fh:
            fh.write("{}\n")
        ids = torch.tensor([[1, 5, 70, 71, 3]])
        with torch.no_grad():
            want = pm(ids).logits.float()
        rec = merge(os.path.join(d, "base"), os.path.join(d, "adapter"), os.path.join(d, "out"), log=lambda *a: None)
        assert rec["vocab"] == 72 and all(rec["checks"].values()), rec
        merged = LlamaForCausalLM.from_pretrained(os.path.join(d, "out"), dtype=torch.bfloat16)
        with torch.no_grad():
            got = merged(ids).logits.float()
        assert torch.allclose(got, want, atol=0.1, rtol=0.05), (got - want).abs().max()
        for f in ("tokenizer.json", "generation_config.json", "merge.json"):
            assert os.path.exists(os.path.join(d, "out", f)), f
        try:
            merge(os.path.join(d, "base"), os.path.join(d, "adapter"), os.path.join(d, "out"), log=lambda *a: None)
            raise AssertionError("overwrote an output")
        except SystemExit:
            pass
    print("self-test passed")


def main():
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True)
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dtype", default="bfloat16", choices=("bfloat16", "float16", "float32"))
    a = ap.parse_args()
    merge(a.base, a.adapter, a.out, a.dtype)


if __name__ == "__main__":
    main()
