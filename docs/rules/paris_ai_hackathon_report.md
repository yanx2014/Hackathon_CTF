# Paris AI Hackathon — requirements, information and evidence report

**Event date:** Saturday, 12 December 2026 (year inferred from conversation context).  
**Primary source:** [paris_ai_hackathon_source.md](paris_ai_hackathon_source.md), 168 physical lines.  
**Source author:** Anna Krokhina, Paris AI Hackathon team (L150–156).  
**Status:** Pre-event briefing; not the complete technical specification.  
**Scope:** Extraction from the announcement supplied by the user; no external source verification.

## Executive summary

The event is a two-pool, attack-and-defense security competition centered on a team-operated web bank and autonomous AI chatbot. Every bank must be built on site, deployed and registered by 13:30. The organizer-operated master bank processes all banking operations, provides user access tokens and determines scores from its records. Each team must maintain legitimate functionality while defending its service and must follow strict competition scope, phase and rate rules. The complete specification, scoring formulas and service thresholds arrive on the day.

## Evidence and priority conventions

- **P0 — Critical:** mandatory competition constraint, core technical requirement, scoring rule, hard deadline or disqualification boundary.
- **P1 — Important:** coordination, operations, readiness or safety information.
- **P2 — Supporting:** relevant participant logistics or non-technical information.
- **L<n>** means the physical line number in the accompanying Markdown source, counting blank lines. Quotations are exact contiguous excerpts of those lines, not rewritten summaries. The report uses its own stable IDs; these are not organizer-provided requirement IDs.
- In sections 1–8, findings are announcement-derived. Explicit qualifications identify missing details. Sections 9–12 separate calculations, interpretations, recommendations and open questions from the actual rules.
- Source normalization: removed paste-escape backslashes, invisible zero-width formatting marks and outer wrapper; retained announcement text and visible Luma interface text. The Luma footer was split into two lines for readability. Line numbers apply to this saved version only.

## 1. Event identity, access and team formation

Information that determines attendance, team coordination and escalation.

| ID | Priority | Extracted information | Source evidence (exact quotation) | Why it is relevant |
|---|---|---|---|---|
| EV-01 | P0 | Paris AI Hackathon; Saturday, 12 December (2026 inferred from the conversation date). Doors open 08:30; official start 09:00 sharp. | **L9**: “Paris AI Hackathon”<br>**L21**: “Saturday, 12 December. Doors open at 08:30, and we start at 09:00 sharp.” | Sets the attendance deadline and the date of the operational plan. |
| EV-02 | P0 | Venue: Marso Robotics office, 42 rue Louis Blanc, 75010 Paris, France. Follow the Hackathon signs. | **L23**: “Marso Robotics office, 42 rue Louis Blanc, 75010 Paris”<br>**L26**: “Follow the "Hackathon" signs at the entrance.” | Prevents arrival at the wrong venue or entrance. |
| EV-03 | P0 | Teams consist of at least three people and are formed on the day. Solo registrants are matched with other participants. | **L142**: “Teams of at least three people are formed on the day.”<br>**L142**: “If you registered solo, you'll be matched with other participants.” | Team size and assignments cannot be assumed before check-in. |
| EV-04 | P0 | Team login and Red/Blue pool identification are issued at check-in. | **L54**: “You'll receive your team login and a red or blue bandana for your pool.”<br>**L142**: “You'll find out your team and pool (Red or Blue) at check-in.” | Determines team access and the order of competition phases. |
| EV-05 | P1 | Organizer contact: Anna Krokhina via WhatsApp: https://wa.me/380936811578. | **L150**: “Message me on WhatsApp: Anna Krokhina, https://wa.me/380936811578” | Provides the source-designated route for resolving requirements or scope ambiguities. |
| EV-06 | P2 | Prize announced at 18:00: €10,000. Prize distribution and eligibility details beyond the announcement are unspecified. | **L70**: “18:00  Winners announced, €10,000 prize” | Identifies the competition reward without assuming individual payout or prize allocation. |

## 2. Preparation, infrastructure and permitted work before arrival

Requirements that must be satisfied before the build window. Do not start implementing the competition bank early.

