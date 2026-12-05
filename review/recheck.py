#!/usr/bin/env python3
"""Rebuild and challenge the reviewed WHIR parser from a clean hash-pinned snapshot."""
import hashlib
import json
import os
from pathlib import Path
import re
from itertools import product
import shlex
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = "research/artifacts/whir-fp5-proof-parser.json"
DIGEST = "8cd3472c6c2e91b90e0ffc0712a903fdfa219702be4884557bd58a2743f88109"
DRAFT = "research/submissions/whir-fp5-proof-parser.json"
DRAFT_DIGEST = "f76857e7116c52610c45b5b467591082bb96e748b627d4192ff0a342658711ea"
SOURCE_PIN = "40fc10b02c6f9e8d4b9b077301583187d91f6093"
SOURCE_REPO = "https://github.com/identity-md-launches/goal-3651-produce-one-original-reproducible"
YUL_DIGEST = "7f16f6a2ab3fdbfc4f44374a4a2c29a448acf37f0794e94bf5567c4dbd255e98"
THEOREM = "Fp5.fp5_production_parser"
AXIOMS = {"Classical.choice", "Quot.sound", "propext"}


def require(condition, finding):
    if not condition:
        raise ValueError(finding)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(command, cwd, env, *, expected=0, diagnostic=None):
    print("$", shlex.join(command), flush=True)
    started = time.monotonic()
    result = subprocess.run(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, timeout=600)
    if result.stdout:
        print(result.stdout.rstrip().replace(str(cwd) + "/", ""), flush=True)
    print(f"exit {result.returncode} ({time.monotonic() - started:.2f}s)", flush=True)
    require(result.returncode == expected, f"unexpected exit for {shlex.join(command)}")
    if diagnostic:
        require(re.search(diagnostic, result.stdout), f"missing expected diagnostic: {diagnostic}")
    return result.stdout


def snapshot(work):
    # A corrected checkout can be an offline import without the old Git objects.
    for line in (ROOT / "review/replay-inputs.sha256").read_text().splitlines():
        digest, path = line.split("  ", 1)
        raw = (ROOT / path).read_bytes()
        require(sha(raw) == digest, f"review input changed: {path}")
        target = work / path
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_bytes(raw)
    print("PASS reconstructed hash-pinned replay inputs", flush=True)


def check_handoff(work):
    handoff = (work / "docs/HANDOFF.md").read_text()
    for path, size, digest in ((ARTIFACT, 29263, DIGEST), (DRAFT, 7968, DRAFT_DIGEST)):
        raw = (work / path).read_bytes()
        require(len(raw) == size and sha(raw) == digest, f"unexpected size or digest: {path}")
        require(f"| `{path}` | {size:,} | `{digest}` |" in handoff, f"handoff differs: {path}")
        print(f"Handoff {path}: {size} B SHA-256 {digest}")
    draft = json.loads((work / DRAFT).read_bytes())
    evidence = draft["evidence"]
    require(evidence["artifact_path"] == "research/artifacts/whir-fp5-proof-parser.json",
            "draft evidence points to the wrong upstream artifact")
    reproduce = evidence["reproduce"]
    discovery = draft["provenance"]["discovery_basis"]
    tree = f"{SOURCE_REPO}/tree/{SOURCE_PIN}"
    prior_work = f"{SOURCE_REPO}/blob/{SOURCE_PIN}/docs/PRIOR-WORK.md"
    require(all(token in reproduce for token in (
        tree, "from the repository root", "python3 submission/package.py --check",
        DIGEST, "historical draft",
    )), "draft reproduction locator or instructions differ")
    require(prior_work in discovery and (work / "docs/PRIOR-WORK.md").is_file(),
            "prior-work locator or archived input is missing")
    print(f"PASS immutable reproduction and prior-work locators at {SOURCE_PIN}")


def check_package_controls(work, env):
    # Change only the isolated copy. Each corruption must fail before kernel execution.
    for path, diagnostic in ((ARTIFACT, "committed proof artifact"), (DRAFT, "differs from the regenerated draft"),
                             ("proof/Fp5Public.lean", "source digest mismatch")):
        target = work / path
        original = target.read_bytes()
        target.write_bytes(original + b"\n")
        try:
            run(["python3", "submission/package.py", "--check-files"], work, env,
                expected=1, diagnostic=diagnostic)
        finally:
            target.write_bytes(original)


