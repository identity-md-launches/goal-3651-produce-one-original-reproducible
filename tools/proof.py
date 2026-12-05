"""Offline build for the pinned KoalaBear5 parser proof."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LEAN_VERSION = "4.36.0"
LEAN_COMMIT = "611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9"

# SHA-256 of the UTF-8 files[].content fields in the verified seed artifact.
# Keep this order: each module imports the previous one.
SOURCE_HASHES = {
    "Fp5Lanes": "431fd972e11485ffbadf145b497271ce5bb571d6cc6d777b75c47ca439457770",
    "Fp5Loads": "f0ad9fda9eb287b7e0922c03c74df2f87b31a4e94d982f2d6fd92e7d79a32265",
    "Fp5Scalar": "1fb599d8eb0b6bd8b1fd4dcc961c8a8b744496ee79d53cbbfc4d6e84765c8dd5",
    "Fp5Blocks": "3015ed8c2926737660db06993cad3b2162669744b0960d7a5526d48f0a53a6ff",
    "Fp5Certificate": "11291d37284d563560e5f7f58c77a55fc6db40870133e5d90b9c575f8ecc71e4",
}
THEOREM = "Fp5.fp5_parser_certificate"
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def resolve_lean_bin() -> Path:
    """Return the release bin directory for this build and companion drivers."""
    override = os.environ.get("LEAN_BIN")
    fetched = ROOT / ".imd" / "fetch" / "lean"
    candidates = (
        (Path(override).expanduser(),)
        if override is not None
        else (fetched / f"lean-{LEAN_VERSION}-linux" / "bin", fetched / "bin")
    )
    for directory in candidates:
        if (directory / "lean").is_file() and os.access(directory / "lean", os.X_OK):
            return directory.resolve()
    raise ValueError("Lean executable missing. Set LEAN_BIN to the pinned release bin directory.")


def run_lean(lean: Path, args: list[str], env: dict[str, str]) -> str:
    result = subprocess.run(
        [str(lean), *args], cwd=ROOT, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    print(result.stdout, end="", flush=True)
    result.check_returncode()
    return result.stdout


def check_axioms(output: str) -> None:
    reports = re.findall(
        rf"^'{re.escape(THEOREM)}' depends on axioms: \[([^\]\n]*)\]$",
        output, re.MULTILINE,
    )
    if len(reports) != 1 or set(reports[0].split(", ")) != ALLOWED_AXIOMS:
        raise ValueError(f"Unexpected axiom report for {THEOREM}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", choices=["Fp5Witness"])
    target = parser.parse_args().target
    try:
        lean = resolve_lean_bin() / "lean"
        env = dict(os.environ, LEAN_PATH=str(BUILD))
        version = run_lean(lean, ["--version"], env)
        if not (
            version.startswith(f"Lean (version {LEAN_VERSION}, ")
            and f", commit {LEAN_COMMIT}, Release)" in version
        ):
            raise ValueError(f"Expected Lean {LEAN_VERSION} release at commit {LEAN_COMMIT}")

        for module, expected in SOURCE_HASHES.items():
            source = ROOT / "proof" / f"{module}.lean"
            if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
                raise ValueError(f"Seed source digest mismatch: proof/{source.name}")

        BUILD.mkdir(exist_ok=True)
        modules = list(SOURCE_HASHES)
        if target:
            modules.append(target)
        for module in modules:
            print(f"Compiling proof/{module}.lean", flush=True)
            output = run_lean(
                lean,
                ["--root=proof", "--trust=0", "-o", f"build/{module}.olean",
                 f"proof/{module}.lean"],
                env,
            )
            if module == "Fp5Certificate":
                check_axioms(output)
        return 0
    except subprocess.CalledProcessError as error:
        print(f"Lean failed with status {error.returncode}", file=sys.stderr)
        return error.returncode if error.returncode > 0 else 128 - error.returncode
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