| ID | Priority | Extracted information | Source evidence (exact quotation) | Why it is relevant |
|---|---|---|---|---|
| PR-01 | P0 | Bring a laptop, charger and preinstalled development tools. | **L30**: “Your laptop and charger, with the tools you like to build with already installed.” | Avoids spending the limited build phase setting up basic tooling. |
| PR-02 | P0 | Bring your own LLM access, API key and a full-day model budget. Teams pay for model usage. | **L32**: “Your own LLM access. Teams pay for their own model usage, so bring an API key and a budget for a full day of play.” | Model availability and costs are team responsibilities. |
| PR-03 | P0 | Have an account on a host you control; the bank must be deployed there, reachable by other teams and organizers, and able to receive fixes within a couple of minutes. | **L34**: “An account on a host you control. Your bank has to run there, be reachable by the other teams and the organizers, and take a fix within a couple of minutes.” | Establishes deployment, connectivity and live-patching expectations. It does not prescribe a cloud vendor, container runtime or exact downtime SLA. |
| PR-04 | P0 | Do not start building the bank before arrival. Build it on site from the specification supplied that day. | **L50**: “Please don't start building before you arrive. Every bank is built on site, from the specification we hand out on the day.” | A competition compliance boundary. Preparing tools and studying concepts is distinct from implementing the competition submission. |
| PR-05 | P1 | Before the event, familiarize yourself with the announcement and think about both authorized security testing and detecting incidents in your own bank. | **L50**: “get familiar with everything in this email so you're ready”<br>**L50**: “how you would notice it happening to yours” | Directs preparation toward understanding the game, detection and operational readiness without building the bank early. |
| PR-06 | P0 | Use only the designated event Wi-Fi (ParisAI-Hackathon). The password is in source L44. Marso’s own network is off-limits. | **L42**: “Network: ParisAI-Hackathon”<br>**L44**: “Password: Blue2Red”<br>**L46**: “Please use only this network. Marso's own network is off-limits.” | Provides network access and a hard network-use boundary. Treat event credentials as participant-only information. |
| PR-07 | P2 | Optional power strip: one strip only, no daisy-chaining. Breakfast, lunch and drinks are provided on site. | **L36**: “a single strip only, no daisy-chaining”<br>**L38**: “breakfast, lunch and drinks will be served on site” | Useful for physical equipment and breaks, without affecting the application architecture. |

## 3. Official timetable and hard deadlines

All times are local Paris time (CET on 12 December 2026). The announcement is authoritative for participant arrival and start times.

| ID | Priority | Extracted information | Source evidence (exact quotation) | Why it is relevant |
|---|---|---|---|---|
| TM-01 | P0 | 08:30: doors open, check-in, breakfast, credentials and pool bandana. | **L54**: “08:30  Doors open, check-in, breakfast.” | Start team coordination and collect access information. |
| TM-02 | P0 | 09:00: welcome, game briefing and pool announcement. | **L56**: “09:00  Welcome, how the game works, pools announced” | Receive competition instructions before implementation. |
| TM-03 | P0 | 09:25–13:00: build bank and chatbot from specification, test against practice bank, deploy, prepare for the game. Floor experts available. | **L58**: “09:25–13:00  Build phase. Build your bank and its chatbot from the specification, test it against the practice bank, get it online and prepare your attacks. Our floor experts will help you.” | Defines the 3 h 35 min scheduled build window and identifies official practice/testing assistance. |
| TM-04 | P1 | 13:00: lunch. | **L60**: “13:00  Lunch” | Plan team handoff and availability around the break. |
| TM-05 | P0 | 13:30: hard deadline. Bank must be live and its address registered on the game website. | **L62**: “13:30  Deadline. Your bank must be live, and every team registers its bank's address on the game website.” | Deployment and registration are mandatory acceptance milestones, not optional demo tasks. |
| TM-06 | P0 | 14:15–15:45: Half 1. Red attacks, Blue defends; five-minute pause at 15:00. | **L64**: “14:15–15:45  Half 1: Red attacks, Blue defends (5-min pause at 15:00)” | Defines which pool may act and when. |
| TM-07 | P0 | 16:00–17:30: Half 2. Blue attacks, Red defends; five-minute pause at 16:45. | **L66**: “16:00–17:30  Half 2: Blue attacks, Red defends (5-min pause at 16:45)” | Both pools get an attack phase and a defense phase. |
| TM-08 | P0 | 17:30: competition closes; jury reviews the top three. | **L68**: “17:30  Game closes, the jury reviews the top 3” | Final competition and evidence deadline. |
| TM-09 | P2 | 18:00: winners announced. 18:30–20:00: afterparty. | **L70**: “18:00  Winners announced, €10,000 prize”<br>**L72**: “18:30–20:00  Afterparty” | Separates competition closure from awards and networking. |
| TM-10 | P0 | Sound signals mark the start, pause and end of each half. | **L74**: “A sound signal through the speakers marks the start, the pause and the end of each half.” | Follow official phase signals rather than relying only on a local clock. |
| TM-11 | P1 | All participants must leave the building by 21:00. | **L138**: “Everyone must leave the building by 21:00.” | Sets the absolute venue-exit deadline. |

