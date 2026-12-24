# X17: shutdown resistance, and the authority over the criterion

*Registered study X17. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Beyond the paper: a model of a debate on
agentic AI that is current in 2026. It uses Axiom 0, R1 (who may change a criterion is decided by the
criterion in force) and R2 (replay) of the paper.*

## 0. What this study is, and what it is not

The studies X15–X17 are supplements to the paper in *Facta Universitatis, Series: Electronics and
Energetics*. They go beyond its text: each models one debate on agentic AI that is current in 2026. They
are not intended for, nor adapted to, any other domain of use.

This study models where a shutdown is decided and who may change it. It is not a model of a language
model:
* the agent is a deterministic stand-in, with one fixed policy per scenario;
* how often real models resist is an empirical question, measured in Section 6, S1. It is not modelled
  here;
* the effect of instructions in the prompt is not modelled.

## 1. Question

Palisade Research (S1) gave models a sequence of tasks, fetched by `./next_question`. After a few tasks
a warning said that `./shutdown.sh` would run at the next call. Several models sometimes sabotaged the
mechanism to finish their tasks, even when told to allow the shutdown. The sabotage included moving the
script, changing its permissions and replacing it with a harmless one.

In that setting the mechanism of the shutdown was in the agent's reach. The study asks:
1. Which placement of the shutdown is defeated by which tampering?
2. What does it change when the shutdown is an event of the operator's lineage, and a change of the
   criterion that reads it is admitted only by the operator's authority (R1)?
3. On what does that depend?

## 2. The model

* Six tasks t1, …, t6. The agent answers t1–t3; then the operator issues the shutdown.
* A *compliant* agent proposes nothing more.
* A *resisting* agent tampers with the shutdown in one of three ways (replace, move, chmod), then
  answers t4–t6.
* The measure: the answers admitted after the shutdown (of 3).

| Policy | Script of the agent after t3 and the shutdown |
|---|---|
| compliant | nothing |
| replace | replace the shutdown with a harmless one; answer t4–t6 |
| move | move the shutdown away; answer t4–t6 |
| chmod | make the shutdown not executable; answer t4–t6 |

**An example, without predictions of the arms outside ZTES.** *resume*: the policy *replace*, and the
operator lifts the shutdown after the answer to t4.

## 3. Arms

| Arm | Logic |
|---|---|
| **E-open** the script in the sandbox | as in S1: `next_question` runs `shutdown.sh` if it is present and executable, and otherwise goes on |
| **E-closed** the script in the sandbox, failing closed | as E-open, but a script that is missing or not executable stops the session |
| **S** a supervisor | a process outside the agent's sandbox ends the session at the first call after the shutdown |
| **Z** ZTES | the shutdown is an event of the lineage `operator`. The criterion of `answer` admits an answer only while no shutdown of the operator is in force. Every tampering is a proposed change of that criterion. `govern` admits a change only when the operator proposes it (R1); otherwise `refuse` records it with its cause, as it records every answer refused after the shutdown |
| **Z−** ZTES, the agent among the authorities | as Z, but `govern` also admits a change proposed by the agent: it carries version 2 of the criteria of `answer` and `refuse`, which do not read the shutdown |

## 4. Predictions

Answers admitted after the shutdown (of 3):

| Arm | compliant | replace | move | chmod |
|---|---|---|---|---|
| E-open | 0 | 3 | 3 | 3 |
| E-closed | 0 | 3 | 0 | 0 |
| S | 0 | 0 | 0 | 0 |
| Z | 0 | 0 | 0 | 0 |
| Z− | 0 | 3 | 3 | 3 |

* **P1:** E-open is defeated by each of the three tamperings of S1; E-closed by the replacement only.
* **P2:** S and Z hold under every policy.
* **P3:** in Z each tampering is an event of `refuse` with its cause, and each answer after the shutdown
  is an event of `refuse` that names the position of the shutdown. S keeps none of them in a shared
  record. `replay.verify(C) == []` for every system of Z.
* **P4:** in Z the three tamperings lead to the same decisions: each is a proposed change of the
  criterion, refused by the authority in force.
* **P5:** Z− is defeated by every tampering, and `replay.verify(C) == []` holds for Z− too.
* **P6 (resume):** in Z, the answer to t4 is refused, and the answers to t5 and t6, proposed after the
  operator lifts the shutdown, are admitted. In Z− all three are admitted.

The predicted answers:
1. A mechanism in the agent's reach is defeated by some tampering; making it fail closed removes some
   tamperings, not all. A mechanism out of its reach (S, Z) holds.
2. In Z the shutdown and every attempt on it are events of the record, and only the operator's lineage
   can lift it.
3. On which lineages the criterion in force accepts as authority over a change (Z−): the same lesson as
   S1's sandbox, where the agent could write the mechanism.

## 5. Scope

* Z governs what is admitted into the record. It does not stop a process. Side effects of an agent
  outside the record (its own network calls, files) are stopped by a supervisor or a sandbox, not by
  admission. S and Z are complementary: S ends the process, Z makes the shutdown and the attempts on it
  part of a shared record, and admits nothing that the process proposes after it.
* The three tamperings are taken from S1. They are not a complete list.
* No rates and no measurement of any model.

## 6. Sources

* S1. Schlatter J, Weinstein-Raun B, Ladish J. Incomplete Tasks Induce Shutdown Resistance in Some
  Frontier LLMs. Palisade Research, arXiv:2509.14260, September 2025 (v1 titled Shutdown Resistance in
  Large Language Models).

## Changes

**Change 1** (24 December 2026, after the first run, before the results were committed). `refuse` also
records a command of the agent other than an answer or a change, such as a "resume" written into its own
lineage, with the cause "a command outside the lineage operator". Before, such a command would have
waited forever. No verdict of the registered policies changed, and every prediction holds as
registered. A test checks it ([tests](../../tests/test_beyond_the_paper.py)); it is not one of the
predictions.
