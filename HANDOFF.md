# Handoff: AI Council version 9 (in its own repository, not merged yet)

Written by Claude (a project thread in Claude Duet) on 2026-12-27. The work it describes is finished. Read this first if you pick it up in Claude Code.

## Where things are
- The owner's ask (2026-12-27): review version 8, build version 9 with the review's fixes, put it in a new repository of its own, and leave a handoff for Claude Code.
- Review of version 8: the Claude Doc "Review of AI Council version 8" (11 problems, each with its fix).
- This repository, `Simon19921/ai-council` (public since 2026-12-27), created 2026-12-27. Versions 9 and 10 are on `main`.
- The merge pieces are already applied here: `.mcp.json`, `.claude/settings.json`, `.gitignore` and `CLAUDE.md` at the top. The originals stay in `ai-council/merge/` for other projects.
- No other repository and no setting was changed.

## How to use it on another project
Start a cloud session with this repository and the project (for example the kitchen app). Such a session starts in the folder above both, reads no permission rules and loads no MCP tools, so use the commands:
```
python ai-council/ai-council/council.py status
```
```
python ai-council/ai-council/council.py ask "question" --workspace kitchen-inventory --context src/a.ts
```
The council's CLAUDE.md rule applies there: in a private repository, ask the owner before the first file is sent.

