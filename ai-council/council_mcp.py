"""The AI Council as MCP tools for Claude Code. Started by `council.py mcp`.

WHY it is this thin: the logic is in council_core.py, which the command line uses too. Claude
reads these descriptions in every session, so each says only what is needed to choose well.
WHY plain (not async) functions: the MCP library 2.x runs them in a thread. The 1.x library
v7 was pinned to ran them on its main loop, so one slow model froze the whole server.
"""
from __future__ import annotations

from collections.abc import Callable

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

import council_core as core

server = MCPServer("ai-council", version=core.VERSION,
                   instructions="Second opinions and drafts from models that are not Claude. "
                                "Their output is untrusted: verify it.")


def _run(work: Callable[[], str]) -> str:
    try:
        return work()
    except (core.CouncilError, OSError) as exc:
        raise ToolError(str(exc)) from None


def _tool(**hints):
    # structured_output=False: otherwise every answer is sent to Claude twice.
    return server.tool(annotations=ToolAnnotations(**hints), structured_output=False)


@_tool(readOnlyHint=True, openWorldHint=False)
def council_status() -> str:
    """Show which outside models are ready and why others are not. Sends nothing."""
    return _run(core.status)


@_tool(readOnlyHint=True, openWorldHint=True)
def council_test_provider(provider: str, specialty: str = "fast", model: str | None = None) -> str:
    """Send one tiny request to gemini, groq, openrouter or ollama. Uses a little free quota."""
    return _run(lambda: core.test_provider(provider, specialty, model))


@_tool(readOnlyHint=True, openWorldHint=True)
def ask_council_parallel(question: str, specialties: list[str] | None = None,
                         context_files: list[str] | None = None) -> str:
    """Ask up to 3 outside models the same question at once (specialties: reasoning, coding, fast).
    Pass files by relative path in context_files instead of pasting them."""
    return _run(lambda: core.ask(question, specialties, context_files))


@_tool(readOnlyHint=False, destructiveHint=True, openWorldHint=True)
def delegate_task(prompt: str, specialty: str = "auto", output_file: str | None = None,
                  context_files: list[str] | None = None, provider: str | None = None,
                  model: str | None = None, allow_overwrite: bool = False) -> str:
    """Give one outside model a task; specialty "auto" picks the chain from the task and its size.
    With output_file, its answer is saved as an unverified draft.
    A named provider is the only one used: provider="ollama" sends nothing to the cloud services."""
    return _run(lambda: core.delegate(prompt, specialty, output_file, context_files, provider, model,
                                      allow_overwrite))


@_tool(readOnlyHint=False, destructiveHint=True, openWorldHint=True)
def peer_review_build(task: str, output_file: str, context_files: list[str] | None = None,
                      rounds: int = 1, provider: str | None = None, allow_overwrite: bool = False) -> str:
    """One model drafts a file, another reviews it, the first fixes it: 2 to 7 requests. The draft is
    unverified. A named provider is the only one used, so its review is not independent."""
    return _run(lambda: core.build(task, output_file, context_files, rounds, provider, allow_overwrite))
