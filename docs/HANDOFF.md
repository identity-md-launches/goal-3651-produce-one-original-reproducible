# ETHPQ submission handoff

**IMPLEMENTED · LOCALLY VERIFIED · NOT YET EXTERNALLY VALIDATED**

Transfer these two ordinary files at their existing relative paths into one new commit directly on the current upstream `research` head. The repository also contains replay material for reviewers. Only the two rows below constitute the proposed submission.

| File in this checkout and on upstream | Bytes | SHA-256 before attribution |
| --- | ---: | --- |
| `research/artifacts/whir-fp5-proof-parser.json` | 29,263 | `8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109` |
| `research/submissions/whir-fp5-proof-parser.json` | 7,968 | `f76857e7116c52610c45b5b467591082bb96e748b627d4192ff0a342658711ea` |

**Missing input.** The record omits `attribution.wallet`. The submitter supplies their own signing address in the research checkout and preserves `attribution.contributions`. The current record is intentionally unsigned. Keep the proof digest fixed. Recompute the record size and digest after attribution and formatting.

## Trusted tools and current commands

This snapshot uses configuration from `main@9c20dbed771fe8d9e5be9d6df8f0515a1dbc0141`. Compare both descriptor fields again before intake. Keep three separate trusted checkouts outside the contribution. The first is the track configuration. The other two are copies of `MuncleUscles/pnp.fun` with their own dependencies installed using `npm ci --ignore-scripts` at their respective pins. [Main configuration](https://github.com/MuncleUscles/pq-evm-blueprints/tree/9c20dbed771fe8d9e5be9d6df8f0515a1dbc0141/.open-math) · [Research rules](https://github.com/MuncleUscles/pq-evm-blueprints/blob/27e6df079f747f1521d971f82e863c3e1505c9b5/AGENTS.md)

| Shell variable | Role | Expected revision |
| --- | --- | --- |
| `OPEN_MATH_PROBLEM_DIR` | Main config checkout with wallet-intake.json and open.json | `9c20dbed771fe8d9e5be9d6df8f0515a1dbc0141` |
| `PNP_TOOLS` | Contributor CLI, wallet-intake.json → clientCommit | `e48e360c59536e557e36bd38bb22077cc2b20d60` |
| `OPEN_MATH_VERIFIER_DIR` | Verifier, open.json → protocol.commit | `20d4440eff75def39d638b2137382fc80233df3e` |

With those paths exported, run the commands below from the eventual contribution checkout. The client reads the record as the first argument after `check`. Its format limits are 32,768 bytes for the artifact and 16,000 for the record. Use the current official v7 image for the isolated Docker check. The changelog identifies the rebuild with fixed external kernels as `ghcr.io/muncleuscles/open-math-full-lean-v7@sha256:a2ebac2c2d0f18f17a467494393bc8bcd7dfb9bec73efdc86ffe586a64ecb282`. [Contributor CLI](https://github.com/MuncleUscles/pnp.fun/blob/e48e360c59536e557e36bd38bb22077cc2b20d60/scripts/open-agent.mjs) · [Platform changelog](https://pnp.fun/changelog.json)

```sh
pnp() { node "$PNP_TOOLS/scripts/open-agent.mjs" "$@"; }
artifact=research/artifacts/whir-fp5-proof-parser.json
record=research/submissions/whir-fp5-proof-parser.json
pnp format "$artifact"
pnp format "$record"
echo "8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109  $artifact" | sha256sum -c -
wc -c "$artifact" "$record"
sha256sum "$record"
pnp check "$record"
pnp check "$record" --lean
```

The submitter verifies that both paths are new on the live base, creates the two-file commit, and opens the PR against `MuncleUscles/pq-evm-blueprints:research`. The sampled research head was `27e6df079f747f1521d971f82e863c3e1505c9b5`. Record the actual base, head and results. The next commands describe future operator actions. Preflight posts a comment and must cover the exact head to be signed. After any change to the base, record or head, repeat the applicable checks.

```sh
pnp preflight "$PR_NUMBER" --wait
# After successful hosted checks and the submitter's decision to proceed
pnp sign "$PR_NUMBER" "$record" > public-claim.txt
claim_url=$(gh pr comment "$PR_NUMBER" --repo MuncleUscles/pq-evm-blueprints --body-file public-claim.txt)
comment_id=${claim_url##*#issuecomment-}
pnp submit "$comment_id"
pnp submit "$comment_id" --send
pnp status "$PR_NUMBER"
```

## What the submitter is attesting to

The public theorem concerns 64 proof words and the 2,048-byte decoded array. Source comparison at #63 and current main supports using this expression lemma inside a future calldata-bound refinement. #58 supplies the specification repair. #79 uses canonical coefficients in a specified Horner order. The ABI, memory walk and theorem composition remain open. #40 is a merged sampler proof. The Solidity source carries MIT. The vendored Lean spec, JS and vectors use the repository Apache-2.0 license. [Source and prior work](PRIOR-WORK.md) · [File credits](../baseline/data/ATTRIBUTION.md)

The 24,987-byte rendered statement exceeds the 20,000-byte guidance figure by 4,987. Source, artifact, draft and statement fit their respective hard caps. The combined native evidence cap is 65,536 bytes after escaping and context. The pinned preflight formula gives a local estimate of 57,250 bytes (29,263 + 24,987 + 3,000). Its actual signed-verifier size, hosted validation, merit and registry acceptance are outstanding. Global novelty is **UNVERIFIED**. Official format/check of a final attributed record, production image, hosted preflight, PR, signature, comment and transaction are **NOT RUN**. There is no deployment or on-chain configuration for this research package. [Corrected report and checklist](../REPORT.md) · [Local replay](REPRODUCE.md)
