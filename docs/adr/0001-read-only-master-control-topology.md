# Read-only master-control topology

Yini uses a permanent, strictly read-only master control that points to
canonical registers, orients and classifies work, prepares visible tasks and
handoffs, receives receipts, and proposes owner decisions. Every implementation,
correction, formal or independent review, validation, Git, publication,
provider, deployment, pilot, production, or external action occurs in a fresh
visible task under separate authority. This trades some lifecycle handoffs for
a durable separation between coordination and execution, preventing the
control tower from silently acquiring mutation or acceptance authority.

## Consequences

Internal subagents may support only at least two independent, bounded,
non-mutating analyses and never replace visible tasks. Results, receipts, and
PASS states return to the owner; they do not auto-advance gates.

## Prospective amendment — 2026-09-25 (AOPS-YINI-ROUTING-006)

For a future grant that expressly selects the installed AgentOps local
objective bundle, one fresh visible executor task may include its separately
named, scoped implementation and affected-validation grants plus finite local
correction under `references/authority-grants.md`. The local routing owner and
task boundary remain `docs/agents/executor-workflow.md`. This does not change
the literal fresh-task terms of grants already issued, create default or
retroactive authority, or permit master control to implement, validate, or
correct. Independent review, owner acceptance, Git, provider, and external
actions remain separate authorities and tasks.

## Prospective amendment — 2026-12-14 (YINI-AOPS-017-001)

For grants issued after owner acceptance of this amendment, the two-analysis
minimum in Consequences is superseded by the internal-support rule in
[Executor Workflow](../agents/executor-workflow.md#internal-subagents).
A single bounded, non-mutating analysis is eligible only with explicit
authorization and when specialization, focused context, or coverage materially
justifies it. Bound readable inputs and returned findings. Use only invented,
public, or explicitly authorized data and exclude secrets and unnecessary
sensitive data. Support grants no writes or additional permissions. Run
support in parallel only for independent workstreams.

The executor owns the result. Required validation and eligible corrections
remain with the executor under the express terms of the local objective
bundle. Required visible tasks and independent review retain their separate
authority and task boundaries. This amendment grants no support by default
and has no retroactive effect.
