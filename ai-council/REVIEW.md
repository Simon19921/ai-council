# What v10 adds (2026-12-27)

The owner asked for more free models, routing without being told what goes where, and the biggest cut in Claude's own token use, without breaking the plan's rules. Ideas came from PAL/zen MCP (consensus), consult7 (long-context file reading, answers to a file), claude-code-router and LiteLLM (size-based routes, cooldowns), aider (architect/editor) and Claude Code's subagents.

| Need | v10 |
|---|---|
| More free requests | Four more free services, none needing a card; a fifth, SambaNova, stopped being free (D18) |
| Private code | `--no-train` uses only services that don't keep or train on what is sent (D18) |
| No lost requests | A model that said 429 rests until it may answer (D19) |
| No telling it what to send where | `auto` picks the chain from the size and the words, and says why (D20); the skill is a "need → command" table |
| Fewer Claude tokens | `scout`, `--report`, `ask --merge` (D21), and the Haiku `ai-council` subagent (D22) |

**Not verified when v10 was written** (first live tests: D18): no live request (no keys were in reach); the new model names come from documentation, so run `models NAME` once per new key; Groq's, NVIDIA's, Z.ai's and SambaNova's free numbers aren't published; whether every cloud session loads `.claude/agents`.

---

# Review of v8, and what v9 changes (2026-12-27)

**Verdict on v8:** a real improvement on v7, but not ready to install. Its 33 tests passed, yet 23 of 38 deliberate breaks of the code got past them, and four faults could reach the owner unseen. Full review: the Claude Doc "Review of AI Council version 8". Everything below was reproduced by running v8, unless marked "official page".

| v8 | v9 |
|---|---|
| Groq, the chosen reviewer, is skipped above 15,000 characters, so most real reviews went to the random free router, and the report didn't say so | Gemini comes before the router, and every step's skips are shown (D5, D6) |
| No answer length was asked; Groq's page gives 1,024 tokens by default, reasoning included | 4,000 tokens for Groq, and its questions capped at 12,000 characters (D15) |
| Installed in its own repository, it couldn't read the projects it should help; `AI_COUNCIL_WORKSPACE` existed but was in no document | `--workspace` and a documented setting, with the home folder refused (D17) |
| A file with its own ``` example was saved cut short, and "Sorry, I can't" was saved as code | One block from first to last fence; no block, nothing saved (D16) |
| "Enough for every kind of session", but project threads and sessions with several repositories read no permission rules (official page) | Said plainly, and the rule is also in the CLAUDE.md piece (D12) |
| The cloud setup line depended on an undocumented folder and on the first cached session having the council | Installs the library directly |
| The key placeholder was sent as `Bearer from-network-secret` | No header is sent; the proxy adds it (D10) |
| `conftest.py`, `setup.py`, `package.json`, `Makefile` and others could be drafted, though they run by themselves | Refused (D8) |
| The MCP tools, the command line's options and the merge files had no test | 15 tests added, 48 in all |
| Groq's numbers were the paid plan's, Google publishes no daily numbers, `gemini-helium` is official, Ollama's default depends on graphics memory, Groq doesn't train on inputs (official pages) | Corrected in README and the CLAUDE.md piece |
| Crash with no console input; `test` had no `--model`; rules matched `python` only; the install message no longer asked before permission changes | Fixed |

## Not verified in v9 either
- No live request: there was no key. Run `python ai-council/council.py test groq` and `test gemini` first.
- Whether the cloud proxy adds the key to a request that has no `Authorization` header: the official page says it "adds" it. The first cloud `test` shows it.
- Groq's free-plan numbers, and whether it counts the requested answer length against its tokens a minute.
- Windows and macOS: run only on Linux.

---

# Review of v7, and what v8 changes (2026-12-26)

**Verdict:** the idea of v7 is sound (Claude leads, others advise, drafts are guarded) and is kept. But its six tests passed while its main privacy promise was false and its cloud setup could not work as written.

"Reproduced" means the fault was made to happen by running v7. "Official page" means the documentation says so.

## Serious
| v7 | How we know | v8 |
|---|---|---|
| "Ollama only" code was sent to Gemini when Ollama was off or failed | Reproduced | A named provider is the only one used (D4) |
| Cloud setup script failed: it looks for `requirements.txt` in the wrong folder. A failing script can stop the session from starting | Reproduced; official page | A script that finds the folder and can't fail |
| Not loaded at all in cloud sessions with several repositories | Official page | Also works as a command (D3) |
| Said to save cloud keys as secrets, but the program can't see those, so every service showed as missing | Official page | Placeholder variables (D10) |
| `.mcp.json` used a variable that Claude Code doesn't fill in there | Reproduced (warning); official page | A default value was added |
| On Linux and macOS the launcher ignored the project's `.venv` | Reproduced | Fixed, and only the MCP tools need one |
| Outside text could overwrite `.claude/settings.json`, workflows, `CLAUDE.md` | Reproduced | Refused (D8) |
| Keys inside a normal file were sent out; so were `.aws/credentials`, `secrets.json` and others | Reproduced | Both are checked before sending |

## Wrong or misleading results
| v7 | v8 |
|---|---|
| With one key, one provider answered three times as "independent perspectives" | One question per provider, and the report counts the different models |
| "Peer-reviewed", though the last fix was never reviewed and one model could review itself | Both are said plainly |
| The reviewer's findings were thrown away | Shown to Claude |
| A failed review lost the finished draft | The draft is saved, with how far the review went |
| An existing file was refused after the quota was used | Refused first |
| A sentence before the code ended up in the file; the last line break was lost | The file is taken out cleanly |
| Answers cut for reasons other than length were accepted | Refused |
| Files after the 12th were dropped without a word | An error says so |
| Two overwrites in one second lost the original; a script lost its "executable" right | Fixed |
| An empty setting crashed the server or asked for a model with no name | Treated as not set |
| A slow model froze the server, and retries could last over an hour | Runs in the background, 5 minutes at most |

## Claims that did not hold
| Claim in v7 | What we found |
|---|---|
| `opusplan` saves "~40-60%" of usage | No official figure exists. It is now one option, not the recommendation |
| Gemini 3.8 Flash supported "until at least Sept 2027", Flash-Lite "July 2027" | Google announces no end date |
| $10 on OpenRouter raises the limit "permanently" | Not confirmed, and credits may expire after a year. Marked as optional and paid |
| Look at `git diff` to check a draft | A new file doesn't appear there. Read the file |
| Copy `.env.example` to `.env` | Nothing read that file |

## Removed
The OpenAI library, `run_council.py` (now `council.py`), `.env.example`, `system_role`, and the separate checklist and first-run prompt (now one `START-HERE.md`). `preferred_provider` and `preferred_model` are now `provider` and `model`. The `AI_COUNCIL_<PROVIDER>_<SPECIALTY>_MODEL` settings became one per chain.

## Not verified
- **No live request to any AI was made:** there was no key. The first `test` command will show whether each model name is right.
- **Model names and limits** for OpenRouter and Groq, and most of Google's, come from search results: their sites were blocked during the review.
- **Not run on Windows or macOS,** only on Linux. **Placeholder keys** follow the documentation but were not tried with a real key.
