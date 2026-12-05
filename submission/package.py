#!/usr/bin/env python3
"""Package the KoalaBear5 WHIR proof-word parser candidate (artifact v2 + schema-3 draft).

python3 submission/package.py           write both files into submission/
python3 submission/package.py --check   regenerate and compare both files, validate the
                                         draft, then run python3 audit/check.py on the
                                         committed artifact (six kernels + pinned v7 audit)

Follows the seed packager package_fp5.py of the input pinned by SHA-256
b1243543c5c1f845cfeabe3b2b795756e4e8cee9319fc31fd61ee9413d507f72: drop import and
diagnostic lines, join the modules in import order, wrap as a version-2 bundle with
empty imports and dependencies. Standard library only.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "submission"
ARTIFACT = OUT / "whir-fp5-proof-parser.json"
DRAFT = OUT / "whir-fp5-proof-parser.draft.json"
INTENDED_PATH = "research/artifacts/whir-fp5-proof-parser.json"
REPRODUCE = "python3 submission/package.py --check"

THEOREM = "Fp5.fp5_production_parser"
THEOREM_TYPE = "Fp5.ProductionParser ∧ Fp5.ProductionWitness"
FULL_THEOREM = ("Fp5.fp5_parser_with_witness : (Fp5.MaskContract ∧ Fp5.ReadContract ∧ "
                "Fp5.BlockContract) ∧ Fp5.ParserWitness")
# Pinned renderer measurements (audit/vendor/pnp at pnp.fun 20d4440e, Policy v7).
STATEMENT_BYTES = 24987        # canonical statement of THEOREM
FULL_STATEMENT_BYTES = 35697   # fp5_parser_with_witness, rendered with the cap lifted (diagnostic)
MAX_SOURCE, MAX_ARTIFACT, MAX_STATEMENT, GUIDANCE = 30000, 32768, 32768, 20000

# Import order. The five seed hashes equal tools/proof.py and audit/check.py.
MODULES = {
    "Fp5Lanes": "431fd972e11485ffbadf145b497271ce5bb571d6cc6d777b75c47ca439457770",
    "Fp5Loads": "f0ad9fda9eb287b7e0922c03c74df2f87b31a4e94d982f2d6fd92e7d79a32265",
    "Fp5Scalar": "1fb599d8eb0b6bd8b1fd4dcc961c8a8b744496ee79d53cbbfc4d6e84765c8dd5",
    "Fp5Blocks": "3015ed8c2926737660db06993cad3b2162669744b0960d7a5526d48f0a53a6ff",
    "Fp5Certificate": "11291d37284d563560e5f7f58c77a55fc6db40870133e5d90b9c575f8ecc71e4",
    "Fp5Witness": "3de6b754fc0567f822e1f90560ded0628b88c1524be84c7f36263104097170d2",
    "Fp5Public": "79b2aa54f20d4aae1aaf8139f05b2154cfe32e0ed57de0b25ec95191344b231a",
}
STRIP = ("import ", "#print ", "#check ")

BASE = "https://github.com/MuncleUscles/pq-evm-blueprints"
PIN = "228432a314d98b8da7e27be35ec46505bfd7c094"

# Immutable goal checkout the upstream reader can replay beside the proof file.
# At GOAL_PIN, REPRODUCE regenerates the proof below and the draft as it stood at that
# revision (the historical draft, before these locators were added).
GOAL_REPO = "https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible"
GOAL_PIN = "2a527f6142e620b41a97f4df84b64868c1518728"
GOAL_TREE = f"{GOAL_REPO}/tree/{GOAL_PIN}"
PRIOR_WORK = f"{GOAL_REPO}/blob/{GOAL_PIN}/docs/PRIOR-WORK.md"
PROOF_SHA256 = "8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109"
REPRODUCE_LIMITS, DISCOVERY_MAX = (20, 1000), 2000
_LOCATOR = re.compile(r"https://github\.com/identity-md-launches/[A-Za-z0-9._-]+/"
                      r"(tree|blob)/([0-9a-f]{40})(/[A-Za-z0-9._/-]+)?")


def fail(message: str) -> None:
    raise SystemExit(f"FAIL {message}")


def build_source() -> str:
    chunks = []
    for module, wanted in MODULES.items():
        raw = (ROOT / "proof" / f"{module}.lean").read_bytes()
        if sha256(raw).hexdigest() != wanted:
            fail(f"source digest mismatch: proof/{module}.lean")
        chunks.append("\n".join(line for line in raw.decode("utf-8").splitlines()
                                if not line.startswith(STRIP)) + "\n")
    source = "\n".join(chunks)
    for token in (r"\bsorry\b", r"\badmit\b", r"^\s*axiom\b", r"native_decide", r"implemented_by",
                  r"\bextern\b", r"^\s*unsafe\b"):
        if re.search(token, source, re.MULTILINE):
            fail(f"forbidden token {token!r} in source")
    if len(source.encode()) > MAX_SOURCE:
        fail(f"source {len(source.encode())} bytes exceeds {MAX_SOURCE}")
    return source


def build_artifact(source: str) -> bytes:
    raw = (json.dumps({"version": 2, "imports": [], "source": source, "theorem": THEOREM,
                       "dependencies": []}, ensure_ascii=False, indent=2) + "\n").encode()
    if len(raw) > MAX_ARTIFACT:
        fail(f"artifact {len(raw)} bytes exceeds {MAX_ARTIFACT}")
    return raw


def build_draft(raw: bytes, source: str) -> bytes:
    digest = sha256(raw).hexdigest()
    draft = {
        "schema_version": 3,
        "problem": "pq-evm-blueprints",
        "kind": "lemma",
        "title": "Production KoalaBear5 WHIR proof-word parser: bounds, per-slot canonical mask, "
                 "stores and final cursor, with an in-kernel success witness",
        "research_direction": "Challenge II-A, expression-level parser lemmas toward "
                              "W3B.VerifierBytecodeRefinement",
        "claim": (
            f"{THEOREM} : {THEOREM_TYPE}. ProductionParser: for every setup, memory, calldata "
            "list a and cursors with setup.q < 56, ptr ≤ endPtr ≤ a.length < 2^256 and "
            "ptr+1280 < 2^256, parseBlock on the 64-slot final-coefficient layout of the pinned "
            "LeanPcs8288Verifier Yul (bounds check first, then per slot the shifted 20-byte load, "
            "the SIGN5/BIAS5 mask and the 32-byte store at 0x5600+32*s, then the cursor) returns "
            "some result iff ptr+1280 ≤ endPtr and every 4-byte limb of all 64 slots is below "
            "p = 2130706433; a successful result has final cursor ptr+1280, the 64 big-endian "
            "words in input order, and memory[0x5600+32*s+k] = 0 for k<12 and "
            "a[ptr+20*s+k-12] for 12≤k<32. ProductionWitness: parseBlock succeeds on 1280 zero "
            "bytes with ptr=0, endPtr=1280, zero setup and memory, checked in the kernel. Both "
            f"are projections of {FULL_THEOREM}, which is compiled and checked in the same "
            "artifact; the exported statement omits MaskContract, ReadContract, the N=16 leaf "
            "and N=1 demo layouts and the 16-slot leaf witness."
        ),
        "novelty": "Unverified beyond the scoped search of 47 advertised PR heads and the research "
                   "branch. The closest records prove canonical-input arithmetic (#7), lane "
                   "separation (#11), wire layout (#32, #17) or sampler fibers (#39, #40).",
        "limitations": (
            "Expression-level model of the pinned Yul under the stated cursor bounds; failure is "
            "modeled as none (revert). Hash, transcript and query values are parameters. EVM "
            "bytecode refinement, verifier soundness, gas and security parameters are outside "
            f"the statement. The exported canonical statement is {STATEMENT_BYTES} bytes, above "
            f"the {GUIDANCE}-byte guidance, because the parseBlock definition closure alone "
            "renders to about 18.9 kB; the full theorem renders to "
            f"{FULL_STATEMENT_BYTES} bytes, above the {MAX_STATEMENT}-byte cap. The artifact is "
            f"{len(raw)} bytes, above the {GUIDANCE}-byte bundle guidance, because the seed "
            "proof modules it must contain total over 22 kB. Global novelty is unverified."
        ),
        "prior_art": [
            {"reference": f"{BASE}/blob/{PIN}/baselines/evm-leanpcs-verifier/src/koalabear5.mjs#L339-L344",
             "relationship": "Baseline JS isValidPackedFp5 rejects bits above the 160-bit word and raw "
                             "or biased sign bits; this lemma proves the shifted Yul predicate equal "
                             "to five canonical limbs inside the production loop."},
            {"reference": f"{BASE}/blob/{PIN}/baselines/evm-leanpcs-verifier/lean/WhirVerifierSpec.lean#L73-L75",
             "relationship": "isCanonicalPackedFp5 states width and lane bounds on words; this lemma "
                             "connects them to calldata bytes, cursor and stores."},
            {"reference": f"{BASE}/pull/7",
             "relationship": "Credited limb arithmetic assuming canonical inputs; this parser result "
                             "establishes those bounds for accepted proof words. #7 supersedes #6."},
            {"reference": f"{BASE}/pull/11",
             "relationship": "Written sign/bias lane-separation argument for packed add/sub on "
                             "canonical inputs; here arbitrary incoming words are covered."},
            {"reference": f"{BASE}/pull/32",
             "relationship": "Wire-layout and vector audit; corroborates the offsets and empirical "
                             "canonicality on its corpus."},
            {"reference": f"{BASE}/pull/17",
             "relationship": "Per-query offsets and proof-size equation; whole-proof consumption "
                             "remains separate from this block lemma."},
            {"reference": f"{BASE}/pull/40",
             "relationship": "Exact sampleFp5 fibers (after note #39); concerns sampled challenges, "
                             "not rejection of noncanonical proof bytes."},
        ],
        "provenance": {
            "mode": "formalization",
            "sources": [
                {"reference": f"{BASE}/blob/{PIN}/baselines/evm-leanpcs-verifier/contracts/LeanPcs8288Verifier.sol",
                 "authors": ["pq-evm-blueprints baseline contributors"],
                 "title": "LeanPcs8288Verifier source",
                 "relationship": "MIT-licensed pinned contract (SHA-256 7f16f6a2ab3fdbfc4f44374a4a2c29a448acf37f0794e94bf5567c4dbd255e98) supplying every transcribed expression and the vectors.",
                 "priority_evidence": f"Exact pinned public baseline commit {PIN}."},
                {"reference": "https://raw.githubusercontent.com/MuncleUscles/pq-evm-blueprints/52f35946c5a1660e7734a559e895e88081de3fe0/research/notes/whir-round0-leaf-width-audit.md",
                 "authors": ["Contributors to pq-evm-blueprints PR #32"],
                 "title": "Round-0 leaf width audit",
                 "relationship": "Prior wire-layout walker used to cross-check the layout offsets.",
                 "priority_evidence": "Final PR #32 research note and immutable research-branch snapshot."},
            ],
            "discovery_basis": "Reviewed the pinned source, research branch, nearest open PRs and "
                               f"public track records ({PRIOR_WORK}). Global novelty was not "
                               "established.",
        },
        "evidence": {
            "kind": "formal",
            "artifact_path": INTENDED_PATH,
            "reproduce": (
                f"In the immutable goal checkout {GOAL_TREE}, from the repository root, run "
                f"{REPRODUCE}. It regenerates the proof artifact (expected SHA-256 {digest}, "
                f"{len(raw)} bytes, source {len(source.encode())} bytes) from proof/*.lean and "
                "the draft as committed at that revision (a historical draft without these "
                "locators), compares both byte for byte, and runs python3 audit/check.py with "
                "Lean 4.36.0 bundled Init: compile with --trust=0, axiom report, six local "
                "kernels and the pinned Policy v7 auditor. Then run the trusted platform check "
                "on the research PR."
            ),
        },
        "dependencies": [],
        "attribution": {
            "contributions": "Baseline contributors and prior PR authors are credited above. The seed "
                             "credits Codex with the parser transcription and five-module proof; "
                             "IdentityMD goal workers added the non-vacuity witness, the public "
                             "production projection and this package."
        },
    }
    return (json.dumps(draft, ensure_ascii=False, indent=2) + "\n").encode()


def validate_draft(raw_draft: bytes, raw: bytes) -> None:
    draft = json.loads(raw_draft)
    required = {"schema_version", "problem", "kind", "title", "research_direction", "claim",
                "novelty", "limitations", "prior_art", "provenance", "evidence", "dependencies",
                "attribution"}
    if set(draft) != required:
        fail(f"draft fields {sorted(set(draft) ^ required)}")
    checks = [
        (draft["schema_version"] == 3, "schema_version must be 3"),
        (draft["kind"] == "lemma" and draft["problem"] == "pq-evm-blueprints", "kind/problem"),
        (draft["dependencies"] == [], "dependencies must be empty"),
        (draft["evidence"]["kind"] == "formal", "evidence.kind must be formal"),
        (draft["evidence"]["artifact_path"] == INTENDED_PATH, "evidence.artifact_path"),
        (REPRODUCE in draft["evidence"]["reproduce"], "reproduce command missing"),
        (sha256(raw).hexdigest() in draft["evidence"]["reproduce"], "artifact digest missing"),
        ("wallet" not in draft["attribution"], "unsigned draft must omit attribution.wallet"),
        (draft["claim"].startswith(json.loads(raw)["theorem"] + " : "), "claim must name theorem"),
        (draft["prior_art"] and all(p["reference"].startswith("https://") and p["relationship"]
                                    for p in draft["prior_art"]), "prior_art entries"),
        (draft["provenance"]["mode"] == "formalization" and draft["provenance"]["sources"],
         "provenance"),
    ]
    for ok, message in checks:
        if not ok:
            fail(f"draft: {message}")
    validate_locators(draft["evidence"]["reproduce"], draft["provenance"]["discovery_basis"])
    if not (isinstance(draft["attribution"], dict) and set(draft["attribution"]) == {"contributions"}):
        fail("draft: unsigned attribution must hold only contributions")


def validate_locators(reproduce: str, discovery: str) -> None:
    """Both locators name the same immutable goal revision, in the expected form and size."""
    low, high = REPRODUCE_LIMITS
    if not low <= len(reproduce) <= high:
        fail(f"draft: evidence.reproduce is {len(reproduce)} characters, outside {low}-{high}")
    if len(discovery) > DISCOVERY_MAX:
        fail(f"draft: provenance.discovery_basis is {len(discovery)} characters, "
             f"above {DISCOVERY_MAX}")
    for field, text, kind, path, needed in (
            ("evidence.reproduce", reproduce, "tree", None, (GOAL_TREE, REPRODUCE, PROOF_SHA256)),
            ("provenance.discovery_basis", discovery, "blob", "/docs/PRIOR-WORK.md", (PRIOR_WORK,))):
        found = [m for m in _LOCATOR.finditer(text)]
        if len(found) != 1:
            fail(f"draft: {field} must hold exactly one goal locator, found {len(found)}")
        match = found[0]
        if (match.group(0) != (GOAL_TREE if kind == "tree" else PRIOR_WORK)
                or match.group(1) != kind or match.group(2) != GOAL_PIN or match.group(3) != path):
            fail(f"draft: {field} locator {match.group(0)!r} is not {kind} {GOAL_PIN}{path or ''}")
        for token in needed:
            if token not in text:
                fail(f"draft: {field} missing {token!r}")
    if not (ROOT / "docs" / "PRIOR-WORK.md").is_file():
        fail("docs/PRIOR-WORK.md named by discovery_basis is missing")


def audit_environment() -> dict[str, str]:
    sys.path.insert(0, str(ROOT))
    from audit.check import CheckError, resolve_lean_bin

    try:
        lean_bin = resolve_lean_bin()
    except CheckError as error:
        fail(str(error))
    # Use absolute release library paths so the loader can find Init even
    # when it cannot resolve the executable-relative RUNPATH via $ORIGIN.
    lib = lean_bin.parent / "lib"
    library_paths = [str(lib / "lean"), str(lib)]
    if inherited := os.environ.get("LD_LIBRARY_PATH"):
        library_paths.append(inherited)
    return dict(os.environ, LD_LIBRARY_PATH=os.pathsep.join(library_paths))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check and sha256(ARTIFACT.read_bytes()).hexdigest() != PROOF_SHA256:
        fail(f"committed proof artifact is not SHA-256 {PROOF_SHA256} (before regeneration)")
    source = build_source()
    raw = build_artifact(source)
    digest = sha256(raw).hexdigest()
    if digest != PROOF_SHA256:
        fail(f"regenerated proof artifact SHA-256 {digest} is not {PROOF_SHA256}")
    raw_draft = build_draft(raw, source)
    validate_draft(raw_draft, raw)
    if not args.check:
        ARTIFACT.write_bytes(raw)
        DRAFT.write_bytes(raw_draft)
        print(f"wrote {ARTIFACT.name}: {len(raw)} bytes, SHA-256 {digest}")
        return 0
    if ARTIFACT.read_bytes() != raw:
        fail(f"{ARTIFACT.relative_to(ROOT)} differs from the regenerated artifact")
    if DRAFT.read_bytes() != raw_draft:
        fail(f"{DRAFT.relative_to(ROOT)} differs from the regenerated draft")
    print(f"PASS regenerated artifact {len(raw)} B (source {len(source.encode())} B), "
          f"SHA-256 {digest}; draft fields and evidence path valid", flush=True)
    print(f"PASS draft {len(raw_draft)} B, SHA-256 {sha256(raw_draft).hexdigest()}; locators "
          f"pinned to {GOAL_PIN}; unsigned attribution", flush=True)
    audit = subprocess.run([sys.executable, "audit/check.py", str(ARTIFACT.relative_to(ROOT))],
                           cwd=ROOT, env=audit_environment())
    if audit.returncode:
        print(f"FAIL python3 audit/check.py exited {audit.returncode}")
        return audit.returncode
    report = json.loads((ROOT / "build" / "policy-v7" / digest / f"report-{digest}.json").read_text())
    semantic = report["semanticAudit"]
    statement = semantic["canonicalStatementBytes"]
    if report["status"] != "PASS" or statement > MAX_STATEMENT or statement != STATEMENT_BYTES:
        fail(f"audit report: status {report['status']}, statement {statement} bytes")
    if report["artifact"]["theorem"] != f"B_{digest}.{THEOREM}":
        fail("audited theorem differs")
    kernels = [c["label"] for c in report["commands"] if c["label"].startswith("kernel-")
               and c["exitCode"] == 0]
    if len(kernels) != 6:
        fail(f"expected six kernel passes, got {kernels}")
    if sha256(ARTIFACT.read_bytes()).hexdigest() != PROOF_SHA256:
        fail(f"proof artifact changed during the audit: not SHA-256 {PROOF_SHA256}")
    print(f"PASS {THEOREM} : {THEOREM_TYPE}; statement {statement} B "
          f"(cap {MAX_STATEMENT}, guidance {GUIDANCE}); axioms {semantic['axioms']}; "
          f"6/6 kernels; statementHash {semantic['statementHash']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
