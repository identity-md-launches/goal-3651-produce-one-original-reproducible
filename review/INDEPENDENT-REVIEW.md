# Historical independent review of the KoalaBear5 WHIR proof-word parser

This is evidence about the earlier goal revisions named below. The [original driver and report](https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible/tree/40fc10b02c6f9e8d4b9b077301583187d91f6093/review) remain available. The [corrected release review](RELEASE.md) identifies the current bytes, checks and submission status.

**IMPLEMENTED:** independent tracked-input rebuild, proposition check, byte regressions and mutation controls in [recheck.py](recheck.py). **LOCALLY VERIFIED:** see the exact-byte evidence below. **NOT YET EXTERNALLY VALIDATED:** hosted ETHPQ Policy v7, signed intake and research acceptance.

- Tested goal revision `78cd79f2a87b4d1887c6cc9c8cc0b184946ed8ef`. Candidate SHA-256 `8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109`. [Candidate](../research/artifacts/whir-fp5-proof-parser.json) · [Draft](https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible/blob/40fc10b02c6f9e8d4b9b077301583187d91f6093/submission/whir-fp5-proof-parser.draft.json)
- Baseline `MuncleUscles/pq-evm-blueprints@228432a314d98b8da7e27be35ec46505bfd7c094`. The tracked contract hashes to `7f16f6a2ab3fdbfc4f44374a4a2c29a448acf37f0794e94bf5567c4dbd255e98`. [Pinned Yul](../baseline/data/LeanPcs8288Verifier.sol)
- Lean 4.36.0 at `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9` with bundled Init. Policy v7 implementation pinned to `pnp.fun@20d4440eff75def39d638b2137382fc80233df3e`. [Local audit driver](../audit/check.py)

## Export and source coverage

