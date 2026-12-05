# Reproduce the checked parser package

| Goal input | Bytes | SHA-256 | Upstream research destination |
| --- | ---: | --- | --- |
| `submission/whir-fp5-proof-parser.json` | 29,263 | `8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109` | `research/artifacts/whir-fp5-proof-parser.json` |
| `submission/whir-fp5-proof-parser.draft.json` | 7,053 | `fea2580feb6c1c5f6da8b035e35ae47f90bbe945b3f3787eb9a240377d041564` | `research/submissions/whir-fp5-proof-parser.json` |

The portable draft and revised packager landed at `e2b8d2ed8dd72027013faa6ec99e1f2bc6beb3ce`. Run `python3 submission/package.py --check` from that checkout's root to reproduce both JSON files in the table.

The [immutable reproduction checkout named in the draft](https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible/tree/2a527f6142e620b41a97f4df84b64868c1518728) contains the historical packager and independent review driver and report. At this pin, `python3 submission/package.py --check` reproduces the same proof artifact and the historical 6,600-byte draft with SHA-256 `1dd4e2b1bafba34462ce6e70b96f6bcb58d55e00390e73945dfd461137bb4901`. The independent review tested proof revision `78cd79f2a87b4d1887c6cc9c8cc0b184946ed8ef`. Its driver and report landed at `0738561f42cbb492e6c95795ebbf2592397a97ba`, with byte-identical candidate inputs.

The historical `python3 review/recheck.py` compares candidate inputs against the earlier reviewed revision, including both JSON files and `submission/package.py`. Use the historical checkout for that command. The changed draft and packager require a separate replay of the portable revision.

The baseline is `MuncleUscles/pq-evm-blueprints@228432a314d98b8da7e27be35ec46505bfd7c094` (tree `dc4096814d7dc817a638277e4fc005b0ebd3406d`). The MIT-licensed Solidity, specification, JS and vectors are checked in under `baseline/data/`, with original paths and license in [ATTRIBUTION](../baseline/data/ATTRIBUTION.md) and hashes in [SHA256SUMS](../baseline/data/SHA256SUMS). The Solidity digest is `7f16f6a2ab3fdbfc4f44374a4a2c29a448acf37f0794e94bf5567c4dbd255e98`.

Policy v7 code is pinned to `MuncleUscles/pnp.fun@20d4440eff75def39d638b2137382fc80233df3e`; the Apache-2.0 license is retained in `audit/vendor/pnp/LICENSE`. The driver verifies vendored bytes before importing them. Published track policy SHA-256: `8349556fd9f8a5d61b48bf9bd1ed0604230ecf10564ccca318a6d2383c311d0a`. These pins reproduce a local policy snapshot, not future hosted policy changes.

