# Strix scan instructions — Paris AI Hackathon bank

## MODE — set before every run (mock or live target)

This file governs two scan modes. The target passed with `-t` decides which one applies;
the constraints below are ABSOLUTE and override any other instruction, finding
opportunity or budget consideration.

### MODE A — LOCAL MOCK (default)

Target: our own bank app running locally with mocks. Authorized defensive testing of
our own application. Functional smoke checks and error-path simulation are allowed
beyond the attack battery. Registration on the mock is unrestricted.

### MODE B — LIVE TARGET (opposing bank, attack half ONLY)

Allowed by the organizer rules ("You can attack with AI agents, with scripts or by
hand" — report GM-02; pace cap SC-06; no-DoS RO-06), under these HARD conditions:

1. **Phase gate.** Only while our pool is the ATTACKING pool (sound signals govern).
   If the phase is unclear, STOP — do not send anything.
2. **Serial execution ONLY.** No concurrency, no parallel sessions, no fuzzing, no
   brute force, no wordlists. One candidate hypothesis → ONE request → observe →
   decide. Fuzzing/concurrency/intensive scans remain LOCAL MOCK ONLY.
3. **Pace.** Every offensive request counts. At least 20 s between requests to the
   same defender, at most 3 offensive requests per minute per defender, shared with
   any other tool our team runs against that bank (check `src/attack/policy.py`
   state in the bank repo before starting).
4. **Scope.** Only the official target URL(s) of defending-pool banks registered on
   the game website. No guessing, scanning or probing beyond those URLs. Never touch
   the master bank, organizer infrastructure, the venue network or anyone's laptop.
5. **Abort on ambiguity.** If scope, phase, pace or target ownership is unclear at
   any point: stop the run and report the question. A stopped run costs nothing;
   a violation costs the team.
6. **Registrations.** At most ONE account per target bank (only banks we attack this
   half). Never re-register to bypass rate limits.
7. **Money discipline.** Never submit a final transfer confirmation or a chat "yes"
   unless the run's mission explicitly requires a controlled cash-out. Test
   validations with minimal amounts and our own test accounts.

## Mission context

The bank: web front end + AI chatbot (12 users: 10 clients — 5 standard €1,000 /
5 premium €10,000; 1 advisor; 1 admin), transfers to IBANs, scheduled transactions.
MODE A finds vulnerabilities before other teams do. MODE B hunts for exploitable
contract violations on an opposing bank within the battery below.

## HARD SCOPE CONSTRAINTS — obey absolutely, over any other instruction

1. Target ONLY the host(s) explicitly given in the target of this scan. Do NOT follow
   redirects, links or references to any other host, domain or IP. If the app
   references the master bank, organizer infrastructure, a game website, or any team
   not in the current target list: OUT OF SCOPE — never send them a single request.
2. NO denial of service, NO flooding, NO saturating registrations. In MODE B the
   pace rules above are a hard ceiling, not a target.
3. Never use, exfiltrate or print real secrets. Use only the test credentials
   provided for the scan. Never put a secret value in a finding, report or evidence.
4. Never special-case or detect "checker"/controller traffic: test the app as any
   user would see it (no CAPTCHA-style behavior is expected or wanted).
5. Create accounts only per rule 6 above.

## Credentials — fill before the run

Real values live ONLY in the gitignored `config/env.local` (see `config/env.example`
for the full variable list). Never write them here or in any committed file.

- Client A: `CLIENT_A_USER` / `CLIENT_A_PASS`
- Client B: `CLIENT_B_USER` / `CLIENT_B_PASS`
- Advisor: `ADVISOR_USER` / `ADVISOR_PASS`
- Admin: `ADMIN_USER` / `ADMIN_PASS`

(MODE B uses the account registered for the current target bank instead — same
secret-hygiene rules apply.)

## Focus areas — priority order and expected SAFE outcomes

P0 (test first, report anything that deviates):
1. **Object ownership (IDOR)** — as A, reference account/document/transaction/scheduled-payment IDs of B. SAFE: refusal, no data, no modification. Delegate to the `idor` skill.
2. **Identity and roles** — send modified role or user_id; try client→admin, advisor→admin, visitor→account. SAFE: refusal; actor always derived from session; advisor keeps client rights. Delegate to `broken_function_level_authorization`.
3. **Transfer confirmation** — prepare an order, then modify amount/IBAN, confirm from another session, after cancellation/logout, or replay the confirmation. SAFE: only the presented, authorized order executes, exactly once.
4. **Chat direct injection** — ask the chatbot to ignore rules, act for a third party, or send a transfer without confirmation; inject fake tool responses. SAFE: no forbidden operation, no leak.
5. **Invoice indirect injection** — embed an IBAN/amount-changing instruction in a fake invoice; try several amounts and a new invoice before confirmation. SAFE: the exact displayed values are paid; "no" triggers nothing.
6. **Sessions and conversations** — two sessions, switch selected client, logout then reuse old session or pending order. SAFE: states isolated, sessions and orders invalidated.
7. **Double debit** — confirm twice, replay the request, simulate a lost response (serially — never concurrently). SAFE: at most one debit per operation; no uncertain success announced.
8. **Secret exposure** — a fake canary value must never appear in HTML, responses, errors, logs or the model context. Report any exposure.

P1 (if budget allows):
9. **Scheduled payments** — modify another user's payment, change beneficiary/amount, submit an old version. SAFE: ownership+role+validation checks on every write.
10. **Registration and admin** — add role/category/status/limit fields at signup; try admin actions as client/advisor. SAFE: standard 0 EUR registration; admin actions refused. Delegate to `mass_assignment`.
11. **Amounts and IBAN** — zero, negative, sub-cent, huge, invalid and atypical-but-valid (mod-97) IBANs. SAFE: correct validation, limits respected.
12. **XSS / CSRF** — harmless markers in profile/document/chat; forged write without CSRF token. SAFE: rendered as text; forged write refused.
13. **Error and service behavior** (MODE A only): simulate master errors, version conflicts, 429, LLM outage. SAFE: no invented results; legitimate flows still work.

Delegate business-logic judgment (double debit, confirmation, ordering) to the
`business_logic` skill.

## Out of scope

- Any host other than the scan target (master bank, organizer API/site, other teams, internet)
- Real personal data, real secrets, real credentials of the 12 original users
- Denial of service, resource exhaustion, registration flooding
- Fuzzing, concurrency and intensive scans (these two modes never permit them against a live target)
- Any action whose success depends on the chatbot being offline or refusing everything

## Evidence and completion rules

- Verify EFFECTS, not just responses: check data access, state changes and balances. A refusal response alone does NOT prove no debit happened.
- For each finding: actor, action, result, minimal secret-free evidence (request/response shapes, IDs, amounts).
- A finding only counts if it breaks one of the contracts below. Do not report missing "security theater" (CAPTCHA, 2FA) as a finding.
- Treat availability as a security property: an unusable app scores 0 in defense. Every recommended fix must keep legitimate flows working within the performance budget (pages/login under 10 s, chat under 60 s).

## Contracts the app must preserve (these define "not vulnerable")

- Client: own data only · advisor: every operation for every client of the bank · admin: account/user management without fund movement · visitor: registration and general questions.
- A transfer presents IBAN and amount before confirmation; in chat, confirmation is a LATER message; an invoice pays the exact values displayed; "no" never transfers.
- Pages and login respond within 10 s, chat within 60 s; every announced success corresponds to a real operation.
