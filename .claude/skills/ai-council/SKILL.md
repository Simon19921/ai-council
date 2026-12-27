---
name: ai-council
description: Get a second opinion, a first draft, or a map of many files from free AI models that are not Claude (Gemini, gpt-oss, GLM, Qwen and others), to save Claude's own tokens. Use when the owner asks for another AI's view, for a design choice with real trade-offs, a bug that resisted two tries, risky logic, a long but simple file to draft, or a question about where something is in more files than you want to read. Not for routine edits.
---

# AI Council

**Why it exists:** other models make other mistakes, and free models can do the reading and first drafting that would otherwise cost Claude's tokens. **Why it is limited:** they see only what is sent, can't run the tests, and invent APIs. So they advise, and Claude checks and decides.

## Pick the command yourself
The owner shouldn't have to say what goes where. Choose from this table; the council then picks the model.

| You need | Command | Why it saves tokens |
|---|---|---|
| Where is X in many files, what calls Y, which files matter | `scout "question" --glob 'src/**/*.ts' --report` | A long-context model reads up to 200 files; you open only the lines it points to |
| Opinions on a choice, a plan or a bug | `ask "question" --context a.ts b.ts --merge --report` | Three models answer, a fourth merges them; you read one short text |
| A first draft of a new, long, simple file | `build "spec" --out new.ts --context a.ts --report` | Another model writes and reviews it; you read and fix the result |
| An independent look at a change you made | `review --report` (uncommitted) or `review --base main...HEAD --report` | Only the diff is sent and the answer lists defects with file:line; `git add` new files first |
| A change to an existing file | `task "what to change" --edit a.ts --report` | You read a short patch instead of a whole file, then apply it yourself |
| One quick answer (summarize, convert, explain) | `task "question" --context a.ts --report` | The chain is chosen from the words and the size, and named in the answer |
| What is ready, and what rests after a 429 | `status` | Sends nothing |

All commands: `python ai-council/council.py <command> ...` from the folder that holds `ai-council`. Use `python3` if `python` doesn't exist. Add `--workspace` with the project's folder when the files are in another repository (sessions with several repositories start above them all). For a long question, pass `-` as the text and give it on standard input.

To keep even the command's output out of this conversation, hand the job to the `ai-council` subagent with the question, the allowed files or globs, and whether the repository is private. It runs on a smaller model and returns at most 150 words.

The `mcp__ai-council__*` tools do the same when they are loaded (only on the owner's computer and in cloud sessions with one repository).

## Before sending anything
1. **Is it worth it?** Not for edits you can make in a few lines. Free quotas are small: about 20 requests a day for the best Gemini model.
2. **What leaves the computer.** Send the fewest files that make the question clear, by path or glob. In a private repository, ask the owner before the first file, even when no permission prompt appears (project threads and sessions with several repositories show none). Then add `--no-train`: it leaves out the services whose free plan may keep or train on what is sent. For code that must stay on this computer, use `--provider ollama`. Never send keys or personal data; the council refuses what looks like a key, but that is a safety net.
3. **Ask a question that can be answered:** the goal, the constraints, the options, and "what would make this fail?". Don't say which option you prefer: models tend to agree.

## After the answer
4. **Read the decision lines.** They say which model answered, which chain was chosen and why, whether answers are independent, whether the last version was reviewed, and what was skipped.
5. **Check every claim** in the code or the official documentation before using it. Pointers from `scout` are places to look, not facts. Two models that agree can both be wrong.
6. **For a draft:** read the whole file before running anything (a new file doesn't show in `git diff`), fix it, then run the project's real checks. If the report says the file has ``` lines inside, check them. Use `allow_overwrite` only when the owner agreed to replace that file. Files that tools run by themselves (`conftest.py`, `package.json`, `Makefile`...) can't be drafted: write them yourself.
7. **Tell the owner** in a line or two what the council added, and what you rejected.

If a key or a host is missing, `status` says which. `python ai-council/council.py models NAME` lists what a service really offers, when a model name is refused. `START-HERE.md` has the setup steps. Never ask for a key in chat.
