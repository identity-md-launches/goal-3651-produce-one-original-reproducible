# Candidate: KoalaBear5 WHIR proof-word parser (artifact v2 + schema-3 draft)

- [Proof bundle](../research/artifacts/whir-fp5-proof-parser.json), version 2.
- [Unsigned record](../research/submissions/whir-fp5-proof-parser.json), schema 3. The submitter supplies the missing `attribution.wallet`.
- `package.py`: follows the seed `package_fp5.py` (input SHA-256
  `b1243543c5c1f845cfeabe3b2b795756e4e8cee9319fc31fd61ee9413d507f72`). It pins
  every module digest, drops `import`/`#print`/`#check` lines, and enforces the
  30,000-byte source, 32,768-byte artifact and 32,768-byte statement caps.

Reproduce: `python3 submission/package.py --check`. It regenerates and compares
both files byte for byte, validates the draft, then runs `python3 audit/check.py`
on the committed artifact. That compiles it with Lean 4.36.0 `--trust=0`, gets
the axiom report, checks it with six local kernels and runs the pinned Policy v7
auditor.

The packager uses the prefetched release under `.imd/fetch/lean` or the bin
directory set by `LEAN_BIN`. For the audit subprocess it prepends the pinned
release's `lib/lean` and `lib` directories to `LD_LIBRARY_PATH` so the tools can
load bundled libraries on holders where executable-relative lookup fails.
Lean startup also requires a readable `/proc/<pid>/exe` link in the running
process's PID namespace. See [the audit README](../audit/README.md).

## Exported theorem

`Fp5.fp5_production_parser : Fp5.ProductionParser ∧ Fp5.ProductionWitness`
(`proof/Fp5Public.lean`). Axioms: `propext`, `Classical.choice`, `Quot.sound`.

- `ProductionParser` is `BlockContract` at the N=64 production layout, with all
  of its premises and clauses: bounds iff, per-slot canonicality, final cursor
  `ptr+1280`, ordered words and the stored bytes at `0x5600+32*s+k`.
- `ProductionWitness` says `parseBlock` succeeds on 1280 zero bytes with
  ptr=0, endPtr=1280 and zero setup and memory.

The full checked theorem, `Fp5.fp5_parser_with_witness`, is also in the
artifact source, so it is compiled and checked along with the rest. It covers
the mask, the reader, all three layouts, and both the 16-slot leaf and 64-slot
production witnesses. It is not exported, because its canonical statement
renders to 35,697 bytes, over the 32,768-byte cap. The exported statement
leaves out `MaskContract`, `ReadContract`, the N=16 and N=1 layouts and the leaf
witness.

## Sizes and missed guidance

- Exported canonical statement: 24,987 bytes (cap 32,768). This misses the
  20,000-byte aim. The `parseBlock` definition closure alone renders to about
  18,900 bytes. The production claim adds 4,837 bytes and the witness 1,181.
  Removing the redundant premises saved only 415 bytes, so the faithful
  projection was kept.
- Artifact: 29,263 bytes (cap 32,768). Source: 28,438 bytes (cap 30,000). Record: 7,968 bytes (cap 16,000).
- Artifact SHA-256:
  `8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109`.

Status: IMPLEMENTED and LOCALLY VERIFIED, using the local Lean build plus six
local kernels. NOT YET EXTERNALLY VALIDATED: ETHPQ's hosted six-kernel
acceptance and the platform preflight are NOT RUN.
The [release review](../review/RELEASE.md) and [handoff](../docs/HANDOFF.md) identify the tested bytes and the outstanding hosted checks.
