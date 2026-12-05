# ETHPQ contribution report · WHIR production coefficient parsing

**IMPLEMENTED · LOCALLY VERIFIED · NOT YET EXTERNALLY VALIDATED**

The final-coefficient loop reads 1,280 physical proof bytes and decodes them into a 2,048-byte array. For the production layout, the selected Lean theorem gives necessary and sufficient conditions for the modeled parser to succeed and specifies the successful array contents, word order and next cursor. The submission consists of one version-2 proof and one unsigned schema-3 record. [Proof](research/artifacts/whir-fp5-proof-parser.json) · [Record](research/submissions/whir-fp5-proof-parser.json)

## Public statement and limits

`Fp5.fp5_production_parser : Fp5.ProductionParser ∧ Fp5.ProductionWitness` quantifies over initial memory, setup, a byte list and natural cursors. Assume `setup.q < 56`, `ptr ≤ endPtr ≤ a.length < 2^256` and `ptr + 1280 < 2^256`. Success requires and follows from `ptr + 1280 ≤ endPtr` and five big-endian four-byte limbs below 2,130,706,433 in each of the 64 input slots. The returned cursor is `ptr + 1280`. Each array element at `0x5600 + 32*s` is 12 zero bytes followed by the 20 bytes of slot `s`. A kernel-checked witness uses 1,280 physical zero bytes at the exact end. [Public theorem](proof/Fp5Public.lean)

The production path’s successful writes are disjoint in these four regions. Only the decoded array has a public output-byte formula. Hash values and transcript updates are parameters in the model. The public witness establishes parser success. Whole-call acceptance, calldata ABI refinement, gas, cryptographic soundness and security estimates remain open.

| Destination | Bytes | Successful production operation |
| --- | ---: | --- |
| `0x5e00` | 32 | Store previous transcript |
| `0x5e20` | 1,280 | Copy raw coefficients |
| `0x860` | 32 | Store updated transcript |
| `0x5600` | 2,048 | Store 64 decoded words |
| Total distinct destinations in this block | 3,392 | |

## Final judge checklist

The original review recorded two medium and four low findings. The source job was `b92e6c39-ea5a-4240-87fe-6e299ec0bc44` and its judge submission was `e3a82378201e7465a353be7ca0ddb112be3884f86f330b25872ff373a7ccf40b`. [Judge evidence](https://api.imd.fun/jobs/b92e6c39-ea5a-4240-87fe-6e299ec0bc44/submissions)

| Finding | Disposition and evidence |
| --- | --- |
| Contributor CLI pin · medium | **Resolved.** Main wallet-intake.json selects `e48e360c59536e557e36bd38bb22077cc2b20d60` for format, check and preflight. open.json pins `20d4440eff75def39d638b2137382fc80233df3e` for verification. [Handoff](docs/HANDOFF.md) |
| Calldata-bound W3B repair · medium | **Resolved.** Accepted #58 explains the inconsistent original state/input relation. Merged #63 adds `encodeCall`, `specVerify` and the initial-calldata equality. The 838-byte production coefficient block and mask constants match at the original pin, #63 and refreshed main. Integration still requires proving the ABI slice, runtime execution and full acceptance predicate. [Source comparison](docs/PRIOR-WORK.md) |
| Memory footprint · low | **Resolved.** 2,048 bytes describes the decoded coefficient array. The raw copy and two transcript stores account for another 1,344 distinct bytes on success. [Pinned Yul](baseline/data/LeanPcs8288Verifier.sol#L649) |
| Sampler #40 · low | **Resolved.** Merged at 16:57:45 UTC on December 5 and credited as a formal result. It proves exact sampler fibers. The parser covers rejection and decoding of physical proof words. [PR #40](https://github.com/MuncleUscles/pq-evm-blueprints/pull/40) |
| Compactness · low | **Resolved interpretation.** The rendered statement is 24,987 bytes, 4,987 above the 20,000 guidance figure. Artifact, source, record and statement each fit their own hard limit. Compactness remains a submitter/registry consideration. [Measurements](docs/REPRODUCE.md) |
| License attribution · low | **Resolved.** LeanPcs8288Verifier.sol carries MIT SPDX. WhirVerifierSpec.lean, koalabear5.mjs and vectors.json carry the pinned repository’s Apache-2.0 license. The vendored Policy v7 files retain their Apache license. [Per-file credits](baseline/data/ATTRIBUTION.md) · [Notice](NOTICE.md) |

## Measurements and overlap

| Object | Measured bytes | Hard cap | Headroom |
| --- | ---: | ---: | ---: |
| Proof JSON | 29,263 | 32,768 | 3,505 |
| Lean source | 28,438 | 30,000 | 1,562 |
| Unsigned record | 7,968 | 16,000 | 8,032 |
| Rendered public statement | 24,987 | 32,768 | 7,781 |

Upstream recommends keeping the rendered statement below 20,000 bytes to leave space for an escaped ledger record below 44,000. Applying its preflight estimate locally gives 57,250 bytes (artifact + rendered statement + 3,000). The combined native evidence cap is 65,536 bytes. The actual size depends on escaping, context and verifier metadata for the final submission. The local estimate supplies no hosted verdict. [Storage rules](https://github.com/MuncleUscles/pq-evm-blueprints/blob/27e6df079f747f1521d971f82e863c3e1505c9b5/AGENTS.md) · [Estimator](https://github.com/MuncleUscles/pnp.fun/blob/e48e360c59536e557e36bd38bb22077cc2b20d60/github/open-preflight.mjs#L281)

Refreshed main `9c20dbed771fe8d9e5be9d6df8f0515a1dbc0141`, research `27e6df079f747f1521d971f82e863c3e1505c9b5` and 88 advertised PR heads. Merged #79 proves packed Horner evaluation for a canonical seed followed by nine rows of seven canonical coefficients. The parser’s increasing-address output can supply coefficient bounds. A proof relating lane extraction and the descending evaluation walk is still needed. The bundle declares zero dependencies. **Global novelty UNVERIFIED.** [Search scope and comparisons](docs/PRIOR-WORK.md)

## Release decision

The artifact reproduces the supplied digest `8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109`. Local evidence includes baseline vectors, success and failure controls, Lean elaboration, six serialized kernels, Policy v7, and a Foundry coefficient-loop regression. The imported independent review and current exact-byte replay are distinguished in the release review. [Review](review/RELEASE.md) · [Reproduction](docs/REPRODUCE.md)

The authorized submitter supplies the missing `attribution.wallet` and reviews the compactness and novelty qualifications. Production-image verification, hosted preflight, signed intake and registry acceptance are **NOT RUN**. No deployment parameters apply. [Two-file handoff and submission commands](docs/HANDOFF.md)