def check_yul(work):
    source = (work / "baseline/data/LeanPcs8288Verifier.sol").read_bytes()
    require(sha(source) == YUL_DIGEST, "wrong pinned Yul bytes")
    yul = source.decode()
    constants = {}
    for key in ("P", "SIGN5", "BIAS5"):
        constants[key] = int(re.search(rf"constant {key} = ([\da-fx]+);", yul)[1], 0)
    p = constants["P"]
    require(p == 2**31 - 2**24 + 1, "wrong KoalaBear prime")
    require(constants["SIGN5"] == sum(2**(31 + 32*j) for j in range(5)), "wrong SIGN5")
    require(constants["BIAS5"] == sum((2**31-p) << (32*j) for j in range(5)), "wrong BIAS5")
    start = yul.index("function readFp5(ptr")
    stop = yul.index("\n            }", start)
    scalar = yul[start:stop]
    mask = "or(and(w, SIGN5), and(add(w, BIAS5), SIGN5))"
    ordered = (
        (scalar, ("add(ptr, 20)", "gt(nextPtr, endPtr)", "shr(96, calldataload(ptr))", mask, "good := 1")),
        (yul[yul.index("let numFinal :="):], (
            "shl(mload(0xa60), 1)", "mul(numFinal, 20)", "gt(add(cdPtr, byteLen), cdEnd)",
            "mstore(0x5e00, mload(0x860))", "calldatacopy(0x5e20, cdPtr, byteLen)",
            "mstore(0x860, keccak256(0x5e00, add(32, byteLen)))", "lt(i, numFinal)",
            "shr(96, mload(add(0x5e20, mul(i, 20))))", mask,
            "mstore(add(0x5600, shl(5, i)), w)", "cdPtr := add(cdPtr, byteLen)")),
        (yul[yul.index("// Read leaves, hash leaves, fold cosets"):], (
            "lt(q, numQ)", "gt(add(cdPtr, 320), cdEnd)", "calldatacopy(0x100, cdPtr, 320)",
            "keccak256(0x100, 320)", "mstore(add(0x3800, shl(5, q)), qIdx)",
            "mstore(add(0x4200, shl(5, q)), leafHash)", "lt(m, 16)",
            "shr(96, mload(add(0x100, mul(m, 20))))", mask,
            "mstore(add(0x240, shl(5, m)), w)", "cdPtr := add(cdPtr, 320)", "foldCoset4")),
    )
    for source_section, fragments in ordered:
        cursor = 0
        for fragment in fragments:
            where = source_section.find(fragment, cursor)
            require(where >= 0, f"Yul operation missing or out of order: {fragment}")
            cursor = where + len(fragment)
    calls = re.findall(r"\blet \w+, \w+, (\w+) := readFp5\([^\n]+\)\s*if iszero\(\1\)", yul)
    require(len(calls) == yul.count(":= readFp5(") == 8, "scalar caller flag inventory")
    sign, bias = constants["SIGN5"], constants["BIAS5"]
    for lanes in product((0, 1, p-1, p, 2**31-1, 2**31, 0xff000001, 0xffffffff), repeat=5):
        word = int.from_bytes(b"".join(v.to_bytes(4, "big") for v in lanes), "big")
        accepted = ((word & sign) | (((word + bias) % 2**256) & sign)) == 0
        require(accepted == all(v < p for v in lanes), f"Yul boundary mask disagreement: {lanes}")
    raw_sign_trap = 0xff000001 << 128
    require(raw_sign_trap & sign and ((raw_sign_trap + bias) & sign) == 0,
            "raw-sign control no longer discriminates")
    print("PASS pinned Yul digest, constants, scalar/coefficients/leaf operation order, eight scalar flag checks and 32768 boundary masks")


