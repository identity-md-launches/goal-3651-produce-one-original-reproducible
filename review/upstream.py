"""Read-only comparison and overlap scan in a Git object store containing the pinned heads."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
BASE = "228432a314d98b8da7e27be35ec46505bfd7c094"
REPAIR = "4f856d4fbe2f9e253cac58a9ac6476ecbe6caa82"
PREFIX = "baselines/evm-leanpcs-verifier/"
SOL = PREFIX + "contracts/LeanPcs8288Verifier.sol"
SPEC = PREFIX + "lean/WhirVerifierSpec.lean"
# Search all versions, including source embedded in JSON. Report unique blob hits.
PATTERNS = {
    "export/model": r"fp5_production_parser|fp5_parser_certificate|ProductionParser|parseBlock",
    "reader/mask": r"readFp5|isCanonicalPackedFp5|isValidPackedFp5|SIGN5|BIAS5",
    "wire/coefficient": r"canonical.{0,30}(proof.word|coefficien|limb)|coefficient.{0,30}(mem|pars|canonic)",
    "nearby": r"sampleFp5|VerifiedHorner|RepairedRefinement",
}


def coefficient_block(text):
    lines = text.splitlines(keepends=True)
    start, = [i for i, line in enumerate(lines) if b"if eq(r, 2) {" in line
              and b"let numFinal :=" in lines[i+1]]
    stop = next(i for i in range(start, len(lines)) if b"cdPtr := add(cdPtr, byteLen)" in lines[i])
    return start+1, stop+2, b"".join(lines[start:stop+2])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("git_dir", help="bare repository or object directory for git --git-dir")
    git_dir = parser.parse_args().git_dir

    def git(*args):
        return subprocess.check_output(["git", "--git-dir", git_dir, *args])

    refs = {ref: rev for rev, ref in (line.split() for line in
            (HERE / "upstream-refs.tsv").read_text().splitlines())}
    main_rev = refs["refs/heads/main"]
    original = (HERE.parent / "baseline/data/LeanPcs8288Verifier.sol").read_bytes()
    _, _, target = coefficient_block(original)
    constants = rb"uint256 internal constant (?:P|BIAS5|SIGN5) = [^;]+;"
    for rev in [BASE, REPAIR, main_rev]:
        sol = git("show", f"{rev}:{SOL}")
        first, last, block = coefficient_block(sol)
        if block != target or re.findall(constants, sol) != re.findall(constants, original):
            raise ValueError(f"coefficient loop or constants changed at {rev}")
        spec = git("show", f"{rev}:{SPEC}")
        body = spec.split(b"def W3B_VerifierBytecodeRefinement", 1)[1].split(b"\n-- ===", 1)[0]
        tied = b"s0.calldata = encodeCall depsHash claimCount whirProof" in body
        if tied != (rev != BASE) or (b"res.success = specVerify depsHash" in body) != tied:
            raise ValueError(f"unexpected specification at {rev}")
        print(f"{rev} Solidity {sha256(sol).hexdigest()} lines {first}-{last} "
              f"block {len(block)} B {sha256(block).hexdigest()} spec {sha256(spec).hexdigest()} bound={tied}")

    blobs = {}
    for rev in refs.values():
        tree = git("ls-tree", "-r", rev, "--", "research", SOL, SPEC, PREFIX+"src/koalabear5.mjs")
        for line in tree.decode().splitlines():
            meta, path = line.split("\t", 1)
            if meta.startswith("100") and path.endswith((".json", ".lean", ".mjs", ".sol", ".md")):
                blobs.setdefault(meta.split()[-1], path)
    patterns = {k: re.compile(v.encode(), re.I) for k, v in PATTERNS.items()}
    counts = dict.fromkeys(patterns, 0)
    for oid, path in sorted(blobs.items(), key=lambda item: (item[1], item[0])):
        content = git("cat-file", "blob", oid)
        hits = [k for k, p in patterns.items() if p.search(content)]
        for k in hits:
            counts[k] += 1
        if hits:
            print(oid, path, ", ".join(hits))
    print(f"{len(refs)} refs, {len(blobs)} distinct blobs, hits {json.dumps(counts)}")


if __name__ == "__main__":
    main()
