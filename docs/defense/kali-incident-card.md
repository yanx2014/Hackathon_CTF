# Kali Bank · Defence shift

**Watch lead** ______   **Sole deployer** ______   **Last healthy revision** ______   **Paris time** ______

Keep the bank usable. A failed service check can zero the half. The organiser's sound signals govern play. The team runbook stops patches at **15:35 Paris** for the planned first-half defence.

## Availability only

Use one of these commands from the `monitoring/` folder of this repository in PowerShell. Press Ctrl+C to stop.

- `python .\kali_watch_session.py` opens one SSH session through **17:30 Paris on 12 December 2026**. Only run this command if the previous session has ended. (The SSH setup guide lives in the team's private deployment runbook — not in this repository.) Enter the SSH passphrase only in your own console. Reconnect manually after a disconnect.
- `python .\watch_kali.py` runs the public checks alone until stopped, without SSH.

Every 30 seconds the SSH watch checks that the bank and Caddy containers are running and the shared tmux session exists. It alternates public HTTPS requests to the homepage and `/health`, so each gets checked about once per minute. It never opens a pane, reads bank logs or checks login, chatbot or financial activity. Container status and liveness alone cannot verify business functionality.

The SSH watch writes time, component status and public check results to `monitoring/uptime/kali-uptime.log` in the repository (gitignored runtime output; see [kali-uptime.log.sample](../../monitoring/uptime/kali-uptime.log.sample) for the format). Keep the laptop awake and connected, with the SSH window and the agent harness open. The scheduled agent review checks this local file every minute until 17:30 Paris. The public-only fallback prints to its console and does not feed that review.

## When an alert fires

| Priority | Trigger | Action |
|---|---|---|
| P1 | Confirmed outage or repeated user-facing errors | Tell the deployer, pause unrelated changes and record time and impact. Follow the service runbook in the team's private deployment repository (authorized scope only). |
| P2 | ALERT, CHECK NOW, ESCALATE or a missing component | Compare the homepage and health endpoint on a second connection. Ask the owner to check the affected service. |
| Coverage gap | No sample for 75 seconds during a shift, or early disconnect | Check the local network and monitor window. Start public-only checks while resolving access. |

No automatic restarts, user blocks or changes to production. If a separate incident is reported, refer it to the incident lead. Keep recovery checks within the availability scope.

## Verify and hand off

Confirm both public endpoints and both containers recover. Observe five minutes without recurrence before closing. If the shift ends sooner, record the remaining uncertainty and who owns it.

Copy one line per update into a private team incident log. Use aliases and aggregate values only. Keep raw logs, prompts, account details, tokens and credentials out of chat and shared notes.

```text
Paris time | ID | priority | owner | signal | verified impact | action / revision | next check | outcome
```

