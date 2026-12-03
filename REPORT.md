# Dynamic contribution attribution: method and design

## 1. Recorded evidence and replay

The input is a synthetic event log, not verified evidence of authorship. Each immutable DAG node records parents, an actor label and ordered set/delete operations on named units. Replay uses a topological queue, accepts out-of-order input and validates the entire supplied graph, including disconnected components. Duplicate IDs/parents, missing parents, cycles, malformed operations, non-JSON values and deletion of absent units raise ValueError. Historical snapshots and caller data remain unchanged.

At a merge, units are unioned across parent snapshots. Identical inherited records coalesce. Different write origins require explicit set/delete resolution, even when the displayed values match, because actor provenance would otherwise be ambiguous. A deletion leaves an internal tombstone; merging a deleted and retained unit therefore requires resolution instead of silently reviving content. A unit never present on one branch is neutral. This conservative policy can require resolution even when a three-way merge could infer a change relative to a common ancestor. It deliberately avoids an arbitrary parent-order winner. Each set, including a same-value set, records the current actor as last setter. This is a documented baseline weakness, not evidence of new creativity. Deletes of unresolved conflicts are permitted; repeated deletion of an already absent unit is invalid. Unknown event metadata is ignored; operation fields are strict.

## 2. Estimator and changing contributions

For selected version v, let S(v) be surviving units. An actor's score is their last-set unit count divided by |S(v)|. Nonempty work sums to 1; empty work returns {}; actors without surviving units are omitted. Unit weights are equal and arbitrary, as required by this fixture. Shared inheritance is counted once. AI is an actor label in the evidence, not a statement of legal personhood.

| Version | A | AI | B | C | Interpretation |
| --- | ---: | ---: | ---: | ---: | --- |
| v1 | 1 | 0 | 0 | 0 | Initial lyrics |
| v2a | 0.5 | 0.5 | 0 | 0 | AI melody joins |
| v2b | 0 | 0 | 1 | 0 | B replaces lyrics on a separate branch |
| v3 | 0 | 1/3 | 0 | 2/3 | C resolves lyrics and adds arrangement |
| v4 | 0 | 0 | 0 | 1 | B deletes melody; only C's units survive |

These are recorded survival shares, not causal contribution estimates or legal ownership. B's useful deletion earns zero; A may have inspired C despite receiving zero. AI melody could improve or worsen the work, and the log cannot decide which. A harmful unit receives positive survival credit until removed. A no-op overwrite can capture credit. There is no justified numeric uncertainty interval from these data; missing drafts, unrecorded discussion, disputed actor identity and subjective unit boundaries remain explicit uncertainties.

Causal attribution needs a specified outcome (e.g., blinded quality ratings), an intervention and a policy for repairing dependencies when an actor is removed. Removing melody may change how arrangement is produced, so simply deleting final units is not a valid counterfactual. Interactions make actor values nonadditive. Even a well-defined Shapley estimate would depend on feasible coalitions, quality measurements and repair assumptions. No causal estimator is claimed here. Ownership/licensing needs separate rights and consent evidence; a score alone establishes neither.

## 3. Validation and cost

Implemented checks cover the supplied fixture's behaviors plus score values, order invariance, parent-order invariance, shared ancestry, mutation isolation, conflicts, same-value provenance ambiguity, tombstones, replacement, empty work, malformed graphs and a chain beyond normal recursion depth. These verify replay semantics, not artistic validity.

Proposed experiment: generate at least 100 small DAGs with scripted additions, destructive edits and dependency interactions. A separate reference replay defines the expected snapshots; injected actor-specific utility effects and pairwise interactions define a synthetic causal target. Compare this survival estimator with an equal-share baseline over all actors in the selected ancestry. Evaluate replay exactness, share MAE against the chosen target, rank agreement and sensitivity to splitting a unit or same-value overwrites. Synthetic utility is a constructed target, not real authorship ground truth. Separately collect blinded independent quality ratings for original and dependency-repaired ablations, randomize presentation, and report agreement and bootstrap intervals. Human ratings need consent and a predefined rubric. Negative marginal quality effects must be retained, not clipped. This study is proposed, not executed.

With V versions, E parent edges, K operations and at most U units/tombstones per snapshot, structural traversal is O(V+E); state copying/merging is O(EU+K), ignoring content byte costs. Storage is O(VU+V+E+K) including the defensive input copy, plus content bytes. Public results sort U units, adding O(U log U). Each API call replays the log; caching/persistent maps are future optimizations. This is appropriate for the small assessment, not a claim of production scalability.

## 4. NFT representation (design only)

An NFT should identify one immutable asset/version manifest and its content hash, not assert copyright ownership. The manifest should link parent hashes, unit provenance, attribution-method version, evidence references, license text/version, consent scope, actor attestations, applicable AI tool terms and dispute status. A signature proves control of a key, not truth, originality or authority. Keep private identities and consent documents in access-controlled off-chain storage; expose only minimal commitments and authorized pointers.

A changed creative version gets a new manifest and linked version identifier; token transfer does not imply consent to new uses or transfer of IP rights. Corrections append a signed superseding attribution record linked to the old one, preserving audit history. Disputes flag the record and pause new licensing/payouts for contested shares pending a defined human resolution process. Never put personal documents on an immutable chain; even hashes can leak information. Broken links, unavailable evidence and invalid consent remain possible.

## 5. Smart-contract workflow (design only)

Use the contribution record as an input to negotiation, not an automatic rights allocation. Relevant rights holders approve a version-specific license and a separate split schedule in integer basis points summing to 10,000. Record the manifest hash, evidence commitment, consent/terms version, authorized payout addresses and signatures. An AI label is not automatically a payee. Identity verification and authority checks remain off-chain. A contract can check signatures and arithmetic but cannot determine that every necessary rights holder has consented.

Proposed states: draft -> consented -> active; active -> disputed/paused -> resolved or cancelled. Licensing receipts bind the exact version and terms. Incoming revenue is escrowed during an agreed challenge window; undisputed amounts become pull-based withdrawals, using vetted contract/security patterns. New creative versions require fresh approval, with no silent migration of licenses. Corrections create a new signed schedule; disputed allocations stay escrowed under a predefined resolver and appeal policy. Changes apply prospectively unless the parties authorize adjustment; withdrawn funds cannot reliably be clawed back, so any compensation requires agreement or external enforcement. Preserve existing license obligations and consent-withdrawal rules specified in the agreement.

Evidence, licenses and decisions stay off-chain with durable backups and controlled access; the contract stores commitments and decision references. Commitments detect changed bytes, not whether evidence is true. Lost keys, fraudulent signatures, privacy, gas costs, security bugs, oracle/governance errors and off-chain sales limit enforceability. No token, wallet, contract deployment or paid API was used.
