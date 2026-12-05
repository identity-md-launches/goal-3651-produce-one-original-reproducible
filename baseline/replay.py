"""Verify the pinned inputs and replay the historical WHIR parser offline."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "baseline"
DATA = BASELINE / "data"
DIGESTS = {
    "LICENSE": "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30",
    "LeanPcs8288Verifier.sol": "7f16f6a2ab3fdbfc4f44374a4a2c29a448acf37f0794e94bf5567c4dbd255e98",
    "WhirVerifierSpec.lean": "f66eb2efe80224b6ddba9f7a7a64fe8e90c6ac100ab96a801d06c5e4a7ea9c5e",
    "koalabear5.mjs": "7689add1115abc36c61a5516cc65186f3decff5bd1d7d070bbefab6d3a9a100f",
    "vectors.json": "8c147282a6560a2efa85d541c676f470f7608dd885bd34b7d62c186cf5769415",
}


def verify_data():
    expected_manifest = "".join(f"{digest}  {name}\n" for name, digest in DIGESTS.items())
    if (DATA / "SHA256SUMS").read_bytes() != expected_manifest.encode("ascii"):
        raise ValueError("Pinned digest list mismatch")
    for name, digest in DIGESTS.items():
        if hashlib.sha256((DATA / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Pinned digest mismatch: {name}")
    print(f"PASS {len(DIGESTS)} pinned upstream file digests", flush=True)


def check_js(slots, canonical):
    loads = [slot.hex() + suffix * 12 for slot in slots for suffix in ("00", "ff")]
    result = subprocess.run(
        ["node", "baseline/check_predicate.mjs"], cwd=ROOT, check=True,
        input="\n".join(loads) + "\n", text=True, stdout=subprocess.PIPE,
    )
    outcomes = result.stdout.splitlines()
    assert len(outcomes) == len(loads)
    for i, slot in enumerate(slots):
        expected = str(int(canonical(slot)))
        if outcomes[2*i:2*i+2] != [expected, expected]:
            raise ValueError(f"JS predicate disagreed with the byte-slice oracle on slot {i}: {slot.hex()}")
    print(f"PASS {len(outcomes)} JS comparisons on {len(slots)} words with zero and changed suffixes", flush=True)


def main():
    if not __debug__:
        raise ValueError("Run with Python assertions enabled")
    sys.dont_write_bytecode = True
    verify_data()
    from fp5_baseline import FIXTURE_COUNT, canonical, generate

    sys.path.insert(0, str(ROOT))
    from tools.proof import BUILD, resolve_lean_bin

    subprocess.run([sys.executable, "tools/proof.py"], cwd=ROOT, check=True)
    fixtures, words = generate()
    check_js(words, canonical)
    path = BUILD / "fp5-baseline-fixtures.txt"
    path.write_text("\n".join(fixtures) + "\n", encoding="ascii")
    assert len(path.read_bytes().splitlines()) == FIXTURE_COUNT
    print(f"Wrote {FIXTURE_COUNT} Lean replay fixtures to {path.relative_to(ROOT)}", flush=True)
    subprocess.run(
        [str(resolve_lean_bin() / "lean"), "--trust=0", "--run",
         "baseline/Fp5Review.lean", str(path.relative_to(ROOT))],
        cwd=ROOT, env=dict(os.environ, LEAN_PATH=str(BUILD)), check=True,
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
