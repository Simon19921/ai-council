---
name: ai-council
description: Get a second opinion or a first draft from AI models that are not Claude (Gemini, gpt-oss, others). Use when the owner asks for another AI's view, for a design choice with real trade-offs, a bug that resisted two tries, or an independent look at risky logic. Not for routine edits.
---

# AI Council

**Why it exists:** other models make other mistakes. Reviewers that are all Claude can share a blind spot. **Why it is limited:** the outside models see only what is sent, can't run the tests, and invent APIs. So they advise, and Claude checks and decides.

## Which way to call it
Use the `mcp__ai-council__*` tools if they are there. If not (cloud sessions with several repositories and a project's threads don't load them), run the same thing as a command from the repository root. Use `python3` if `python` doesn't exist. If the council sits in another repository than the files you need, add `--workspace` with that project's folder.

| Need | MCP tool | Command |
|---|---|---|
| What is ready | `council_status` | `python ai-council/council.py status` |
| Opinions, up to 3 models | `ask_council_parallel` | `python ai-council/council.py ask "question" --context a.ts b.ts` |
| One answer or draft | `delegate_task` | `python ai-council/council.py task "task" --out new.ts` |
| Draft, review, fix | `peer_review_build` | `python ai-council/council.py build "task" --out new.ts --context a.ts` |

For a long question, pass `-` as the text and give it on standard input.

## Steps
1. **Decide if it is worth it.** The best free model answers about 20 times a day. A `build` uses 2 to 7 requests.
2. **Check what leaves the computer.** Send the fewest files that make the question clear, by path. In a private repository, ask the owner before the first file, even when no permission prompt appears: project threads and sessions with several repositories show none. For code that must not go to one more company, name `ollama` as provider: then nothing else is ever asked. (Claude itself still reads the file.)
3. **Ask a question that can be answered:** the goal, the constraints, the options considered, and "what would make this fail?". Don't say which option you prefer: models tend to agree.
4. **Read the last lines of the result.** They say which model really answered, whether the answers are independent, and whether the last version was reviewed.
5. **Check every claim** in the code or the official documentation before using it. Two models that agree can both be wrong.
6. **For a draft:** read the whole file before running anything (a new file doesn't show in `git diff`), fix it, then run the project's real checks. If the report says the file has ``` lines inside, check that they belong to it. Use `allow_overwrite` only when the owner agreed to replace that file. Files that tools run by themselves (`conftest.py`, `package.json`, `Makefile`...) can't be drafted: write them yourself from the council's answer.
7. **Tell the owner** what the council added in a line or two, and what you rejected.

If a key or a host is missing, `status` says which. `START-HERE.md` in the package, or `ai-council/README.md`, has the setup steps. Never ask for a key in chat.
