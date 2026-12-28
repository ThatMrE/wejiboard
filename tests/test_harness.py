"""Stdlib tests for the tinyharness and other-models skills."""
from __future__ import annotations

import importlib.util
import io
import sys
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / ".claude" / "skills" / "harness"
OTHER = ROOT / ".claude" / "skills" / "other-models"
sys.path.insert(0, str(HARNESS))

import agent  # noqa: E402
import providers  # noqa: E402
import tools  # noqa: E402
from jev import Decisions, MockJev  # noqa: E402


def load_llm():
    spec = importlib.util.spec_from_file_location("llm_shim", OTHER / "llm.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class EncodingTests(unittest.TestCase):
    def test_session_roundtrip_uses_utf8(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "sessions" / "s.jsonl"
            with warnings.catch_warnings():
                warnings.simplefilter("error", EncodingWarning)
                session = agent.Session(path)
                session.append({"role": "user", "text": "ghosts ♥ emoji"})
                loaded = agent.Session(path)
            self.assertEqual(loaded.transcript()[0]["text"], "ghosts ♥ emoji")

    def test_workspace_read_write_edit(self):
        with tempfile.TemporaryDirectory() as td:
            ws = tools.Workspace(td)
            with warnings.catch_warnings():
                warnings.simplefilter("error", EncodingWarning)
                tools.t_write(ws, {"path": "note.txt", "content": "planchette"})
                self.assertIn("planchette", tools.t_read(ws, {"path": "note.txt"}))
                tools.t_edit(ws, {"path": "note.txt", "old": "planchette", "new": "Weji"})
                self.assertIn("Weji", tools.t_read(ws, {"path": "note.txt"}))


class WorkspaceTests(unittest.TestCase):
    def test_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as td:
            ws = tools.Workspace(td)
            with self.assertRaises(PermissionError):
                ws.path("../outside.txt")

    def test_plan_mode_blocks_writes(self):
        verdict = tools.permission("write", {"path": "index.html"}, "plan")
        self.assertTrue(verdict.startswith("deny:"))
        self.assertEqual(tools.permission("write", {"path": "plan.md"}, "plan"), "allow")


class ProviderTests(unittest.TestCase):
    def test_resolve_default_and_colon_spec(self):
        name, model, cfg = providers.resolve("grok")
        self.assertEqual(name, "grok")
        self.assertEqual(model, "grok-4.6")
        self.assertEqual(cfg["api"], "openai")
        name, model, _ = providers.resolve("ollama:llama3.2:3b")
        self.assertEqual((name, model), ("ollama", "llama3.2:3b"))

    def test_unknown_provider(self):
        with self.assertRaises(ValueError):
            providers.resolve("not-a-model")

    def test_mock_script(self):
        brain = providers.Mock([{"text": "hello", "tool_calls": [{"name": "read", "args": {"path": "a"}}]}])
        reply = brain.complete("sys", [{"role": "user", "text": "hi"}], [])
        self.assertEqual(reply["text"], "hello")
        self.assertEqual(reply["tool_calls"][0]["name"], "read")
        self.assertTrue(reply["tool_calls"][0]["id"].startswith("call_"))

    def test_ask_uses_mock(self):
        with mock.patch.object(providers, "make_provider", return_value=providers.Mock([{"text": "ok"}])):
            self.assertEqual(providers.ask("mock", "ping"), "ok")


class AgentLoopTests(unittest.TestCase):
    def test_mock_agent_stops_without_tools(self):
        with tempfile.TemporaryDirectory() as td:
            brain = providers.Mock([{"text": "done"}])
            runner = agent.Agent(brain, td, persist=False, yolo=True, log=lambda *_: None)
            self.assertEqual(runner.run("finish"), "done")

    def test_session_branch_keeps_old_future(self):
        with tempfile.TemporaryDirectory() as td:
            session = agent.Session(Path(td) / "s.jsonl")
            first = session.append({"role": "user", "text": "one"})
            session.append({"role": "assistant", "text": "two", "tool_calls": []})
            session.head = first
            session.append({"role": "user", "text": "branch"})
            texts = [m["text"] for m in session.transcript()]
            self.assertEqual(texts, ["one", "branch"])
            stored = Path(td, "s.jsonl").read_text(encoding="utf-8")
            self.assertIn("two", stored)


class LlmShimTests(unittest.TestCase):
    def test_shim_loads_harness_providers(self):
        llm = load_llm()
        self.assertTrue(callable(llm.ask))
        self.assertEqual(llm.resolve("gemini")[0], "gemini")
        self.assertEqual(Path(llm.__file__).resolve(), (HARNESS / "providers.py").resolve())

    def test_install_skill_vendors_providers_as_llm(self):
        with tempfile.TemporaryDirectory() as td:
            dest = providers.install_skill(td, "other-models")
            copied = (dest / "llm.py").read_text(encoding="utf-8")
            source = (HARNESS / "providers.py").read_text(encoding="utf-8")
            self.assertEqual(copied, source)
            self.assertIn("name: other-models", (dest / "SKILL.md").read_text(encoding="utf-8"))


class JevFallbackTests(unittest.TestCase):
    def test_risk_gate_asks_when_jev_fails(self):
        def boom(*_a, **_k):
            raise RuntimeError("offline")

        decisions = Decisions(MockJev(boom))
        verdict, answer = decisions.risk_gate("rm -rf /", "/tmp")
        self.assertEqual(verdict, "ask")
        self.assertIsNone(answer)


class CliSmokeTests(unittest.TestCase):
    def test_providers_list(self):
        buf = io.StringIO()
        with mock.patch("sys.stdout", buf):
            providers.main(["--list"])
        self.assertIn("grok", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
