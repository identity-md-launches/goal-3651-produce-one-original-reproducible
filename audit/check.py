#!/usr/bin/env python3
"""Offline replay of the pinned pnp.fun Policy v7 checks for this proof word.

The checker deliberately accepts a supplied version-two bundle as data.  It
reassembles the digest-namespaced Candidate module, compiles it with the pinned
Lean release, exports the selected declaration, and gives that same export to
all six local kernel tools and the vendored Policy v7 semantic auditor.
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
import time
from typing import Any

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "audit"
VENDOR = AUDIT / "vendor" / "pnp"
VENDOR_LEAN = VENDOR / "lean"
BUILD_ROOT = ROOT / "build" / "policy-v7"

PROTOCOL_COMMIT = "20d4440eff75def39d638b2137382fc80233df3e"
TRACK_POLICY_SHA256 = "8349556fd9f8a5d61b48bf9bd1ed0604230ecf10564ccca318a6d2383c311d0a"
SEED_INPUT_SHA256 = "b1243543c5c1f845cfeabe3b2b795756e4e8cee9319fc31fd61ee9413d507f72"
BASELINE_COMMIT = "228432a314d98b8da7e27be35ec46505bfd7c094"
LEAN_VERSION = "4.36.0"
LEAN_COMMIT = "611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9"
MAX_ARTIFACT_BYTES = 32768
ORIGINAL_BYTES = 24643
ORIGINAL_SHA256 = "02ad74942b452302a941b8147d8f86f8ec9bfe2dd41b0082f6ea4418a599fe8d"
ORIGINAL_STATEMENT_BYTES = 31863
ALLOWED_AXIOMS = ["Classical.choice", "Quot.sound", "propext"]
MODULES = ("Fp5Lanes", "Fp5Loads", "Fp5Scalar", "Fp5Blocks", "Fp5Certificate")
SOURCE_HASHES = {
    "Fp5Lanes": "431fd972e11485ffbadf145b497271ce5bb571d6cc6d777b75c47ca439457770",
    "Fp5Loads": "f0ad9fda9eb287b7e0922c03c74df2f87b31a4e94d982f2d6fd92e7d79a32265",
    "Fp5Scalar": "1fb599d8eb0b6bd8b1fd4dcc961c8a8b744496ee79d53cbbfc4d6e84765c8dd5",
    "Fp5Blocks": "3015ed8c2926737660db06993cad3b2162669744b0960d7a5526d48f0a53a6ff",
    "Fp5Certificate": "11291d37284d563560e5f7f58c77a55fc6db40870133e5d90b9c575f8ecc71e4",
}
# Exact bytes from MuncleUscles/pnp.fun at PROTOCOL_COMMIT.  The Apache-2.0
# license and the minimal imported data-only implementation are vendored here.
VENDOR_HASHES = {
    "LICENSE": "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30",
    "lean/open_check.py": "16f829a2b9b6c0b27faaa9b7b9ab544b8534934f8ff1f5301585d41b5e32074c",
    "lean/problem_check.py": "86cd8c6948c2adcbcdb556af2c110d9bdf4ac5bc743a51e76b81d5445e4bd169",
    "lean/full_lean/__init__.py": "f4d572dbcbf23065bdcf833f8d0ca15f75d1ad8f512586c47d4aa52f5a42256a",
    "lean/full_lean/bundle.py": "9df37bd22854646153dd36333d4f4ec861253eb848cd73f7f8655fc457c35c53",
    "lean/full_lean/legacy_adapters.py": "049b5a36573bb9619404282cc60105a86c1fbbc2793abbd707a838364009aee6",
    "lean/full_lean/legacy_adapters.json": "5e2a0cc959ff42027656800bfe35bcf23f87100128a718e9ccdcd7068f40e216",
    "lean/full_lean/export.py": "d1c9d461e4f3d8b6ba3fdd66a0c7d4824db7254c6a0aef8226a7701ca0a8f37c",
    "lean/full_lean/audit_driver.py": "8ac2926a6b33dba4c627c5cb9bbdccf1ae3f6a6d3f365363f6b471303f86e86e",
    "lean/full_lean/ExportBaseline.lean": "2e9c861d379e173d24d9b745d24ea36b96dd75d5cf15f4ff11d9f4c9a5025be8",
}
PRIMITIVES = (
    "Nat.add Nat.sub Nat.mul Nat.pow Nat.gcd Nat.div Nat.mod Nat.beq Nat.ble "
    "Nat.land Nat.lor Nat.xor Nat.shiftLeft Nat.shiftRight String.ofList Char.ofNat "
    "List eagerReduce Nat String String.mk Char optParam autoParam semiOutParam "
    "outParam Quot Quot.mk Quot.lift Quot.ind"
).split()


class CheckError(RuntimeError):
    pass


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def digest_file(path: Path) -> str:
    checksum = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CheckError(message)


def root_relative(path: Path) -> str:
    return str(path.relative_to(ROOT))


def resolve_lean_bin() -> Path:
    """Use the seed's LEAN_BIN override and pinned fetched-release convention."""
    override = os.environ.get("LEAN_BIN")
    fetched = ROOT / ".imd" / "fetch" / "lean"
    candidates = ([Path(override).expanduser()] if override is not None else
                  [fetched / f"lean-{LEAN_VERSION}-linux" / "bin", fetched / "bin"])
    for directory in candidates:
        if (directory / "lean").is_file() and os.access(directory / "lean", os.X_OK):
            return directory.resolve()
    raise CheckError("Lean executable missing; set LEAN_BIN to the pinned release bin directory")


