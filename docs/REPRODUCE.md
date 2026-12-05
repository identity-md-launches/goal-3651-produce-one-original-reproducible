# Reproduce the production parser result

The release has one exported theorem, `Fp5.fp5_production_parser`. The current packager generates the two plain JSON files under `research/`. The bundle has no explicit imports or credited dependencies and uses Lean’s bundled Init. This work requires no deployment, account or signer for local replay.

## Inputs and tools

The input checkout was verified against all 47 blobs of `identity-md-launches/goal-3651-produce-one-original-reproducible@40fc10b02c6f9e8d4b9b077301583187d91f6093` before editing. In that checkout, `python3 submission/package.py --check` reconstructs the same 29,263-byte proof and the historical 7,053-byte draft (`fea2580feb6c1c5f6da8b035e35ae47f90bbe945b3f3787eb9a240377d041564`). The historical reproduction link in the corrected draft is for these original inputs. Use **this checkout** for the 7,968-byte record and amended report. [Original checkout](https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible/tree/40fc10b02c6f9e8d4b9b077301583187d91f6093) · [Corrected input manifest](../review/replay-inputs.sha256)

The five pinned baseline files include the MIT SPDX Solidity verifier, the Apache-2.0 Lean spec, JS predicate and vectors, and the upstream Apache license. The tests use the historical vectors at `228432a314d98b8da7e27be35ec46505bfd7c094`. The separately pinned comparison in the prior-work guide covers the repaired spec and identical coefficient loop at #63 and current main. [File provenance](../baseline/data/ATTRIBUTION.md) · [Source comparison](PRIOR-WORK.md)

Use Python 3.12+, Node 22.22+ and Linux x86-64. This replay used Python 3.12.3 and Node 24.21.0. Provision the complete Lean release in a tool directory. For example, from the checkout root:

```sh
mkdir -p build/toolchain
archive=build/toolchain/lean-4.36.0-linux.tar.zst
curl -fL https://github.com/leanprover/lean4/releases/download/v4.36.0/lean-4.36.0-linux.tar.zst -o "$archive"
echo "2b7ab1ed8b92d2e6abfaf41344823b510064dbc9c0260cac73eb496ab2dea6eb  $archive" | sha256sum -c -
tar --zstd --no-same-owner -xf "$archive" -C build/toolchain
export LEAN_BIN="$PWD/build/toolchain/lean-4.36.0-linux/bin"
export PATH="$LEAN_BIN:$PATH"
export LD_LIBRARY_PATH="$LEAN_BIN/../lib/lean:$LEAN_BIN/../lib"
export PYTHONDONTWRITEBYTECODE=1
```

