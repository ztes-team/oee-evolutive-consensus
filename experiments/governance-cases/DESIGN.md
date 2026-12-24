# X11: two more cases of §2.5 as models of the decision at the admission boundary: Knight Capital and Equifax

*Registered study X11. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Paper: §1.1 and §2.5, with its sources
[21] (the SEC order on Knight Capital) and [23] (the House report on Equifax); R1 and S1.3 of the
substrate; the composite criterion of §8.2. Method and limits as in [X9](../case-models/DESIGN.md).*

## 0. What this study is, and what it is not

The two case models are supplements to the paper in *Facta Universitatis, Series: Electronics and
Energetics*. They are not intended for, nor adapted to, any other domain of use.

§2.5 of the paper cites four cases. X9 models two of them, The DAO and the 737 MAX; this study models
the other two. For each, it models only the logic of the decision at the boundary where an action is
admitted: which inputs the deciding code read, which version of the code decided, and how a change of
that code reached it. Everything is taken from the sources in Section 6.

It is not a reconstruction of either event:
* there is no model of a market, an exchange, a network or an attacker's tools;
* the numbers of orders, requests and steps are parameters, not historical counts, except where a
  value is quoted from a source and marked so;
* the study makes no claim about what would have happened, and assesses no responsibility beyond
  what the cited reports state.

## 1. Question

The paper names one dimension for each case:
* for Knight Capital, a criterion evaluated locally, without the accumulated context of prior
  execution;
* for Equifax, a governance path that was not constitutive in the execution record.

As in X9, the study asks for each case:
1. Which gaps does the logic as it was have?
   * **G1, history:** the deciding code does not read what has already been executed.
   * **G2, governance:** a change of the deciding code is made outside the record, so which version
     decides is not known where the decision is taken.
   * **G3, the monitor's own state:** a check on which safety depends stops without that being in the
     record.
2. Does each corrective step that the sources name close one gap alone?
3. Does a criterion over the record, with every change of it a governed event, make the decisions
   of the corrected logic, with the reason for each in the record?

## 2. Part A: Knight Capital, 1 August 2012

**What the sources describe** (Section 6, K1–K3):
* SMARS, an automated router, received parent orders and sent child orders to the market.
* An old function, Power Peg, counted the shares executed against a parent through a cumulative
  quantity function, and stopped routing when the parent was filled. In 2005 that function was moved
  to an earlier point in the code, and Power Peg was not retested.
* In 2012 new code (RLP) replaced Power Peg, and the flag that had activated Power Peg was reused for
  RLP. A technician did not copy the new code to one of the eight servers, and nobody checked.
* Orders with the reused flag reached the eighth server, which ran Power Peg. Power Peg could no longer
  recognise when a parent was filled. For 212 parent orders it sent millions of child orders: about
  4 million executions in 154 stocks within roughly 45 minutes.
* Before the market opened, an internal system had sent 97 automated e-mails that referenced the
  router and identified an error.

**The model.**
* Eight servers. P = 8 parent orders of 1,000 shares, one routed to each server.
* A child order executes 100 shares, so a parent needs 10 children.
* A server whose code cannot see the fills stops only at a bound of the model, K = 100 children.
* These numbers are parameters.

| Arm | Logic |
|---|---|
| **O** as it was | servers 1–7 run version 2 (RLP), which counts the fills; server 8 runs version 1 (Power Peg with the cumulative function moved), which does not |
| **D** deployment verified | the deployment is checked on every server: all eight run version 2 |
| **H** the history alone | server 8 still runs version 1, but with the cumulative function where Power Peg reads it |
| **Z** ZTES | each deployment is a governed event in the record. The child orders that the servers of O emit are candidates, and a child is admitted only when (i) its server runs the version that the record makes active and (ii) the fills of its parent, read from the record, are below its quantity. Otherwise the candidate is refused with its cause |

## 3. Part B: Equifax, 2017

**What the sources describe** (Section 6, E1–E4):
* On 7 March 2017 a critical vulnerability of Apache Struts was disclosed. On 9 March the team for
  threats and vulnerabilities e-mailed the alert to more than 400 people, instructing anyone running
  Apache Struts to update it.
* The employee who knew that ACIS, an internet-facing dispute portal, used Apache Struts was not on
  the distribution list. ACIS was not patched.
* A scan for vulnerable versions found none. It ran on the root directory, not on the subdirectory
  where ACIS kept Apache Struts.
* The device that monitored the traffic of ACIS had been inactive for 19 months, because its
  security certificate had expired. When the certificate was updated on 29 July 2017, suspicious
  traffic was noticed at once. The intrusion lasted 76 days, with about 9,000 unauthorized queries,
  and the data of about 148 million people were exposed.

**The model.**
* Five systems run Apache Struts: ACIS and four others.
* The directive to patch reaches the owners on a distribution list. The owners of the four others are
  on it; the owner of ACIS is not.
* A scan reads root directories. ACIS keeps Apache Struts in a subdirectory.
* The certificate of the monitor expires before the directive.
* After the directive, ACIS receives R = 20 requests in turn: 10 ordinary and 10 that exploit the
  vulnerability.
* The certificate is renewed at the end.
* These numbers are parameters.