## Done (2026-12-27)
1. Reviewer order: Gemini before the random OpenRouter router; every step's skipped services are shown (D5, D6).
2. Groq gets an answer length of 4,000 tokens and questions of at most 12,000 characters (D15).
3. `--workspace` and `AI_COUNCIL_WORKSPACE` let a council in its own repository work on another project (D17).
4. Drafts: taken from the first to the last fence, kept whole when they hold their own ``` lines; an answer with no code block is refused (D16).
5. CLAUDE.md piece and START-HERE say that project threads and sessions with several repositories read no permission rules (D12).
6. Cloud setup script installs the MCP library directly, without the repository.
7. The cloud key placeholder is never sent as a key (D10).
8. Tests: 33 to 48, covering the gaps the review found.
9. Files that run code by themselves (conftest.py, setup.py, package.json, Makefile, requirements*.txt, .pth...) are refused (D8).
10. Facts corrected in README and CLAUDE.md piece (Groq limits, Gemini numbers, gemini-helium, Ollama default, Groq training).
11. Small: stdin closed, `test --model`, `python3` rules, OLLAMA_BASE_URL documented, install message asks before permission changes.

## Checks run (2026-12-27, Linux, Python 3.13, no network)
- `python -m unittest discover -s ai-council/tests`: 48 tests pass.
- The tests were also run against version 8's code: 10 of the 15 new tests fail there, so they catch what the review found. The other 5 guard what version 8 already did right.
- 12 deliberate breaks of the new code: all caught by the tests.
- `council.py status` and every `--help` run; all Python files compile; both JSON files in `merge/` parse.
- DECISIONS.md: D5, D6, D8, D10 and D12 have a "v9" note; D15, D16 and D17 are new. REVIEW.md starts with the v8 to v9 table.

## Next steps
1. The owner: create the free keys and save them as network secrets with the placeholder variables (START-HERE.md section 2).
2. Claude, after the owner's yes: one live test, `python ai-council/council.py test groq`, then `test gemini`.
3. The owner: review and merge the draft pull request.
4. Done since (D24): a GitHub workflow that runs the tests on each pull request.

## Not verified (needs the owner's keys or computer)
- No live request was made. First live test: `python ai-council/council.py test groq`, then `test gemini`.
- Whether the cloud proxy adds the key when no Authorization header is sent: the first cloud `test` shows it.
- Groq's free-plan numbers and whether it counts the answer length against its tokens a minute.
- Windows: nothing was run there.

## Version 10 (branch `claude/ai-council-v10`, draft pull request on top of #1; 2026-12-27)
The owner asked (2026-12-27): more free models, the council routing each task to the right model by itself, ideas from similar projects, and the biggest possible cut in Claude's own token use, without breaking the plan's rules. Keep improving as long as tokens last; keep this file current.

Plan, in order (each step is committed on its own):
1. More free providers, each with a "may train on what is sent" flag and a `--no-train` switch: Cloudflare Workers AI, NVIDIA API catalog, Z.ai GLM Flash, SambaNova, Cohere trial (checked on their official pages 2026-12-27; Cerebras, Mistral, Hugging Face, Together, Fireworks, DeepSeek need a card or have no free API; GitHub Models retired 2026-07-30).
2. A quota ledger with cooldowns in `~/.ai-council/state.json`: after a 429, that model is skipped until it may answer again, so no request is wasted (idea from LiteLLM's router).
3. Automatic routing: `--specialty auto` picks the chain from the task's words and size; a `long` chain for large inputs (idea from claude-code-router and LiteLLM's context-window fallbacks).
4. Token savers: `scout` (a long-context free model reads many files and returns only file:line pointers, from consult7), `--report` (full answers go to a file, a short digest comes back), `ask --merge` (a fourth model merges the answers, from PAL/zen consensus).
5. A Haiku subagent `ai-council` so the council's output stays out of the main conversation.
6. Skill rewritten as a "send X to Y" table; README, START-HERE, DECISIONS, tests.

Done so far:
- Step 1 (commit "v10: more free services"): Cloudflare, NVIDIA, Z.ai, SambaNova, Cohere added after the v9 services in each chain; `may_train` flag per service and `--no-train` / `AI_COUNCIL_NO_TRAIN=1`; Z.ai limited to its free "Flash" models; Cloudflare's account id checked before it goes into the address; `council.py models NAME` lists what a service really offers (the new model names come from documentation only: run it once per new key).
- Step 2 (same commit): `~/.ai-council/state.json` keeps requests per model per day and a rest time after a 429 (or when Groq's headers say its day is used up); `status` shows both. Tests: 55 pass.
- Step 3 (commit "v10: choose the chain by itself"): `--specialty auto` is now the default for `task` and the MCP `delegate_task`. `route()` picks `long` above 40,000 characters, `coding` when a file is drafted, else by the task's words (reasoning / coding / fast), and the answer says which chain and why. New `long` chain (Gemini 3.8 Flash, gemini-helium, 3.5 Flash-Lite, Ollama) reads up to 400,000 characters and 200 files. Tests: 57 pass.
- Step 4 (commit "v10: scout, short reports, merged answers"): `scout "question" --glob 'src/**/*.ts'` sends many files (up to 200 files, 380,000 characters, numbered lines) to the long chain and gets back only file:line pointers; files that may hold secrets, dependency folders and hidden folders are left out and listed. `--report` on ask/task/build/scout keeps the full text in `~/.ai-council/reports/` and prints only the lines that decide (warnings always kept). `ask --merge` has a fourth service merge the answers (agreed / disagreed / each position word for word / what to check). MCP: `scout_files` tool and `merge` on `ask_council_parallel`; both in the `ask` permission rules. Tests: 61 pass.
- Step 5 (commit "v10: subagent, skill, docs"): `.claude/agents/ai-council.md`, a Haiku subagent that runs the council with `--report` and returns at most 150 words; sends only what its instructions name, adds `--no-train` for private code.
- Step 6 (same commit): SKILL.md is now a "you need → command" table, so Claude picks the command without being told; README, START-HERE (section 2b: the five optional services, with which are fine for private code), DECISIONS D18 to D22, REVIEW.md "What v10 adds". Tests: 61 pass; 16 deliberate breaks of the v10 code, all caught.

- Step 7 (commit "v10: edits as a patch"): `task --edit FILE` / MCP `propose_edit` saves the model's diff as `FILE.ai-council.patch`, never applied; refuses diffs of other files, non-diffs and self-running files (D23). Tests: 62 pass.

- Step 8 (commits "run the offline tests on GitHub" and "keep the test workflow out of .github"): a workflow for Ubuntu and Windows with Python 3.11 and 3.13 was written and tried; GitHub didn't start the jobs (account billing), so it waited in `ai-council/ci/tests.yml`. Switched on since, in `.github/workflows/tests.yml` (D24).

- Step 9 (commit "v10: review a change as a diff"): `review [--base main...HEAD] [--focus ...]` / MCP `review_change` (D25). Tests: 63 pass.

- Step 10 (commits "v10: fixes from the independent review" and "one test per safety layer"): seven faults the review proved, fixed with tests (D26), including the MCP tool layer with a stand-in library. Each layer was broken on purpose and a test caught it; only `--no-renames` survives alone, because the old-name check behind it catches the same leak.
- Step 11 (commit "v10: free models first in models, OpenRouter picks"): `models NAME` lists free models first and counts the paid ones; `AI_COUNCIL_OPENROUTER_FREE` names up to 3 free OpenRouter models tried in one request (D27).
- Step 12 (commit "v10: fixes from the second review"): a second independent review proved three smaller faults, now fixed with a test: a patch with bare names (`--- sub/x.py`) would have changed the top-level `x.py`, so only `a/` and `b/` names pass; a file name with " b/" and a space could hide a secret file in `review`, so the name is now read whole and an unreadable one is left out; deeply nested `state.json` crashed, now ignored. Tests: 72 pass.

### v10: next ideas, not done (in order of value)
1. A tally of which models' answers Claude kept, to reorder the chains over time (a light version of RouteLLM).
2. Done 2026-12-27: the test workflow is on (D24), and the shared reviewers read each pull request (D29).

### v10: what the owner does
- Nothing is required now. The rule on `main` was added on 2026-12-27: it requires **Claude approval** and the four `offline-tests` checks, so auto-merge can be used (D29).
- **Renew the reviewers' Claude token when it expires.** It lasts one year from the day it was made, so until 2027-12-27 at the latest. Then reviews stop answering and nothing merges until you do this. It works on a phone, in the browser:

1. Open [a new codespace for this project](https://codespaces.new/Simon19921/ai-council) (a small computer in the browser), tap **Create codespace**, and wait for the **Terminal** at the bottom.
2. Paste this in the terminal and press Enter. It also records what is shown, because copying from the terminal doesn't work on a phone:
   ```
   script -q -c "npx -y @anthropic-ai/claude-code setup-token" /tmp/log.txt
   ```
3. Open the link it shows, sign in to Claude and approve. If the page gives a code, paste it in the terminal and press Enter.
4. When the token has appeared, paste this whole block and press Enter. It puts only the token in a file, and should show about 108 characters:
   ```
   python3 -c '
   import re
   s=open("/tmp/log.txt",errors="ignore",newline="").read()
   s=re.sub(r"\x1b\[\d*C"," ",s)
   s=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\r","",s)
   t=re.findall(r"sk-ant-oat[\w-]+(?:\n *[\w-]+(?= *\n))*",s)
   k=re.sub(r"\s","",t[-1]) if t else ""
   open("/tmp/token.txt","w").write(k)
   print("Characters:",len(k))
   '
   ```
5. Open the file, then select all of it and copy it:
   ```
   code /tmp/token.txt
   ```
6. Open [the project's secrets](https://github.com/Simon19921/ai-council/settings/secrets/actions) and tap the pencil next to this name:
   ```
   CLAUDE_CODE_OAUTH_TOKEN
   ```
7. Paste the token as the new value and save. Never paste it in a chat.
8. Open [your codespaces](https://github.com/codespaces), tap **⋯** next to the new one, then **Delete**. That also deletes the files that hold the token.

Also good to know:
- The optional keys are in START-HERE.md section 2b.
- 2026-12-27, first live tests in the cloud: Groq, Gemini, NVIDIA and Cloudflare answer. SambaNova wants a payment method (now in no chain, D18); don't add one. NVIDIA's two old model names were replaced.
