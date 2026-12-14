# Vendored: Strix (autonomous AI pentesting tool)

This folder is a **vendored, unmodified copy** of the open-source Strix CLI
(github.com/usestrix/strix), Apache-2.0 licensed — see [LICENSE](LICENSE).

- **Do not modify** code under `vendor/strix/` as part of this repository; treat
  it as an upstream dependency. Updates = replace the whole folder with a fresh
  upstream release.
- Its own `AGENTS.md`, `README.md`, `CONTRIBUTING.md` and layout belong to the
  upstream project and describe *Strix itself*, not this hackathon repository.
- How we drive Strix (orchestration, safety rules, the only sanctioned
  invocation) is documented in the top-level [README.md](../../README.md) of
  this repository and in [docs/attack/strix-attack-instructions.md](../../docs/attack/strix-attack-instructions.md).

## Running it

Strix is a Python 3.12+ project managed with `uv` and requires Docker for its
sandbox runtime. See its own [README.md](README.md) for full instructions; the
short version for our use:

```powershell
# from this folder, with Docker running and an LLM key exported
uv run strix -n -t <LOCAL-MOCK-URL-or-folder> `
  --instruction-file ..\..\docs\attack\strix-attack-instructions.md `
  --skills idor,broken_function_level_authorization,mass_assignment,business_logic `
  --max-budget <USD>
```

Exit codes: `0` clean, `1` fatal error, `2` findings. Always check
`run.json` (`status`, `llm_usage.cost`) before interpreting a run.
