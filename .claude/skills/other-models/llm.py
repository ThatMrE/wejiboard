"""CLI and import shim for the other-models skill.

The implementation lives once, in the tinyharness skill:

    ../harness/providers.py

`python3 llm.py ...` and `from llm import ask, ask_many, chat` load that file.
To vendor this skill into another repository, copy providers.py as llm.py
(`python3 llm.py --install-skill REPO` does that).
"""
import importlib.util
import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "harness" / "providers.py"


def _load():
    if not _SRC.is_file():
        raise FileNotFoundError(
            f"tinyharness providers.py not found at {_SRC}. "
            "Keep one copy of the model client in the harness skill."
        )
    name = "llm" if __name__ != "__main__" else "llm_cli"
    spec = importlib.util.spec_from_file_location(name, _SRC)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {_SRC}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_mod = _load()

if __name__ == "__main__":
    raise SystemExit(_mod.main())

# Re-export the public API so `from llm import ask` keeps working in this repo.
globals().update({k: v for k, v in vars(_mod).items() if k != "__name__"})
