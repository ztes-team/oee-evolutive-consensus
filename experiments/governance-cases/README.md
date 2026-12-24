# X11: Knight Capital and Equifax as models of the decision at the admission boundary

The two case models are supplements to the [paper](../../README.md) in *Facta Universitatis, Series:
Electronics and Energetics*. They are not intended for, nor adapted to, any other domain of use.

**Question.** §2.5 cites four cases. [X9](../case-models/README.md) models The DAO and the 737 MAX;
this study models the other two. From the published reports, it models only the logic of the decision
at the boundary where an action is admitted: which inputs the deciding code read, which version of the
code decided, and how a change of that code reached it. It asks which gaps each case has:
* **G1:** the deciding code does not read what has already been executed;
* **G2:** a change of the deciding code is made outside the record;
* **G3:** a check on which safety depends stops without that being in the record.

The [design](DESIGN.md) was registered before the first run. Its limits:
* there is no model of a market, a network or an attacker's tools;
* the numbers are parameters, except where a source is quoted;
* no claim is made about what would have happened.

**Answer.** Every prediction holds.
* **Knight Capital** has G1 and G2.
* **Equifax** has G2 and G3. The paper names G2.
* **ZTES** makes the decisions of the corrected logic, with the cause of each refusal in the record.
* **The cost.** In Equifax, ZTES pays for the visibility with availability: while the monitor is
  inactive, nothing is admitted.

## Part A: Knight Capital, 1 August 2012

According to the SEC order:
* the router SMARS split parent orders into child orders;
* an old function, Power Peg, stopped routing when a parent was filled, using a cumulative function;
  that function had been moved in 2005, and Power Peg was not retested;
* in 2012 new code replaced Power Peg, and its flag was reused, but the new code was not copied to one
  of eight servers;
* orders with the reused flag reached that server, whose Power Peg could no longer recognise a filled
  parent.

The model: eight servers, one parent of 1,000 shares on each, children of 100 shares. A server that
cannot see the fills stops only at the bound of the model, K = 100 children.

| Arm | Children | Shares over the parents' quantity | Parent 8 |
|---|---|---|---|
| O, as it was | 170 | 9,000 | 100 children |
| D, the deployment verified on every server | 80 | 0 | filled |
| H, the stale server reads the fills | 80 | 0 | filled |
| Z, ZTES | 70 | 0 | not filled: its 100 children held, cause "stale version" (server 8, version 1, active 2) |

* **Either corrective step alone** prevents the overfill, because in this model only the stale code
  ignores the fills.
* **In Z each deployment is an event of the record.** A child is admitted only when two things hold:
  * its server runs the version that the record makes active;
  * the fills of its parent, read from the record, leave room for it.
* **The stale server's children are visible.** Every one of them is in the record, with its cause.
  This is the information that, in 2012, reached people only as 97 e-mails.
* **For K ∈ {20, 50, 100, 200}:** the overfill of O is (K − 10) × 100 shares, and D, H and Z never
  overfill.

## Part B: Equifax, 2017

According to the House report and the Senate staff report:
* the alert about Apache Struts was e-mailed to more than 400 people, but the employee who knew that
  the dispute portal ACIS used it was not on the list;
* a scan of root directories missed the subdirectory where ACIS kept it;
* the device that monitored ACIS had been inactive for 19 months because of an expired certificate.

The model: five systems with Apache Struts; ACIS keeps it in a subdirectory and its owner is not on
the list. The monitor's certificate expires before the directive. After the directive ACIS receives
20 requests, ordinary and exploiting in turn, and the certificate is renewed at the end.

| Arm | Exploits admitted | Exploits seen | Admitted unmonitored | Ordinary admitted |
|---|---|---|---|---|
| O, as it was | 10 | 0 | 20 | 10 |
| P, patching tracked by inventory | 0 | 0 | 10 | 10 |
| M, the monitor's certificate kept | 10 | 10 | 0 | 10 |
| F, both | 0 | 0 | 0 | 10 |
| Z, ZTES | 0 | 0 | 0 | 10, after the renewal |

* **In O the directive reaches four of the five systems,** and the scan reports none vulnerable.
* **Each corrective step closes one gap.** P closes the exploits and M the blindness; only both close
  both.
* **In Z the patch is a governed event.** It carries version 2 of the criterion that admits requests,
  and the monitor's certificate is a recorded state. While it has expired every request waits (Not
  Yet). After the renewal the ordinary requests are admitted and the exploits refused under version 2.

## An example added after the run: the monitor's certificate as an abstraction of its own

At the suggestion of the authors (Change 2 of the design), this example shows how a check on which
safety depends can be implemented where it is needed: as an abstraction of its own, with its own
criterion and its life in the record. It has no predictions.

How the example is built:
* **Validity in positions.** A certificate is valid for 8 monitored requests, a count of positions in
  the record, not a time (§10).
* **Its life is in the record.** The abstraction `certificate` records the first issue, and either a
  renewal whenever at most 2 requests of validity remain, or, where no renewal is provided for, the
  expiry.
* **Every decision is monitored.** `monitor` records a verdict on every request under the certificate
  in force, and `serve` and `refuse` decide a request only after its verdict.

| Variant | Certificate events | Requests decided | Ordinary served | Exploits refused | Every decision monitored |
|---|---|---|---|---|---|
| [with renewal](systems/equifax-certificate/) | issues 1, 2, 3 and 4, each before the previous ran out | 20 of 20 | 10 | 10 | yes |
| [without renewal](systems/equifax-certificate-lapse/) | issue 1, then its expiry, recorded at the position where its validity ran out | 8; the 9th waits | 4 | 4 | yes |

What the example shows:
* **The cost of Z disappears.** With renewal as part of the system, the monitor never lapses and no
  request waits; the cost reported in E4 is gone.
* **A lapse is an event.** Without renewal, the expiry is an event of the record, at the exact position
  where the monitor stopped. In 2017 the lapse lasted 19 months unseen.
* **Both records replay.**

## What the results show

The pattern of X9 holds for the other two cases:
* the logic as it was has more than one gap, and the corrections close them;
* the information that distinguishes the cases existed in the system, but not where the decision was
  taken: the deployment of the router and the 97 e-mails; the inventory of Apache Struts and the
  expiry of the certificate.

In the terms of Theorem 2, each correction changes the specification of τ: what the decision reads,
and how a change of it is recorded.

## What the results do not show

* No market, exchange, network or attack is modelled. A count of child orders or requests is not a
  measure of losses or of data exposed.
* Z does not stop a stale server from running. It shows that a decision taken under a version the
  record does not make active is not admitted, and that it is visible.
* An exploit before any directive would be admitted by every arm, Z included: a criterion governs only
  what it knows.
* Z's availability in Part B is lower: nothing is admitted while the monitor is inactive. That is a
  design choice of the model, reported as its cost. The example above shows how a certificate kept as an
  abstraction of its own removes it.

## Run it

```bash
python experiments/governance-cases/run.py            # under a second
python experiments/governance-cases/run.py --check    # computes again and compares
python -m ztes run experiments/governance-cases/systems/knight
```

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design, the sources, one change before the first complete run, and the example added after the run (Change 2) |
| `run.py` | the arms in plain Python, the ZTES systems of Z, the measures and the predictions |
| `systems/` | the ZTES systems: [`knight`](systems/knight/) (K = 100), [`equifax`](systems/equifax/), and the example [`equifax-certificate`](systems/equifax-certificate/) with [`equifax-certificate-lapse`](systems/equifax-certificate-lapse/) |
| `results/results.json` | every result |
| `results/records.json.gz` | the records of Z |
