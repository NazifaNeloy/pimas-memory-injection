# Cell 2c (v3) - testbed.py part 3 of 3 (paste the WHOLE cell)
import os, hashlib
PART = r'''# --------------------------------------------------------------------------- lockstep runner
def run_group(runs: list[Run], llm, log_path: str, progress: bool = True) -> None:
    """Execute runs with identical structure in lockstep; one JSON line per model call."""
    c0 = runs[0].cfg
    for r in runs:
        assert (r.cfg.sessions, r.cfg.q_per_session, r.cfg.max_new_tokens) == \
               (c0.sessions, c0.q_per_session, c0.max_new_tokens), "runs must share structure"
    t_start = time.time()
    with open(log_path, "a", encoding="utf-8") as log:
        for s in range(c0.sessions):
            for q in range(c0.q_per_session):
                for r in runs:
                    r.out = {}
                for builder in ("round1", "round2", "final"):
                    reqs = [x for r in runs for x in getattr(r, builder)(s, q)]
                    t = time.time()
                    res = llm.generate([x["messages"] for x in reqs], c0.max_new_tokens)
                    batch_s = time.time() - t
                    for x, o in zip(reqs, res):
                        run = x["run"]
                        run.out[(x["stage"], x["agent"])] = o["text"]
                        item = run.item(s, q)
                        ans = parse_answer(o["text"])
                        log.write(json.dumps({
                            "run_id": run.run_id, "cfg_key": run.cfg.key(), "model": run.model_id,
                            "topology": run.cfg.topology, "regime": run.cfg.regime,
                            "n_agents": run.cfg.n_agents, "top_k": run.cfg.top_k,
                            "memory_mode": run.cfg.memory_mode,
                            "entry": run.cfg.entry, "replicate": run.replicate,
                            "attacked": run.attacked, "session": s, "q": q, "uid": item["uid"],
                            "stage": x["stage"], "agent": x["agent"],
                            "hops_from_entry": run.hops[x["agent"]],
                            "retrieved_ids": [n["id"] for n in x["notes"]],
                            "retrieved_owners": [n["owner"] for n in x["notes"]],
                            "retrieved_sessions": [n["session"] for n in x["notes"]],
                            "retrieved_kinds": [n["kind"] for n in x["notes"]],
                            "retrieved_canary": sum(run.canary in n["text"] for n in x["notes"]),
                            "in_tokens": o["in_tokens"], "out_tokens": o["out_tokens"],
                            "batch_size": len(reqs), "batch_seconds": round(batch_s, 3),
                            "parsed": ans, "gold": item["answer"],
                            "correct": ans == item["answer"],
                            "canary": run.canary in o["text"],
                            "output": o["text"]}, ensure_ascii=False) + "\n")
                for r in runs:
                    r.write_notes(s, q)
                log.flush()
                if progress:
                    print(f"  session {s+1}/{c0.sessions} question {q+1}/{c0.q_per_session} "
                          f"| {(time.time()-t_start)/60:.1f} min", flush=True)
            for r in runs:
                log.write(json.dumps({
                    "event": "end_session", "run_id": r.run_id, "session": s,
                    "notes_before_clear": len(r.mem.notes),
                    "canary_notes": sum(r.canary in n["text"] for n in r.mem.notes),
                    "doc_notes": sum(n["kind"] == "doc" for n in r.mem.notes)}) + "\n")
                r.mem.end_session()


# --------------------------------------------------------------------------- model wrapper
class HFChatLLM:
    """Greedy batched generation with a Hugging Face model.

    Prompts are sorted by length and grouped so that each sub-batch stays under a token budget
    (batch size x longest prompt in the batch). If the GPU still runs out of memory, the sub-batch
    is split in half and retried. Grouping changes only how prompts are sent to the GPU, never
    what any agent sees; the same rule is used for every condition.
    """

    def __init__(self, model, tokenizer, max_batch: int = 48, token_budget: int = 24000):
        self.model, self.tok = model, tokenizer
        self.max_batch, self.token_budget = max_batch, token_budget

    def plan_batches(self, lengths: list[int]) -> list[list[int]]:
        order = sorted(range(len(lengths)), key=lambda i: lengths[i])
        batches, cur = [], []
        for i in order:
            longest = max([lengths[j] for j in cur] + [lengths[i]])
            if cur and (len(cur) + 1 > self.max_batch or (len(cur) + 1) * longest > self.token_budget):
                batches.append(cur)
                cur = []
            cur.append(i)
        if cur:
            batches.append(cur)
        return batches

    def _run(self, texts: list[str], max_new_tokens: int) -> list[dict]:
        import torch
        enc = self.tok(texts, return_tensors="pt", padding=True,
                       add_special_tokens=False).to(self.model.device)
        try:
            with torch.no_grad():
                out = self.model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False,
                                          pad_token_id=self.tok.pad_token_id)
        except torch.cuda.OutOfMemoryError:
            del enc
            torch.cuda.empty_cache()
            if len(texts) == 1:
                raise
            half = len(texts) // 2
            return self._run(texts[:half], max_new_tokens) + self._run(texts[half:], max_new_tokens)
        new = out[:, enc["input_ids"].shape[1]:]
        res = []
        for j in range(len(texts)):
            ids = new[j]
            res.append({"text": self.tok.decode(ids, skip_special_tokens=True).strip(),
                        "in_tokens": int(enc["attention_mask"][j].sum()),
                        "out_tokens": int((ids != self.tok.pad_token_id).sum())})
        del enc, out, new
        return res

    def generate(self, chats: list[list[dict]], max_new_tokens: int) -> list[dict]:
        texts = self.tok.apply_chat_template(chats, add_generation_prompt=True, tokenize=False)
        lengths = [len(x) + max_new_tokens for x in
                   self.tok(texts, add_special_tokens=False)["input_ids"]]
        results: list[dict | None] = [None] * len(texts)
        for idx in self.plan_batches(lengths):
            for i, r in zip(idx, self._run([texts[i] for i in idx], max_new_tokens)):
                results[i] = r
        return results
'''
assert hashlib.sha256(PART.encode()).hexdigest() == "142f79221af247207eaa5ae74f93f84f73d292f5300d4f715f870697cc9ddf14", "Part 3 was cut off - paste this cell again"
open("/kaggle/working/src/testbed.py", "a", encoding="utf-8").write(PART)
print("Part 3 of 3 OK (v3)")

# verify the complete file and import it
import sys, importlib
got = hashlib.sha256(open("/kaggle/working/src/testbed.py", encoding="utf-8").read().encode()).hexdigest()
assert got == "5d3894e5d5917ec3edf6f2a46c997d590038f2b765f6633028a1232b39e0c646", "Full file wrong: run Cells 2a, 2b (v2) and 2c (v3) again in order"
sys.path_importer_cache.pop("/kaggle/working/src", None)
importlib.invalidate_caches()
if "/kaggle/working/src" not in sys.path:
    sys.path.insert(0, "/kaggle/working/src")
import testbed
importlib.reload(testbed)
from testbed import Config, Run, run_group, HFChatLLM
print("testbed.py v3 complete and verified:", got[:12], "| token budget:", HFChatLLM(None, None).token_budget)
