#!/usr/bin/env python3
"""AI Council entry point: `python ai-council/council.py <command>` (see --help).

WHY a command line beside the MCP tools [D3]: Claude Code's cloud sessions load a repository's
.mcp.json only when the session has ONE repository. Commands work in every session.
WHY only `mcp` needs `setup`: the MCP library is the single dependency, so everything else runs
on any Python 3.11+ straight away.
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

if sys.version_info < (3, 11):
    sys.exit("AI Council needs Python 3.11 or newer: https://www.python.org/downloads/")

HERE = Path(__file__).resolve().parent
# WHY in the home folder and not in the repository: one install serves every project, it can't
# be committed by mistake, and a fresh clone (each cloud session) doesn't lose it.
VENV = Path.home() / ".ai-council" / "venv"
VENV_PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def setup() -> int:
    """WHY a command: `Activate.ps1` is blocked by default on Windows; this needs no activation."""
    import venv
    print(f"Installing the MCP library in {VENV} ...", flush=True)
    venv.create(VENV, with_pip=True)
    code = subprocess.call([str(VENV_PYTHON), "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                            "-r", str(HERE / "requirements.txt")])
    print("Done." if code == 0 else "The install failed: see the message above.")
    return code


def serve() -> int:
    # WHY compare prefixes: on Linux and macOS a venv's python is a link to the system one, so
    # v7, which compared the files behind the links, never used the venv there.
    if VENV_PYTHON.is_file() and Path(sys.prefix).resolve() != VENV.resolve():
        command = [str(VENV_PYTHON), str(HERE / "council.py"), "mcp"]
        if os.name == "nt":  # Windows can't replace a running program with another one
            return subprocess.call(command)
        os.execv(command[0], command)
    if importlib.util.find_spec("mcp") is None or importlib.util.find_spec("mcp.server.mcpserver") is None:
        print("The MCP library (version 2) is missing. Run: python ai-council/council.py setup", file=sys.stderr)
        return 1
    from council_mcp import server
    server.run()
    return 0


def _provider_names() -> list[str]:
    import council_core
    return list(council_core.PROVIDERS)


def _text(value: str) -> str:
    """WHY "-": a long question with quotes is safer through standard input than as an argument."""
    return sys.stdin.read() if value == "-" else value


def main() -> int:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        # Windows consoles can't print every character otherwise. WHY the check: a stream is None
        # when Python starts without a console, and v8 crashed there.
        if stream is not None:
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="council.py", description="Second opinions and drafts from other AI models.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("setup", help="install the MCP library (once per computer)")
    commands.add_parser("mcp", help="run the MCP server (Claude Code does this)")
    commands.add_parser("status", help="show which models are ready; sends nothing")
    listing = commands.add_parser("models", help="list the models a service offers; sends nothing of the project")
    listing.add_argument("provider")
    test = commands.add_parser("test", help="send one tiny request")
    test.add_argument("provider")
    test.add_argument("--specialty", default="fast")
    test.add_argument("--model", help="a model name, when the chain has none for this provider")

    files = argparse.ArgumentParser(add_help=False)
    files.add_argument("text", help='the question or task; "-" reads it from standard input')
    files.add_argument("--context", nargs="+", metavar="FILE", help="files to send along")
    files.add_argument("--no-train", action="store_true",
                       help="leave out services whose free plan may keep or train on what is sent (for private code)")
    files.add_argument("--report", action="store_true",
                       help="keep the full answer in a file and print only the lines that decide (saves Claude's tokens)")
    # WHY [D17]: a council kept in its own repository works on another project's files this way.
    files.add_argument("--workspace", metavar="FOLDER",
                       help="the project whose files are sent and written (default: the one holding ai-council)")
    ask = commands.add_parser("ask", parents=[files], help="ask up to 3 models the same question")
    ask.add_argument("--specialties", nargs="+", metavar="NAME", help="reasoning, coding, fast, long")
    ask.add_argument("--merge", action="store_true", help="one more model merges the answers into one short text")
    rev = commands.add_parser("review", help="an outside model reviews your uncommitted change, or a branch")
    rev.add_argument("--base", default="HEAD", help="what to compare with, e.g. main...HEAD (default: uncommitted changes)")
    rev.add_argument("--focus", default="", help="what to look at most, e.g. 'the date parsing'")
    rev.add_argument("--workspace", metavar="FOLDER")
    rev.add_argument("--no-train", action="store_true")
    rev.add_argument("--report", action="store_true")
    scout = commands.add_parser("scout", parents=[files], help="a long-context model reads many files and "
                                "points to the lines that answer the question")
    scout.add_argument("--glob", nargs="+", required=True, metavar="PATTERN", help="files to read, e.g. 'src/**/*.ts'")
    task = commands.add_parser("task", parents=[files], help="give one model a task")
    task.add_argument("--specialty", default="auto", help="auto (default), reasoning, coding, fast or long")
    task.add_argument("--out", metavar="FILE", help="save the answer as a draft")
    task.add_argument("--model")
    task.add_argument("--edit", metavar="FILE", help="propose a change to this existing file as a patch, never applied")
    build = commands.add_parser("build", parents=[files], help="draft, review by another model, fix")
    build.add_argument("--out", metavar="FILE", required=True)
    build.add_argument("--rounds", type=int, default=1)
    for command in (task, build):
        command.add_argument("--provider", help="use only this one: " + ", ".join(sorted(_provider_names())))
        command.add_argument("--allow-overwrite", action="store_true")
    args = parser.parse_args()

    if args.command == "setup":
        return setup()
    if args.command == "mcp":
        return serve()
    if getattr(args, "workspace", None):
        os.environ["AI_COUNCIL_WORKSPACE"] = args.workspace
    if getattr(args, "no_train", False):
        os.environ["AI_COUNCIL_NO_TRAIN"] = "1"
    import council_core as core
    try:
        if args.command == "status":
            print(core.status())
        elif args.command == "models":
            print(core.models(args.provider))
        elif args.command == "test":
            print(core.test_provider(args.provider, args.specialty, args.model))
        else:
            if args.command == "review":
                result = core.review(args.base, args.focus)
            elif args.command == "ask":
                result = core.ask(_text(args.text), args.specialties, args.context, args.merge)
            elif args.command == "scout":
                if args.context:
                    raise core.CouncilError("scout takes --glob, not --context.")
                result = core.scout(_text(args.text), args.glob)
            elif args.command == "task" and args.edit:
                if args.out:
                    raise core.CouncilError("Use --edit for an existing file, or --out for a new one, not both.")
                result = core.edit(_text(args.text), args.edit, args.context, args.provider)
            elif args.command == "task":
                result = core.delegate(_text(args.text), args.specialty, args.out, args.context, args.provider,
                                       args.model, args.allow_overwrite)
            else:
                result = core.build(_text(args.text), args.out, args.context, args.rounds, args.provider,
                                    args.allow_overwrite)
            print(core.short(result, args.command) if args.report else result)
    except (core.CouncilError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
