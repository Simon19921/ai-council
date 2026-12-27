# Start here

This adds an "AI Council" to a project that uses Claude Code: Claude stays in charge, and can ask other AI models for a second opinion or a first draft.

Nothing in this package replaces a file you already have. Only two folders are copied (`ai-council` and `.claude/skills/ai-council`). The four small pieces that must join existing files are in `ai-council/merge`, and Claude adds them for you.

## 1. Get the free keys (once)
Create only the ones you want. Two are enough: with one, there is no independent second opinion.
1. [Google AI Studio](https://aistudio.google.com/apikey). **Create a new project for this key.** Free limits are counted per project, so a key from an app you already run would use up that app's daily quota.
2. [Groq](https://console.groq.com/keys)
3. [OpenRouter](https://openrouter.ai/keys)

No payment card is needed. Never paste a key in a chat.

## 2. Give the keys to Claude Code

### In the cloud (claude.ai/code, phone or browser)
1. Open [claude.ai/code](https://claude.ai/code), select your environment, then edit it.
2. Open **Network secrets** and add one secret per key. Keep the type **Bearer**, and put the key in **Value**. The website for each:

   Google:
   ```
   generativelanguage.googleapis.com
   ```
   Groq:
   ```
   api.groq.com
   ```
   OpenRouter:
   ```
   openrouter.ai
   ```
3. Open **Environment variables** and add these lines, exactly as they are, for the keys you saved. They are not the keys: they only tell the council which services it can use. The real key is added outside the session.
   ```
   GEMINI_API_KEY=from-network-secret
   GROQ_API_KEY=from-network-secret
   OPENROUTER_API_KEY=from-network-secret
   ```
4. Save, then start a **new** session.

### On a Windows computer
1. Install [Python](https://www.python.org/downloads/) 3.11 or newer, and tick **Add python.exe to PATH**.
2. Open PowerShell and paste this. It asks for each key, and keeps them out of the command history:
   ```powershell
   foreach ($n in 'GEMINI_API_KEY','GROQ_API_KEY','OPENROUTER_API_KEY') { $k = Read-Host "$n (Enter to skip)"; if ($k) { [Environment]::SetEnvironmentVariable($n, $k.Trim(), 'User') } }
   ```
3. Close and reopen your terminal and editor.

## 2b. Optional: more free services (v10)
Each one adds free requests when the others are used up. None needs a card. Add a key the same way as above: a **Network secret** for its website, and a placeholder line in **Environment variables**.

| Service | Get a key | Website for the secret | Variable line | Fine for private code? |
|---|---|---|---|---|
| Cloudflare Workers AI | [Cloudflare's guide](https://developers.cloudflare.com/workers-ai/configuration/open-ai-compatibility/): an API token with Workers AI rights, and your account id | `api.cloudflare.com` | `CLOUDFLARE_API_TOKEN=from-network-secret` and `CLOUDFLARE_ACCOUNT_ID=` followed by your account id (not a secret) | Yes |
| SambaNova | [SambaNova's docs](https://docs.sambanova.ai/docs/en/models/rate-limits). Never add a payment method: the account then stops being free | `api.sambanova.ai` | `SAMBANOVA_API_KEY=from-network-secret` | Yes |
| NVIDIA | [build.nvidia.com](https://build.nvidia.com/llms.txt) | `integrate.api.nvidia.com` | `NVIDIA_API_KEY=from-network-secret` | No: kept 30 days, may train |
| Z.ai (GLM Flash) | [Z.ai's docs](https://docs.z.ai/guides/overview/pricing) | `api.z.ai` | `ZAI_API_KEY=from-network-secret` | No: may train |
| Cohere (trial, 1,000 a month) | [Cohere's docs](https://docs.cohere.com/v2/docs/rate-limits) | `api.cohere.ai` | `COHERE_API_KEY=from-network-secret` | Unclear: treated as no |

For a private repository, Claude adds `--no-train`, which uses only the services marked "Yes" (and Groq). After adding a key, `python ai-council/council.py models NAME` shows whether the model names in the chains are right.

## 3. Choose where it goes
The council works on the files of the project it sits in [D17]. Two ways:
- **In each project that uses it** (simplest): it sees that project's files with no setting. Each copy is updated separately.
- **In a small repository of its own:** one copy to keep up to date, but each command must name the project's folder with `--workspace`, and that project must be in the same session or on the same computer. The MCP tools have no such option: they use the setting `AI_COUNCIL_WORKSPACE` instead.

## 4. Let Claude install it
Open a session on the project, attach this zip file, and send:

```
Install the attached AI Council package in this repository, on a new branch.
1. Read START-HERE.md, ai-council/README.md and ai-council/DECISIONS.md in it, and this repository's own instructions, which win where they differ.
2. Copy the folders ai-council and .claude/skills/ai-council. Stop if either already exists and differs.
3. Show me how you would merge the four files of ai-council/merge into .mcp.json, .claude/settings.json, .gitignore and CLAUDE.md, without removing anything. Wait for my yes before changing permissions, hooks, workflows or CLAUDE.md.
4. Run: python -m unittest discover -s ai-council/tests (offline, no quota), then: python ai-council/council.py status
5. Find this repository's real test, lint and build commands, and tell me which ones the council's drafts must pass.
6. Ask me before the first live test, then test one provider: python ai-council/council.py test groq
7. Tell me what works, what is missing, and anything here that conflicts with this repository.
Don't read or print any key or .env file. Don't merge, deploy or buy anything.
```

The commands work in every kind of session. The permission rules don't: Claude Code reads `.claude/settings.json` only on your computer and in cloud sessions with **one** repository, never in a project's threads. There, the council's rule in `CLAUDE.md` is what makes Claude ask before sending a private file [D12].

## 5. Optional: also as built-in tools
Claude can always run the council as a command. It can also have it as MCP tools, which load only on your computer and in cloud sessions with **one** repository (never in a project's threads).
- **Windows:** in the project's folder, once:
  ```powershell
  python ai-council\council.py setup
  ```
  Restart Claude Code there, approve `ai-council` when asked, and check with `/mcp`.
- **Cloud:** put this in the environment's **Setup script**. It installs the library where the council looks for it, without needing the repository, and it can't stop a session from starting, even if it fails:
  ```bash
  (python3 -m venv ~/.ai-council/venv && ~/.ai-council/venv/bin/pip install --quiet "mcp>=2.4,<3") || true
  ```
  WHY not the repository's own `setup` command: the cloud saves the machine after the first run and then skips the script, and the script's folder isn't documented. v8's line could find nothing and install nothing.

## 6. Use it
```
Ask the AI council what could go wrong with this plan, then tell me what you agree with.
```
