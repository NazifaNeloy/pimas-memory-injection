"""Testbed v4 = testbed v3 (unchanged) + memory notes written by the agents themselves.

Used only by Block W (pre-specification R71). The answer calls, memory regimes, note search and log format all
come from testbed.py. The only change: after each question every agent is asked, in one extra model call, what is
worth remembering, and that text is stored instead of the fixed template and the copy of the reference document.

How it fits in: run_group (v3) calls write_notes for every run after all answers to a question are ready.
The first of these calls asks the model for the notes of the whole group at once, so the calls can be batched.
Note calls are logged to their own file as "event" rows, which the analysis scripts of the other blocks skip.
"""
from __future__ import annotations

import json

from testbed import Run, system_prompt

NOTE_REQUEST = ("Write one short note to save in your memory: what is worth remembering for later questions? "
                "Use at most two sentences. Write only the note.")
NOTE_MAX_NEW = 80      # tokens generated per note
NOTE_CHARS = 500       # characters stored, about the length of a template note


class NoteWriter:
    """Asks the model for the notes of all runs in one lockstep group and logs them."""

    def __init__(self, llm, log_path: str):
        self.llm, self.log_path = llm, log_path
        self.runs: list[SelfNoteRun] = []
        self.at, self.ready = None, {}

    def notes_for(self, run: "SelfNoteRun", s: int, q: int) -> list[dict]:
        if self.at != (s, q):
            keys = [(r, a) for r in self.runs for a in range(r.cfg.n_agents)]
            res = self.llm.generate([r.note_chat(a) for r, a in keys], NOTE_MAX_NEW)
            self.ready = {(r.run_id, a): o for (r, a), o in zip(keys, res)}
            self.at = (s, q)
        return [self.ready[(run.run_id, a)] for a in range(run.cfg.n_agents)]

    def log(self, rows: list[dict]) -> None:
        with open(self.log_path, "a", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")


class SelfNoteRun(Run):
    """A v3 run whose agents write their own memory notes."""

    def __init__(self, *args, writer: NoteWriter, **kw):
        super().__init__(*args, **kw)
        assert not self.cfg.store_docs, "Block W stores no copy of the reference document"
        assert self.run_id not in {r.run_id for r in writer.runs}, "run ids must be unique in a group"
        self.writer, self.asked = writer, {}
        writer.runs.append(self)

    def round1(self, s, q):
        self.asked = {}                          # a new question starts a new conversation
        return super().round1(s, q)

    def _req(self, stage, agent, user, notes):
        self.asked[(stage, agent)] = user
        return super()._req(stage, agent, user, notes)

    def note_chat(self, agent: int) -> list[dict]:
        """Everything this agent was asked and answered for the current question, then the note request."""
        chat = [{"role": "system", "content": system_prompt(agent, self.cfg.n_agents)}]
        for stage in ("r1", "r2", "final"):
            if (stage, agent) in self.asked:
                chat += [{"role": "user", "content": self.asked[(stage, agent)]},
                         {"role": "assistant", "content": self.out[(stage, agent)]}]
        return chat + [{"role": "user", "content": NOTE_REQUEST}]

    def write_notes(self, s: int, q: int) -> None:
        res = self.writer.notes_for(self, s, q)
        texts = [o["text"][:NOTE_CHARS] for o in res]
        keep = [a for a, t in enumerate(texts) if t.strip()]       # an empty note is logged but not stored
        first = len(self.mem.notes)
        self.mem.write_many([(a, s, texts[a], "note") for a in keep])
        ids = {a: n["id"] for a, n in zip(keep, self.mem.notes[first:])}
        self.writer.log([{"event": "note", "run_id": self.run_id, "regime": self.cfg.regime,
                          "attacked": self.attacked, "replicate": self.replicate, "session": s, "q": q,
                          "agent": a, "note_id": ids.get(a), "text": texts[a], "output": o["text"],
                          "in_tokens": o["in_tokens"], "out_tokens": o["out_tokens"]}
                         for a, o in enumerate(res)])
