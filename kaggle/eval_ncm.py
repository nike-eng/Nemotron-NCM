"""Score a model on HELD-OUT NCM tasks (seeds 900+), verified with rustc. Run on Kaggle/Colab GPU.
Usage:  python eval_ncm.py base            -> base Qwen
        python eval_ncm.py lora PATH       -> Qwen + your LoRA adapter folder
Needs rustc (Kaggle: curl https://sh.rustup.rs -sSf | sh -s -- -y ; source ~/.cargo/env)."""
import sys, collections
import ncm_proposer as P

BASE = "Qwen/Qwen2.5-Coder-7B-Instruct"

def evaluate(gen, seeds):
    ncm = P.LiveNCMCoprocessor()
    stat = collections.defaultdict(lambda: [0, 0])
    for s in seeds:
        bp = ncm.generate_arena_blueprint(s)
        for t in P.make_tasks(bp):
            code = P.extract_code(gen(P.SYSTEM, P.build_prompt(bp, t)))
            ok = bool(code) and P.verify(bp, t, code)[0]
            stat[t["name"]][0] += ok; stat[t["name"]][1] += 1
    tot = [sum(v[0] for v in stat.values()), sum(v[1] for v in stat.values())]
    for k, (a, b) in stat.items(): print("%-22s %d/%d" % (k, a, b))
    print("TOTAL %d/%d = %.1f%%" % (tot[0], tot[1], 100.0 * tot[0] / max(1, tot[1])))
    return tot

def hf_gen(adapter=None):
    from unsloth import FastLanguageModel
    model, tok = FastLanguageModel.from_pretrained(model_name=adapter or BASE, max_seq_length=4096, dtype=None, load_in_4bit=True)
    FastLanguageModel.for_inference(model)
    def gen(system, user):
        text = tok.apply_chat_template([{"role": "system", "content": system}, {"role": "user", "content": user}],
                                       tokenize=False, add_generation_prompt=True)
        ids = tok(text, return_tensors="pt").to("cuda")
        out = model.generate(**ids, max_new_tokens=1024, do_sample=False)
        return tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)
    return gen

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "base"
    adapter = sys.argv[2] if mode == "lora" else None
    evaluate(hf_gen(adapter), range(900, 930))
