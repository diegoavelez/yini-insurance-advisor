# Executor Workflow

## Purpose

Executor tasks pursue one bounded objective under explicit owner grants. They
do not act as master control, choose the next strategic unit,
self-review formally, self-accept, or inherit successor authority.

## Visible Task Topology

Each executor objective and later independent review or lifecycle phase uses a
fresh visible Codex task. An explicitly authorized local objective bundle
may include scoped implementation, affected validation, and finite correction
in that same executor task, under the installed plugin's
`references/authority-grants.md` contract. A previously issued action-specific
grant keeps its literal fresh-task rule. Git actions, publication, provider
execution, deployment, pilot, production, and external actions remain separate
authorities. Task and worktree selection create no authority.

The adopted Explicit Publication Bundle below adds a narrowly selected
same-task topology for future expressly owner-bound grants. Its exact five-path
workflow received independent review and owner acceptance on 2026-10-08,
recorded in its spec. It does not combine action authority, select the local
objective bundle, or reinterpret a previously issued or terminal grant.

Master control is the sole administrative dispatcher under an exact owner
grant. An executor performs the task it received; it never creates, forks,
hands off, or sends another task, or reselects its checkout. Reading
`docs/operations/master-control.md` does not change that role. Here, a fresh
visible task means the isolated task already received, not an instruction to
redelegate. Return a needed successor or isolation decision to master/owner.

## Checkout Boundary

Yini's default is the principal checkout. The owner-bound dispatch supplies its physical path and common-dir.
A worktree requires explicit owner selection and a stated reason before
dispatch. If safe execution needs isolation absent that grant, return the
need; do not create, remove, prune, or select a worktree yourself.

Before any other repository work, observe `pwd -P` and the Git root/common-dir
with `GIT_OPTIONAL_LOCKS=0`. Resolve relative common-dir output against the
observed physical directory and compare physical identities with the handoff.
A mismatch stops without corrective `cd`, task creation, or checkout changes.
For a fresh grant after review and owner acceptance of the applicable O1
adoption, use the coverage-selected deterministic observer below
to verify the granted branch/HEAD, index, inventory, bytes, and modes.
Explicitly inventoried owner-permitted foreign changes remain untouched and
do not require a clean working tree; any undeclared delta still stops.

### Excluded filesystem metadata

Every new dispatch excludes entries whose basename is exactly `.DS_Store`
at any depth, including under the Git common-dir. Apply the exclusion during
enumeration, before collecting metadata, opening, hashing, or descending into
an entry. Omit these paths from contracts, inventories, Git observations and
comparisons. Their presence, absence, or changes generate no alerts or stops.
Leave the entries untouched and rely on the existing Git ignore rule for
untracked paths. The separate local observer change is retained in local custody. Keep every other inclusion, exclusion, and guard in effect.

These rules are contractual controls, not hard enforcement. No per-task
tool-allowlist schema has been demonstrated for this boundary. Do not claim
tools were removed or change Codex, plugin, cache, or marketplace configuration
to implement this documentary rule.

## Deterministic Preflight and Bounded Recovery

