# Decisions, and why

The code and settings point here as [D1], [D2]... Add new decisions at the end, with a date. If one changes, say so under it instead of deleting it: the old reason is what stops the same mistake from coming back. All are from the v8 review, 2026-12-26, unless noted. Changes from the review of v8 (2026-12-27) are marked "v9".

### D1. Claude leads, the council advises (since v2, kept)
Outside models see only what is sent and can't run tests. So they never approve anything, and Claude checks each claim. **Not chosen:** several AIs working on their own. It costs more, and nobody would be responsible for the result.

### D2. No library for the requests
All four services accept the same small JSON request, so Python's own library is enough. **Gained:** the council works in any session with no install, and there is one less package that changes often (the OpenAI one went from 2 to 3 in August 2026, and v7 was pinned to 2). **Cost:** about 60 lines of our own, tested against a real local web server.

### D3. Commands as well as MCP tools
Claude Code's cloud sessions load a repository's `.mcp.json` only when the session has one repository ([official page](https://code.claude.com/docs/en/cloud-environments)). In a session with two, v7 simply wasn't there. Commands work in both. Both use the same code, so they can't drift apart. **Not chosen:** commands only, because the MCP tools are easier for Claude to find and have clearer permission rules.

### D4. A named provider is the only one used
In v7, `preferred_provider="ollama"` was described as keeping code "100% on your PC", but a failure sent the same code to Gemini. The word now means "only". Without a name, the fallback chain works as before. For the same reason Ollama must be on this computer, and its "-cloud" models are refused.

### D5. Which models, in which order
- **Reviewer: Groq gpt-oss-120b first,** not OpenRouter's free router as in v7. That router picks a free model at random, so the quality of the review would change from one call to the next.
- **Coding: Gemini 3.8 Flash first,** for its very long input. Its free limit is small (20 a day), so one review round is the default, not two.
- **Not chosen yet: `gemini-helium`,** which is newer and reported free. Its page could not be opened during this review. Try it with `python ai-council/council.py task "Say OK" --provider gemini --model gemini-helium`. If it works, put it first in `AI_COUNCIL_CHAIN_CODING`.
- **One local model** by default, small enough for an ordinary computer.
- **v9, reviewer order changed:** Groq, then Gemini, then OpenRouter's free router. In v8 the router came second, and Groq is skipped for any review over 12,000 characters (task, context and draft together), so most real reviews got a random model. `build` still moves the draft's own service to the end, so Gemini never reviews a Gemini draft while another service is ready.
- **v9, `gemini-helium` is now confirmed** on Google's page: stable, free, "for high-volume workloads". Being made for volume, it is a candidate for the `fast` chain rather than for coding. Try it as above.

### D6. The report says who really answered
An opinion is independent only if it comes from another model. The same model can sit behind two services, so the name in the answer counts, not the name requested. The report also says what was skipped and why, and whether the last version was reviewed.
**v9:** `build` lists the draft, each review and each fix with what each of them skipped. v8 showed only the first draft's skips, so a reviewer that fell back looked like a choice.

### D7. Refuse before sending
Wrong path, existing file, too much text, a key in the text: all are checked before the first request. v7 found out about an existing file after using the quota.

### D8. Outside text can't write files that steer tools
Drafts can't go to a file or folder whose name starts with a dot (`.github`, `.claude`, `.mcp.json`), to `CLAUDE.md`-type files, or to the council itself. Those take effect without anyone reading them first. v7 allowed them all.
**v9:** the same now holds for files that tools run by themselves: `conftest.py` (run by every pytest), `setup.py`, `pyproject.toml`, `package.json`, `Makefile`, `requirements*.txt`, `.pth` files, `AGENTS.override.md` and similar. v8 accepted them. Claude can still write them after reading the draft.

### D9. Free by default
Paid OpenRouter models are refused unless `AI_COUNCIL_ALLOW_PAID=1`. The council can't see whether billing is on for a Google or Groq account, so keep it off there.

### D10. Keys: the environment, never a file here
In the cloud, a key goes in **Network secrets**: it is added outside the session, so no command can read it. A program then sees no key at all, so the environment variables hold a placeholder that says which services are ready. v7's documents said to copy `.env.example` to `.env`, but nothing ever read that file. It is gone.
**v9:** the placeholder `from-network-secret` is never sent as a key: the request goes without an `Authorization` header, which the proxy adds. v8 sent `Bearer from-network-secret`, and the official page doesn't say whether the proxy replaces a header that is already there.

### D11. One folder, and a `merge` folder
v7 put its own `README.md`, `CLAUDE.md`, `tests/` and `requirements.txt` at the top of the repository, where most projects already have theirs. Now unzipping can't replace anything.

### D12. Ask before sending
Every tool that sends text asks first. To stop being asked for one you trust, move its line from `ask` to `allow` in `.claude/settings.json`. In cloud sessions, a repository's `allow` lines are ignored, and with several repositories none of these rules is read: there, the skill's own rule applies.
**v9:** a project's threads read none of these rules either, however many repositories they have ([official page](https://code.claude.com/docs/en/claude-projects)), and v8 said its setup was "enough for every kind of session". So the rule "ask the owner before the first file of a private repository is sent" is now also in the CLAUDE.md piece, which every session reads. The rules exist for `python3` too, since a rule matches the command as typed.

### D13. No automatic "Stop" hook (since v3, kept)
A hook can't tell whether work is correct, and gives false confidence. The project's own tests and reviews do that.

### D14. Python 3.11 and MCP library 2
Version 2 of the library needs 3.11, and it keeps the server responsive during a slow call. Version 1 did not.

### D15. An answer length for Groq (v9, 2026-12-27)
Groq's page gives a default answer of 1,024 tokens for gpt-oss, and its reasoning is counted inside it, so v8's drafts and reviews could be cut short there and then refused as half answers. The council now asks for up to 4,000 tokens, and sends Groq questions of at most 12,000 characters (about 4,000 tokens), so both stay under its 8,000 tokens a minute. The other services keep their own defaults, which are much larger. **Not checked:** whether Groq counts the requested length against the minute's tokens; the first live test will show it.

### D16. A draft comes in one code block (v9, 2026-12-27)
The prompt asks for one fenced block. The file is taken from the first fence to the last one of the same kind, so a file with its own ``` examples stays whole: v8 stopped at the first inner fence and saved the file cut short. An answer without a block is refused and nothing is saved: v8 saved "Sorry, I can't write that file" as code. When the file holds fence lines, the report asks Claude to check them, because one file with examples and two blocks look the same. **Not chosen:** refusing every answer with inner fences, which would refuse real files.

### D17. The project can be named (v9, 2026-12-27)
By default the council works on the repository that holds its folder. `--workspace FOLDER` (or `AI_COUNCIL_WORKSPACE`) names another project, so one copy kept in its own repository can work on the kitchen app in the same session. The home folder and a whole disk are refused, because they hold keys and other projects. The secret and steering-file rules apply in the named folder as everywhere.

### D18. More free services, and a switch for private code (v10, 2026-12-27)
Added after the v9 services in every chain, so nothing changes for keys already set: Cloudflare Workers AI, NVIDIA's API catalog, Z.ai's GLM Flash models, SambaNova and Cohere's trial keys. Each was checked on its own official pages on 2026-12-27: free, no card needed, and none bills by itself (Cloudflare's free plan fails instead of charging; SambaNova stays free while no payment method is linked; on Z.ai only the "Flash" models are free, so others are refused like OpenRouter's paid models, D9).
Each service has a `may_train` flag: Google's free plan, OpenRouter, NVIDIA (keeps content 30 days, may use it to improve its models), Z.ai (may train for "feedback or troubleshooting") and Cohere (its pages don't say) may; Groq, Cloudflare, SambaNova and Ollama don't. `--no-train` (or `AI_COUNCIL_NO_TRAIN=1`) leaves out the ones that may, which gives private code a path that doesn't go to Google.
**Not added:** Cerebras (needs a card), Mistral (no free API), Hugging Face (no free credits), Together, Fireworks, DeepSeek, Chutes, Novita (no lasting free tier), GitHub Models (retired 2026-07-30), Alibaba (bills after its free quota unless a setting is changed).
**Not checked:** the new model names come from documentation; `council.py models NAME` lists what each service really offers. NVIDIA's and Cohere's free terms say "evaluation", "testing" or "not production": fine for a developer's second opinion, not for running an app.
**Changed 2026-12-27, after the first live tests:**
- **SambaNova left every chain.** A new key with no payment method got HTTP 402 `PAYMENT_METHOD_REQUIRED` (balance 0), so it isn't free, and with a card it would bill. The service stays in the code, but no chain uses it, and it is refused unless `AI_COUNCIL_ALLOW_PAID=1` (D9).
- **NVIDIA's models replaced.** `deepseek-v4-pro` answered HTTP 410 (end of life 2026-08-07) and `kimi-k2-thinking` is no longer listed. `qwen/qwen4-35b-a3b` (coding, reasoning) and `nvidia/nemotron-3.5-lightning-30b-a3b` (fast) both answered. Kimi K3.1 Pro, GLM-5.3 Flash and MiniMax M3.1 Flash were listed but took too long, and Nemotron 3 Ultra answered 404. One "OK" shows a model answers, not how good it is.

### D19. Rest a model after a 429 (v10, 2026-12-27)
A model that answered 429 is skipped until its "Retry-After" time, or 10 minutes when it gives none; the same when Groq's headers say its day is used up. v9 asked it again in the next command and lost a request each time (OpenRouter counts failed ones). `~/.ai-council/state.json` keeps only counts and times, never what was sent; `status` shows both. Idea from LiteLLM's router cooldowns. In a fresh cloud session the file starts empty, and the first 429 fills it again.

### D20. The council chooses the chain (v10, 2026-12-27)
`task` and `delegate_task` use `auto` by default: a file being drafted goes to `coding`, more than 40,000 characters to the new `long` chain (Gemini, which reads about a million tokens), otherwise the task's words pick `reasoning`, `coding` or `fast`. The answer says which chain and why. **Not chosen:** a model that routes, which would cost a request to save none; RouteLLM-style learned routers, which need training data. Ideas from claude-code-router (a long-context route above a size) and LiteLLM (leave out models whose window is too small).

### D21. Spend free tokens, not Claude's (v10, 2026-12-27)
Every line the council prints is read by Claude and paid for in Claude's usage. So:
- `scout` lets a long-context model read up to 200 files and answer only with file:line pointers; Claude opens just those lines (from consult7). Files that may hold secrets, dependency folders and hidden folders are left out and listed. Everything is checked before the one request (D7).
- `--report` keeps the full text in `~/.ai-council/reports/` (outside the repository) and prints only the lines that decide. Warnings are always printed.
- `ask --merge` has a fourth service merge the answers, keeping each model's first sentence word for word so a minority view can't vanish (from PAL/zen's consensus).
**Not chosen:** letting a free model apply edits (D1), or replacing Claude Code's model with a router (claude-code-router), which gives up Claude as the lead.

### D22. A small helper runs the council (v10, 2026-12-27)
The `ai-council` subagent runs on Haiku, reads the council's long output and hands back at most 150 words, so the main conversation pays for the summary only. It may send only what its instructions name, adds `--no-train` for private code, and never applies a draft. **Not checked:** whether every kind of cloud session loads `.claude/agents`; the commands work without it.

### D23. Changes come back as a patch, never applied (v10, 2026-12-27)
`task --edit FILE` (MCP `propose_edit`) sends the file and saves the model's unified diff as `FILE.ai-council.patch`. Nothing is applied: Claude reads the few changed lines, applies them itself and runs the checks. A patch that names another file, isn't a diff, or targets a file that runs by itself (D8) is refused and nothing is saved; an earlier patch is never replaced. Idea from aider's architect/editor split, with Claude as the architect. **Not chosen:** applying the patch automatically, which would let outside text change code unread (D1).


### D24. A ready test workflow, not switched on (v10, 2026-12-27)
`ai-council/ci/tests.yml` runs the offline tests on Ubuntu and Windows, with Python 3.11 (the oldest supported) and 3.13. No key is used and nothing is sent. WHY: the owner's rule is never to merge with a failing check, and nothing had ever run on Windows.
It was tried as `.github/workflows/tests.yml` on 2026-12-27, and GitHub didn't start the jobs in this private repository: "recent account payments have failed or your spending limit needs to be increased". A check that can't run would only show red on every pull request, so the file was moved out of `.github/workflows`. To switch it on once GitHub runs jobs here, move it back. That is the owner's decision, because it depends on his GitHub account.
**Changed 2026-12-27:** switched on, in `.github/workflows/tests.yml`. The owner made the repository public, where GitHub's standard runners are free.

### D25. Review a change as a diff (v10, 2026-12-27)
`review` (MCP `review_change`) sends `git diff` against `HEAD`, or against a range such as `main...HEAD`, to the reasoning chain (the long chain if it is large), and gets back defects with file:line. Claude wrote the change, so any outside model is an independent reviewer. The diff of a file that may hold secrets, and any section with what looks like a key, is left out and named. The base is checked before git runs, so it can't pass an option to git. Idea from PAL's codereview and precommit. **Limit:** git doesn't show new files until they are added.

### D26. What the review of v10 changed (2026-12-27)
An independent review of v10 proved seven faults by running them; all are fixed, each with a test:
- **Patches:** the check read only the `---`/`+++` lines, so `git apply` would have carried out a rename to `conftest.py`, a mode change or a binary file in the same patch. Every line is now read: headers may name only the one file, hunks are counted line by line, and git's extras are refused (D23).
- **Scout:** `--glob '**/*'` would have sent `.pgpass`, `.my.cnf`, `.vault-token`, `production.env`, shell histories and backups. Hidden files are now left out unless the pattern names them, and those names are secret everywhere (D7, D21).
- **Review:** a renamed `.env` showed its old lines, and a workspace inside a bigger repository sent changes from outside it. Now `--no-renames`, `--relative`, and both names checked (D25).
- **MCP:** the tools had no way to leave out services that may train. Each sending tool now takes `no_train`, for that call only; `ask`'s threads get it too (D18).
- **Z.ai:** "GLM-4.7-FlashX" contains "flash" but costs money. Free names must now match fully (D9).
- **Ledger:** a cut or hand-edited `state.json` crashed every command. Anything odd in it is now ignored (D19).

### D27. Choosing free OpenRouter models (2026-12-27)
`openrouter/free` picks a random free model. OpenRouter's own page says a `models` list is tried in order within one request and "Requests are priced using the model that was ultimately used", and "To keep a request free, list only `:free` models" (https://openrouter.ai/docs/guides/routing/model-fallbacks, read 2026-12-27). So `AI_COUNCIL_OPENROUTER_FREE` may name up to 3 models; any name not ending in `:free` is dropped, and `openrouter/free` always stays last. WHY: a known good model first, without spending one of the 50 daily requests per try. `models openrouter` shows the free names to pick from.

### D28. What the second review of v10 changed (2026-12-27)
- **Patches:** headers must read `--- a/FILE` and `+++ b/FILE`. WHY: `git apply` drops the first folder of each name, so `--- sub/x.py` changed `x.py` at the top, and `/dev/null` would create a file (D23).
- **Review:** each section's name is read whole from `diff --git a/NAME b/NAME`, where both names are equal with `--no-renames`. A name that can't be read that way is left out and listed. WHY: `x b/prod settings.env` was split into `x` and `prod` and sent (D25).
- **Ledger:** deeply nested JSON raised RecursionError; it is now ignored like any broken file (D19).

### D29. Public repository, with reviewers and auto-merge (2026-12-27)
The owner asked for auto-merge and the reviewers of [claude-tools](https://github.com/Simon19921/claude-tools). GitHub's free plan has neither required checks nor auto-merge for a private repository, so the owner made this one public, after a search of the whole history found no key and nothing private. **So nothing private goes in a file, a commit or a pull request here.**
`.github/claude-review.json` names seven of the shared reviewers; those for screens, accessibility, saved data and speed are left out, because this is a small command line tool. Auto-merge waits only for what a rule on `main` requires: without that rule it must not be used.
The owner added the rule the same day (**Claude approval** and the four test runs, all from GitHub Actions), and lets sessions turn on auto-merge for their finished pull requests without asking each time.
