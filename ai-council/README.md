# AI Council (v10)

Claude Code stays the lead developer. The council lets it ask other AI models for a second opinion or a first draft. It is not a team that works alone, a test, or an approval. Setup: `START-HERE.md` in the package. Why each choice was made: [DECISIONS.md](DECISIONS.md). What changed in each version: [REVIEW.md](REVIEW.md).

## When it is worth using
| Situation | Use |
|---|---|
| Routine work, tests, reviews | Claude Code's own subagents and `/code-review`. They see the repository and can run things |
| A choice with real trade-offs, a bug that resisted two tries, risky logic | The council: a model from another maker makes different mistakes |
| Saving Claude usage | `scout` and `--report` save the most: a free model reads, Claude reads only the result. Drafts help for long, simple, well-described files; Claude must still read and check them |

## Commands
Run from the repository root; `--help` shows every option. The MCP tools do the same.

| Command | Does | Requests |
|---|---|---|
| `python ai-council/council.py status` | Shows which models are ready, which rest after a 429, and today's count | 0 |
| `… models groq` | Lists the models a service really offers | 0 (sends the key only) |
| `… scout "where is X?" --glob 'src/**/*.ts'` | A long-context model reads the files and points to lines | 1 |
| `… test groq` | One tiny question | 1 |
| `… ask "…" --context a.py` | Up to 3 models answer the same question; `--merge` adds one that merges them | 1 to 4 |
| `… task "…" --out new.py` | One model answers or drafts a file; the chain is chosen by itself | 1 |
| `… review` (or `--base main...HEAD`) | Another maker's model reviews your change as a diff; new files need `git add` first | 1 |
| `… task "…" --edit a.py` | One model proposes a change to an existing file as `a.py.ai-council.patch`, never applied | 1 |
| `… build "…" --out new.py` | Draft, review by another model, fix | 2 or 3 (up to 7 with `--rounds 3`) |

Retries and fallbacks add requests. `--provider NAME` uses that provider only, never another. `--workspace FOLDER` works on another project's files (see Settings). `--no-train` leaves out the services whose free plan may keep or train on what is sent. `--report` keeps the full text in a file and prints only the lines that decide.

Drafts come back in one code block. An answer with no block is refused and nothing is saved, and a file with its own ``` lines inside is kept whole, with a note to check them [D16].

## Models (names checked 2026-12-26, limits 2026-12-27)
| Use | First | Then | Then |
|---|---|---|---|
| coding | Gemini 3.8 Flash | Groq gpt-oss-120b | OpenRouter free router |
| reasoning, and the reviewer | Groq gpt-oss-120b | Gemini 3.8 Flash | OpenRouter free router |
| fast | Groq gpt-oss-20b | Gemini 3.5 Flash-Lite | OpenRouter free router |
| long (large inputs, `scout`) | Gemini 3.8 Flash | gemini-helium | Gemini 3.5 Flash-Lite |

Since v10, each chain also holds the optional services (NVIDIA, Z.ai, Cloudflare, Cohere) before the OpenRouter router or after it, as listed in `council_core.py`. A service without a key is skipped with no request. `--specialty auto` (the default for `task`) picks the chain from the task's size and words.

Ollama comes last in each, when turned on. The reviewer is never the service that wrote the draft, while another is ready. **Free limits** change without notice, so read yours: [Google](https://aistudio.google.com/rate-limit), [Groq](https://console.groq.com/settings/limits), [OpenRouter](https://openrouter.ai/settings/credits). Checked on the official pages on 2026-12-27:
- **Gemini:** Google publishes no daily numbers: they show only in AI Studio, for each project. The owner's AI Studio showed 20 requests a day for 3.8 Flash and 500 for 3.5 Flash-Lite on 2026-12-17. `gemini-helium`, newer, stable and free, is made "for high-volume workloads": try it in the `fast` chain.
- **Groq:** its page lists 10 requests a minute, 100 a day and 8,000 tokens a minute for each gpt-oss model, but calls these the paid Developer plan's base limits, so the free ones may be lower. The council asks for answers of at most 4,000 tokens there, and sends Groq questions of at most 12,000 characters; longer ones go to the next service [D15].
- **Optional services (v10):** Cloudflare Workers AI 10,000 "neurons" a day, then it refuses until the next day; NVIDIA and Z.ai's Flash models publish no numbers; SambaNova is in no chain, because it now asks for a payment method; Cohere's trial allows 1,000 calls a month. See D18 for who may train on what is sent.
- **OpenRouter:** 50 requests a day, 20 a minute. Failed ones count too. Buying $10 of credits raises it to 1,000 a day. That costs money, OpenRouter may let unused credits expire after a year, and it isn't needed.

## Settings (environment variables)
| Name | Default | What it does |
|---|---|---|
| `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY` | none | Turns each service on |
| `AI_COUNCIL_CHAIN_CODING`, `_REASONING`, `_FAST` | table above | Replaces a whole chain, for example `gemini/gemini-3.5-flash-lite, groq/openai/gpt-oss-120b` |
| `AI_COUNCIL_ALLOW_PAID` | off | `1` allows paid OpenRouter and Z.ai models, and SambaNova, which has no free ones |
| `AI_COUNCIL_OPENROUTER_FREE` | empty | Up to 3 free OpenRouter models, comma-separated, each ending in `:free`, tried in order in one request before the random free router (D27). `models openrouter` lists the free ones |
| `AI_COUNCIL_TIMEOUT_SECONDS`, `AI_COUNCIL_TOTAL_SECONDS` | 120, 300 | Longest wait for one request, and for a whole command |
| `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`, `NVIDIA_API_KEY`, `ZAI_API_KEY`, `SAMBANOVA_API_KEY`, `COHERE_API_KEY` | none | The optional services (v10). Cloudflare also needs its account id, which is not a secret. SambaNova now costs money, so it is refused unless `AI_COUNCIL_ALLOW_PAID=1` |
| `AI_COUNCIL_NO_TRAIN` | off | `1` leaves out services that may keep or train on what is sent. Same as `--no-train` |
| `AI_COUNCIL_STATE`, `AI_COUNCIL_REPORTS` | `~/.ai-council/state.json`, `~/.ai-council/reports` | Where the request counts and rests, and the full reports, are kept |
| `AI_COUNCIL_WORKSPACE` | the repository holding `ai-council` | The project whose files may be sent and written. Same as `--workspace`. Not the home folder or a whole disk [D17] |
| `OLLAMA_ENABLED` | off | `1` allows the local model |
| `AI_COUNCIL_OLLAMA_MODEL` | `qwen2.5-coder:7b` | Which local model |
| `OLLAMA_BASE_URL` | `http://localhost:11434/v1` | Where Ollama answers. Only an address on this computer is accepted |
| `OLLAMA_CONTEXT_LENGTH` | 4096 on most computers | Ollama's own setting: how much text it can read. Ollama gives more by default with 24 GB of graphics memory or more; the council counts on 4096 unless this is set |
| `AI_COUNCIL_PYTHON` | `python` | Python's name, for the MCP tools only |

