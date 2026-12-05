# KoalaBear5 WHIR parser replay

Run `python3 baseline/replay.py` from the repository root with Python 3.9+
and Node.js (locally checked with 22.22.1). The driver builds the seed with
`python3 tools/proof.py` and uses the same Lean 4.36.0 release, commit
`611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`, and bundled Init. For standalone
reproduction set `LEAN_BIN` to that release's bin directory. The replay runs
offline and writes its generated fixtures to `build/fp5-baseline-fixtures.txt`.

The Python replay transcribes the pinned Solidity load, bounds and mask
expressions. The reference for a shifted 160-bit word is five big-endian
four-byte slices strictly below the KoalaBear prime, as specified by
`isCanonicalPackedFp5` in the pinned Lean specification. The unmodified JS
predicate is evaluated on 32-byte loads shifted right by 96 bits, with zero
and all-ones suffixes. The oracle compares all 19,234 historical words and 30
boundary words covering `P-1`, `P`, and sign-set values in each lane.

The replay requires complete consumption of 11 original proof layouts
(one demo, five MCA, five Johnson), covering 17,984 leaf slots, 641 coefficient
slots and 609 scalar slots. It requires exactly 1,864 fixtures both before
invoking Lean and inside the harness. Lean checks scalar reads and 1-, 16-,
and 64-word blocks at exact and one-byte-short logical ends. Block comparisons
cover clean and dirty initial memory, changed calldata suffixes, cursor
advancement, and every destination byte on success.

The adapted Python and Lean harnesses come from the Codex seed artifact,
verified against SHA-256
`b1243543c5c1f845cfeabe3b2b795756e4e8cee9319fc31fd61ee9413d507f72`.
The traversal follows the prior vector and wire audit attributed to gladcow
and the PR #32 contributors. [Seed artifact](https://api.imd.fun/artifacts/b1243543c5c1f845cfeabe3b2b795756e4e8cee9319fc31fd61ee9413d507f72) · [PR #32](https://github.com/MuncleUscles/pq-evm-blueprints/pull/32)

## Validation scope

The replay executes the Lean models and upstream JavaScript and compares them
against pinned inputs and the slice oracle. Solidity is inspected as source.
EVM execution, bytecode refinement, full verifier soundness, and compilation of
the upstream Mathlib-based Lean specification are outside this check.

From the pinned upstream checkout, `node --test tests/leanpcs.test.mjs`
exited 1 because the named suite was missing. The associated Foundry suite
reported in the upstream benchmark was NOT RUN. The pinned tree has no
`tests/` or `test/` entries and no `package.json` or `foundry.toml`.
`node baselines/evm-leanpcs-verifier/src/soundness.mjs` exited 0 and printed
parameter estimates, with zero parser assertions. [Upstream benchmark](https://github.com/MuncleUscles/pq-evm-blueprints/blob/228432a314d98b8da7e27be35ec46505bfd7c094/baselines/evm-leanpcs-verifier/BENCHMARK-128BIT.md)

Independent reproduction and hosted ETHPQ six-kernel acceptance are NOT RUN
for this item. The replay is NOT YET EXTERNALLY VALIDATED.
