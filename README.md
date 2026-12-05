# KoalaBear5 WHIR proof-word parser

**IMPLEMENTED · LOCALLY VERIFIED · NOT YET EXTERNALLY VALIDATED.** This package formalizes the proof-word parser expressions in the pinned WHIR verifier, with an in-kernel production success witness. It is a local correctness contribution toward Challenge II-A / W3B.VerifierBytecodeRefinement, with global novelty **UNVERIFIED**.

The exported claim is exactly
`Fp5.fp5_production_parser : Fp5.ProductionParser ∧ Fp5.ProductionWitness`.
The [corrected report and six-finding checklist](REPORT.md) records the package and the remaining intake work. See [the public theorem](proof/Fp5Public.lean), [reproduction](docs/REPRODUCE.md), and [submission handoff](docs/HANDOFF.md).

For each invocation, for arbitrary setup, initial memory, calldata list `a` and natural cursors, the public contract assumes:

- `setup.q < 56`;
- `ptr ≤ endPtr ≤ a.length < 2^256`;
- `ptr + 1280 < 2^256` (no cursor wrap).

Under those premises, `parseBlock` on the 64-slot production coefficient layout succeeds iff `ptr+1280 ≤ endPtr` and all five big-endian four-byte limbs of every 20-byte slot are strictly below `p = 2130706433`. Success returns the cursor `ptr+1280`, all 64 words in input order, and stores each word at `0x5600+32*s` as 12 zero bytes followed by its 20 input bytes. The 2,048-byte decoded coefficient array occupies `[0x5600,0x5e00)`. Preparation also writes 1,280 raw bytes and two 32-byte transcript words. The witness proves success on 1280 physical zero bytes at `ptr=0,endPtr=1280`, with zero setup and memory. It witnesses parser success, without claiming a valid whole WHIR proof.

The 256-bit Yul load is shifted right by 96, so the trailing 12 bytes cannot affect its five limbs. Lane 0 occupies source offsets 16–19; lane 4 occupies 0–3. Physical slice bounds prevent implicit calldata zero-padding from counting as supplied proof bytes. The coefficient loop ignores `q`; its bound is retained from the common source contract. Deriving the premises from the ABI and callers remains open.

The fuller source theorem is
`Fp5.fp5_parser_with_witness : (Fp5.MaskContract ∧ Fp5.ReadContract ∧ Fp5.BlockContract) ∧ Fp5.ParserWitness`.
It covers the mask, scalar return flag/word/cursor, 1/16/64-word blocks, destination bytes, and leaf and production witnesses. All are compiled in the same artifact. The public export omits the mask and scalar contracts, the 16-word leaf and 1-word demo clauses, and the leaf witness: the fuller statement exceeds the canonical statement cap. Source coverage must not be represented as publicly exposed clauses.

The preserved baseline uses five 32-bit limbs and extension polynomial `X^5 + X^2 − 1`. Both production profiles have 64 final coefficients, 16-word leaves, three arity-16 folding rounds and PoW 22; MCA-128 queries are `[36,27,22]` and Johnson-128 queries `[56,45,37]`. M1-Demo has one final coefficient, PoW 16 and `[4,3,2]` queries; it is only a functional demonstration. This work changes no profile and supplies no new security estimate.

| Artifact of record | Value |
| --- | --- |
| [Version-2 artifact](research/artifacts/whir-fp5-proof-parser.json) SHA-256 | `8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109` |
| Artifact / source bytes | 29,263 / 28,438 |
| Canonical public statement bytes | 24,987 |
| Hard artifact / source / statement caps | 32,768 / 30,000 / 32,768 |
| Standard axiom closure | `propext`, `Classical.choice`, `Quot.sound` |

The rendered statement exceeds the 20,000-byte guidance figure by 4,987. The artifact has 3,505 bytes of headroom and the source has 1,562. The fuller statement measured 35,697 bytes in the historical diagnostic. The unsigned [schema-3 record](research/submissions/whir-fp5-proof-parser.json) is 7,968 bytes against the 16,000-byte cap.

At accepted #58 and merged #63 the specification acquired a binding between initial calldata and the encoded logical call. The parser loop itself is identical at the old pin, the #63 merge and the refreshed main. The theorem supplies a coefficient-slice result under the physical bounds above. The ABI bridge and the remainder of the verifier still require proof. Merged #79 proves packed Horner arithmetic for canonical coefficients supplied in descending order. Its ordering and lane representation still need to be connected to these ascending stores. Merged #40 concerns exact sampler fibers. [Pinned comparisons and search scope](docs/PRIOR-WORK.md)

Rebuild with `python3 submission/package.py --check`. The worker-local baseline, six kernels, semantic audit, EVM loop tests and corruption controls are recorded in the [reproduction guide](docs/REPRODUCE.md) and [review](review/RELEASE.md). The preserved input is commit `40fc10b02c6f9e8d4b9b077301583187d91f6093`. Its Solidity verifier is MIT. Its Lean spec, JavaScript and vectors are distributed with Apache-2.0. [Attribution](baseline/data/ATTRIBUTION.md) · [Credits](NOTICE.md)

The contributor CLI is pinned by main’s wallet-intake.json to `e48e360c59536e557e36bd38bb22077cc2b20d60`. The Policy v7 verifier is pinned separately to `20d4440eff75def39d638b2137382fc80233df3e`. The submitter supplies the missing `attribution.wallet` and owns the final checks and any later external actions. No deployment parameters apply to this research package. [Submission handoff](docs/HANDOFF.md)

The proof files are [lanes](proof/Fp5Lanes.lean), [loads](proof/Fp5Loads.lean), [scalar](proof/Fp5Scalar.lean), [blocks](proof/Fp5Blocks.lean), [certificate](proof/Fp5Certificate.lean), [witness](proof/Fp5Witness.lean), and [public projection](proof/Fp5Public.lean). Lean uses bundled Init, without Mathlib or external proof dependencies.

Remaining limitations: an expression-level transcription is not an EVM execution or bytecode-refinement proof. Setup supplies hashes, transcript and query values. Failure is modeled as `none`; revert payloads, discarded writes and other memory are unspecified. Whole-proof exact consumption, verifier equations, sampler/Fiat–Shamir semantics, PoW, full verifier soundness and gas remain outside the claim. Finite regression counts do not establish those properties or global novelty. Hosted preflight, trusted platform validation, registry review, signing and external submission are **NOT RUN**. The unsigned schema-3 record still needs submitter-owned attribution.
