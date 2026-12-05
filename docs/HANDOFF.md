# Submission handoff — unsigned, not submitted

**IMPLEMENTED:** source, witness, public projection, deterministic package and draft record.
**LOCALLY VERIFIED:** Lean `--trust=0`, six local serialized kernels, pinned Policy v7, baseline replay and independent challenge of the final candidate.
**NOT YET EXTERNALLY VALIDATED:** trusted hosted checks, registry review and research acceptance. External validation, signing and submission are **NOT RUN**. This document describes a handoff only; it authorizes no external operation.

The exact selected theorem is
`Fp5.fp5_production_parser : Fp5.ProductionParser ∧ Fp5.ProductionWitness`.
The final artifact SHA-256 is
`8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109` (29,263 bytes).
The reviewed goal candidate revision is `78cd79f2a87b4d1887c6cc9c8cc0b184946ed8ef`; review landed at `0738561f42cbb492e6c95795ebbf2592397a97ba`. See [README](../README.md), [reproduction/evidence](REPRODUCE.md), [prior work](PRIOR-WORK.md), [source map](SOURCE-REVIEW.md) and [independent review](../review/INDEPENDENT-REVIEW.md).

An eventual authorized submitter should prepare **one commit against upstream `MuncleUscles/pq-evm-blueprints`' research branch**, containing these two mapped files:

| Goal repository input | Upstream research destination |
| --- | --- |
| `submission/whir-fp5-proof-parser.json` | `research/artifacts/whir-fp5-proof-parser.json` |
| `submission/whir-fp5-proof-parser.draft.json` | `research/submissions/whir-fp5-proof-parser.json` |

The artifact is a self-contained version-2 bundle with empty explicit imports/dependencies and bundled Init. Preserve its bytes. The second file is an unsigned schema-3 `lemma` record whose evidence already names the destination artifact. Its current 6,600-byte draft has SHA-256 `1dd4e2b1bafba34462ce6e70b96f6bcb58d55e00390e73945dfd461137bb4901`. Completing attribution changes the record digest, not the artifact digest.

Missing submitter-owned input is `attribution.wallet`, matching the eventual authorized signer. No address or signature has been supplied or fabricated. Preserve the existing contribution credits, provenance, limitations and UNVERIFIED novelty qualification. The draft intentionally omits the wallet; it is not a final intake-valid signed claim. The upstream registry format and policy must be checked again when preparing the eventual commit.

Before submitting, the authorized operator's remaining sequence is:

1. Re-run `python3 submission/package.py --check` and `python3 review/recheck.py` in the goal checkout. Confirm candidate inputs still match the reviewed revision and artifact digest. Any proof/envelope edit requires new measurements and independent review.
2. Copy the two files to the mapped research paths in a fresh upstream research checkout, complete submitter-owned attribution, and validate the final schema-3 record with the trusted current registry tooling. Check the record's theorem/claim, problem/kind, evidence path, dependency list, provenance and signer/wallet equality. Check destination artifact bytes against the exact SHA-256 and length above. Check source length 28,438 and canonical public statement length 24,987; do not substitute seed measurements or the fuller source theorem.
3. Run the trusted installed platform **`pnp check --lean`**, using its current documented arguments for the actual upstream checkout and candidate. A local wrapper or repository-provided verdict cannot stand in for the trusted platform. This exact future invocation and its exit are **NOT RUN**, as the final attributed upstream record does not exist here.
4. On the eventual PR's actual head commit, obtain hosted preflight and six-kernel/policy results for those exact bytes. Record the head SHA and result. Rebase or edits invalidate evidence tied to an older head and require preflight again. Local kernel success does not establish hosted acceptance.
5. Obtain registry review of scope, novelty, attribution, compactness and acceptance of the narrowed public claim. Only after the final record/head checks should the authorized submitter complete any required signing and intake. External PR creation, signed claims and wallet transactions are outside this task and were **NOT RUN**.

Unresolved findings affecting submission remain explicit. F05 is repaired for the public 64-word production parser by an in-kernel physical-byte success witness; it does not witness whole-verifier acceptance. F06 compactness is unresolved: artifact 29,263 and statement 24,987 exceed the 20,000-byte aims, though they fit hard caps (artifact 32,768, source 30,000, statement 32,768). The full source theorem's reported statement is 35,697 bytes and cannot replace the selected export under that cap. F07 awaits signer-owned wallet attribution and intake validation. F02/F04/F08/F10 leave caller bounds, shared-model transcription, EVM refinement, exact whole-proof consumption and full security outside the result. Hosted acceptance of this narrower claim is open. Global novelty remains UNVERIFIED after the bounded public-head search.

No external acceptance, proof credit or registry identifier is claimed. The independently checked artifact and unsigned draft are the handoff deliverables; the remaining hosted checks and submitter-owned steps must be recorded when actually performed.
