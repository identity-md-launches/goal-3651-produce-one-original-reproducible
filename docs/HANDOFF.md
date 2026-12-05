# Submission handoff — unsigned, not submitted

**IMPLEMENTED:** source, witness, public projection, deterministic package and draft record.
**LOCALLY VERIFIED:** the unchanged proof artifact passed Lean `--trust=0`, six local serialized kernels and pinned Policy v7 in the earlier independent review. This handoff checked the landed JSON bytes and path mapping.
**NOT YET EXTERNALLY VALIDATED:** trusted hosted checks, registry review and research acceptance. Hosted checks, final attributed intake, signing and submission are **NOT RUN**.

The exact selected theorem is
`Fp5.fp5_production_parser : Fp5.ProductionParser ∧ Fp5.ProductionWitness`.
The final artifact SHA-256 is
`8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109` (29,263 bytes).
The independent review tested proof revision `78cd79f2a87b4d1887c6cc9c8cc0b184946ed8ef`. Its driver and report landed at `0738561f42cbb492e6c95795ebbf2592397a97ba` and are present alongside the historical packager in the [immutable reproduction checkout named in the draft](https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible/tree/2a527f6142e620b41a97f4df84b64868c1518728). The revised packager and portable draft landed together at `e2b8d2ed8dd72027013faa6ec99e1f2bc6beb3ce`. The independent review in that checkout still records the historical inputs. [Reproduction and evidence](REPRODUCE.md) · [Prior work](PRIOR-WORK.md) · [Source map](SOURCE-REVIEW.md) · [Independent review](../review/INDEPENDENT-REVIEW.md)

An eventual authorized submitter should prepare **one commit against upstream `MuncleUscles/pq-evm-blueprints`' research branch**, containing these two mapped files:

| Goal repository input | Upstream research destination |
| --- | --- |
| `submission/whir-fp5-proof-parser.json` | `research/artifacts/whir-fp5-proof-parser.json` |
| `submission/whir-fp5-proof-parser.draft.json` | `research/submissions/whir-fp5-proof-parser.json` |

The artifact is a self-contained version-2 bundle with empty explicit imports/dependencies and bundled Init. Preserve its bytes. The second file is an unsigned schema-3 `lemma` record whose evidence already names the destination artifact. The landed draft is 7,053 bytes with SHA-256 `fea2580feb6c1c5f6da8b035e35ae47f90bbe945b3f3787eb9a240377d041564`. Measure the final record again after completing attribution and formatting. The mapped proof artifact must still match its pinned digest and length.

Missing submitter-owned input is `attribution.wallet`, matching the eventual authorized signer. No address or signature has been supplied or fabricated. Preserve the existing contribution credits, provenance, limitations and UNVERIFIED novelty qualification. The draft omits the wallet pending final attributed intake. The upstream registry format and policy must be checked again when preparing the eventual commit.

Before submitting, the authorized operator should follow these steps.

1. Run `python3 submission/package.py --check` at the landed portable revision to reproduce the revised draft and proof artifact. For the historical independent replay, run `python3 review/recheck.py` at the immutable checkout named in the draft. The historical driver compares all tracked candidate inputs, including the packager and draft, with the reviewed revision. The batch's independent replay of the portable revision is outstanding. Any proof or envelope edit requires new measurements and independent review.
2. Copy the two JSON files to the mapped paths in a fresh upstream research checkout. Supply `attribution.wallet` from the eventual authorized signer and confirm the record's theorem, problem, kind, evidence path, dependencies and provenance.
3. From the upstream checkout root, use the trusted platform CLI. The pinned open-agent checker reads the submission record as its first positional argument after `check`. After the two format commands, verify the artifact still matches the SHA-256 and length above before running either check. Confirm the final record's bytes and digest before signing. These commands are **NOT RUN** for the final attributed record. [Pinned open-agent implementation](https://github.com/MuncleUscles/pnp.fun/blob/20d4440eff75def39d638b2137382fc80233df3e/scripts/open-agent.mjs)

   ```sh
   pnp format research/artifacts/whir-fp5-proof-parser.json
   pnp format research/submissions/whir-fp5-proof-parser.json
   pnp check research/submissions/whir-fp5-proof-parser.json
   pnp check research/submissions/whir-fp5-proof-parser.json --lean
   ```

4. Obtain hosted preflight and six-kernel/policy results for the eventual PR head and record its SHA and results. Repeat preflight after rebasing or editing the head. Check the source length of 28,438 bytes and canonical public statement length of 24,987 bytes against the exact artifact. Hosted PR-head checks and production-image validation are **NOT RUN**.
5. Obtain registry review of scope, novelty, attribution, compactness and acceptance of the narrowed public claim. Complete any required signing and intake with the authorized signer after the exact record and head checks. Final attributed intake, external PR creation, signing and wallet transactions are **NOT RUN**.

Unresolved findings affecting submission remain explicit. F05 is repaired for the public 64-word production parser by an in-kernel physical-byte success witness; it does not witness whole-verifier acceptance. F06 compactness remains unresolved. The 29,263-byte artifact, 28,438-byte source and 24,987-byte public statement exceed the 20,000-byte guidance and fit the respective hard caps of 32,768, 30,000 and 32,768 bytes. The full source theorem's reported statement is 35,697 bytes and cannot replace the selected export under that cap. F07 awaits signer-owned wallet attribution and intake validation. F02/F04/F08/F10 leave caller bounds, shared-model transcription, EVM refinement, exact whole-proof consumption and full security outside the result. Hosted acceptance of this narrower claim is open. Global novelty remains UNVERIFIED after the bounded public-head search.
