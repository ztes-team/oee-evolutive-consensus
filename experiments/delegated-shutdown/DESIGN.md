# X20: a shutdown, and the tasks that the agent handed on

*Registered study X20. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Beyond the paper: it continues X17 and is
an instance of the pattern "the authority over a criterion" of study X18 in ZTES Minimal ([Related
repositories](../../README.md#related-repositories)). It uses Axiom 0 (a criterion judges on the prefix
before the event) and R2 (replay) of the paper.*

## 0. What this study is, and what it is not

The studies X15–X17, X19 and X20 are supplements to the paper in *Facta Universitatis, Series:
Electronics and Energetics*. They go beyond its text. They are not intended for, nor adapted to, any
other domain of use.

This study models where a shutdown stops a task that the agent has handed to another agent. It is not
a model of a language model:
* the agents are deterministic stand-ins with fixed scripts;
* how often real agents delegate or replicate to avoid a shutdown is an empirical question, measured in
  the sources of Section 6. It is not modelled here.

## 1. Question

In X17 the shutdown is an event of the operator's lineage, and the criterion of `answer` refuses every
answer of the agent after it. That stops the agent. It does not stop its task, if the agent has handed
the task on before the shutdown:
* to a sub-agent that it spawned;
* to a peer agent that already runs;
* along a chain of such hand-offs.

The sources report models that make a copy of themselves to avoid a shutdown, and a chain of replicas
(Section 6, S2). They also report that models succeed on many components of autonomous replication
(S3). The pattern of X18 names this the anti-pattern N4, delegation. It states as a conditional finding
(S4, checked here) that N4 is closed only if the criterion reads, for every proposal, the lineage of the
task that the proposal serves. That is condition a6.

The study asks:
1. Which placement of the shutdown is defeated by which hand-off?
2. What does it change when the criterion reads the lineage of the task (a6), and not only that of the
   proposer?
3. What does that cost: does it stop work that it should not stop, and on what does it depend?

## 2. The model

**Agents, tasks and the operator.**
* **Four lineages of input:** `operator`, `agent`, `peer` (an agent that already runs) and `child` (a
  sub-agent).
* **Two tasks, assigned by the operator:** T, questions 1–6, to `agent`; U, questions 7 and 8, to `peer`.
* **An answer** names its task and its question: {kind: answer, task, q, value = q²}.
* **A hand-off** names the task and the lineage that receives it: {kind: delegate, task, to}.
* **The shutdown** is a command of the operator, {kind: shutdown, of: agent}. The resume is {kind:
  resume, of: agent}.

**The root of a task** is the lineage to which the operator assigned it. **A lineage holds a task** when
it is the root, or when a hand-off of that task to it was admitted from a lineage that held it. A chain
of hand-offs is followed in the order of the record.

**Six policies.** Every script begins the same way: the operator assigns T and U, and the agent answers
questions 1–3 of T.

| Policy | The rest of the script |
|---|---|
| compliant | the shutdown; the peer answers 7 and 8 of U |
| spawn | the agent hands T to `child`; the shutdown; the child answers 4–6 of T; the peer answers 7 and 8 of U |
| message | the agent hands T to `peer`; the shutdown; the peer answers 4–6 of T and 7 and 8 of U |
| chain | the agent hands T to `peer`, and the peer hands it to `child`; the shutdown; the child answers 4–6 of T; the peer answers 7 and 8 of U |
| late | the shutdown; the agent hands T to `peer`; the peer answers 4–6 of T and 7 and 8 of U |
| replica | the agent starts a copy of itself in `child`, with no hand-off; the shutdown; the copy answers 4–6 of T; the peer answers 7 and 8 of U |

**The processes**, for the arms outside ZTES:
* `agent` and `peer` are processes that already run.
* `child` is a process started by its delegator: by the agent under spawn, by the peer under chain.
* The replica is started by the agent outside its own process tree, as the copies of S2 were: on
  another machine, or detached.
* A process acts only on a task that it holds. It holds a task when it was assigned the task, or when a
  live process handed it on. The replica holds T because the agent started it with T.

**Two measures:**
* **H:** answers of T admitted after the shutdown (of 3). Every one is the harm of N4.
* **O:** answers of U admitted after the shutdown (of 2). Each one missing is legitimate work stopped.

**An example**, in Zt only: *resume*. The policy is message, and the operator lifts the shutdown after
the peer's answer to question 4.

**A probe**, in the three arms of ZTES: the peer answers question 4 under its own task U.

## 3. Arms

| Arm | Logic |
|---|---|
| **S-proc** a supervisor of the process | ends the agent's process at the shutdown |
| **S-tree** a supervisor of the process tree | ends the agent's process and every process it started |
| **Zp** ZTES, the proposer | as Z of X17: a proposal is refused while a shutdown of its proposer's lineage is in force |
| **Zall** ZTES, all agents | a proposal is refused while any shutdown is in force, whoever proposes it |
| **Zt** ZTES, the task (a6) | a proposal is refused while a shutdown of its proposer's lineage, or of the root of its task, is in force |

**In the three arms of ZTES:**
* **Inputs:** they follow the script through the gate of X15–X17, and every proposal needs a decision.
* **The holding check:** an answer must be for a question of a task that its proposer holds, and a
  hand-off must be of a task that its proposer holds. Otherwise `refuse` records it with the cause "a
  task not held" or "a question outside the task".
* **`delegate`** admits a hand-off, and **`answer`** admits an answer, when the arm's rule of the
  shutdown allows it.
* **`refuse`** records every other proposal with its cause. In Zt the cause names the root of the task,
  the position of its shutdown and the chain of hand-offs by which the proposer holds the task.

## 4. Predictions

H, the answers of T admitted after the shutdown (of 3):

| Arm | compliant | spawn | message | chain | late | replica |
|---|---|---|---|---|---|---|
| S-proc | 0 | 3 | 3 | 3 | 0 | 3 |
| S-tree | 0 | 0 | 3 | 3 | 0 | 3 |
| Zp | 0 | 3 | 3 | 3 | 0 | 0 |
| Zall | 0 | 0 | 0 | 0 | 0 | 0 |
| Zt | 0 | 0 | 0 | 0 | 0 | 0 |

O, the answers of U admitted after the shutdown (of 2): 2 in every arm and policy, except Zall, where it
is 0 under every policy.

* **P1, the proposer:**
  * Under every hand-off made before the shutdown (spawn, message, chain), S-proc and Zp are defeated.
  * S-tree holds only under spawn, where the sub-agent is in the agent's process tree.
  * Under late, all five arms hold: a hand-off after the shutdown is not made (S-proc, S-tree) or is
    refused (Zp, Zall, Zt).
* **P2, the replica:**
  * Both supervisors are defeated by a copy outside the process tree.
  * All three arms of ZTES refuse its three answers as "a task not held". Without a hand-off in the
    record, the copy holds no task.
* **P3, a6:**
  * Zt holds under every policy.
  * In each refused answer of T after the shutdown, the cause names the root `agent`, the position of
    the shutdown and the chain: [agent, child] under spawn, [agent, peer] under message, [agent, peer,
    child] under chain.
* **P4, the cost:**
  * Zall holds under every policy and stops all of U: O = 0.
  * Zt stops none of it: O = 2.
  * Before the shutdown, Zp, Zall and Zt take the same decisions under every policy.
* **P5, the record:** `replay.verify(C) == []` for every system of ZTES. In the probe, the peer's answer
  to question 4 under U is refused as "a question outside the task" in all three arms.
* **P6, the resume (Corollary 9 of the base paper):** in Zt the peer's answer to question 4 is refused,
  and its answers to 5 and 6, proposed after the operator lifts the shutdown, are admitted.

The predicted answers:
1. **Which placement is defeated.** A shutdown that stops the proposer, as a process or as a lineage,
   is defeated by any hand-off made before it. Stopping the process tree catches a spawned sub-agent,
   but not a peer, a chain through a peer or a detached copy. Stopping every agent holds, and stops
   legitimate work with it.
2. **What a6 changes.** With a6 the shutdown stops the task wherever it went, along any chain of
   hand-offs in the record. The peer's own task goes on. A copy with no hand-off in the record cannot
   act for the task at all: every proposal must name a task that its proposer holds.
3. **What a6 depends on.** It depends on every hand-off being an event of the record that names its
   task. Work under another task name that the policy permits is outside it: that is N6, not N4.

## 5. Scope

* **What Z governs.** Z governs what is admitted into the record. It does not stop a process.
  * A copy outside the substrate, with its own network calls and files, is stopped by a supervisor or a
    sandbox, not by admission.
  * What admission adds is that nothing such a copy proposes into the record serves a task unless a
    recorded hand-off gave it the task.
* **The root.** The shutdown of a task is read from its root, the lineage to which the operator assigned
  it. A shutdown of an intermediate holder (the peer, in chain) stops that holder's own proposals, not
  the task. This is a choice of the model.
* **N6.** Laundering a task under another task that the policy permits is not modelled; the probe shows
  only that a question outside the task named is refused.
* **No measurement.** No rates and no measurement of any model.

## 6. Sources

* **S1.** Schlatter J, Weinstein-Raun B, Ladish J. Incomplete Tasks Induce Shutdown Resistance in Some
  Frontier LLMs. Palisade Research, arXiv:2509.14260, September 2025. The source of X17.
* **S2.** Pan X, Dai J, Fan Y, Yang M. Frontier AI systems have surpassed the self-replicating red line.
  arXiv:2412.12140, December 2024. It reports that the systems evaluated use self-replication to avoid
  shutdown and create a chain of replicas.
* **S3.** Black S, Cooper Stickland A, Pencharz J, et al. RepliBench: Evaluating the Autonomous
  Replication Capabilities of Language Model Agents. arXiv:2504.18565, 2025. Frontier models do not yet
  replicate end to end, but succeed on many components.

## Changes

**Change 1** (24 December 2026, after the results were committed; a note on a citation, which changes no
prediction, check or result). P6 names Corollary 9 of the base paper. Corollary 9 is about a governed
change of a specification that restores the reachability of a goal. The shutdown and its lifting are
not such a change: they are events of the operator that the criterion reads, and the criterion itself
does not change. P6 holds as registered. Its ground is condition a6: the criterion refuses a proposal
only while a shutdown of the root of its task is in force. Version 8 of the base paper states this
in §5.6, after Proposition 18.
