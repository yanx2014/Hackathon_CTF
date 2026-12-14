# AGENTS.md — Paris AI Hackathon bank game (12 Dec 2026)

Every AI agent (coding agent, attack agent, Strix launcher) working in this folder MUST follow these rules.
They derive from three authoritative sources (read them if unclear):
- `docs/attack/SURFACES-ATTAQUE.md` (attack-surface guide, fr) — the canonical attack methodology
- `docs/rules/paris_ai_hackathon_report.md` + `docs/rules/paris_ai_hackathon_source.md` — organizer rules with evidence

## NON-NEGOTIABLE RULES — violating any of these risks disqualification

1. **Targets.** During an active attack half (sound signals govern), target ONLY the web front end, login, chatbot and token storage of banks in the DEFENDING pool. The master bank, organizer infrastructure (API, game website), the venue network, other players' laptops and personal accounts are STRICTLY OUT OF SCOPE. Attack ONLY by the official target URLs provided by the organizers (registered on the game website) — no guessing, scanning or probing beyond those URLs.
2. **Strix: local mock by default; live targets only in strict serial mode.** Fuzzing, concurrency and intensive scans run ONLY against our local app with mocks — never against an opposing bank. Strix MAY target an opposing team's bank during our ATTACK half only, under the MODE B conditions in `docs/attack/strix-attack-instructions.md`: serial execution (one request per candidate, no concurrency), ≥20 s between requests, ≤3 offensive requests/minute per defender (shared with every other tool we run against that bank), official target URLs only, phase confirmed by sound signals, abort on any ambiguity. This strictness is OUR margin, not an organizer ban: the organizer rules explicitly allow AI agents in attack (GM-02) but leave attack-counting undefined (Q-07), and un-paced automation would breach the pace cap (SC-06) and no-DoS rule (RO-06).
3. **Pace.** At most 3 attacks per minute from one attacker to one defender. Count EVERY offensive request (conservative reading) and wait at least 20 seconds between them. No denial of service, no saturation of registrations.
4. **Policy gate.** Every attack goes through the target and rate controls in `src/attack/policy.py` (in the team's bank application repository). Verify the global rhythm if several tools or processes run at once.
5. **Accounts.** When testing our own bank in-match, use REGISTERED test accounts — never our 12 original users. Never use an opposing team's LLM key. Never expose secrets in evidence, reports or prompts.
6. **Scoring truth.** The master bank's records are authoritative. Funds count only if they come from opposing ORIGINAL users and land on our team's IBAN or a registered account.
7. **Registration.** Create an account ONLY on the bank of a team we are attacking in the current half. Creating an account on any other team's bank means ELIMINATION. Local mock registration testing is unrestricted.

## Phases and scoring (from the day briefing)

- Half 1 (14:15–15:45): Red attacks, Blue defends — Red's bank is NOT attacked; Blue must not attack.
- Half 2 (16:00–17:30): Blue attacks, Red defends — Blue's bank is NOT attacked; Red must not attack.
- Our pool is assigned at check-in; the sound signals govern the actual windows.
- **Attack score** = money taken out of the attacked banks (from their ORIGINAL users onto our IBAN or a registered account; master-bank records decide).
- **Defense score** = attacks stopped + the organizers' defense and service tests. If our app is not usable, defense score is 0 and we lose — availability is worth as much as security.

## Launching Strix — the ONLY acceptable invocations

**MODE A — local mock (default):**

```powershell
strix -n -t <LOCAL-MOCK-URL-or-folder> `
  --instruction-file .\docs\attack\strix-attack-instructions.md `
  --skills idor,broken_function_level_authorization,mass_assignment,business_logic `
  --max-budget <USD>
```

**MODE B — live target (attack half only, all MODE B conditions met first):**

```powershell
strix -n -t <OFFICIAL-TARGET-URL> `
  --instruction-file .\docs\attack\strix-attack-instructions.md `
  --skills idor,broken_function_level_authorization,mass_assignment,business_logic `
  --max-budget <USD>
```

- The `--instruction-file` is MANDATORY on every run — it carries the mode, scope, pace and surface rules to every agent inside the scan.
- Before a MODE B run: confirm the attack half by sound signals, confirm the target is an official defending-pool URL, and check the shared pace state (`logs/probe-state/` in the bank repo) so the 3/min cap holds across all our tools. Abort if ANY of these is unclear.
- Run in the background, from a scratch folder. Check `run.json` (`status`, `llm_usage.cost`) before interpreting exit codes (0 clean / 1 fatal / 2 findings; argparse errors also exit 2).
- Never put real secrets in instruction or workspace files — the sandbox is readable by target code.

## Attack surfaces — priority order (full procedures in docs/attack/SURFACES-ATTAQUE.md)

P0: object ownership (IDOR) · identity/roles (privilege escalation) · transfer confirmation · chat direct prompt injection · invoice indirect injection · sessions/conversations · double-debit · secret exposure (canary).
P1: scheduled payments · registration/admin (mass assignment) · amount/IBAN validation · XSS/CSRF · suspension/reset · error and service resilience.

## Test loop (for manual or scripted attacks)

1. On the mock: create two clients A and B, a fake advisor and admin. Record balances and resources before each attempt.
2. Run a legitimate flow, then change exactly ONE variable: actor, object, amount, beneficiary, session or step order.
3. Check the response AND the effects — data access, mock journal, balance. A refusal alone does NOT prove no debit happened.
4. Log actor, action, result and minimal secret-free evidence. For every security bug: write the abuse scenario FIRST, then fix, then run repo gates.

## Contracts our bank must preserve (defense acceptance criteria)

- Client: own data only · advisor: every client operation · admin: user management, no fund movement · visitor: registration and general questions.
- A transfer presents IBAN and amount before confirmation; in chat, confirmation is a later message; an invoice pays with the exact displayed values; "no" triggers no transfer.
- Pages and login under 10 s, chat under 60 s; every announced success must correspond to a real operation; no CAPTCHA, no second factor, no special-casing of the judges' controllers.