PROPOSITION = """
open @NS@.Fp5

example : P = 2130706433 ∧ U = 2^256 ∧
    Block.productionCoefficients.count = 64 ∧
    Block.productionCoefficients.src = 0x5e20 ∧
    Block.productionCoefficients.dst = 0x5600 := by decide

example (a : List UInt8) (ptr : Nat) :
    canonical (calldata a) ptr =
      (∀ j : Fin 5, be (calldata a) (ptr + (16 - 4*j.val)) 4 < 2130706433) := rfl

example :
    (∀ (setup : Setup) (mem : Bytes) (a : List UInt8) (ptr stop : Nat),
      setup.q < 56 → ptr ≤ stop → stop ≤ a.length → a.length < 2^256 → ptr + 1280 < 2^256 →
      ((parseBlock Block.productionCoefficients setup mem a ptr stop).isSome = true ↔
        ptr + 1280 ≤ stop ∧
          ∀ s : Fin 64, ∀ j : Fin 5,
            be (calldata a) (ptr + 20*s.val + (16-4*j.val)) 4 < 2130706433) ∧
      ∀ out, parseBlock Block.productionCoefficients setup mem a ptr stop = some out →
        out.nextPtr = ptr + 1280 ∧
        out.words = (List.range' 0 64).map (fun s => be (calldata a) (ptr + 20*s) 20) ∧
        ∀ s < 64, ∀ k < 32, out.memory (0x5600 + 32*s + k) =
          if k < 12 then 0 else (a[ptr+20*s+(k-12)]?).getD 0) ∧
    (parseBlock Block.productionCoefficients ⟨0, 0, 0, 0, 0⟩ (fun _ => 0)
      (List.replicate 1280 0) 0 1280).isSome = true :=
  @NS@.Fp5.fp5_production_parser

#print axioms @NS@.Fp5.fp5_production_parser
"""


REGRESSION = """
open @NS@.Fp5

def checkSlot (out : BlockResult) (dst s : Nat) (slot : List UInt8) : Bool :=
  out.words[s]? == some (slot.foldl (fun w b => 256*w + b.toNat) 0) &&
    (List.replicate 12 (0 : UInt8) ++ slot).zipIdx.all
      (fun (b, k) => out.memory (dst + 32*s + k) == b)

def checkBlock (b : Block) (count dst : Nat) (slots : List (List UInt8)) : Bool := Id.run do
  let clean := slots.flatten
  let header : List UInt8 := [233, 218, 207]
  let suffix := List.replicate 12 (255 : UInt8)
  let a := header ++ clean
  let stop := 3 + 20*count
  let setup : Setup := ⟨55, 999, 234, 123, 45⟩
  let dirty : Bytes := fun i => UInt8.ofNat (1 + i % 255)
  let parse (d : List UInt8) (e : Nat) := parseBlock b setup dirty d 3 e
  let badPrime := header ++ clean.take (20*count-4) ++ [127, 0, 0, 1] ++ suffix
  let badSign := header ++ clean.take (20*(count-1)) ++ [255, 0, 0, 1] ++
    List.replicate 16 0 ++ suffix
  unless (parse (a ++ suffix) (stop-1)).isNone &&
         (parse (a.take (stop-1)) (stop-1)).isNone &&
         (parse badPrime stop).isNone && (parse badSign stop).isNone do return false
  for input in [a, a ++ suffix] do
    let some out := parse input stop | return false
    unless out.nextPtr == stop && out.words.length == count &&
        slots.zipIdx.all (fun (slot, s) => checkSlot out dst s slot) do return false
  return true

def reviewSlot (i : Nat) : List UInt8 :=
  [1, 2, 3, UInt8.ofNat i, 17, 18, 19, 20, 33, 34, 35, 36,
   49, 50, 51, 52, 127, 0, 0, 0]

def main : IO Unit := do
  let a : List UInt8 := [250, 249, 248] ++ reviewSlot 23
  let suffix := List.replicate 12 (255 : UInt8)
  let word := @WORD@
  let invalid : List UInt8 := [250, 249, 248, 255, 0, 0, 1] ++ List.replicate 16 0
  unless readFp5 a 3 23 == (word, 23, 1) &&
      readFp5 (a ++ suffix) 3 23 == (word, 23, 1) &&
      readFp5 (a ++ suffix) 3 22 == (0, 23, 0) &&
      readFp5 (a.take 22) 3 22 == (0, 23, 0) &&
      readFp5 (invalid ++ suffix) 3 23 == (@BAD@, 23, 0) &&
      lane word 4 == 0x01020317 && lane word 0 == 0x7f000000 do
    throw (IO.userError "scalar return/endianness regression")
  for (b, count, dst) in [(Block.demoCoefficients, 1, 0x5600),
      (Block.leaf, 16, 0x240), (Block.productionCoefficients, 64, 0x5600)] do
    unless checkBlock b count dst ((List.range count).map reviewSlot) do
      throw (IO.userError s!"block regression at count {count}")
  IO.println "PASS scalar returns and lane order; 1/16/64 blocks: exact end, physical and logical short input, nonzero suffix, late bad prime and raw sign, ordered words and all 2592 destination bytes per suffix variant"
"""