def source_from_proof() -> bytes:
    chunks: list[str] = []
    for module in MODULES:
        path = ROOT / "proof" / (module + ".lean")
        raw = path.read_bytes()
        require(digest(raw) == SOURCE_HASHES[module], f"seed source digest mismatch: {path}")
        chunks.append("\n".join(
            line for line in raw.decode("utf-8").splitlines()
            if not line.startswith(("import ", "#print "))
        ) + "\n")
    return "\n".join(chunks).encode("utf-8")


def make_original() -> bytes:
    source = source_from_proof().decode("utf-8")
    require(len(source.encode()) <= 30000, "source exceeds 30,000 bytes")
    raw = (json.dumps({
        "version": 2, "imports": [], "source": source,
        "theorem": "Fp5.fp5_parser_certificate", "dependencies": [],
    }, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    require(len(raw) == ORIGINAL_BYTES, "original artifact length changed")
    require(digest(raw) == ORIGINAL_SHA256, "original artifact digest changed")
    return raw


def check_vendor() -> None:
    for relative, wanted in VENDOR_HASHES.items():
        path = VENDOR / relative
        require(path.is_file() and digest(path.read_bytes()) == wanted,
                f"pinned Policy v7 source digest mismatch: audit/vendor/pnp/{relative}")


def load_bundle(raw: bytes) -> tuple[dict[str, Any], bytes, str]:
    require(len(raw) <= MAX_ARTIFACT_BYTES, "artifact exceeds 32,768 bytes")
    check_vendor()
    sys.path.insert(0, str(VENDOR_LEAN))
    from full_lean.bundle import assemble, load_closure, theorem
    manifest = json.dumps({"version": 1, "artifacts": []}, indent=2).encode("utf-8")
    bundle, dependencies, order = load_closure(raw, manifest, policy_version=7)
    require(bundle["bundle"]["version"] == 2, "exact version-two envelope required")
    candidate_source, imports = assemble([bundle], policy_version=7)
    require(not dependencies and not order, "this offline replay accepts no dependency artifacts")
    require(imports == ["Init"], "this replay requires the seed's bundled Init-only envelope")
    selected = theorem(bundle)
    require(selected.startswith("B_" + digest(raw) + "."), "digest-derived Candidate namespace mismatch")
    require(len(bundle["bundle"]["source"].encode("utf-8")) <= 30000, "source exceeds 30,000 bytes")
    return bundle, candidate_source, selected


def run_command(records: list[dict[str, Any]], command: list[str], env: dict[str, str],
                label: str, output_file: Path | None = None) -> str:
    started = time.monotonic()
    record: dict[str, Any] = {"label": label, "command": command}
    try:
        if output_file is None:
            completed = subprocess.run(command, cwd=ROOT, env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            output = completed.stdout.decode("utf-8", errors="replace")
        else:
            record["stdoutPath"] = root_relative(output_file)
            with output_file.open("wb") as output_stream:
                completed = subprocess.run(command, cwd=ROOT, env=env,
                                           stdout=output_stream, stderr=subprocess.PIPE)
            output = completed.stderr.decode("utf-8", errors="replace")
        record.update(exitCode=completed.returncode, tail=output[-1600:])
    except OSError as error:
        record.update(exitCode=None, tail=str(error))
        raise
    finally:
        record["seconds"] = round(time.monotonic() - started, 3)
        records.append(record)
    if completed.returncode:
        explanation = output[-700:].strip()
        if "failed to locate application" in explanation:
            explanation += ("; Lean 4.36.0 startup on Linux requires the running "
                            "process's /proc/<pid>/exe link to be readable")
        raise CheckError(f"{label} failed with exit {completed.returncode}: {explanation}")
    return output


def reported_axioms(output: str, selected: str) -> list[str]:
    prefix = rf"^'{re.escape(selected)}' "
    if re.search(prefix + r"does not depend on any axioms$", output, re.MULTILINE):
        return []
    matches = re.findall(prefix + r"depends on axioms: \[([^\]]*)\]$", output, re.MULTILINE)
    require(len(matches) == 1, "Lean did not print an unambiguous axiom report for the selected theorem")
    return sorted(name.strip() for name in matches[0].split(",") if name.strip())


def write_report(build: Path, report: dict[str, Any]) -> Path:
    build.mkdir(parents=True, exist_ok=True)
    name = "report-" + report.get("artifact", {}).get("sha256", "failed") + ".json"
    path = build / name
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return path


def validate(raw: bytes, original: bool) -> tuple[dict[str, Any], Path]:
    artifact_hash = digest(raw)
    build = BUILD_ROOT / artifact_hash
    build.mkdir(parents=True, exist_ok=True)
    artifact = build / "whir-fp5-proof-parser.json"
    candidate = build / "Candidate.lean"

    records: list[dict[str, Any]] = []
    report: dict[str, Any] = {
        "policy": {
            "protocolRepository": "MuncleUscles/pnp.fun", "protocolCommit": PROTOCOL_COMMIT,
            "trackPolicySha256": TRACK_POLICY_SHA256, "license": "Apache-2.0",
            "trackGuidance": "The track recommends a rendered formal_statement below 20,000 UTF-8 bytes.",
        },
        "seedInputSha256": SEED_INPUT_SHA256,
        "baselineCommit": BASELINE_COMMIT,
        "toolchain": {"version": LEAN_VERSION, "commit": LEAN_COMMIT, "library": "bundled Init"},
        "artifact": {
            "bytes": len(raw), "sha256": artifact_hash, "originalReplay": original,
        },
        "vendorSourceSha256": VENDOR_HASHES,
        "commands": records,
        "status": "FAILED",
        "hostedValidation": "NOT RUN",
    }
    try:
        write_report(build, report)
        bundle, candidate_source, selected = load_bundle(raw)
        source = bundle["bundle"]["source"].encode("utf-8")
        prefix = ("B_" + artifact_hash).encode("ascii")
        require(candidate_source == b"import Init\n\nnamespace " + prefix + b"\n" +
                source + b"\nend " + prefix + b"\n",
                "v2 envelope did not produce the canonical Candidate wrapper")
        artifact.write_bytes(raw)
        candidate.write_bytes(candidate_source)
        (build / "theorem.txt").write_text(selected + "\n", encoding="utf-8")
        report["artifact"].update(path=root_relative(artifact), sourceBytes=len(source), theorem=selected)
        report["candidate"] = {"path": root_relative(candidate), "sha256": digest(candidate_source),
                               "bytes": len(candidate_source)}
        report["envelope"] = {"policyVersion": 7, "version": 2, "imports": ["Init"], "dependencies": []}
        lean_bin = resolve_lean_bin()
        sysroot = lean_bin.parent
        require((sysroot / "lib" / "lean" / "Init.olean").is_file(), "pinned release is missing bundled Init")
        env = dict(os.environ, LEAN_PATH=str(build), LEAN_SYSROOT=str(sysroot),
                   PYTHONDONTWRITEBYTECODE="1",
                   PATH=str(lean_bin) + os.pathsep + os.environ.get("PATH", ""))
        report["toolchain"].update(bin=str(lean_bin), LEAN_SYSROOT=str(sysroot), LEAN_PATH=str(build))
        version = run_command(records, [str(lean_bin / "lean"), "--version"], env, "lean-version")
        require(version.startswith(f"Lean (version {LEAN_VERSION}, ") and
                f", commit {LEAN_COMMIT}, Release)" in version, "wrong Lean release")
        run_command(records, [
            str(lean_bin / "lean"), f"--root={root_relative(build)}", "--trust=0",
            "-DmaxHeartbeats=2000000", "-o", root_relative(build / "Candidate.olean"),
            root_relative(candidate),
        ], env, "compile-candidate")
        axiom_check = build / "AxiomCheck.lean"
        axiom_check.write_text(f"import Candidate\n#print axioms {selected}\n")
        axiom_output = run_command(records, [str(lean_bin / "lean"), "--trust=0",
                                              root_relative(axiom_check)], env, "axiom-report")
        axioms = reported_axioms(axiom_output, selected)
        report["axioms"] = axioms
        require(set(axioms) <= set(ALLOWED_AXIOMS), f"unexpected axioms: {axioms}")
        if original:
            require(axioms == sorted(ALLOWED_AXIOMS), f"original axiom closure changed: {axioms}")
        proof = build / "proof.ndjson"
        run_command(records, [str(lean_bin / "leanexport"), "Candidate", "--", selected,
                              *PRIMITIVES, *ALLOWED_AXIOMS], env, "serialize-export", output_file=proof)
        from full_lean.export import V7_MAX_EXPORT
        require(0 < proof.stat().st_size <= V7_MAX_EXPORT, "serialized export is empty or exceeds the v7 bound")
        report["export"] = {"path": root_relative(proof), "bytes": proof.stat().st_size,
                            "sha256": digest_file(proof)}
        kernel_failures = []
        for name, args in (
            ("leanchecker", ["--silent", "--from-export", str(proof)]),
            ("leanchecker-paranoid", ["--silent", "--from-export", str(proof)]),
            ("lean4lean", ["--import", str(proof)]),
            ("nanoda_bin", [str(build / "nanoda.json")]),
            ("con-leche", ["--jobs=2", str(proof)]),
            ("con-ron", ["--jobs=2", str(proof)]),
        ):
            if name == "nanoda_bin":
                (build / "nanoda.json").write_text(json.dumps({
                    "use_stdin": False, "export_file_path": str(proof),
                    "permitted_axioms": ALLOWED_AXIOMS, "unpermitted_axiom_hard_error": True,
                    "num_threads": 2, "nat_extension": True, "string_extension": True,
                }) + "\n")
            try:
                run_command(records, ["timeout", "90s", str(lean_bin / name), *args],
                            env, "kernel-" + name)
            except (CheckError, OSError) as error:
                kernel_failures.append(str(error))
        require(not kernel_failures, "\n".join(kernel_failures))
        candidate_export = build / "candidate.ndjson"
        candidate_export.unlink(missing_ok=True)
        candidate_export.hardlink_to(proof)
        baseline_plan = build / "baseline-plan.json"
        baseline_plan.write_text(json.dumps({
            "policy_version": 7, "imports": ["Init"], "exports": [str(candidate_export)],
        }))
        baseline = build / "baseline.ndjson"
        run_command(records, [str(lean_bin / "lean"), "--run",
                              str(VENDOR_LEAN / "full_lean" / "ExportBaseline.lean"),
                              str(baseline_plan)], env, "export-baseline", output_file=baseline)
        from full_lean.audit_driver import run as semantic_audit
        semantic_started = time.monotonic()
        semantic = semantic_audit({
            "policy_version": 7, "bundle_hash": artifact_hash, "theorem": selected,
            "primitives": PRIMITIVES, "dependencies": [], "direct": [],
        }, build)
        records.append({
            "label": "pinned-v7-semantic-audit", "command": ["audit_driver.run", "policy_version=7"],
            "exitCode": 0, "seconds": round(time.monotonic() - semantic_started, 3),
            "tail": "canonical statement rendered and selected declaration audited",
        })
        statement = semantic["formal_statement"].encode("utf-8")
        require(len(statement) <= 32768, "canonical statement exceeds 32,768 bytes")
        if original:
            require(len(statement) == ORIGINAL_STATEMENT_BYTES,
                    f"original canonical statement is {len(statement)} bytes, expected {ORIGINAL_STATEMENT_BYTES}")
        (build / "audit.json").write_text(json.dumps(semantic, ensure_ascii=False, indent=2) + "\n")
        report["semanticAudit"] = {
            "canonicalStatementBytes": len(statement),
            "canonicalStatementSha256": digest(statement),
            "belowTrackGuidance": len(statement) < 20000,
            # Local estimate used by the contributor release's open-preflight.mjs.
            "estimatedNativeEvidenceBytes": len(raw) + len(statement) + 3000,
            "statementHash": semantic["statement_hash"],
            "definitionClosureHash": semantic["definition_closure_hash"],
            "exportClosureHash": semantic["export_closure_hash"],
            "axioms": semantic["axioms"],
        }
        require(sorted(semantic["axioms"]) == axioms,
                f"semantic axiom closure differs from Lean's report: {semantic['axioms']}")
        report["status"] = "PASS"
        report_path = write_report(build, report)
        return report, report_path
    except Exception as error:
        report["error"] = str(error)
        write_report(build, report)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--original", action="store_true", help="regenerate the seed candidate from proof/")
    group.add_argument("artifact", nargs="?", type=Path, help="a v2 artifact to audit")
    args = parser.parse_args()
    try:
        if args.original:
            raw = make_original()
        else:
            with args.artifact.open("rb") as artifact_input:
                raw = artifact_input.read(MAX_ARTIFACT_BYTES + 1)
            require(len(raw) <= MAX_ARTIFACT_BYTES, "artifact exceeds 32,768 bytes")
        report, report_path = validate(raw, args.original)
        print(f"PASS Policy v7 replay: {root_relative(report_path)}")
        return 0
    except (CheckError, OSError, ValueError, TypeError, KeyError, RecursionError, subprocess.SubprocessError) as error:
        print(f"FAIL Policy v7 replay: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
