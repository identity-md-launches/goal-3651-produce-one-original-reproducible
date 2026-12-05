# KoalaBear5 WHIR proof-word parser

**IMPLEMENTED · LOCALLY VERIFIED · NOT YET EXTERNALLY VALIDATED.** This package formalizes the proof-word parser expressions in the pinned WHIR verifier, with an in-kernel production success witness. It is a local correctness contribution toward Challenge II-A / W3B.VerifierBytecodeRefinement, with global novelty **UNVERIFIED**.

The exported claim is exactly
`Fp5.fp5_production_parser : Fp5.ProductionParser ∧ Fp5.ProductionWitness`.
See [the public theorem](proof/Fp5Public.lean), [reproduction](docs/REPRODUCE.md), and [submission handoff](docs/HANDOFF.md).

For each invocation, for arbitrary setup, initial memory, calldata list `a` and natural cursors, the public contract assumes:

- `setup.q < 56`;
- `ptr ≤ endPtr ≤ a.length < 2^256`;
- `ptr + 1280 < 2^256` (no cursor wrap).

Under those premises, `parseBlock` on the 64-slot production coefficient layout succeeds iff `ptr+1280 ≤ endPtr` and all five big-endian four-byte limbs of every 20-byte slot are strictly below `p = 2130706433`. Success returns the cursor `ptr+1280`, all 64 words in input order, and stores each word at `0x5600+32*s` as 12 zero bytes followed by its 20 input bytes. The destination interval is `[0x5600,0x5e00)`. The witness proves success on 1280 physical zero bytes at `ptr=0,endPtr=1280`, with zero setup and memory. It witnesses parser success, without claiming a valid whole WHIR proof.

The 256-bit Yul load is shifted right by 96, so the trailing 12 bytes cannot affect its five limbs. Lane 0 occupies source offsets 16–19; lane 4 occupies 0–3. Physical slice bounds prevent implicit calldata zero-padding from counting as supplied proof bytes. The coefficient loop ignores `q`; its bound is retained from the common source contract. Deriving the premises from the ABI and callers remains open.

The fuller source theorem is
`Fp5.fp5_parser_with_witness : (Fp5.MaskContract ∧ Fp5.ReadContract ∧ Fp5.BlockContract) ∧ Fp5.ParserWitness`.
It covers the mask, scalar return flag/word/cursor, 1/16/64-word blocks, destination bytes, and leaf and production witnesses. All are compiled in the same artifact. The public export omits the mask and scalar contracts, the 16-word leaf and 1-word demo clauses, and the leaf witness: the fuller statement exceeds the canonical statement cap. Source coverage must not be represented as publicly exposed clauses.

The preserved baseline uses five 32-bit limbs and extension polynomial `X^5 + X^2 − 1`. Both production profiles have 64 final coefficients, 16-word leaves, three arity-16 folding rounds and PoW 22; MCA-128 queries are `[36,27,22]` and Johnson-128 queries `[56,45,37]`. M1-Demo has one final coefficient, PoW 16 and `[4,3,2]` queries; it is only a functional demonstration. This work changes no profile and supplies no new security estimate.

| Artifact of record | Value |
| --- | --- |
| [Version-2 artifact](submission/whir-fp5-proof-parser.json) SHA-256 | `8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109` |
| Artifact / source bytes | 29,263 / 28,438 |
| Canonical public statement bytes | 24,987 |
| Hard artifact / source / statement caps | 32,768 / 30,000 / 32,768 |
| Standard axiom closure | `propext`, `Classical.choice`, `Quot.sound` |

The 20,000-byte compactness aims were missed: the artifact exceeds that guidance by 9,263 bytes and the statement by 4,987. The fuller statement was reported as 35,697 bytes; it is not the exported statement. There are no `sorry`, `admit`, added axioms or native decision shortcuts in the proof.

The [independent review](review/INDEPENDENT-REVIEW.md) tested candidate revision `78cd79f2a87b4d1887c6cc9c8cc0b184946ed8ef` and the exact artifact digest above. It records baseline replay (11 vectors, 38,528 JS predicate comparisons, 1,864 Lean fixtures), public-proposition checks, independent byte regressions and four expected-failing mutation controls. The final candidate passed Lean 4.36.0 `--trust=0`, six local serialized-proof kernels and the pinned Policy v7 audit. These are local execution results, not ETHPQ acceptance. [Check commands and provenance](docs/REPRODUCE.md).

Read [prior work](docs/PRIOR-WORK.md) for the four-track comparison and nearest arithmetic (#7/#11), wire-layout (#32/#17) and sampler (#39/#40) contributions; read [the source map F01–F11](docs/SOURCE-REVIEW.md) with the final [review dispositions](review/INDEPENDENT-REVIEW.md). Earlier “pending” statements in component notes describe their own snapshots; the final independent review is now present. [NOTICE](NOTICE.md) and [source origins](baseline/data/ATTRIBUTION.md) preserve upstream and seed attribution.

The proof files are [lanes](proof/Fp5Lanes.lean), [loads](proof/Fp5Loads.lean), [scalar](proof/Fp5Scalar.lean), [blocks](proof/Fp5Blocks.lean), [certificate](proof/Fp5Certificate.lean), [witness](proof/Fp5Witness.lean), and [public projection](proof/Fp5Public.lean). Lean uses bundled Init, without Mathlib or external proof dependencies.

Remaining limitations: an expression-level transcription is not an EVM execution or bytecode-refinement proof. Setup supplies hashes, transcript and query values. Failure is modeled as `none`; revert payloads, discarded writes and other memory are unspecified. Whole-proof exact consumption, verifier equations, sampler/Fiat–Shamir semantics, PoW, full verifier soundness and gas remain outside the claim. Finite regression counts do not establish those properties or global novelty. Hosted preflight, trusted platform validation, registry review, signing and external submission are **NOT RUN**. The unsigned schema-3 record still needs submitter-owned attribution.
