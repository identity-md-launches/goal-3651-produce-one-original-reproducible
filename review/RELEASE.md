# Release review

**IMPLEMENTED · LOCALLY VERIFIED · NOT YET EXTERNALLY VALIDATED**

The worker replayed the original 47-blob goal checkout at `40fc10b02c6f9e8d4b9b077301583187d91f6093` before changing the package. The original proof and draft reproduced at their recorded lengths and hashes. The proof, all seven Lean modules and all five upstream baseline blobs remain byte-identical. The delivery moves the JSON files to their actual intake paths. The corrected record hash is `f76857e7116c52610c45b5b467591082bb96e748b627d4192ff0a342658711ea`. [Manifest](replay-inputs.sha256) · [Corrected record](../research/submissions/whir-fp5-proof-parser.json)

## Independence and file scopes

- The original goal’s separate reviewer authored the literal expected Lean type, byte-level regressions, Yul inventory and four theorem mutations. This run also executed that **unmodified** review driver on the original 40fc10b checkout, with its 8851f712 comparison revision available. It exited 0. [Original independent driver](https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible/blob/40fc10b02c6f9e8d4b9b077301583187d91f6093/review/recheck.py) · [Original independent replay receipt](https://api.imd.fun/artifacts/e71450cf3a0b8214a385d63b46258a5551ec8cf40645fe827205895decb17250)
- Package work covers `submission/package.py`, the two JSON paths and the measurement fields in `audit/check.py`. The current review builds only from hash-pinned inputs in a separate temporary tree. It independently pins both output digests, directly checks the serialized conjunction and imports the same compiled module used for export. Corruptions affect only that copy. [Release driver](recheck.py)
- The separate Solidity test executes the coefficient-loop excerpt and a byte-oriented oracle. The search/comparison program reads the advertised upstream Git objects. Neither supplies proof terms to the candidate. [Foundry test](../test/Fp5ProductionParser.t.sol) · [Comparison](upstream.py)
- One worker prepared this correction and ran the review programs. The prior independent review, independent kernel implementations and fresh replays are the available independent evidence. A new contributor review of the corrected metadata is **NOT RUN**.

## Replay observations

| Check | Exit | Observation |
| --- | ---: | --- |
| Seed modules and witness | 0 | Lean 4.36.0 release, trust 0, with the three standard axioms |
| `baseline/replay.py` | 0 | 11 vectors consumed exactly, 17,984 leaf slots, 641 coefficient slots, 609 scalar slots, 38,528 JS comparisons and 1,864 Lean fixtures |
| Package regeneration and file check | 0 | Matches both destination files, seven source hashes and absent wallet |
| Pinned protocol `verify_open.py --syntax-only` | 0 | Bundle envelope syntax-pass, verified=false and production_verified=false |
| Lean and local auditor | 0 | Compiled the named candidate, printed its axiom closure, serialized the declaration, checked all six kernels, constructed the Init baseline and audited semantic closure |
| Independent proposition and byte regressions | 0 | Serialized public conjunction and 1,280-byte witness. Dirty initial memory, suffix changes, nonzero cursor, short input and all 2,592 destination bytes over 1/16/64 slots per suffix case |
| Four Lean mutations | 1 each, expected | Prime increment, raw-sign test removal, strict scalar end, strict block end. Diagnostics must identify the expected failed proof in each mutated module |
| Three package mutations | 1 each, expected | Appended newline to artifact, draft and public source separately. The driver checked the failure diagnostic and restored each input |
| Foundry build, seeded tests, format check | 0 each | Four tests passed including 256 fuzz cases. Exact physical zero witness, ordered nonzero limbs, short bounds, last-slot invalid limb and an arbitrary five-limb word |
| Source equivalence and overlap | 0 | 838-byte coefficient block identical across three revisions. Snapshot at 20:46:07 UTC, 90 refs, 155 unique blobs |

The rendered statement’s UTF-8 digest and the protocol’s semantic statement hash are distinct. SHA-256 of the 24,987 rendered bytes is `e56dacc5d6b86feb3ccafda490a027a5f1f06dc2aa2116e502a3314ed0d3808e`. The semantic identity hash is `49abc0864dfba53ff42fc174f4ca40b8205478b1e19ae33e6745ce003948bae5`. All six local kernels consumed the same 8,623,357-byte export with digest `95a29086dfcd375bd2c68703bfd20297330c632e16bb261d44cd1deb25df9425`. The reachable axioms are `Classical.choice`, `Quot.sound` and `propext`. [Commands, revisions and hashes](local-checks.json)

## Repairs made during replay

Initial checks reproduced the original JSON bytes but stopped at missing Lean (exit 1). Provisioning the hash-checked release enabled the full rerun. Foundry’s default compiler fetch could not write its shared cache (exit 1). The subsequent local compile caught two 20-byte hex literals interpreted as addresses (exit 1). The harness now uses the verifier’s original 256-bit constant spellings and a pinned compiler executable. The revised draft initially failed its immutable-link check because trailing punctuation became part of the URL (exit 1). Parenthesizing the source locator fixed it. Review also found the old bundle-guidance flag in the audit JSON. The checker now evaluates guidance on the measured rendered bytes and reports the native-evidence estimate separately.

All six judge corrections are documented in the report. The 20,000-byte statement recommendation remains missed. Final wallet attribution, official production-image and hosted verification, escaped native evidence size and ledger/merit acceptance remain pending. No external submission action ran. [Checklist](../REPORT.md) · [Operator handoff](../docs/HANDOFF.md)