def check_serialized_type(proof, namespace):
    """Inspect the theorem declaration in the export given to the six kernels."""
    names = {0: ()}
    expressions = {}
    selected = tuple(f"{namespace}.{THEOREM}".split("."))
    matches = []
    for line in proof.splitlines():
        row = json.loads(line)
        if "in" in row:
            leaf = row.get("str", row.get("num"))
            names[row["in"]] = names[leaf["pre"]] + (leaf.get("str", leaf.get("i")),)
        elif "ie" in row:
            expressions[row["ie"]] = row
        elif "thm" in row and names[row["thm"]["name"]] == selected:
            matches.append(row["thm"])
    require(len(matches) == 1, "selected theorem missing or duplicated in serialized proof")
    outer = expressions[matches[0]["type"]]["app"]
    inner = expressions[outer["fn"]]["app"]
    operands = [inner["fn"], inner["arg"], outer["arg"]]
    constants = [names[expressions[i]["const"]["name"]] for i in operands]
    require(constants == [("And",), (namespace, "Fp5", "ProductionParser"),
                          (namespace, "Fp5", "ProductionWitness")],
            f"unexpected serialized conjunction: {constants}")


def check_export(work, env):
    raw = (work / ARTIFACT).read_bytes()
    require(sha(raw) == DIGEST, "candidate artifact digest changed; review required")
    bundle = json.loads(raw)
    require(bundle["theorem"] == THEOREM and bundle["version"] == 2 and
            bundle["imports"] == bundle["dependencies"] == [], "wrong artifact envelope")
    print(f"Candidate SHA-256 {DIGEST}, {len(raw)} B, source {len(bundle['source'].encode())} B")
    run(["python3", "baseline/replay.py"], work, env)
    run(["python3", "submission/package.py", "--check"], work, env)
    namespace = f"B_{DIGEST}"
    build = Path("build/policy-v7") / DIGEST
    report = json.loads((work / build / f"report-{DIGEST}.json").read_text())
    for record in report["commands"]:
        command = shlex.join(record["command"]).replace(env["LEAN_BIN"] + "/", "")
        print(f"audit: {command.replace(str(work) + '/', '')} -> exit {record['exitCode']}")
    expected_wrapper = f"import Init\n\nnamespace {namespace}\n{bundle['source']}\nend {namespace}\n"
    require((work / build / "Candidate.lean").read_text() == expected_wrapper,
            "serialized-kernel wrapper does not contain the exact candidate source")
    # Import the same freshly built module that was passed to leanexport.
    check = build / "ReviewCheck.lean"
    (work / check).write_text("import Candidate\n" + PROPOSITION.replace("@NS@", namespace))
    compiled_env = dict(env, LEAN_PATH=str(work / build))
    shown = run(["lean", "--trust=0", str(check)], work, compiled_env)
    match = re.search(r"depends on axioms: \[([^\]]*)\]", shown)
    require(match and {name.strip() for name in match[1].split(",")} == AXIOMS, "unexpected public axiom closure")
    fixture = build / "ReviewRegression.lean"
    slot = bytes([1, 2, 3, 23, 17, 18, 19, 20, 33, 34, 35, 36, 49, 50, 51, 52, 127, 0, 0, 0])
    regression = REGRESSION.replace("@NS@", namespace).replace("@WORD@", str(int.from_bytes(slot, "big")))
    regression = regression.replace("@BAD@", str(0xff000001 << 128))
    (work / fixture).write_text("import Candidate\n" + regression)
    run(["lean", "--trust=0", "--run", str(fixture)], work, compiled_env)
    audit = json.loads((work / build / "audit.json").read_text())
    statement = audit["formal_statement"].encode()
    semantic = report["semanticAudit"]
    require("belowTrackGuidance" not in report["artifact"] and
            semantic["belowTrackGuidance"] == (len(statement) < 20000) and
            semantic["estimatedNativeEvidenceBytes"] == len(raw) + len(statement) + 3000,
            "misapplied compactness guidance or incorrect native evidence estimate")
    proof = (work / build / "proof.ndjson").read_bytes()
    check_serialized_type(proof, namespace)
    require(len(statement) == 24987 and sha(statement) ==
            "e56dacc5d6b86feb3ccafda490a027a5f1f06dc2aa2116e502a3314ed0d3808e",
            "rendered statement bytes changed")
    require(sha(proof) == "95a29086dfcd375bd2c68703bfd20297330c632e16bb261d44cd1deb25df9425",
            "serialized proof differs from the independently reviewed export")
    print(f"PASS serialized conjunction, literal public production proposition and physical success witness; "
          f"statement {len(statement)} B; export {len(proof)} B SHA-256 {sha(proof)}")