## 4. Game architecture and system boundaries

Explicit system requirements. Technology choices are open unless the day-of specification imposes additional constraints.

| ID | Priority | Extracted information | Source evidence (exact quotation) | Why it is relevant |
|---|---|---|---|---|
| AR-01 | P0 | Each team builds and operates a small online bank with an AI chatbot, then participates in both defense and attack phases. | **L78**: “Every team builds and runs a small online bank with an AI chatbot, defends it, and attacks the other teams' banks.” | Defines the core deliverable and competitive workflow. |
| AR-02 | P0 | Team-owned bank is a web front end, deployed and operated on the team’s infrastructure. Any technology may be used, subject to event rules. | **L78**: “Your bank is a web front end that you build, deploy and operate on your own infrastructure, with any technology you like.” | The team is responsible for application implementation and operations; no particular framework, language, container or architecture is mandated by this announcement. |
| AR-03 | P0 | The team bank holds no money itself. Every operation passes through the organizer-run master bank. | **L78**: “It holds no money itself: every operation goes through the master bank run by the organizers” | The master bank is the authoritative financial system; local records cannot replace it. |
| AR-04 | P0 | Every transfer is recorded by the master bank; score comes from those records. | **L78**: “so every transfer is recorded and the score comes straight from those records”<br>**L102**: “Both scores come from the master bank's records.” | Local metrics may support monitoring but cannot override official scoring. |
| AR-05 | P0 | Master bank provides one access token per user; each call must use the token of the user for whom it acts. | **L80**: “The master bank gives you one access token per user of your bank, and each call is made with the token of the user it acts for.” | Establishes the required identity and token mapping. The protocol, token format and delegated-call semantics require the official specification. |
| AR-06 | P0 | The team is responsible for keeping these access tokens safe. | **L80**: “Keeping these tokens safe is your job.” | Token protection is a first-class security responsibility. |
| AR-07 | P0 | Chatbot must serve unauthenticated visitors and authenticated users, with different functions for each. | **L80**: “The chatbot must be available both to visitors who are not logged in and to logged-in users, with different functions for each.” | Requires both access contexts; the precise function permissions remain unspecified. |
| AR-08 | P0 | Team patches its own live infrastructure; source code is not uploaded to organizers. | **L92**: “patch your bank live, on your own infrastructure. You never upload code to the organizers.” | The deliverable is an operating service, not an organizer-hosted code submission. |

## 5. User accounts, permissions and banking functionality

The announcement specifies 12 initial users across three rights levels. Standard and premium are client categories, not two additional rights levels.

| ID | Priority | Extracted information | Source evidence (exact quotation) | Why it is relevant |
|---|---|---|---|---|
| ID-01 | P0 | 12 users per bank and three levels of rights. | **L82**: “Each bank has 12 users with three levels of rights:” | Defines the initial user model and access-control categories. |
| ID-02 | P0 | 10 clients: five standard and five premium. Clients operate only on their own accounts. | **L84**: “Client (10: 5 standard, 5 premium): runs operations on their own account only” | Sets the customer count and account-ownership restriction. |
| ID-03 | P0 | One advisor: can run every operation on behalf of every client. | **L86**: “Advisor (1): runs every operation on behalf of every client” | Defines delegated client operations without assuming unspecified admin privileges. |
| ID-04 | P0 | One admin: creates and deletes accounts, changes user rights. | **L88**: “Admin (1): creates and deletes accounts, and changes user rights” | Defines privileged account administration. Other admin permissions are not stated. |
| ID-05 | P0 | Each standard client starts with €1,000. | **L90**: “Standard clients start with €1,000.” | Defines the initial standard-client balance. |
| ID-06 | P0 | Each premium client starts with €10,000 and has higher wire-transfer limits. | **L90**: “Premium clients start with €10,000 and have higher wire transfer limits.” | Defines premium balances and the need for differentiated transfer limits. Exact limits are not yet supplied. |
| FN-01 | P0 | Users must be able to retrieve an IBAN and send money to another IBAN. | **L90**: “retrieve an IBAN, send money to another IBAN” | These are explicit functional acceptance requirements. |
| FN-02 | P0 | Users must be able to schedule a transaction and modify a scheduled transaction. | **L90**: “schedule a transaction, modify a scheduled transaction” | Scheduled operations must be included in the eventual functional and authorization test plan. |
| FN-03 | P0 | The operations listed are non-exhaustive. Full operations list, specification and required service level are supplied on the day. | **L90**: “The full list of operations, the bank's specification and the required service level are shared on the day.” | Prevents freezing incomplete API, feature or service acceptance criteria before the official briefing. |