The five original proof modules and wrapper ancestry come from the [seed](https://api.imd.fun/artifacts/b1243543c5c1f845cfeabe3b2b795756e4e8cee9319fc31fd61ee9413d507f72), whose bytes were SHA-256 checked before its archive metadata was read for this guide. It credits Codex for the transcription/proof and the baseline contributors and prior authors for upstream work; see [NOTICE](../NOTICE.md). Verify any IMD artifact against its URL's SHA-256 suffix before using its source or result fields.

Lean is `leanprover/lean4:v4.36.0`, commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`, with bundled Init only. The exact Linux release archive is:

```text
https://github.com/leanprover/lean4/releases/download/v4.36.0/lean-4.36.0-linux.tar.zst
607649028 bytes
SHA-256 2b7ab1ed8b92d2e6abfaf41344823b510064dbc9c0260cac73eb496ab2dea6eb
```

Those are the original release archive's measurements in the verified seed. The pre-extracted fetch has different storage metadata; its `.imd-bytes` is not the release archive length. The archive was not fetched or rebuilt for this handoff. In this task use the supplied `.imd/fetch/lean/lean-4.36.0-linux` in place. For a fresh external checkout, obtain that release archive separately, check its size and digest before extraction with `tar --no-same-owner --zstd -xf`, and supply its full `bin` directory. No Mathlib download, Lake dependency resolution or Lean rebuild is needed.

Set up the release and run these commands from the root of the immutable checkout named in the draft. For the landed portable revision, use the same release setup and run its packager command above. Python 3.12+ supports the review driver's tar extraction API; Node.js was checked at 22.22.1. The release bin directory must also provide the six kernel executables. Supply the Linux procfs executable links required by Lean startup.

```sh
export PYTHONDONTWRITEBYTECODE=1
export LEAN_BIN="$(realpath .imd/fetch/lean/lean-4.36.0-linux/bin)"
# For a standalone release replace the preceding path with its bin directory.
export PATH="$LEAN_BIN:$PATH"
export LD_LIBRARY_PATH="$LEAN_BIN/../lib/lean:$LEAN_BIN/../lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
(cd baseline/data && sha256sum -c SHA256SUMS)
python3 tools/proof.py
python3 tools/proof.py Fp5Witness
python3 baseline/replay.py
python3 submission/package.py --check
python3 audit/check.py submission/whir-fp5-proof-parser.json
python3 audit/check.py --original
python3 audit/check.py audit/fixtures/selected.json
python3 review/recheck.py
```

The packager regenerates both committed JSON files in memory and compares their bytes; it then audits the actual candidate. `tools/proof.py` alone builds only the seed modules (plus witness when requested), not the selected public export. The package audit compiles the full bundled source and selected declaration with `--trust=0`, prints the axiom closure, serializes it, runs six kernels and audits the canonical statement. All driver-generated files are disposable build outputs. The review driver checks tracked inputs against the reviewed revision and archives them into a temporary directory under `review/`. Run it in a reproduction checkout with that directory writable.

To repeat the six kernel commands individually after a successful candidate audit:

```sh
FP5_AUDIT=build/policy-v7/8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109
timeout 90s leanchecker --silent --from-export "$FP5_AUDIT/proof.ndjson"
timeout 90s leanchecker-paranoid --silent --from-export "$FP5_AUDIT/proof.ndjson"
timeout 90s lean4lean --import "$FP5_AUDIT/proof.ndjson"
timeout 90s nanoda_bin "$FP5_AUDIT/nanoda.json"
timeout 90s con-leche --jobs=2 "$FP5_AUDIT/proof.ndjson"
timeout 90s con-ron --jobs=2 "$FP5_AUDIT/proof.ndjson"
```

The semantic audit is part of `audit/check.py`, not a consequence of the kernel commands alone. Exact argument arrays, exits, generated exports and audit data are recorded under the digest-specific build directory in `report-<artifact SHA-256>.json` and companion files (see [driver](../audit/check.py)).

The table records earlier component runs and the [independent review](../review/INDEPENDENT-REVIEW.md). The independently repeated commands used inputs pinned to `78cd79f2a87b4d1887c6cc9c8cc0b184946ed8ef`. The portable-record target subsequently passed `python3 submission/package.py --check` on the pair landed at `e2b8d2ed8dd72027013faa6ec99e1f2bc6beb3ce`, using the revised packager and 7,053-byte draft.

| Command | Exit | Artifact-specific evidence |
| --- | --- | --- |
| `python3 tools/proof.py` | 0 | Five byte-pinned modules, Lean 4.36.0 `--trust=0`, three standard axioms. |
| `python3 tools/proof.py Fp5Witness` | 0 | Source theorem and physical zero-byte witnesses at 16/64 slots. |
| `python3 baseline/replay.py` | 0 | 11 vectors consumed exactly; 17,984 leaf, 641 coefficient and 609 scalar slots; 38,528 Node comparisons; 1,864 Lean fixtures. Independently repeated on the reviewed candidate inputs. |
| `python3 submission/package.py --check` | 0 | Exact artifact 29,263 bytes, source 28,438 bytes, historical 6,600-byte draft regenerated, and Policy v7 passed. Independently repeated on the reviewed inputs. |
| `python3 audit/check.py submission/whir-fp5-proof-parser.json` | 0 | Called by package check; public statement 24,987 bytes, standard axiom closure, all six local kernel exits 0. |
| `python3 audit/check.py --original` | 0 | Seed artifact 24,643 bytes, SHA-256 `02ad74942b452302a941b8147d8f86f8ec9bfe2dd41b0082f6ea4418a599fe8d`; statement 31,863 bytes. This is not the final candidate. |
| `python3 audit/check.py audit/fixtures/selected.json` | 0 | Selected-theorem control, empty axiom closure, six kernel exits 0. |
| `python3 review/recheck.py` | 0 | Independent tracked-input replay, 32,768 boundary words, public type/witness check, byte regressions and four mutation controls. |

Independent generated `ReviewCheck.lean` (`lean --trust=0`) and `ReviewRegression.lean` (`lean --trust=0 --run`) each exited 0. Regressions compared all 2,592 destination bytes across 1/16/64-slot layouts for each successful suffix variant, with dirty memory and nonzero cursor, and checked short/late-invalid rejection and scalar return triples. Four mutation compilations exited 1 as intended: prime change at `Fp5Lanes.lean:125:4`, raw-sign removal at `Fp5Lanes.lean:101:12`, strict scalar guard at `Fp5Scalar.lean:31:68`, strict block guard at `Fp5Blocks.lean:183:14`. See the independent review for exact generated commands and repaired harness-development failures.

Final canonical statement SHA-256 is `49abc0864dfba53ff42fc174f4ca40b8205478b1e19ae33e6745ce003948bae5`; serialized proof is 8,623,357 bytes, SHA-256 `95a29086dfcd375bd2c68703bfd20297330c632e16bb261d44cd1deb25df9425`. These numbers belong to the final candidate, not the larger source-only theorem or seed export. The reported 35,697-byte fuller statement was not freshly rendered by the independent review; **NOT RUN** here as well.

Upstream evidence has limits: `node --test tests/leanpcs.test.mjs` exited 1 because that suite is absent at the baseline pin. `node baselines/evm-leanpcs-verifier/src/soundness.mjs` exited 0 but has zero parser assertions. Foundry tests and EVM execution/refinement were **NOT RUN**. Do not count these as passing parser tests.

This documentation handoff measured both landed JSON files, checked the documented paths and ran the documentation acceptance check. Lean/kernel replay was **NOT RUN** by this target. The historical review and portable-record package check supply local evidence, with the independent portable replay still outstanding.

The artifact and public statement remain above the 20,000-byte compactness guidance. The submitter's `attribution.wallet` is outstanding. The trusted platform format and check commands, hosted PR-head preflight and six-kernel validation, production-image validation, final attributed intake, signing and submission are **NOT RUN**. The pinned open-agent checker takes the submission record as its first positional argument after `check`. The full future command sequence is in the [submission handoff](HANDOFF.md).