The serialized theorem declaration is `And ProductionParser ProductionWitness` under the candidate digest namespace. The independent Lean check imports the freshly compiled module used for that export. A separately written expected type must elaborate using the exact selected theorem as its proof term. This expands the two public definitions into the universal parser contract and a concrete `parseBlock … |>.isSome = true` witness. The witness applies the 64-coefficient layout to 1,280 physical zero bytes, initial cursor 0, end cursor 1,280, five zero setup fields and zero initial memory. In the source proof, `zero_block_witness` proves that the full input is in bounds and every 20-byte slot is canonical, then applies `parseBlock_pass`. The public witness uses the success branch at a deployed coefficient count. The source also proves a 320-byte, 16-slot leaf success witness, scalar contracts, the mask theorem and the demo layout contract. Those results remain in the compiled bundle source. [Public theorem](../proof/Fp5Public.lean#L11) · [Source witness](../proof/Fp5Witness.lean#L48) · [Source certificate](../proof/Fp5Certificate.lean#L5)

For the production clause, the model assumes `q < 56`, `ptr ≤ endPtr ≤ a.length < 2^256` and `ptr+1280 < 2^256`. It accepts iff `ptr+1280 ≤ endPtr` and all five big-endian four-byte limbs in each of 64 slots are below 2130706433. Lane 0 occupies offsets 16–19 of each slot. Lane 4 occupies offsets 0–3. The Yul right shift by 96 discards the trailing 12 bytes of the 32-byte load. Success returns an ordinary cursor advanced by 1,280 and the 64 big-endian words in input order, with each word physically written as 12 zero bytes and then 20 source bytes at `0x5600 + 32*s`. The decoded array occupies `[0x5600,0x5e00)`. Preparation also writes the raw coefficients and two transcript words. The leaf counterpart writes `[0x240,0x440)`. Its final load begins at `0x22c`, so its ignored suffix can include already-written output bytes. [Load and lane proof](../proof/Fp5Loads.lean#L53) · [Block model](../proof/Fp5Blocks.lean#L36) · [Coefficient Yul](../baseline/data/LeanPcs8288Verifier.sol#L649) · [Leaf Yul](../baseline/data/LeanPcs8288Verifier.sol#L700)

## Findings and dispositions

I fetched each historical report with curl and verified its SHA-256 against the URL suffix before reading its JSON findings. The reports describe the seed bundle. The findings below use the final candidate bytes and fresh local executions. [Earlier rebuild](https://api.imd.fun/artifacts/46a74293b1cff18ab715a0ce6808c267d408630e1984c65178cba58a5ae72527) · [Earlier source review](https://api.imd.fun/artifacts/99676913f941a897846bda67c5f923d6cb57e15f1c00be7281d24b73a5f6b913)

| Earlier finding | Disposition for the final candidate |
| --- | --- |
| R1 | Reproduced from the tracked inputs. The final public theorem, digest and serialized export supersede the seed measurements. |
| R2 | Scope limitation retained. `prepare` takes hash, query index and transcript values as setup inputs. The expressions were checked against Yul source. EVM runtime and W3B refinement remain follow-up work. [Model](../proof/Fp5Blocks.lean#L29) |
| R3 | Local Policy v7 and the six serialized-kernel checks ran against the final digest. Hosted preflight and ledger intake remain open. [Audit driver](../audit/check.py#L270) |
| F01 | Confirmed. Yul tests strict greater-than after word addition. Scalar short returns `(0,next,0)`, noncanonical input returns `(loaded,next,0)`, and success returns `(loaded,next,1)`. The model retains modular addition. For example `ptr=2^256−20` wraps to `next=0` and lies outside the scalar contract. [Yul](../baseline/data/LeanPcs8288Verifier.sol#L314) · [Lean](../proof/Fp5Scalar.lean#L19) |
| F02 | Contextual premises retained. Physical slice bounds prevent implicit zero-padding from counting as proof bytes. The coefficient path ignores `q`. Profiles and the leaf loop justify the 56 bound in context, with ABI and caller arithmetic still to be proved. [ABI and profiles](../baseline/data/LeanPcs8288Verifier.sol#L509) · [Public premises](../proof/Fp5Public.lean#L11) |
| F03 | Draft order repaired. The bound precedes preparation. Each mask check precedes its own store. Cursor advancement follows all stores. A late invalid limb can follow earlier stores before Yul reverts. The model reports `none` and the theorem leaves revert codes and discarded memory unspecified. Scalar uses `leave` and a caller-tested flag. [Yul](../baseline/data/LeanPcs8288Verifier.sol#L649) · [Draft](https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible/blob/40fc10b02c6f9e8d4b9b077301583187d91f6093/submission/whir-fp5-proof-parser.draft.json#L7) |
| F04 | Shared-reference limitation retained. Byte expectations in the regression use literal destination addresses, a byte fold for words and a zero-prefix byte list. They do not reuse `prepare`, `storeWord` or `referenceBlock`. The contract only claims destination bytes on success. [Reference model](../proof/Fp5Blocks.lean#L168) |
| F05 | Closed for the selected public production claim. The successful production coefficient witness is in the selected theorem's right conjunct. The leaf witness is source coverage. Whether the hosted track accepts the narrowed claim is open. [Public witness](../proof/Fp5Public.lean#L23) |
| F06 | Final artifact 29,263 bytes, source 28,438 bytes and canonical statement 24,987 bytes. The statement has 7,781 bytes of headroom under the 32,768-byte cap and exceeds the 20,000-byte guidance by 4,987 bytes. The artifact has 3,505 bytes of headroom under its 32,768-byte cap. Compactness and hosted intake remain open. [Package limits](../submission/package.py) |
| F07 | Schema-3 package check passed. The unsigned draft includes contributions and formal evidence metadata. An authorized signer and matching wallet attribution remain needed for final intake. [Draft](https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible/blob/40fc10b02c6f9e8d4b9b077301583187d91f6093/submission/whir-fp5-proof-parser.draft.json) |
| F08 | Scope limitation retained. Final exact consumption, proof equations, transcript and sampler semantics, PoW, soundness, gas and bytecode refinement are outside the public clause. [Final verifier checks](../baseline/data/LeanPcs8288Verifier.sol#L806) |
| F09 | Parameters preserved. The Yul profiles select finalVars 0/6/6, yielding 1/64/64 coefficients, with 16-word leaves. Production query schedules remain [36,27,22] and [56,45,37]. The demo uses [4,3,2]. No new security estimate. [Profiles](../baseline/data/LeanPcs8288Verifier.sol#L509) |
| F10 | Eight call sites at Yul lines 580, 600, 602, 604, 641, 767, 769 and 771 check the actual returned flag before proceeding. The leaf and coefficient loops use their inline checks. This is a source inventory. A reachability proof remains open. [First scalar caller](../baseline/data/LeanPcs8288Verifier.sol#L580) |
| F11 | Fresh baseline replay plus independent checks on the exact exported module. The controls use scratch copies, leaving candidate sources unchanged. See the command results below. |

The nearest comparisons are canonical-input packed arithmetic (#7), the sign/bias arithmetic note (#11), wire layout and exact proof length (#32/#17) and sampler fibers (#39/#40). The contribution checks proof-word rejection and resulting memory for the production coefficient block. Global novelty remains **UNVERIFIED**. [Prior-work comparison](../docs/PRIOR-WORK.md)

## Reproduction and evidence

Run `python3 review/recheck.py` from the repository root. The checker compares the working inputs against the reviewed revision and archives HEAD's tracked inputs into a new temporary directory under `review/`. All build and mutation files are disposable. It uses the prebuilt Lean release and its libraries from `.imd/fetch/lean`, supports the existing `LEAN_BIN` release-bin override and requires Python and Node for the replay. It prints commands and exit codes. It uses neither historical report's verdict as a check input.

The following commands run from the temporary tracked snapshot. Paths beginning with `build/` are relative to that snapshot. `<audit-build>` denotes `build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109`.

| Command | Exit | Evidence |
| --- | --- | --- |
| `git diff --exit-code 78cd79f2a87b4d1887c6cc9c8cc0b184946ed8ef -- audit baseline proof submission tools lean-toolchain` | 0 | Candidate inputs byte-identical to the review revision. |
| `git archive 78cd79f2a87b4d1887c6cc9c8cc0b184946ed8ef audit baseline proof submission tools lean-toolchain` | 0 | Fresh build inputs came from Git objects. |
| `python3 baseline/replay.py` | 0 | Five pinned file digests. Rebuilt all five seed modules with `--trust=0`. Replayed 11 exact-layout vectors with 17,984 leaf slots, 641 coefficient slots and 609 scalar slots. Passed 38,528 Node predicate comparisons and 1,864 Lean fixtures. |
| `python3 submission/package.py --check` | 0 | Regenerated the artifact and draft byte-for-byte and ran Policy v7 on the final candidate. |
| `lean --trust=0 <audit-build>/ReviewCheck.lean` | 0 | Literal public theorem and witness match. Only `propext`, `Classical.choice`, `Quot.sound`. |
| `lean --trust=0 --run <audit-build>/ReviewRegression.lean` | 0 | With a nonzero starting cursor and dirty memory, checked exact-end success, physical and logical one-byte-short failure, and rejection of invalid limbs in the last slot with a nonzero suffix. Compared all 2,592 physical destination bytes and ordered words across 1/16/64-slot layouts for each successful suffix variant. Scalar checks covered all three return triples and lane order. |
| `lean --trust=0 build/review-mutations/prime/Fp5Lanes.lean` | 1 expected | Raising the prime by one breaks `mask_iff` at 125:4. A limb exactly equal to the original prime would pass the altered bound. |
| `lean --trust=0 build/review-mutations/raw-sign/Fp5Lanes.lean` | 1 expected | Dropping the raw sign check breaks `mask_iff` at 101:12. The independent Yul arithmetic confirmed that a high limb `0xff000001` with four zero limbs clears the biased sign mask while its raw sign remains set. |
| `lean --trust=0 build/review-mutations/scalar-exact/Fp5Scalar.lean` | 1 expected | Changing the scalar guard from `>` to `>=` breaks `readFp5_spec` at 31:68. The valid scalar regression requires success at equality. |
| `lean --trust=0 build/review-mutations/block-exact/Fp5Blocks.lean` | 1 expected | Changing the block guard likewise breaks `parseBlock_spec` at 183:14. The valid block regression requires success at equality. |

The Python source checker also compared the Yul mask arithmetic with independent four-byte-limb bounds over the Cartesian product of eight boundary values per lane, totaling 32,768 packed words. Those finite checks complement the universal proof. The canonical statement hash reported by the pinned renderer is `49abc0864dfba53ff42fc174f4ca40b8205478b1e19ae33e6745ce003948bae5`. The raw proof export is 8,623,357 bytes with SHA-256 `95a29086dfcd375bd2c68703bfd20297330c632e16bb261d44cd1deb25df9425`.

Review tooling repairs during development recorded three harness issues. An initial end-to-end run exited 1 at the scalar flag inventory because the matcher expected the literal name `good` at all call sites. The matcher now captures and checks each caller's actual flag variable. A quick standalone fixture run exited 1 at `ReviewRegression.lean:12:5` because the generated Lean used reserved word `prefix` as a local name. Renaming it to `header` repaired the fixture. A full development run passed the package and Lean proposition check, then exited 1 at the reviewer’s axiom parser because Lean wrapped the comma-separated list across lines. The parser now trims whitespace from each name.

For the fresh `submission/package.py --check` invocation, the audit command `python3 audit/check.py submission/whir-fp5-proof-parser.json` exited 0. Its six commands below each exited 0 on the same export. The check also logged exit 0 for Lean version, candidate compilation, axiom reporting, serialization, baseline export and the semantic audit. The replay took 102.95 s and the packaging and audit command took 165.67 s.

```text
timeout 90s leanchecker --silent --from-export <audit-build>/proof.ndjson
timeout 90s leanchecker-paranoid --silent --from-export <audit-build>/proof.ndjson
timeout 90s lean4lean --import <audit-build>/proof.ndjson
timeout 90s nanoda_bin <audit-build>/nanoda.json
timeout 90s con-leche --jobs=2 <audit-build>/proof.ndjson
timeout 90s con-ron --jobs=2 <audit-build>/proof.ndjson
```

**NOT RUN:** hosted exact-head ETHPQ checks, production-image validation, ledger registration, signed submission, EVM execution/refinement, gas or security benchmarking, fresh all-track novelty search, and canonical rendering of the larger source-only theorem. Local six-kernel acceptance is evidence for the exact serialized proof, with platform acceptance still outstanding. The handoff is the digest-pinned candidate and its unsigned draft. An authorized submitter can run hosted exact-head validation on those bytes and complete the signed intake.

## Release handoff replay

Independent replay by Codex for the IdentityMD `fp5-release-check/independent-replay` target.

**IMPLEMENTED.** The review driver is bound to landed goal revision `8851f712aee51378ae37f411314f9255f33ece14`. It still checks working inputs against both HEAD and the reviewed pin and builds only from the tracked archive. The archive now includes the handoff and prior-work document required by the revised packager. The isolated build uses a temporary directory outside the repository.

The batch board returned HTTP 200 and identified that revision as trunk, with both the portable-record and handoff targets landed. `git diff --name-status 2a527f6142e620b41a97f4df84b64868c1518728 HEAD` exited 0 and listed four modifications.

- `docs/HANDOFF.md` and `docs/REPRODUCE.md` record the portable and historical reproduction routes, destinations, sizes and digests, and the future platform command sequence.
- `submission/package.py` adds the immutable locators, checks the draft's locator fields and unsigned attribution, and checks the original proof digest before regeneration, on regeneration and after the audit. The proof construction and proof check invocations are unchanged.
- `submission/whir-fp5-proof-parser.draft.json` changes exactly `evidence.reproduce` and `provenance.discovery_basis`. An independent Python JSON comparison exited 0 after checking that both values changed and every remaining field was equal. The historical draft measured 6,600 bytes with SHA-256 `1dd4e2b1bafba34462ce6e70b96f6bcb58d55e00390e73945dfd461137bb4901`.

`git diff --name-status 78cd79f2a87b4d1887c6cc9c8cc0b184946ed8ef HEAD -- audit baseline proof submission tools lean-toolchain` exited 0 and listed only the packager and draft. The recursive Git tree comparison also confirmed identical entries for the proof artifact, baseline, Lean modules, audit, proof tool and toolchain pin. The initial full diff exited 128 when Git attempted to fetch missing historical blobs into the read-only partial clone. With a writable scratch object directory and the checkout's objects as alternates, the same diff exited 0. No working input needed replacement.

The new reproduction text points to the goal tree at `2a527f6142e620b41a97f4df84b64868c1518728`, instructs the reader to run `python3 submission/package.py --check` from its root, and identifies the proof digest and the historical draft reproduced there. The discovery text points to `docs/PRIOR-WORK.md` at the same revision. The pinned tree and raw prior-work URL returned HTTP 200. Downloads of the pinned packager and prior-work document via `curl -fsSL` each exited 0 and matched their corresponding `git show` blobs via `cmp` (exit 0). I also inspected the pinned open-agent source. Its `check` branch reads the record from `rest[0]` and the proof from the record's `evidence.artifact_path`. [Batch board](https://api.imd.fun/goals/b92e6c39-ea5a-4240-87fe-6e299ec0bc44/board?batch=fp5-release-check) · [Pinned goal tree](https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible/tree/2a527f6142e620b41a97f4df84b64868c1518728) · [Pinned prior work](https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible/blob/2a527f6142e620b41a97f4df84b64868c1518728/docs/PRIOR-WORK.md) · [Historical protocol helper](https://github.com/MuncleUscles/pnp.fun/blob/20d4440eff75def39d638b2137382fc80233df3e/scripts/open-agent.mjs)

| Tracked input | Upstream research destination | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `submission/whir-fp5-proof-parser.json` | `research/artifacts/whir-fp5-proof-parser.json` | 29,263 | `8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109` |
| `submission/whir-fp5-proof-parser.draft.json` | `research/submissions/whir-fp5-proof-parser.json` | 7,053 | `fea2580feb6c1c5f6da8b035e35ae47f90bbe945b3f3787eb9a240377d041564` |

The archive's byte counts, digests and both mappings match the updated handoff. The draft's evidence path matches the upstream artifact destination.

A scratch-only `python3 -` test called `check_handoff` directly. It exited 0 after the original inputs passed and both a draft edit and an altered upstream submission destination raised their expected errors.

**LOCALLY VERIFIED.** `python3 review/recheck.py` exited **0**. It used the provided Lean 4.36.0 release at `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9` with bundled Init. In the commands below, `<audit-build>` means `build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109`.

| Command | Exit | Observed result |
| --- | --- | --- |
| `git diff --exit-code 8851f712aee51378ae37f411314f9255f33ece14 -- audit baseline proof submission tools lean-toolchain docs/HANDOFF.md docs/PRIOR-WORK.md` | 0 | HEAD and the review pin coincided. All scoped working inputs matched. |
| `git archive 8851f712aee51378ae37f411314f9255f33ece14 audit baseline proof submission tools lean-toolchain docs/HANDOFF.md docs/PRIOR-WORK.md` | 0 | Built from tracked inputs. Yul source and all 32,768 boundary masks passed. |
| `python3 baseline/replay.py` | 0 | 63.13 s. Five pinned digests and five Lean modules checked, 11 vectors consumed exactly, 17,984 leaf slots, 641 coefficient slots and 609 scalar slots. All 38,528 JavaScript comparisons and 1,864 Lean fixtures passed. |
| `python3 submission/package.py --check` | 0 | 66.80 s. Both landed JSON files regenerated byte-for-byte. Delegated `python3 audit/check.py submission/whir-fp5-proof-parser.json` succeeded with Policy v7 and all six serialized kernels. |
| `lean --trust=0 <audit-build>/ReviewCheck.lean` | 0 | Literal public proposition and physical success witness elaborated against the exact candidate. Axiom closure was `propext`, `Classical.choice`, `Quot.sound`. |
| `lean --trust=0 --run <audit-build>/ReviewRegression.lean` | 0 | Scalar return and lane order, 1/16/64-slot exact end and short cases, nonzero suffix, late bad prime and raw sign, ordered words and 2,592 destination bytes per successful suffix variant. |
| `lean --trust=0 build/review-mutations/prime/Fp5Lanes.lean` | 1 expected | Raising the prime failed at 125:4. |
| `lean --trust=0 build/review-mutations/raw-sign/Fp5Lanes.lean` | 1 expected | Dropping the raw sign check failed at 101:12. |
| `lean --trust=0 build/review-mutations/scalar-exact/Fp5Scalar.lean` | 1 expected | Changing the scalar guard to `>=` failed at 31:68. |
| `lean --trust=0 build/review-mutations/block-exact/Fp5Blocks.lean` | 1 expected | Changing the block guard to `>=` failed at 183:14 and 184:2. |

The serialized theorem remained the conjunction of `ProductionParser` and `ProductionWitness`. The rendered statement was 24,987 bytes and Policy v7 reported semantic statement_hash `49abc0864dfba53ff42fc174f4ca40b8205478b1e19ae33e6745ce003948bae5`. The serialized proof was 8,623,357 bytes with SHA-256 `95a29086dfcd375bd2c68703bfd20297330c632e16bb261d44cd1deb25df9425`, matching the earlier review.

The audit reported the following commands and exits from the tracked snapshot.

```text
lean --version -> exit 0
lean --root=build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109 --trust=0 -DmaxHeartbeats=2000000 -o build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109/Candidate.olean build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109/Candidate.lean -> exit 0
lean --trust=0 build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109/AxiomCheck.lean -> exit 0
leanexport Candidate -- B_8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109.Fp5.fp5_production_parser Nat.add Nat.sub Nat.mul Nat.pow Nat.gcd Nat.div Nat.mod Nat.beq Nat.ble Nat.land Nat.lor Nat.xor Nat.shiftLeft Nat.shiftRight String.ofList Char.ofNat List eagerReduce Nat String String.mk Char optParam autoParam semiOutParam outParam Quot Quot.mk Quot.lift Quot.ind Classical.choice Quot.sound propext -> exit 0
timeout 90s leanchecker --silent --from-export build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109/proof.ndjson -> exit 0
timeout 90s leanchecker-paranoid --silent --from-export build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109/proof.ndjson -> exit 0
timeout 90s lean4lean --import build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109/proof.ndjson -> exit 0
timeout 90s nanoda_bin build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109/nanoda.json -> exit 0
timeout 90s con-leche --jobs=2 build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109/proof.ndjson -> exit 0
timeout 90s con-ron --jobs=2 build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109/proof.ndjson -> exit 0
lean --run audit/vendor/pnp/lean/full_lean/ExportBaseline.lean build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109/baseline-plan.json -> exit 0
audit_driver.run policy_version=7 -> exit 0
```

**Findings.** No unexplained release input changes or failed required checks. The handoff's statement that the portable replay is outstanding describes its state before this review. F06 compactness and F07 signer-owned attribution remain open. The theorem remains scoped to the parser model and its stated premises. Global novelty remains unverified.

**NOT YET EXTERNALLY VALIDATED.** Trusted platform format and check commands for the final attributed record, hosted exact-head ETHPQ preflight and six-kernel validation, production-image validation, registry acceptance, signing and submission are **NOT RUN**. This release replay also did not rerun the historical checkout's packager, EVM execution or refinement, or an all-track novelty search. [Submission handoff](../docs/HANDOFF.md)