A `.env` file is **not** read. Keys belong in the environment, not in the repository's folder.

## What leaves the computer
- Everything sent to a cloud model: the question, the files named, and in `build` the draft. On Google's free plan, Google may use it to improve its products and people may read it (not in the EEA, Switzerland or the UK); some of OpenRouter's models do the same. NVIDIA (which keeps content 30 days), Z.ai and perhaps Cohere may also use it to improve their models. `--no-train` leaves all of these out (D18). Groq's agreement says it doesn't train on what you send. Fine for public code. Not for private code without the owner's yes, and never for personal data.
- **Blocked before sending:** files that usually hold secrets, and text that looks like a key. This catches common cases, not all of them.
- **Ollama only** (`--provider ollama`): the council sends nothing outside. Claude Code itself still sends what it reads to Anthropic.

## Optional: a local model with Ollama (Windows)
Slower and weaker than the free cloud models, but without quota. It doesn't work in cloud sessions, which can't reach your computer.
1. Install [Ollama](https://ollama.com/download), then get a model. This one is a 4.7 GB download, for a computer with 16 GB of memory (8 GB is tight):
   ```powershell
   ollama pull qwen2.5-coder:7b
   ```
2. Turn it on, give it room to read real files, and turn off Ollama's own cloud models:
   ```powershell
   setx OLLAMA_ENABLED 1; setx OLLAMA_CONTEXT_LENGTH 16384; setx OLLAMA_NO_CLOUD 1
   ```
3. Quit Ollama from its icon near the clock, start it again, and reopen your terminal.

With a strong graphics card, look at newer models in [Ollama's library](https://ollama.com/library) and name one in `AI_COUNCIL_OLLAMA_MODEL`.

## Which Claude model leads
Keep Claude Code's default (Opus 5.6 on paid plans), and lower `/effort` for simple work. `/model opusplan` (Opus in plan mode, Sonnet for the rest) is useful when you often reach your usage limit. If your sessions already plan with Opus and give the coding to Sonnet subagents, you have the same benefit.

## Files
| File | Why it exists |
|---|---|
| `council.py` | The one entry point, for commands and MCP |
| `council_core.py` | All the logic, with Python's own library only |
| `council_mcp.py` | Presents the same functions as MCP tools |
| `requirements.txt` | The MCP library, only for those tools |
| `tests/test_council.py` | The offline tests, against a small local web server |
| `../.claude/agents/ai-council.md` | A small helper (Haiku) that runs the council and returns a short result |
| `merge/` | The pieces to add to files you already have |
| `../.github/workflows/tests.yml` | The offline tests on Linux and Windows, at each pull request (D24) |
| `../.github/workflows/claude-review.yml`, `claude-review-start.yml`, `../.github/claude-review.json` | The reviewers of pull requests, what starts them, and which ones look here (D29) |
| `../.claude/skills/ai-council/SKILL.md` | Tells Claude when and how to use it |