The archive contains the six checkers and is 607,649,028 bytes. The build checks the Lean release commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`. Python and Node replay code and the selected Policy v7 implementation are included as ordinary source files. With the named tools provisioned, the following checks run offline.

## From a clean corrected checkout

```sh
(cd baseline/data && sha256sum -c SHA256SUMS)
sha256sum -c review/replay-inputs.sha256
python3 tools/proof.py Fp5Witness
python3 baseline/replay.py
python3 submission/package.py --check-files
python3 submission/package.py --check
python3 review/recheck.py
forge build
FOUNDRY_FUZZ_SEED=0x475b5b7db8ba1ecbca3aafe28744712971e819c41bec681c5d2c47587c0031e0 forge test
forge fmt --check
```

For Foundry, the supplied tree has no `foundry.toml`. The test pragma pins solc 0.8.30, matching the imported verifier’s version range. Forge 1.9.0 (`6056c5845d34205a83cf7108042adb137325c9df`) and solc `0.8.30+commit.73712a01` were used. If the compiler is provisioned independently, set `FOUNDRY_SOLC` to its executable. The Linux amd64 binary digest is `f3e987dc6ecebd4bd350c48edcbc320b46cf9e3109bd3fc3d88f1acaf4c428f7`. Foundry executes an extracted production loop with a physical-slice wrapper. The historical upstream full-verifier test suite remains outside this replay. [Solidity test](../test/Fp5ProductionParser.t.sol)

`--check-files` verifies deterministic output without starting Lean. `--check` also invokes the local semantic auditor and all six checkers on the same export. The independent review reconstructs its checked inputs in a temporary directory under `build/`, challenges three corrupted files, and imports the compiled candidate for separate proposition, byte and mutation tests. [Review checks](../review/RELEASE.md)

The full audit is written to `build/policy-v7/<artifact SHA-256>/`. It contains the exact generated source, export, audit JSON with the rendered statement, and a report of process arguments and exit codes. The portable execution record preserves the commands without machine paths. [Execution record](../review/local-checks.json)

| Measured object | Bytes | SHA-256 of bytes |
| --- | ---: | --- |
| [Proof](../research/artifacts/whir-fp5-proof-parser.json) | 29,263 | `8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109` |
| [Unsigned record](../research/submissions/whir-fp5-proof-parser.json) | 7,968 | `f76857e7116c52610c45b5b467591082bb96e748b627d4192ff0a342658711ea` |
| Rendered formal_statement | 24,987 | `e56dacc5d6b86feb3ccafda490a027a5f1f06dc2aa2116e502a3314ed0d3808e` |
| Lean serialized export | 8,623,357 | `95a29086dfcd375bd2c68703bfd20297330c632e16bb261d44cd1deb25df9425` |

Policy v7 separately computes the semantic `statement_hash` over canonical identity JSON, `49abc0864dfba53ff42fc174f4ca40b8205478b1e19ae33e6745ce003948bae5`. The source field is 28,438 UTF-8 bytes. The rendered statement alone carries the <20,000 guidance. The full source-only theorem measured 35,697 bytes in the earlier diagnostic with the rendering cap lifted. Re-rendering that larger theorem was **NOT RUN** in this release.

## Reproduce the upstream comparison

The branch and PR search is optional for proof replay. To repeat the fixed search, provision the Git objects into a separate bare database. This command fetches exactly the checked revisions even if branch names move.

```sh
store=build/blueprints-objects
remote=https://github.com/MuncleUscles/pq-evm-blueprints.git
git init --bare "$store"
cut -f1 review/upstream-refs.tsv | xargs git --git-dir="$store" fetch --no-tags --depth=1 "$remote" 228432a314d98b8da7e27be35ec46505bfd7c094 4f856d4fbe2f9e253cac58a9ac6476ecbe6caa82
python3 review/upstream.py "$store"
```

The original refresh used `git ls-remote` for the two named branches and `refs/pull/*/head`, fetched them, and compared the resulting list to the advertisement. The fixed replay reads Git objects directly by SHA. [Search scope, PR #40 status and comparison with #79](PRIOR-WORK.md)

## External intake

Use contributor clientCommit `e48e360c59536e557e36bd38bb22077cc2b20d60` and verifier protocol `20d4440eff75def39d638b2137382fc80233df3e`. Worker-local proof and syntax results are reproducible without a wallet. Production-image execution, hosted PR-head verification, the actual native evidence size and final attributed intake are **NOT RUN**. The authorized submitter supplies the missing `attribution.wallet`, rechecks the current rules, and measures the formatted record before signing. [Commands and responsibilities](HANDOFF.md)

With the three trusted paths exported, the operator can verify both tool selections from the contribution checkout before invoking the handoff commands.

```sh
client_rev=$(node -p 'require(process.env.OPEN_MATH_PROBLEM_DIR + "/.open-math/wallet-intake.json").clientCommit')
verifier_rev=$(node -p 'require(process.env.OPEN_MATH_PROBLEM_DIR + "/.open-math/open.json").protocol.commit')
test "$(git -C "$PNP_TOOLS" rev-parse HEAD)" = "$client_rev"
test "$(git -C "$OPEN_MATH_VERIFIER_DIR" rev-parse HEAD)" = "$verifier_rev"
```

To repeat the separate syntax-only envelope check, use that pinned verifier and a frozen copy of main’s open-policy.json. The head and base below label the original proof checkout and sampled research base. Syntax mode does not validate a PR or require a signed record.

```sh
python3 -B "$OPEN_MATH_VERIFIER_DIR/scripts/verify_open.py" \
  --bundle research/artifacts/whir-fp5-proof-parser.json \
  --policy "$OPEN_MATH_PROBLEM_DIR/.open-math/open-policy.json" \
  --policy-hash 8349556fd9f8a5d61b48bf9bd1ed0604230ecf10564ccca318a6d2383c311d0a \
  --head 40fc10b02c6f9e8d4b9b077301583187d91f6093 \
  --base 27e6df079f747f1521d971f82e863c3e1505c9b5 \
  --protocol-commit 20d4440eff75def39d638b2137382fc80233df3e \
  --repository MuncleUscles/pq-evm-blueprints --syntax-only
```
