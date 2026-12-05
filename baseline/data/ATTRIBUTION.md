# Pinned upstream inputs

These files are byte-identical Git blobs from MuncleUscles/pq-evm-blueprints
at commit `228432a314d98b8da7e27be35ec46505bfd7c094`, tree
`dc4096814d7dc817a638277e4fc005b0ebd3406d`. Credit goes to the upstream
contributors. See the original [repository license](LICENSE) and the SPDX
identifier in the Solidity source.

| Local file | Path in the pinned tree |
| --- | --- |
| `LICENSE` | `LICENSE` |
| `LeanPcs8288Verifier.sol` | `baselines/evm-leanpcs-verifier/contracts/LeanPcs8288Verifier.sol` |
| `WhirVerifierSpec.lean` | `baselines/evm-leanpcs-verifier/lean/WhirVerifierSpec.lean` |
| `koalabear5.mjs` | `baselines/evm-leanpcs-verifier/src/koalabear5.mjs` |
| `vectors.json` | `baselines/evm-leanpcs-verifier/artifacts/vectors.json` |

The Solidity, Lean spec, and vector digests in `SHA256SUMS` also match the
verified seed artifact's independent pins. The JS and license digests were
computed from their pinned Git blobs. [Upstream commit](https://github.com/MuncleUscles/pq-evm-blueprints/commit/228432a314d98b8da7e27be35ec46505bfd7c094)

| Redistributed input | License basis |
| --- | --- |
| LeanPcs8288Verifier.sol | SPDX-License-Identifier: MIT in the file |
| WhirVerifierSpec.lean | Apache-2.0 repository LICENSE |
| koalabear5.mjs | Apache-2.0 repository LICENSE |
| vectors.json | Apache-2.0 repository LICENSE |

The latter three inputs have no separate MIT notice. The Solidity regression excerpt in `test/Fp5ProductionParser.t.sol` derives from the MIT verifier's production coefficient loop.