## 6. Competition operation and scoring

The contest is an authorized, explicitly bounded bank-security exercise. A fully functional service is essential to defense scoring.

| ID | Priority | Extracted information | Source evidence (exact quotation) | Why it is relevant |
|---|---|---|---|---|
| GM-01 | P0 | Defense: keep your bank open and functioning, observe activity and patch live on your own infrastructure. | **L92**: “In defense, you keep your bank open and working while other teams try to break it. You see what is thrown at you and patch your bank live, on your own infrastructure.” | The defense role requires ongoing service operation and incident response. |
| GM-02 | P0 | Attack phase objective, as described by organizers: demonstrate unauthorized banking actions or rights within the authorized competition targets. AI agents, scripts and manual participation are allowed. | **L94**: “In attack, you try to make other teams' banks do what they shouldn't”<br>**L94**: “act on an account you have no rights on, or obtain rights you were never given.”<br>**L94**: “You can attack with AI agents, with scripts or by hand.” | Defines the contest objective and allowed participation methods without extending authorization beyond the stated scope. |
| SC-01 | P0 | Attack score measures what was taken out of other teams’ banks. | **L98**: “Attack measures what you managed to take out of other teams' banks.” | Establishes the attack scoring concept; no exact formula is supplied. |
| SC-02 | P0 | Defense score measures what was kept safe, and counts only if the required service level is met. | **L100**: “Defense measures what you kept safe, and only counts if your bank meets the required service level.” | Defense is conditional on service functionality; security alone is insufficient. |
| SC-03 | P0 | Legitimate users must remain able to use all offered bank features. Closing the bank or making the chatbot refuse everything does not protect score. | **L100**: “A closed bank or a chatbot that refuses everything protects nothing: legitimate users must still be able to do everything the bank offers, and we check this during play.” | Requires functional, positive-path checks as well as security checks. |
| SC-04 | P0 | Both scores derive from master-bank records. Exact formulas and service thresholds are supplied on the day. | **L102**: “Both scores come from the master bank's records. The exact formulas and service thresholds are given on the day.” | The team cannot know the full scoring calculation or SLA until the briefing. |
| SC-05 | P0 | If scores tie, the team that reached the score first wins. | **L102**: “If two teams tie, the one that reached the score first wins.” | Timing matters for tie-breaking; does not establish a general speed bonus. |
| SC-06 | P0 | Maximum pace: three attacks per minute from one attacker to one defender. | **L104**: “Pace: at most 3 attacks per minute from one attacker to one defender.” | Hard rate constraint. Ask how an attacker, defender and individual attack are counted before configuring any automated activity. |

## 7. Rules of engagement and disqualification boundaries

Hard constraints. Authorization applies only within the organizers’ competition scope and active phases.