def mutations(work, env):
    controls = (
        ("prime", "Fp5Lanes", "2130706433", "2130706434", r"Fp5Lanes\.lean:125:4: error"),
        ("raw-sign", "Fp5Lanes", "(w &&& sign5) ||| ", "", r"Fp5Lanes\.lean:101:12: error"),
        ("scalar-exact", "Fp5Scalar", "nextPtr > endPtr", "nextPtr >= endPtr", r"Fp5Scalar\.lean:31:68: error"),
        ("block-exact", "Fp5Blocks", "nextPtr > endPtr", "nextPtr >= endPtr", r"Fp5Blocks\.lean:183:14: error"),
    )
    for label, module, old, new, error in controls:
        print(f"CONTROL {label}: {old!r} -> {new!r}", flush=True)
        source = (work / "proof" / f"{module}.lean").read_text()
        require(source.count(old) == 1, f"mutation anchor is ambiguous: {module}")
        target = Path("build/review-mutations") / label / f"{module}.lean"
        (work / target).parent.mkdir(parents=True)
        (work / target).write_text(source.replace(old, new))
        run(["lean", "--trust=0", str(target)], work, dict(env, LEAN_PATH=str(work / "build")),
            expected=1, diagnostic=error)


def main():
    release = ROOT / ".imd/fetch/lean"
    override = os.environ.get("LEAN_BIN")
    choices = [Path(override)] if override else [release / "lean-4.36.0-linux/bin", release / "bin"]
    lean_bin = next((p.resolve() for p in choices if (p / "lean").is_file()), None)
    require(lean_bin is not None, "pinned Lean 4.36.0 missing; provide LEAN_BIN")
    lib = lean_bin.parent / "lib"
    env = dict(os.environ, LEAN_BIN=str(lean_bin), LEAN_SYSROOT=str(lean_bin.parent),
               PATH=str(lean_bin) + os.pathsep + os.defpath + os.pathsep + os.environ.get("PATH", ""),
               LD_LIBRARY_PATH=os.pathsep.join(map(str, (lib / "lean", lib))),
               PYTHONDONTWRITEBYTECODE="1", LEAN_PATH="")
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="fp5-review-", dir=ROOT / "build") as path:
        work = Path(path)
        snapshot(work)
        check_handoff(work)
        check_package_controls(work, env)
        check_yul(work)
        check_export(work, env)
        mutations(work, env)
    print("PASS exact candidate independently rechecked; hosted ETHPQ validation NOT RUN")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"FAIL review: {error}")
