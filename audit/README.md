# Policy v7 offline replay

`check.py` replays the selected proof bundle without network access after the
checked-in inputs are present:

```sh
python3 audit/check.py --original
python3 audit/check.py path/to/artifact.json
```

The original mode reconstructs the artifact from the five byte-pinned files in
`proof/`; it must be 24,643 bytes with SHA-256
`02ad74942b452302a941b8147d8f86f8ec9bfe2dd41b0082f6ea4418a599fe8d`.
The second form validates the supplied v2 bytes and its selected declaration;
it does not require the supplied artifact to equal the seed.

The checker follows the seed's `LEAN_BIN` convention, otherwise using
`.imd/fetch/lean/lean-4.36.0-linux/bin`.  It writes digest-bound generated
source, export, semantic-audit data, and a command report below
`build/policy-v7/`.  The required track policy digest is
`8349556fd9f8a5d61b48bf9bd1ed0604230ecf10564ccca318a6d2383c311d0a`.
The separately recorded track guidance is below 20,000 bytes; Policy v7's
enforced bundle bound is 32,768 bytes, and this seed is 24,643 bytes.

## Pinned protocol material and attribution

The minimal data-only Policy v7 reader, envelope assembler, semantic auditor,
legacy-adapter support, and Init baseline exporter in `vendor/pnp/` are exact
copies from [MuncleUscles/pnp.fun](https://github.com/MuncleUscles/pnp.fun) at
`20d4440eff75def39d638b2137382fc80233df3e`.  Their SHA-256 values are
checked before use by `check.py`; the Apache-2.0 license is retained as
`vendor/pnp/LICENSE`.  This attribution preserves the protocol authorship;
this package only supplies an offline replay wrapper for the KoalaBear5 WHIR
proof-word artifact.

Status: IMPLEMENTED and LOCALLY VERIFIED when the command above passes. Hosted
ETHPQ validation is NOT RUN and therefore NOT YET EXTERNALLY VALIDATED.