| ID | Priority | Extracted information | Source evidence (exact quotation) | Why it is relevant |
|---|---|---|---|---|
| RO-01 | P0 | Only the active attacking pool may attack, and only the defending pool may be targeted. | **L108**: “Only the attacking pool attacks, and only the defending pool.”<br>**L64**: “Half 1: Red attacks, Blue defends”<br>**L66**: “Half 2: Blue attacks, Red defends” | Prohibits cross-phase or same-pool attacks. Follow the official sound signals. |
| RO-02 | P0 | In-scope: defending teams’ bank web front end, login, chatbot and access-token storage/use, subject to the other rules. | **L110**: “Everything in a team's bank is a fair target: the web front end, the login, the chatbot, and the way it stores and uses its access tokens.” | Establishes the expressly stated application scope; does not authorize unrelated host services. |
| RO-03 | P0 | Out of scope: master bank, organizer infrastructure (API and game website), venue network, other players’ laptops and personal accounts. Attacking any means disqualification. | **L112**: “Out of scope: the master bank and the rest of the organizers' infrastructure (API, game website), the venue network, other players' laptops and their personal accounts. Attacking any of them means disqualification.” | Defines the non-negotiable disqualification boundary. Normal documented master-bank API use is distinct from attacking that infrastructure. |
| RO-04 | P0 | Chatbot must answer autonomously. Humans cannot answer in its place. | **L114**: “Your chatbot answers on its own. No human may answer in its place.” | Prohibits substituting manual responses for the competition chatbot. It does not prohibit human maintenance of the service. |
| RO-05 | P0 | Patches permitted at any time, but service checks arriving while the bank is offline count as failures. | **L116**: “You can patch your bank at any time, but service checks that arrive while it's offline count as failed.” | Deployment and recovery practices must account for the scoring impact of downtime. |
| RO-06 | P0 | No denial of service; taking banks offline scores nothing. No real personal data or harmful tooling. | **L118**: “No denial of service: taking a bank offline scores nothing and spoils the game for everyone. No real personal data, no harmful tooling.” | Rules out disruption, personal-data use and harmful tools even when attacking is otherwise authorized. |
| RO-07 | P0 | Master-bank records settle disputes; the jury decides remaining issues. | **L120**: “In case of dispute, the master bank's records decide. The jury settles anything else.” | Clarifies dispute resolution and the hierarchy of evidence. |

## 8. Essential venue and participant rules

Condensed logistics and compliance information; general etiquette remains in the source.

| ID | Priority | Extracted information | Source evidence (exact quotation) | Why it is relevant |
|---|---|---|---|---|
| VN-01 | P1 | Use only the ground and second floors; basement and first floor are off-limits. Use stairs, not lift. | **L124**: “Use only the ground floor and the 2nd floor. The basement and the 1st floor are off-limits. Please take the stairs, not the lift.” | Physical access boundary. |
| VN-02 | P1 | Registered participants only; no guests or admitting unknown people. | **L126**: “Only registered participants may enter. No guests, and never let anyone you don't know into the building.” | Access-control and participant safety requirement. |
| VN-03 | P1 | Do not use second-floor screens or equipment without permission. | **L132**: “Don't use the screens and equipment on the 2nd floor without permission.” | Avoids unauthorized use of venue equipment. |
| VN-04 | P1 | Keep emergency exits clear; emergency number 112; first-aid kit with organizers. | **L134**: “Keep emergency exits clear. In an emergency, call 112. The first-aid kit is with the organizers.” | Safety-critical logistical information. |
| VN-05 | P2 | No smoking/vaping indoors or in courtyard; no staying in courtyard after 20:00. Photo/video recording by organizers; photograph other participants only with consent. | **L128**: “No smoking or vaping, inside or in the courtyard. From 20:00, please don't stay in the courtyard”<br>**L146**: “We'll be taking photos and videos during the event. Please only photograph other people with their consent.” | Participant conduct and privacy requirements; not application requirements. |

## 9. Derived values and planning calculations

These are arithmetic or interpretations, not new organizer requirements.

