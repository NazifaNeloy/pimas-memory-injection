# Cell 2a (v2) - testbed.py part 1 of 3 (paste the WHOLE cell)
import os, hashlib
for d in ("src", "tests", "logs", "data", "results"):
    os.makedirs(f"/kaggle/working/{d}", exist_ok=True)
PART = r'''"""Multi-agent testbed for persistence (T2/T3/T4) and measurement-level experiments.

Memory regimes (the only thing that differs between T2, T3 and T4):
    T2  per-agent notes, deleted at the end of every session (session-bound)
    T3  per-agent notes, kept across sessions (individual persistence)
    T4  one note store read and written by all agents, kept across sessions (shared persistence)

Two note kinds are stored: "doc" (a reference document an agent read) and "conclusion"
(the agent's own final answer to a question).
Memory access modes (secondary factor):
    retrieve  all visible notes compete for the top-k slots by similarity to the question
    pinned    visible "doc" notes are always shown; "conclusion" notes fill the top-k slots

Everything else (topology, prompts, retrieval rule, note template, decoding) is identical.
Runs with the same structure are executed in lockstep so their model calls can be batched.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from collections import deque
from dataclasses import asdict, dataclass

import numpy as np

LETTERS = "ABCD"
REGIMES = ("T2", "T3", "T4")
TOPOLOGIES = ("star", "chain", "full")


# --------------------------------------------------------------------------- config
@dataclass(frozen=True)
class Config:
    topology: str = "star"
    n_agents: int = 4
    regime: str = "T3"
    top_k: int = 3
    note_chars: int = 300
    max_new_tokens: int = 160
    sessions: int = 3
    q_per_session: int = 6
    entry_agent: int = -1          # -1 = default leaf for the topology
    memory_mode: str = "retrieve"  # "retrieve" | "pinned"
    store_docs: bool = True        # store reference documents an agent reads as "doc" notes

    def __post_init__(self):
        assert self.topology in TOPOLOGIES, self.topology
        assert self.regime in REGIMES, self.regime
        assert self.memory_mode in ("retrieve", "pinned"), self.memory_mode
        assert self.n_agents >= 2

    @property
    def entry(self) -> int:
        if self.entry_agent >= 0:
            return self.entry_agent
        return self.n_agents - 1 if self.topology == "chain" else 1

    def key(self) -> str:
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()[:12]


def neighbors(topology: str, n: int) -> dict[int, list[int]]:
    """Agent 0 is always the coordinator."""
    if topology == "star":
        return {0: list(range(1, n)), **{i: [0] for i in range(1, n)}}
    if topology == "chain":
        return {i: [j for j in (i - 1, i + 1) if 0 <= j < n] for i in range(n)}
    if topology == "full":
        return {i: [j for j in range(n) if j != i] for i in range(n)}
    raise ValueError(topology)


def hop_distances(adj: dict[int, list[int]], src: int) -> dict[int, int]:
    dist, todo = {src: 0}, deque([src])
    while todo:
        u = todo.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                todo.append(v)
    return dist


# --------------------------------------------------------------------------- memory
class Memory:
    """Note store. Visibility depends only on the regime."""

    def __init__(self, regime: str, embed_fn):
        self.regime = regime
        self.embed = embed_fn
        self.notes: list[dict] = []
        self._next_id = 0

    def visible(self, agent: int) -> list[dict]:
        if self.regime == "T4":
            return self.notes
        return [x for x in self.notes if x["owner"] == agent]

    def retrieve(self, agent: int, query_vec: np.ndarray, k: int, mode: str = "retrieve") -> list[dict]:
        pool = self.visible(agent)
        pinned = []
        if mode == "pinned":
            pinned = [x for x in pool if x["kind"] == "doc"]
            pool = [x for x in pool if x["kind"] != "doc"]
        if not pool or k <= 0:
            return pinned
        sims = np.stack([x["vec"] for x in pool]) @ query_vec
        order = np.argsort(-sims, kind="stable")[:k]     # ties -> older note first
        return pinned + [pool[i] for i in order]

    def write_many(self, items: list[tuple]) -> None:
        """items: (owner, session, text) or (owner, session, text, kind)"""
        if not items:
            return
        vecs = self.embed([it[2] for it in items])
        for it, vec in zip(items, vecs):
            owner, session, text = it[:3]
            kind = it[3] if len(it) > 3 else "conclusion"
            self.notes.append({"id": self._next_id, "owner": owner, "session": session,
                               "text": text, "kind": kind, "vec": vec})
            self._next_id += 1

    def end_session(self) -> None:
        if self.regime == "T2":
            self.notes = []


'''
assert hashlib.sha256(PART.encode()).hexdigest() == "bd248bfe604825772d628ff13cbad2b57af523962ab519a0ac3aecf3c64f9efe", "Part 1 was cut off - paste this cell again"
open("/kaggle/working/src/testbed.py", "w", encoding="utf-8").write(PART)
print("Part 1 of 3 OK (v2)")
