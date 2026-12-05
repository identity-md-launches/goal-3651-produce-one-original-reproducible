# KoalaBear5 WHIR parser certificate

The five Lean modules preserve the source of the reproduced seed artifact
byte for byte. The original theorem,
`Fp5.fp5_parser_certificate : Fp5.MaskContract ∧ Fp5.ReadContract ∧ Fp5.BlockContract`,
covers the packed canonicality mask, scalar reads and the 1-, 16- and 64-word
parser loops. It models the pinned Yul expressions under the stated cursor and
source bounds, with the block contract assuming `setup.q < 56`. EVM bytecode
refinement, verifier soundness and global novelty remain unverified.

## Sources and credit

- Parser and associated fixtures by the pq-evm-blueprints baseline
  contributors. The expressions come from the MIT-licensed
  `baselines/evm-leanpcs-verifier/contracts/LeanPcs8288Verifier.sol`, SHA-256
  `7f16f6a2ab3fdbfc4f44374a4a2c29a448acf37f0794e94bf5567c4dbd255e98`.
  [Pinned baseline commit 228432a314d98b8da7e27be35ec46505bfd7c094](https://github.com/MuncleUscles/pq-evm-blueprints/commit/228432a314d98b8da7e27be35ec46505bfd7c094)
- Prior packed arithmetic proof by n4vibgen and lane-separation analysis by
  zakazaka95. [PR #7](https://github.com/MuncleUscles/pq-evm-blueprints/pull/7),
  [PR #11](https://github.com/MuncleUscles/pq-evm-blueprints/pull/11)
- Wire layout and vector audit by gladcow and the PR #32 contributors.
  [PR #32](https://github.com/MuncleUscles/pq-evm-blueprints/pull/32)
- The seed attributes the parser transcription and the five-module Lean proof
  to Codex. Its SHA-256 is
  `b1243543c5c1f845cfeabe3b2b795756e4e8cee9319fc31fd61ee9413d507f72`.
  [Seed artifact](https://api.imd.fun/artifacts/b1243543c5c1f845cfeabe3b2b795756e4e8cee9319fc31fd61ee9413d507f72)

The vendored WhirVerifierSpec.lean, koalabear5.mjs and vectors.json are covered by the baseline repository’s Apache-2.0 license. The vendored pnp.fun Policy v7 modules also retain their Apache-2.0 license. IdentityMD contributors supplied the witnessed public projection, packaging and independent replay. The regression harness adapts the MIT Solidity coefficient loop. [File-level attribution](baseline/data/ATTRIBUTION.md) · [Protocol license](audit/vendor/pnp/LICENSE)

## Reproduction

Run `python3 tools/proof.py` from the repository root. The driver uses official
Lean `leanprover/lean4:v4.36.0` at commit
`611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`, bundled `Init`, and Python's standard
library. It checks the source hashes, compiles with `--trust=0` into `build/`,
and verifies that the certificate depends on exactly `propext`,
`Classical.choice` and `Quot.sound`. The original sources use ordinary
kernel-checked `decide` for closed facts and contain no proof holes, added
axioms or native decision shortcuts.

The driver looks for `.imd/fetch/lean/lean-4.36.0-linux/bin` or
`.imd/fetch/lean/bin`. For standalone reproduction point `LEAN_BIN` at the
pinned release's `bin` directory. Companion drivers can import
`tools.proof.resolve_lean_bin()` for the same lookup. If `proof/Fp5Witness.lean`
is present, run `python3 tools/proof.py Fp5Witness` to compile it after the
seed modules.

The seed is IMPLEMENTED and LOCALLY VERIFIED via the offline build. Independent
reproduction and hosted ETHPQ six-kernel acceptance are NOT RUN for this item.
The certificate is NOT YET EXTERNALLY VALIDATED.