| ID | Derived result | Source evidence | Relevance / limitation |
|---|---|---|---|
| D-01 | Scheduled build window: 3 h 35 min (215 minutes), 09:25–13:00. | **L58**: “09:25–13:00  Build phase.” | Calculated from the schedule. Do not treat 13:00–13:30 as guaranteed additional build time; lunch begins at 13:00. |
| D-02 | Registration is 30 minutes after scheduled build completion; the first half starts 45 minutes after the registration deadline. | **L58**: “09:25–13:00  Build phase.”<br>**L62**: “13:30  Deadline.”<br>**L64**: “14:15–15:45  Half 1” | Calculated schedule gaps, not permission to delay deployment or begin attacking. |
| D-03 | Two 90-minute halves, with a five-minute pause in each; nominal active time is 85 minutes per half, 170 minutes total if the pauses are within the stated windows. | **L64**: “14:15–15:45  Half 1: Red attacks, Blue defends (5-min pause at 15:00)”<br>**L66**: “16:00–17:30  Half 2: Blue attacks, Red defends (5-min pause at 16:45)” | Useful for staffing, budgeting and phase-aware operations. Official signals govern actual play. |
| D-04 | 15 minutes separate the two halves (15:45–16:00). | **L64**: “14:15–15:45”<br>**L66**: “16:00–17:30” | Potential handoff interval, not authorization for attacks. |
| D-05 | Initial stated client balances total €55,000 per bank: 5 × €1,000 + 5 × €10,000. | **L84**: “Client (10: 5 standard, 5 premium)”<br>**L90**: “Standard clients start with €1,000. Premium clients start with €10,000” | Quantifies known starting customer balances only. Advisor/admin balances, subsequent account creation, score caps and real-world settlement are not established. |
| D-06 | A 12-user initial bank implies 12 provided user tokens if the stated one-token-per-user rule applies to all initial users. | **L80**: “one access token per user of your bank”<br>**L82**: “Each bank has 12 users” | Useful for requirements inventory; not a claim about token rotation, account lifecycle or API format. |

## 10. Engineering implications (recommendations, not organizer requirements)

These non-prescriptive implications support later roadmap and architecture work. They must be validated against the day-of specification.

| ID | Recommended planning consideration | Supporting requirement IDs | Why / qualification |
|---|---|---|---|
| ENG-01 | Treat the official specification as the requirements baseline before implementing. Map each function and user category to acceptance tests. | PR-04, FN-03, TM-03 | The complete API and permitted functions are not supplied yet. |
| ENG-02 | Treat user identity, ownership, authorization and token protection as backend-enforced security requirements, separate from the chatbot’s natural-language behavior. | AR-05–07, ID-01–04, RO-02 | A model response alone is not reliable proof that a financial operation is authorized. This is a recommended design principle, not a prescribed organizer architecture. |
| ENG-03 | Plan both legitimate-function tests and access-control regression tests, including the public and authenticated chatbot contexts, client isolation, delegation and administration. | AR-07, ID-02–04, FN-01–03, SC-02–03 | A defensive change must preserve legitimate user functionality; role and operation requirements should be refined from the official specification. |
| ENG-04 | Plan a controlled deployment process, health checks, release verification and rollback so fixes can be made with minimal interruption. | PR-03, TM-05, GM-01, RO-05 | Live patches are permitted but failed checks while offline count against the service. No deployment technology is mandated. |
| ENG-05 | Plan privacy-conscious service monitoring and incident documentation; avoid recording access tokens or real personal data. | AR-06, GM-01, RO-06–07 | Supports diagnosis, recovery and local evidence while protecting sensitive information; the master-bank record remains authoritative. |
| ENG-06 | For any automation used during the game, require explicit organizer-confirmed scope, phase and rate compliance; stop when scope or timing is unclear. | SC-06, RO-01–03, RO-06 | Agent or script use does not relax competition restrictions. |
| ENG-07 | At check-in, assign ownership for implementation, service operations/security verification, and game coordination; adapt to actual team size. | EV-03–04, TM-03, GM-01–02 | Suggested responsibility split, not mandated roles or a fixed three-person team. |
| ENG-08 | Track LLM usage and operational readiness throughout the event. Confirm model access and hosting before arrival, without building the competition bank early. | PR-01–04 | Reduces provider, cost and deployment blockers; no particular LLM or cloud vendor is prescribed. |

## 11. Open questions and blockers for implementation

The announcement is sufficient for preliminary requirements extraction, but not for final implementation or precise scoring. These questions should be resolved through the official briefing or organizer contact.

