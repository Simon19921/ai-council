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
