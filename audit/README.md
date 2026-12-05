# Policy v7 offline replay

`check.py` replays the selected proof bundle without network access after the
checked-in inputs are present:

```sh
python3 audit/check.py --original
python3 audit/check.py path/to/artifact.json
python3 audit/check.py audit/fixtures/selected.json
```

The original mode reconstructs the artifact from the five byte-pinned files in
`proof/`; it must be 24,643 bytes with SHA-256
`02ad74942b452302a941b8147d8f86f8ec9bfe2dd41b0082f6ea4418a599fe8d`.
The second form validates the supplied v2 bytes and the theorem named in
their envelope. The small fixture exercises this path with two theorems and
selects the second, which has an empty axiom closure. The offline replay
uses bundles with empty library imports and dependency lists, so bundled
`Init` suffices.

The checker follows the seed's `LEAN_BIN` convention, otherwise using
`.imd/fetch/lean/lean-4.36.0-linux/bin` or `.imd/fetch/lean/bin`. Point
`LEAN_BIN` at the full Lean 4.36.0 release's `bin` directory for a
standalone replay. The checker derives `LEAN_SYSROOT` from that release
for the export tools. On Linux, Lean itself reads `/proc/<pid>/exe` at
startup, including for `lean --version`. A holder that receives
`failed to locate application` needs a procfs view matching the running
process's PID namespace and readable executable links.

Generated source, the actual NDJSON export, canonical audit data and command
report appear under `build/policy-v7/<artifact SHA-256>/`. Each local
kernel checks the same `proof.ndjson`. The six checkers are `leanchecker`,
`leanchecker-paranoid`, `lean4lean`, `nanoda_bin`, `con-leche` and
`con-ron`. The pinned auditor computes the canonical statement and
reachable axiom closure. The original replay requires exactly 31,863
statement bytes and all three permitted axioms. Supplied artifacts may use
any subset of those axioms and have at most 32,768 canonical statement bytes.

The track publishes policy SHA-256
`8349556fd9f8a5d61b48bf9bd1ed0604230ecf10564ccca318a6d2383c311d0a`.
The track guidance is below 20,000 UTF-8 bytes for the rendered formal_statement. The enforced limits are
32,768 artifact bytes and 30,000 source bytes. The original bundle is
24,643 bytes. [Track bounty feed](https://pnp.fun/ethereum-pq/bounties.json)

## Pinned protocol material and attribution

The minimal data-only Policy v7 reader, envelope assembler, semantic auditor,
legacy-adapter support, and Init baseline exporter in `vendor/pnp/` are exact
copies from [MuncleUscles/pnp.fun](https://github.com/MuncleUscles/pnp.fun) at
`20d4440eff75def39d638b2137382fc80233df3e`.  Their SHA-256 values are
checked before use by `check.py`; the Apache-2.0 license is retained as
`vendor/pnp/LICENSE`.  This attribution preserves the protocol authorship;
this package only supplies an offline replay wrapper for the KoalaBear5 WHIR
proof-word artifact.

The wrapper follows the byte-pinned seed's `package_fp5.py`,
`check_targets.py`, `run_kernel.py`, `check_envelope.py` and `check_audit.py`.
The model's Solidity baseline is `pq-evm-blueprints` at
`228432a314d98b8da7e27be35ec46505bfd7c094`.
[Seed input and original check evidence](https://api.imd.fun/artifacts/b1243543c5c1f845cfeabe3b2b795756e4e8cee9319fc31fd61ee9413d507f72)
· [Pinned baseline](https://github.com/MuncleUscles/pq-evm-blueprints/commit/228432a314d98b8da7e27be35ec46505bfd7c094)

Lean elaborates the submitted source locally. Use an isolated runtime for
artifacts from untrusted sources.

## Validation status

IMPLEMENTED and LOCALLY VERIFIED with the bundled release. The original
export is 8,402,140 bytes with SHA-256
`4290807558e84d6a4a4fdb6bec6b20154c8d7cd76ca13c55ea8e95b097130f0a`.
Independent holder reproduction is pending. Hosted ETHPQ validation is
NOT RUN. The package is NOT YET EXTERNALLY VALIDATED.