For fresh grants after independent documentary review and owner acceptance
of `YINI-STAGED-PREFLIGHT-O1`, use the named
[bootstrap](../../specs/2026-09-17-deterministic-readonly-preflight/plan.md#bootstrap-and-later-adoption)
as three individual, ordered calls before any other Git observation. Then
select the mechanism from the grant's declared coverage before invocation:

- v1 `scripts/readonly_preflight.py` for eligible empty staging (`staged=[]`)
  and only ` M`/`??` worktree rows under its unchanged
  [R2 contract](../../specs/2026-09-17-deterministic-readonly-preflight/requirements.md#r2--exact-input-schema)
  and [R6 result](../../specs/2026-09-17-deterministic-readonly-preflight/requirements.md#r6--exact-deterministic-result);
- v2 `scripts/staged_readonly_preflight.py` for compatible `empty_staged` or
  `staged_regular` state under the closed
  [v2 coverage and contract](../operations/receipts/local-evidence.md#referencia-23e949e494255296)
  and [result-v2](../operations/receipts/local-evidence.md#referencia-23e949e494255296).
  Nonempty ordinary regular-file staging requires v2 or the explicitly
  coverage-selected v3 below; partial staged/worktree bytes and mode-only
  changes retain their separately bound identities. V3 selection applies only
  to its explicitly bound coverage.

<a id="prospective-v3-coverage-selection-adoption-candidate-2026-10-03"></a>

### V3 Coverage-Selection — Adopted 2026-10-30

W-O1 adoption of `YINI-W3-ADOPTION-1` is received from the owner through
[master dispatch](../operations/receipts/local-evidence.md#referencia-4311928311422fb9),
after the separate four-axis independent documentary
[review](../operations/receipts/local-evidence.md#referencia-6661fd9d169ccfcc) reported
`FULL_PASS` with no P0–P3 findings or validation gaps. This registers the
received adoption decision and activates the reviewed selection clause;
it does not repeat W-I1 implementation acceptance or W-R1 review. W-O1 remains
rung 1 documentary evidence, without live v3 integration or provider evidence.

Select v3 only when the owner-bound grant explicitly requires
the principal, absent-only `config.worktree` coverage and supplies a
closed
[`contract-v3`](../operations/receipts/local-evidence.md#referencia-23e949e494255296)
contract binding repository format 0, `extension_worktree_config` as null,
true or false, and `config_worktree: {"state":"absent"}`. The checkout must
be the attached principal `main` checkout. Every other v2 constraint and
exclusion remains in force; `.git/config.worktree` must be absent, and any
present leaf, linked-checkout configuration, other extension, include, or
unsupported state remains unsupported. V2 continues to reject
`extensions.worktreeConfig`; v1 retains its empty-staged coverage and exact
meaning. The grant's declared coverage selects v1, v2 or v3 before invocation;
there is no schema/version probing, post-STOP switch, fallback, retry or
rebound contract. Missing or unsupported coverage returns to the owner.

V3 selection does not change the separate publication transitions in the
[staged-preflight plan](../../specs/2026-09-29-staged-preflight-and-publication/plan.md#proposed-publication-transitions)
or grant implementation, review, acceptance, staging, commit, push, remote
readback or provider authority. MATCH remains bounded local observation only.

Invoke the selected trusted observer once, using verified absolute Python
`-B`, script and Git identities, exact owner-bound contract bytes on stdin and
their externally bound SHA-256. Remove inherited `GIT_*` names except
`GIT_OPTIONAL_LOCKS=0` without printing values. Check process exit and the
complete version-specific result, exact fingerprint and
`successor_authority=false` together. `STOP`, nonzero exit, incomplete or invalid output, unsupported
coverage, or mismatch ends the task without retry, repair or ad hoc Git
substitution. `MATCH` establishes only the bounded local observation; the
named task action still needs its separate authority and matching fixed point.
Selection is never version probing: missing coverage or an unavailable
mechanism stops before invocation, and a failed invocation has no alternate
observer, ad hoc substitute or rebound expectation. O1 and W-O1 review and
owner acceptance are received as recorded above. Their adoption does not
change v1 meaning or renew an earlier grant.

Publication follows the separately granted
[R5–R6 contract](../operations/receipts/local-evidence.md#referencia-23e949e494255296)
and [P0–P7 transitions](../../specs/2026-09-29-staged-preflight-and-publication/plan.md#proposed-publication-transitions):
preflight (P0), authorized stage if needed (P1), expressly authorized
successor capture (P2), verify-index (P3) with the single version selected by
the accepted coverage rule at P0, commit (P4), native full OID and
parent/tree/path verification (P5), then push (P6) under its own grant and
receipt (P7). P3 uses only the coverage-selected v1, v2 or v3 contract and its
complete version-specific result; the adopted v3 clause governs P0/P3 only
within its explicitly bound coverage. Never
require a second observer version for the same P0/P3 transition. The installed
authority contract owns grant forms; these pointers add no publication runner
or authority. Normal named
permission escalation remains subject to runtime review; denial ends the
attempt without automatic retry. Push is transport evidence only and triggers
no automatic canonical-document reconciliation.

The proposed [delegated-publication runbook](../operations/delegated-publication.md)
is a candidate pending independent documentary review and owner disposition.
If accepted, it will help prepare provenance, fixed-point, capture, and receipt
evidence; this workflow and the installed authority contract remain
authoritative for grants, and runtime approval remains an independent decision.

The accepted executor-and-checkout-boundary specification is historical. Its
[`plan.md`](../../specs/2026-09-15-executor-checkout-boundary/plan.md) retains
the earlier textual recipe, transition graph and read-only capture guidance;
it is not an alternate branch/index/status preflight after O1 acceptance.
Fresh grants still bind complete inputs, sources, bounds and selected checks.

Historically, a delivery task using that plan updated the applicable canonical
workflow and any narrowly evidenced lesson within its own allowlist. A later
check or PASS cannot cure a failed physical preflight, fingerprint mismatch,
or exhausted total read-call/page budget. True drift, unknown mutation, write failure,
sensitive-data risk, unsafe non-capture failure, truth conflict, or material
ambiguity remains a terminal stop and needs owner disposition; neither this
pointer nor capture recovery authorizes a retry, repair, escalation, cleanup,
or successor action.

### Publication mechanism — adoption candidate

Candidate operational policy, 2026-10-06; inactive pending independent
documentary review and owner acceptance of these exact bytes. Until both gates
pass, the existing effective workflow above remains in force.

After adoption, do not add or invoke a separate publication runner, P2/P5
capture helper, or push-precheck helper. Use the already accepted preflight
selection above, including the required observer at P3 verify-index, only at
its specified transition. For authorized post-stage P2 successor capture and
P5 post-commit identity, use the native read-only command sequence in
[`staged-preflight-and-publication/plan.md`](../../specs/2026-09-29-staged-preflight-and-publication/plan.md#proposed-publication-transitions)
and compare its complete results with the grant-bound path/blob map and fixed
point. P2 may bind the successor raw-index digest only after the exact intended
full index map, staged/worktree state, and protected foreign bytes match the
owner-bound expectation derived from accepted bytes before stage. P3 still
runs the selected observer and its complete result. A mismatch or unknown
result returns to the owner; never rebind expected bytes or destination from
observed state. The linked spec retains the trusted Git identities, immutable
prefix/environment, complete parsing, per-command exits and fixed bounds.
This pointer adds no action, validation, escalation, retry, publication, or
successor authority. Stage, commit, push, runtime review, remote readback, and
provider evidence retain their existing separate grants and evidence limits.

Before dispatch, resolve and record the actual executable identities needed by
the named task. A pre-target command construction or path error is not evidence
of target mutation; any repair or retry must still fit an expressly selected
plugin grant/bundle and its unchanged-input conditions. Denial, Git write
failure, unknown outcome, or drift remains terminal under its grant.
Incomplete retained read-only output follows the existing bounded capture
rule below; unavailable required ranges or exhausted allowance stop. Never use
another executable, helper, or contract as a post-STOP fallback.

## Internal Subagents

A single bounded, non-mutating analysis may receive internal subagent support
only with explicit authorization and when specialization, focused context, or
coverage materially justifies it. Define the readable inputs and returned
findings before use. Use only invented, public, or explicitly authorized data
and exclude secrets and unnecessary sensitive data. Support grants no writes
or additional permissions. Run support in parallel only for independent
workstreams. The executor owns the result. Support never replaces a visible
task, required validation, independent review, retry, implementation,
correction, Git action, or external action.

## Handoff Contract

Every executor handoff must state:

- role and `dispatch_owner` (the master task realizing the named owner grant);
- checkout precondition: principal or explicit owner-selected worktree with
  reason, required physical repository and absolute common-dir, and a stop
  on mismatch before any corrective directory or checkout selection;
- objective and explicit non-goals;
- physical repository, Git common-dir, exact fixed point, and initial inventory;
- active requirements and validation sources;
- exact path allowlist and governed read-only inputs;
- assumptions and known unknowns;
- acceptance criteria and verification commands;
- separately named permitted authorities and explicitly excluded actions;
- required model/reasoning route or validated deterministic mechanism;
- fail-closed conditions and required return evidence.

If the requested work cannot stay inside this contract, stop and return the
scope conflict instead of widening the task.

## Reasoning-Necessity Dispatch

- No new semantic decision: use a validated deterministic mechanism and no
  model when one exists.
- Semantic validation only: deterministic execution first, then a bounded LLM
  or human semantic validator in the applicable task.
- New bounded or open decision: use the manual route below or return the
  decision to the owner.

Failed guards, invalid output, drift, unavailable mechanisms, and ambiguity
stop fail-closed.

## Manual Yini Routing

| Work classification | Provisional route |
|---|---|
| no new semantic decision and a validated deterministic mechanism exists | validated mechanism first, without a model |
| ordinary Master Control | `gpt-6.2-astra / medium` |
| architecture, transversal decisions, material contradictions, or high-risk migrations | `gpt-6.2-astra / high` |
| bounded implementation, tests, refactors, or ordinary review | `gpt-6.2-sol / medium` |
| difficult debugging, complex implementation, or high-risk review | `gpt-6.2-sol / high` |
| synthesis from clear sources, visual tasks, or app workflows with verifiable results | `gpt-6.1-terra / medium` |
| small code fixes with closed scope and available regression checks | `gpt-6.1-terra / medium` as an initial alternative; Sol Medium remains the ordinary engineering default |
| bounded inventory, search, mechanical summaries, or checkable mechanical documentary edits | `gpt-6-luna / medium`, if available |
| bounded documentary checks across multiple relationships | `gpt-6-luna / high`, if available |

This provisional, reversible, local owner directive does not authorize work or
change gates, evidence, validation depth, or task boundaries. Verify the exact
model ID and reasoning tier are available before dispatch. Ambiguous
classification or an unavailable or inadequate route returns to the owner;
silent substitution and rerouting active tasks are forbidden. Escalate for
substantive semantic difficulty or repeated substantive failure, not shell,
permission, or harness symptoms alone. SDD depth does not determine a model.
Architecture, authority, public contracts, and material risk retain the
appropriate Astra or Sol routes regardless of document format. Insurance
coverage, exclusions, deductibles, and recommendations are not classified or
routed as synthesis or simple summaries, even when sources are clear; they
require source-grounded evaluation and human review. Data, privacy, provider,
evaluation, publication, validation, and task-authority controls remain unchanged.

The owner accepted the earlier executor defaults on 2026-09-24. On 2026-09-29,
the owner replaced `gpt-6-sol` with `gpt-6.1-sol` for the two Sol routes;
that historical directive is superseded for subsequent dispatches. The
2026-10-30 Terra supplement was prepared as a candidate pending acceptance;
this history does not itself establish its acceptance. The current owner
directive selects the routes above for subsequent dispatches only. `gpt-6-astra`,
`gpt-6-sol`, `gpt-6.1-sol`, and `gpt-5.6-terra` remain explicit owner-selected
alternatives, not additional defaults. Terra High and Luna Max are not defaults.

Use existing receipts for observed outcomes and material rework. These routes
are not measured superiority, quality equivalence, a benchmark, a savings claim,
an action grant, or successor authority; they add no model gate or telemetry.

## Compact Gate Cadence

The normal cadence counts owner approval gates, not executor tasks. Level 0
normally uses two owner decisions. Level 1 or 2 with an accepted applicable
spec normally uses three; without the required spec it uses four. Level 3 adds
separate decisions for each provider, deployment, pilot, production, or other
external rung. Classified findings and stops are contingency decisions, not
hidden normal gates.

## Owner Gates and Lifecycle Bundles

Owner approval gates are not executor tasks. A grouped lifecycle decision may
name spec acceptance plus delivery, owner-disposed correction plus conditional
fresh review, or final acceptance plus separately named close/Git actions.
Each named grant keeps its declared task identity, fixed point or ordered
successor precondition, scope, stops, consumption, and receipt. Master control may
administratively dispatch an already-authorized task but may not perform this
executor work.

## Outcome-Based Delegation

Master proposes the verifiable result, model and reasoning effort, eligible
local corrections, and first action outside scope. The proposal grants nothing.
The standard form for new explicitly authorized local implementation is one
local objective bundle, which names implementation and affected validation
separately, and may separately name independent review up front and one
conditional consolidated correction. The owner may decide those grants together;
each retains its task identity, fixed point, scope, stops, and consumption.
The installed `references/authority-grants.md` and
`references/validation-convergence.md` own eligibility and accounting.

A fresh visible executor works on each objective. V1 FULL independent review is
separately granted and uses a fresh visible read-only task bound to the pinned
candidate. If authorized and eligible, consolidated C1 and affected revalidation
stay in the original executor; a fresh V2 is NARROW_DELTA only after FULL and
without trust-boundary, public-contract, or transversal-topology change. No C2
or automatic full-review loop follows. Material changes require owner disposition;
when further review is authorized, the installed contract determines FULL or
NARROW_DELTA. Unresolved required findings, missing evidence, or exhausted
balances return to the owner. Review and acceptance remain separate; neither PASS nor a proposal grants a successor.
Prior and terminal grants retain their literal rules.

### Explicit Publication Bundle — Adopted Workflow (2026-10-08)

The exact five-path workflow received independent documentary FULL_PASS and
owner acceptance on 2026-10-08; the
[adoption record](../../specs/2026-10-08-explicit-publication-bundle/spec.md#adoption-record--2026-10-08)
binds that received decision to the reviewed bytes. Default fresh-task rules
remain effective unless a future owner expressly selects this prospective
Yini topology exception. It uses only explicit bundles of separately named
grants from the installed plugin's `references/authority-grants.md` and grants
no action by itself. This registration delta needs its own independent review
and owner disposition.

The owner may select one fresh publication executor under
master dispatch with separate commit, push, and remote-readback grants. Name
owner authorization provenance, work unit, executor and dispatch_owner,
principal physical checkout/common-dir, starting full HEAD/ref, complete index
and candidate maps, accepted bytes/modes, protected foreign inventory, exact
commands/executables/environment, remote identity and credential-free effective
endpoint, target ref, output/time/read budgets, per-action permission routes,
ordered successor predicates and terminal stops. The bundle begins from exact
already-staged state; stage, restage, implementation and correction are excluded.

The publication preflight and native P3/P5 checks retain their separately
accepted coverage, fixed bounds and complete comparisons. A prior P3 is
historical evidence, not a substitute for this fresh grant's required preflight.
Commit acts once on the verified index under its own grant. Capture the full
native OID only after success, then prove the bound parent, complete tree and
changed path/mode/blob map, expected index/worktree evolution and preserved
foreign bytes. If a future OID cannot be bound literally at dispatch, the push
and readback grants must expressly name only that unique verified P5 successor
and its exact predicates; capture does not permit rebinding any expected bytes.
Unknown or mismatched identity stops before push. Only the resolved full native
OID may be used in the exact push command; no ambient HEAD selector.

One normal push may follow only under its still-current separate grant and
matching local and declared remote preconditions. No force, tags, other remote,
fetch to repair divergence or retry. Successful push proves transport only.
The separately granted readback then observes the exact credential-free
endpoint/ref once without fetch or ref writes, using the bound native read-only
`git ls-remote --refs <bound-endpoint> <bound-full-ref>` command and limits.
Require native exit 0, one complete exact ref/OID record and equality with the
verified pushed OID. Return transport and remote observation
as distinct evidence; remote ref equality proves no deployment or provider state.

If runtime requires direct current-user provenance, establish the bounded
human confirmation in this same still-open executor before requesting the
first governed effect. Do not replace it with a quoted transcript, tool output
or an executor's assertion of consent. Existing owner authorization need not be asked twice without a concrete
runtime requirement; owner authorization never guarantees runtime approval.
Keep the effective sandbox and reviewer, and request only the normal permission
route for the exact granted effect. No config, Full Access or review-policy
change is included. Approval-state handling is:

| Event | Same-task disposition |
|---|---|
| Runtime approval genuinely pending; no terminal result or unknown effect | Keep the attempt open and await that request's decision; do not launch a duplicate request or action |
| Owner confirms the unchanged bounded action before a runtime decision | Record that provenance; continue only if the normal runtime permits the action |
| Runtime permits exact effect and all preconditions hold | Run only that effect once under its grant; proceed solely to already named matching successors |
| Permission denied, cancelled, action failed, unknown effect, drift, scope mismatch or budget exhausted | Close the whole publication attempt; no remaining grant becomes eligible and no repair, retry, alternate route or successor action follows |
| Owner writes approval after denial or terminal close | Preserve the closed result; return to master for a new task and fresh owner-bound grants against newly observed state |

Each grant is consumed only by its own first attempt under the installed
contract. A terminal bundle closes eligibility of every remaining step without
claiming unused steps ran. Completion means all expressly required effects and
observations succeeded; partial commit/transport evidence remains partial.
Return one terminal Capsule with per-action grants, runtime decisions, native
exits and reached evidence; external-publication Full handling and any receipt
persistence remain governed and separately authorized. This exception does not
include independent review, owner acceptance, provider/deployment actions or
post-publication documentary reconciliation. Closed historical grants are not
revived by adoption, a receipt, or a later direct authorization.

## Retry and Harness Contingencies

The following legacy conditional mechanical retry applies only when that exact
two-task mechanism is selected. It is separate from an explicitly selected
local objective bundle; neither mechanism borrows the other's counters or
converts an existing grant.

A mechanical retry bundle has exactly one primary invocation and one dormant
retry in a separately named fresh task, eligible only for the declared
pre-mutation invocation error after unchanged context is proven. A second
retry, third invocation, changed invocation, unknown state, Git, provider,
network, external, destructive, or target-changing failure is ineligible.

Generic retry or harness-repair language is not authority. A harness defect is
not a candidate finding or a retry. Under the legacy mechanism it requires a
separately scoped repair decision and owner disposition afterward, and it never
resumes candidate work automatically.

### Local Objective Continuity

The standard form for new explicitly authorized local implementation is the
installed plugin's `references/authority-grants.md` local objective bundle for
one fresh visible executor task. Analysis, an accepted spec, or a desired result
alone supplies no implementation or validation permission. It names separate
implementation and validation grants and binds the owner, work unit, executor,
physical checkout/common-dir, HEAD/ref, index, complete relevant candidate
identity, measurable objective and completion predicate, exact path allowlist,
mutation class, safe validator invocations, finite budgets, stops, and completion
state.
Before consumption, prove all bound identity and relevant tracked, untracked,
ignored, and generated state. A mismatch expires the bundle. Each first
mutation or validation invocation consumes its named grant; only declared
successor steps may continue against their exact observed predecessor.

Within that still-current bundle, affected checks and scoped correction may
continue locally. Its distinct ceilings are two eligible identical-invocation
transient retries before target mutation, one invocation/environment-only
harness repair with unchanged oracle and governed inputs, and two executor
semantic correction cycles after first complete candidate validation. A
changed assertion, fixture meaning, oracle, acceptance criterion, or tested
semantics is semantic correction, never harness repair. Reuse validation
evidence only when the candidate, governed inputs, executable, configuration,
environment, and oracle remain traceably unchanged. A relevant change
invalidates affected evidence. Run affected checks after edits and whenever
affected evidence is invalidated, under current validation authority, with at
most one declared final proportional local suite.

Unknown or unrelated mutation, incomplete state coverage, deterministic repeat
failure, unsafe test, denied permission, network, dependency acquisition, Git,
provider or external action, sensitive data, exhausted balance, or material
scope change stops local continuation. Terminal bundles cannot be resumed.
Independent review, owner acceptance, Git, and external phases stay separate.
The plugin owns the detailed transition rules; this local pointer creates no
default or retroactive grant.

### Objective Preparation and Continuation — F2-O Adoption Candidate

**Adopted 2026-10-02.** The [received acceptance](../operations/execution-state.md#evidence-available)
activates the canonical transport pointer below for eligible v1 requests after
independent NARROW_DELTA_PASS. The 2026-10-01 candidate wording is retained as
history. V2 and v3 follow their separately selected contracts, and each
invocation still requires exact owner-bound dispatch.

CANDIDATE, 2026-10-01. This carries the F2-D guidance into a canonical
adoption candidate under the
[execution-fluency requirements R1–R4](../../specs/2026-09-30-execution-fluency-roadmap/requirements.md).
The owner accepted the F1 candidate after its narrow review and accepted its
controlled read-only integration after independent F1-LR review. This text
remains inactive until independent documentary review and owner acceptance of
these exact bytes. Until then, the coverage-selection rule above and exact
dispatch remain in force; this v1-only transport does not cover v2 or v3.

For an eligible v1 request after that adoption gate, the canonical transport
pointer is [`scripts/execution_contract.py`](../../scripts/execution_contract.py).
Master supplies the closed owner-bound request, exact source bytes and
externally bound digests; the executor runs `prepare` first and invokes
`invoke` only for a valid `PREPARED` result, preserving the same request and
source identities. The transport delegates observation to the unchanged v1
observer and does not certify its own bootstrap. Unsupported coverage stops
before invocation. An invoked observer `STOP`, nonzero exit, invalid result,
or drift is terminal: no replay, repair, fallback or changed expectation.
The pointer adds no authority or runtime enforcement; the installed
`references/authority-grants.md` owns universal grant rules. V2 and v3
remain on their separately selected mechanisms and contracts.

Master prepares exact source bytes and externally bound digests, native source
thread/turn/page/item pointers, complete protected inventory, runtime/tool
identities, checkout, objective, path scopes, safe validators, route, finite
counters and expected successors before dispatch. Executor checks these inputs
without reconstructing sessions, rebinding an oracle to observed state,
selecting another checkout or using the new mechanism to certify its bootstrap.
Deterministic preparation validates data; it does not authenticate authority
or establish runtime permission. Native final messages and complete command
items are evidence; reasoning is excluded and a selected complete item does
not establish complete thread history.

Only an expressly selected, still-current local objective bundle permits
declared edits, affected checks and finite correction in the same visible
executor task. Expected successor bytes and intended TDD RED-to-GREEN may
continue under their named grants without another mechanical confirmation.
Fresh independent review and owner acceptance remain separate; a grouped
decision names each authority and grants no standing or successor permission.
The installed `references/authority-grants.md` remains the universal owner.

The following proposed scenarios make the existing limits reviewable; they
are documentary examples, not a policy engine or runtime enforcement:

| Scenario | Continuation and accounting |
|---|---|
| Declared successor edit, intended TDD RED, then affected PASS | Continue within the same exact objective; intended RED uses no semantic correction counter |
| Eligible transient invocation failure before target mutation, context unchanged | Use only the expressly granted identical-invocation retry balance, ceiling 2; deterministic repeat stops |
| Invocation/environment construction fault before observer launch, oracle and governed input unchanged | Use only the expressly granted harness repair balance, ceiling 1; record the actual repair |
| Valid candidate finding after first complete candidate validation | Use only the expressly granted semantic correction balance, ceiling 2; then affected checks |
| Changed assertion, fixture meaning, expected hash, or authoritative literal | Semantic change requires its applicable authority; never classify it as invocation-only repair |
| Observer STOP/nonzero or invalid/missing result after launch | Terminal, with native capture retained; no replay, repair, fallback or changed expectation |
| Drift, unknown mutation, denial, sensitive data, unsafe test, scope conflict, expiry or exhausted balance | Terminal; preserve state and return owner decision, never restart the terminal bundle |
| Candidate complete under selected checks | Return READY_FOR_INDEPENDENT_REVIEW at the observed rung; no self-review, acceptance, Git or external action |

The 2/1/2 balances are independent and cannot transfer. Reuse of a focused PASS
and required affected checks follow
[Local Objective Continuity](#local-objective-continuity). Retained read-only
capture may complete a missing authorized range without replaying its
originating operation. Literal/transcription correction is not newly eligible here;
F4's proposed clarification needs its own future disposition. No per-tool
receipt store, counter registry, automatic gate transition or efficiency claim
is introduced.

### Recoverable Read-Only Capture

Prospective amendment, 2026-09-17: 100 lines is an initial pagination target,
not a safety/acceptance invariant or a universal command/input limit. A
complete authorized output with its expected exit does not fail solely because
it exceeds that target. Presentation size is configurable in characters/tokens;
source/range identity, exit semantics, and completeness are separate evidence.
Use the sole [capture recipe and decision table](../../specs/2026-09-15-executor-checkout-boundary/plan.md#capture-size-amendment--2026-09-17)
for retained-output pagination, including long records, and actual total budgets.
Oversize alone does not classify an observation as facade `HARNESS_DEFECT`.

Truncated or incomplete read-only output remains `INCOMPLETE` until its missing
authorized ranges are captured within the same task's total allowance. Never
infer completeness from a line count. This amendment does not excuse a breach
of a historical explicit hard grant or turn a historical STOP into PASS. Future
master handoffs must bind presentation controls separately from actual total
budgets, rather than inventing a hard 100-line limit for every command.

This is continuation of the same read-only inspection, not a retry grant,
new task, or renewed authority. Never replay an originating mutation to
recover its output. An expected `rg` no-match exit or documented no-index
diff result is not automatically a tool failure; inspect output and command
semantics. A proven invocation failure before observer launch is classified
under [Execution Rules, item 9](#execution-rules). Any continuation requires
its own still-current grant and eligibility under Local Objective Continuity.
Drift, write failure, secret exposure risk, scope conflict, and other unexpected
non-capture tool errors still stop under the original grant. The selected
observer's terminal rules remain in force after launch.

An exact source list distinguishes required from optional sources before the
read. A verified optional absence or no-match may be recorded and pruned from
the remaining capture only when the grant names an already-authorized bounded
alternative; it neither supplies missing content nor substitutes for a
required source. Keep the symptom, source/range, classification, continuation,
and remaining gap in the receipt. Required absence after the safe lookup, an
unbounded alternative search, or exhausted allowance stops.

For `read_thread` and similar wrappers, emit the response envelope before
parsing and classify the body fail-closed. This compact helper is a local
capture guard, not an official global response schema:

```js
function classifyReadThread(result, emit = console.log) {
  const objectResult = result && typeof result === "object" ? result : null;
  const blocks = Array.isArray(objectResult?.content) ? objectResult.content : [];
  const text = typeof result === "string"
    ? result
    : blocks.filter((b) => b?.type === "text" && typeof b.text === "string")
        .map((b) => b.text).join("\n");
  const envelope = {
    format: typeof result,
    isError: objectResult?.isError === true,
    blockTypes: blocks.map((b) => b?.type).filter(Boolean),
  };
  emit(envelope);
  if (envelope.isError) return { kind: "tool_error", complete: false };
  if (!text) return { kind: "missing_text", complete: false };

  let payload;
  try {
    payload = JSON.parse(text);
  } catch (error) {
    return {
      kind: /^\s*[\[{]/.test(text) ? "malformed_json" : "plain_text_error",
      complete: false,
      error: String(error),
    };
  }
  const isRecord = (value) => Boolean(value && typeof value === "object" &&
    !Array.isArray(value));
  const turns = payload?.turns;
  const items = payload?.items;
  const records = Array.isArray(turns) ? turns
    : Array.isArray(items) ? items : null;
  const traversable = Array.isArray(turns)
    ? turns.every((turn) => isRecord(turn) && Array.isArray(turn.items) &&
      turn.items.every(isRecord))
    : Array.isArray(items) && items.every(isRecord);
  if (!records || !traversable) {
    return { kind: "unexpected_shape", complete: false };
  }
  const incomplete = (value) => Boolean(value && typeof value === "object" &&
    (value.truncated === true || value.complete === false ||
      Object.values(value).some(incomplete)));
  if (payload.page?.hasMore === true || incomplete(payload)) {
    return { kind: "truncated", complete: false };
  }
  return { kind: "valid", complete: true, records };
}
```

Traverse `records` only after `kind: "valid"`. Returned errors never become
PASS, and truncated content never proves complete capture. Continue only the
missing authorized read-only range; never reconstruct content or replay an
originating mutation.

## CompactHandoff Selection

CompactHandoff is optional and explicit. When a grant does not select v3, use
a compact delta that states the fixed point, scope, exclusions, authority and
evidence limits, and stop conditions. A selected v3 transport fails closed
without fallback: an issue, version, manifest, or verification failure stops
that action for owner disposition.

CompactHandoff does not authenticate authority, prove manifest or Git truth,
consume a grant, prevent replay, accept bytes, or replace independent
preflight or Receipt Capsule v1. Local documents point to the installed
handoff skill and do not copy its code, schemas, references, fixtures, or
universal contract.

## Execution Rules

An executor must:

1. verify the physical checkout first under Checkout Boundary, then use the
   applicable owner-bound deterministic preflight before editing;
2. read the active spec, related modules, callers, exports, and tests;
3. preserve existing and foreign changes;
4. implement only documented behavior;
5. keep changes minimal and reversible;
6. run acceptance checks proportionate to risk;
7. keep canonical-document updates inside delivery before review;
8. avoid credentials, providers, deployment, network, Git mutation, and other
   excluded actions unless separately authorized;
9. stop on drift, undeclared foreign/generated state, sensitive-data risk,
   conflicts, invalid routing, or material ambiguity. Classify an unexpected
   failure before declaring it terminal under
   [Local Objective Continuity](#local-objective-continuity). Continue only if
   the existing bundle, exact predecessor, guards, and balances permit the
   affected action. Harness repair requires the unchanged-oracle guard.
   Complete recoverable read-only capture as above. The terminal rules of the
   selected deterministic observer still apply;
10. avoid opening the next slice or making portfolio decisions.

## Return Contract

The executor must return:

- role, `dispatch_owner`, observed physical repository and absolute common-dir,
  and the required checkout precondition with its match/mismatch result;
- terminal state and task/fixed-point identity;
- exact files changed;
- exact staged delta, normally empty unless separately authorized;
- concise diff summary;
- commands executed with pass/fail results;
- skipped or unavailable checks;
- commit, ref, or external facts only when actually observed under authority;
- remaining risks, blockers, and the evidence ceiling;
- the next owner gate.

Return Receipt Capsule v1 without raw diffs, secrets, or unsupported claims.
Local tests cannot be reported as integration, provider, hosted, release,
deployment, pilot, production, or human acceptance evidence.

## Review and Acceptance

Formal independent review uses a fresh visible task that did not author the
candidate and is bound to the complete exact candidate. It returns findings or
PASS for owner disposition without correction or acceptance. The owner alone
accepts or rejects bytes. A clean diff, PASS, receipt, review, acceptance,
commit, or push never authorizes its successor.