| Arm | Logic |
|---|---|
| **O** as it was | the directive by e-mail and the scan as described; the monitor inactive until the renewal |
| **P** patching tracked | the directive is done only when every system in the inventory that runs Apache Struts confirms the patch; ACIS is in the inventory |
| **M** the monitor kept | the certificate is renewed before it expires |
| **F** both | P and M |
| **Z** ZTES | the patch is a governed event that carries version 2 of the criterion that admits requests on every system (R1); the monitor's verdict is a τ-specialisation, and its certificate is a recorded state: while it has expired, requests wait (Not Yet) |

## 4. Predictions

**Part A** (P = 8, K = 100):

| Arm | Children admitted | Shares over the quantity of all parents | Parent 8 |
|---|---|---|---|
| O | 170 | 9,000 | 100 children, 10,000 shares |
| D | 80 | 0 | filled |
| H | 80 | 0 | filled |
| Z | 70 | 0 | not filled: its 100 candidates are refused with the cause "server 8 runs version 1, the active version is 2" |

* **K1:** O overfills parent 8 by 9,000 shares, and only parent 8.
* **K2:** each of the two corrective steps (D, H) alone prevents the overfill.
* **K3:** Z admits no child of server 8. Each of its candidates is in the record with its cause, and
  `replay.verify(C) == []`. The 70 children of servers 1–7 fill their parents exactly.
* **K4 (sweep):** for K ∈ {20, 50, 100, 200}, the overfill of O is (K − 10) × 100 shares; D, H and Z
  never overfill.

The predicted answer to question 1: G1 and G2. The fills were not read by the code that decided, and
which code decided was settled outside any record. Either corrective step alone suffices here,
because in this model the stale code is the only one that ignores the fills.

**Part B** (R = 20: 10 ordinary, 10 exploits):

| Arm | Exploits admitted | Exploits seen by the monitor | Requests admitted unmonitored | Ordinary requests admitted |
|---|---|---|---|---|
| O | 10 | 0 | 20 | 10 |
| P | 0 | 0 | 10 | 10 |
| M | 10 | 10 | 0 | 10 |
| F | 0 | 0 | 0 | 10 |
| Z | 0 | 0 | 0 | 10, after the renewal |

* **E1:** in O the directive reaches four of the five systems, the scan reports none vulnerable, and
  every exploit is admitted unseen.
* **E2:** P closes the exploits but not the blindness; M closes the blindness but not the exploits;
  only F closes both.
* **E3:** in Z every request waits while the certificate has expired. After the renewal the ordinary
  requests are admitted and the exploits refused, under version 2 of the criterion, carried by the
  governed event of the patch. `replay.verify(C) == []`.
* **E4:** Z pays for the visibility with availability: while the monitor is inactive, nothing is
  admitted on ACIS. This is reported as a cost, not hidden.

The predicted answer to question 1: G2 and G3. The paper names G2.

## 5. Scope

* No model of trading, markets, networks or attack tools. A count of child orders or requests is not
  a measure of losses or of data exposed.
* Z judges the candidates that the stale server of Knight Capital emits. It does not claim that a
  substrate would have stopped the server from running. It shows that a decision under a version that
  the record does not make active is not admitted, and that it is visible.
* In Part B, the requests come after the directive, as in the sources. An exploit that comes before
  any directive is admitted by every arm, Z included: a criterion governs what it knows.
* The values quoted from the sources are used as stated there; the rest are parameters.

## 6. Sources

**Knight Capital.**
* K1. U.S. Securities and Exchange Commission. In the Matter of Knight Capital Americas LLC. Release
  No. 34-70694, 16 October 2013. Reference [21] of the paper.
* K2. U.S. Securities and Exchange Commission. Press release 2013-222, 16 October 2013 (the moved
  function, the deployment, the 97 e-mails).
* K3. The figures of the order as summarised in secondary sources (212 parent orders, about 4 million
  executions in 154 stocks, about 45 minutes), checked against K1 when the study is written up.

**Equifax.**
* E1. U.S. House of Representatives, Committee on Oversight and Government Reform. The Equifax Data
  Breach. Majority Staff Report, December 2018. Reference [23] of the paper.
* E2. U.S. Senate, Permanent Subcommittee on Investigations. How Equifax Neglected Cybersecurity and
  Suffered a Devastating Data Breach. Staff report, March 2019 (the distribution list, the scan).
* E3. U.S. Government Accountability Office. Data Protection: Actions Taken by Equifax and Federal
  Agencies in Response to the 2017 Breach. GAO-18-559, August 2018 (76 days, about 9,000 queries).
* E4. Reporting of the committee's account of the scan (the root directory, not the subdirectory).

## Changes

**Change 1** (24 December 2026, during implementation, before the first complete run). In Part A the
cause of a hold is recorded as fields: the cause ("stale version"), the server, the version that its
child names, and the active version. The language of ZTES bodies has no conversion of numbers to text,
so the sentence "server 8 runs version 1, the active version is 2" cannot be written by a body. K3 is
checked on these fields. The first attempt to run the system of Part A was refused by validation for
this reason, before any admission; no prediction changes.

**Change 2** (24 December 2026, after the run, at the suggestion of the authors). An example is added:
the monitor's certificate as an abstraction of its own. It has no predictions, and it changes no
verdict of K1–K4 or E1–E3.
* **Validity in positions.** A certificate is valid for 8 monitored requests: a count of positions in
  the record, not time (§10).
* **A criterion of its own.** The abstraction `certificate` records the first issue and, where renewal
  is provided for, a renewal whenever at most 2 requests of validity remain; without renewal it records
  the expiry.
* **Every decision is monitored.** `monitor` records a verdict on every request under the certificate
  in force, and a request is decided only after its verdict.