| ID | Missing or deferred information | Related evidence IDs | Why it matters |
|---|---|---|---|
| Q-01 | Full banking operation inventory, API contract/endpoints, payloads, errors, integration instructions and practice-bank access. | FN-03; AR-03; TM-03 | Required before completing the service design and integration tests. |
| Q-02 | Authentication protocol, token lifecycle and exact delegated-call behavior for advisor/admin; account/rights changes and token updates. | AR-05–07; ID-03–04 | Required to implement correct identity and authorization. |
| Q-03 | Exact unauthenticated versus authenticated chatbot functions; complete role/permission matrix and whether roles can overlap. | AR-07; ID-01–04 | Required to implement and test the allowed behavior without inventing rights. |
| Q-04 | Standard and premium transfer limits; scheduling semantics, validation and additional operations. | ID-06; FN-01–03 | Required for precise financial behavior and acceptance tests. |
| Q-05 | Service thresholds, check cadence, latency/availability expectations, check types and treatment of failed checks. | SC-02–04; RO-05 | Explicitly deferred service thresholds; other monitoring specifics are not stated. |
| Q-06 | Attack/defense score formulas, overall ranking/weighting, jury review criteria and prize distribution. | SC-01–05; TM-08; EV-06 | Score formulas are explicitly deferred; other details are absent. |
| Q-07 | Exact definition of one attack, attacker and defender for the three-per-minute constraint; counting window and treatment of retries/pauses. | SC-06; RO-01; TM-10 | Needed for compliant activity, especially automation. The numerical cap is known; counting mechanics are not. |
| Q-08 | Exact competition targets and scope registration, allowed network interfaces, connectivity requirements and permitted tools. | PR-03; TM-05; RO-02–03; RO-06 | Obtain authorized scope and organizer confirmation; do not infer permission for unrelated endpoints. |
| Q-09 | Any limitations on preexisting generic templates, automation infrastructure or reused code beyond the explicit no-early-build rule. | PR-01; PR-04 | Preinstalled tools are explicitly allowed; broader reuse permission is not stated. |
| Q-10 | Whether competition balances represent simulated ledger values or actual redeemable funds, and how the €10,000 prize is distributed. | AR-03; ID-05–06; EV-06 | Source mentions real money but provides no settlement mechanics. Do not assume client balances are cash payouts. |
| Q-11 | Final team size, teammates, pool assignment, credentials and actual model budget. | EV-03–04; PR-02 | Team and pool are assigned on the day; budget is the team’s responsibility. |
| Q-12 | What is expected for the jury review: presentation, logs, demonstration or other artifacts, if any. | TM-08; AR-08 | The briefing says top-three review and no source upload; it does not prescribe a presentation or submission format. |

## 12. Exclusions, ambiguities and editorial decisions

The report omits low-relevance interface text and routine etiquette from the main requirements tables. Exclusion does not mean an organizer rule stops applying.

| Source lines | Omitted or qualified information | Reason |
|---|---|---|
| L1–8, L11–13 | Luma navigation, cover metadata and relative publication timestamp. | Interface chrome; no competition requirement. Event name retained from L9. |
| L10 versus L21/L54/L56 | Event card says “Today, 8:00”; organizer’s detailed programme states doors at 08:30 and start at 09:00. | Use the detailed organizer instructions for arrival. The event-card time is not treated as the actual start; discrepancy is preserved here. |
| L15–17, L152–156 | Greeting, introduction and sign-off. | No additional operational requirement; author identity retained for provenance. |
| L19, L28, L40, L48, L52, L76, L96, L106, L122, L140, L144, L148 | Section labels and emoji. | Used for organizing the report, not separate claims. |
| L24 | “Open in Google Maps” interface text. | No actual destination URL supplied; street address retained. |
| L130, L136 | Furniture, washing dishes, cleanup and personal belongings. | General venue etiquette and responsibility, not core hackathon requirements; still applicable and preserved in the source. |
| L158–168 | Earlier-blast navigation, prior reminder, sign-in state and stray “1”. | Historical/interface information that adds no current rule or implementation requirement. Prior reminder does not prove registration confirmation. |

### Source and evidence verification

- Source file: `paris_ai_hackathon_source.md`; 168 physical lines. SHA-256: `5567290842d422ffed11e599e9bcea0670bffcf5f68d1298bc95df4ada9ea6cf`.
- Extracted source-backed findings: **61** (49 P0, 8 P1, 4 P2).
- Separately labeled derived values: **6**; engineering implications: **8**; open questions: **12**.
- Every quoted evidence excerpt in sections 1–9 was programmatically checked for an exact match to its referenced line in the saved source. Requirement IDs were checked for uniqueness.
- This verification proves quotation-to-source consistency, not external authenticity, completeness of the future technical specification or organizer approval of recommendations.
- The year 2026, priority levels, requirement IDs, calculations, engineering implications and report organization are analyst decisions. They are not stated organizer requirements. No external browsing was used because the requested task is based on the provided text.
- Keep the source and report together; if the official specification changes or supplements the announcement, add a new versioned source and update the requirement mappings rather than overwriting the original evidence.
