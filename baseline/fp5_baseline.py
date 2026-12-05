"""Reproduce the parser expressions on the pinned vectors using Python 3 stdlib."""
import json
from pathlib import Path
import re

DATA = Path(__file__).resolve().parent / "data"
SOURCE = (DATA / "LeanPcs8288Verifier.sol").read_text()
SPEC = (DATA / "WhirVerifierSpec.lean").read_text()
VECTORS = json.loads((DATA / "vectors.json").read_text())

P, BIAS, SIGN = (int(re.search(rf"constant {name} = ([\da-fx]+);", SOURCE)[1], 0)
                 for name in ("P", "BIAS5", "SIGN5"))
assert P == int(re.search(r"def koalaBearPrime : Nat := (\d+)", SPEC)[1])
assert P == (1 << 31) - (1 << 24) + 1
assert "(w >>> 160) = 0" in SPEC
assert "∀ i : Fin 5, ((w >>> (32 * i.val)) &&& 0xffffffff).toNat < koalaBearPrime" in SPEC
assert BIAS == sum(((1 << 24) - 1) << (32*j) for j in range(5))
assert SIGN == sum(1 << (32*j+31) for j in range(5))
expression = "or(and(w, SIGN5), and(add(w, BIAS5), SIGN5))"
assert SOURCE.count(expression) == 3
assert "nextPtr := add(ptr, 20)" in SOURCE
assert "w := shr(96, calldataload(ptr))" in SOURCE
assert "if gt(nextPtr, endPtr) { leave }" in SOURCE
for fragment in (
    "if gt(add(cdPtr, byteLen), cdEnd)",
    "calldatacopy(0x5e20, cdPtr, byteLen)",
    "shr(96, mload(add(0x5e20, mul(i, 20))))",
    "mstore(add(0x5600, shl(5, i)), w)",
    "if gt(add(cdPtr, 320), cdEnd)",
    "calldatacopy(0x100, cdPtr, 320)",
    "shr(96, mload(add(0x100, mul(m, 20))))",
    "mstore(add(0x240, shl(5, m)), w)",
):
    assert fragment in SOURCE

FIXTURE_COUNT = 1864
JS_WORD_COUNT = 19264


def canonical(slot):
    """Byte-slice oracle for the spec on words with zero high 96 bits."""
    assert len(slot) == 20
    return all(int.from_bytes(slot[i:i+4], "big") < P for i in range(0, 20, 4))


def packed(load):
    word = int.from_bytes(load.ljust(32, b"\0"), "big") >> 96
    return word, ((word & SIGN) | (((word + BIAS) % (1 << 256)) & SIGN)) == 0

def scalar(data, ptr, end):
    return (*packed(data[ptr:ptr+32]), ptr+20) if ptr+20 <= end else (0, False, ptr+20)

def block(data, ptr, end, size, tail):
    if ptr+20*size > end:
        return None
    src, dst = (0x100, 0x240) if size == 16 else (0x5e20, 0x5600)
    mem = bytearray(b"\xa5" * 0x7000)
    mem[src+20*size:src+20*size+12] = tail
    mem[src:src+20*size] = data[ptr:ptr+20*size]
    for i in range(size):
        word, good = packed(mem[src+20*i:src+20*i+32])
        if not good:
            return None
        mem[dst+32*i:dst+32*i+32] = word.to_bytes(32, "big")
    return bytes(mem[dst:dst+32*size]), ptr+20*size

def boundary(fixture):
    for lane in range(5):
        for limb in (0, P-1, P, (1 << 31)-1, 1 << 31, (1 << 32)-1):
            values = [P-1, 1, P-2, 0, 256]
            values[4-lane] = limb
            slot = b"".join(x.to_bytes(4, "big") for x in values)
            expected = (int.from_bytes(slot, "big"), canonical(slot), 23)
            assert expected[1] == (limb < P)
            fixture("s", slot, limb < P)
            for n in (1, 16, 64):
                fixture(str(n), bytes(20*(n-1)) + slot, limb < P)
            for suffix in (b"", b"\xff"*12):
                data = b"hdr" + slot + suffix
                assert scalar(data, 3, 23) == expected
                assert scalar(data, 3, 22) == (0, False, 23)
                for n in (1, 16, 64):
                    block_data = b"hdr" + bytes(20*(n-1)) + slot + suffix
                    end = 3+20*n
                    expected_block = (bytes(32*(n-1)+12)+slot, end) if limb < P else None
                    assert block(block_data, 3, end, n, suffix.ljust(12, b"\0")) == expected_block
                    assert block(block_data, 3, end-1, n, b"\xff"*12) is None
    print("PASS five-lane boundary, suffix, and exact/short bounds for scalar and N=1,16,64")

def walk(fixture):
    # Wire order cross-checked against PR #32's walk in whir-round0-leaf-width-audit.md.
    cases = {"m1Toy": ((4, 3, 2), 0, 1), "mca128": ((36, 27, 22), 6, 5),
             "johnson128": ((56, 45, 37), 6, 5)}
    vector_count = leaf_count = coefficient_count = scalar_count = 0
    for profile, (queries, final_vars, count) in cases.items():
        assert len(VECTORS[profile]) == count
        for key, entry in sorted(VECTORS[profile].items(), key=lambda row: int(row[0])):
            data = bytes.fromhex(entry["whirProofHex"].removeprefix("0x"))
            assert len(data) == entry["whirProofBytes"]
            cursor = 0

            def take(n):
                nonlocal cursor
                assert cursor+n <= len(data)
                value = data[cursor:cursor+n]
                cursor += n
                return value

            def read_scalar():
                nonlocal scalar_count
                start = cursor
                slot = take(20)
                assert canonical(slot)
                assert scalar(data, start, len(data)) == (int.from_bytes(slot, "big"), True, cursor)
                fixture("s", slot)
                scalar_count += 1

            def read_block(size):
                start = cursor
                slots = [take(20) for _ in range(size)]
                assert all(canonical(slot) for slot in slots)
                expected = b"".join(slot.rjust(32, b"\0") for slot in slots)
                assert block(data, start, len(data), size, b"\xff"*12) == (expected, cursor)
                fixture(str(size), b"".join(slots))

            take(32)
            read_scalar()
            for round_idx, q in enumerate(queries):
                for _ in range(12):
                    read_scalar()
                if round_idx < 2:
                    take(32)
                    read_scalar()
                else:
                    read_block(1 << final_vars)
                    coefficient_count += 1 << final_vars
                take(8)
                for _ in range(q):
                    read_block(16)
                    leaf_count += 16
                siblings = int.from_bytes(take(2), "big")
                take(32*siblings)
            for _ in range(3*final_vars):
                read_scalar()
            assert cursor == len(data), (profile, key, cursor)
            vector_count += 1
        print(f"PASS {profile}: {len(VECTORS[profile])} vectors")
    assert (vector_count, leaf_count, coefficient_count, scalar_count) == (11, 17984, 641, 609)
    print(f"PASS {vector_count} exact layouts, {leaf_count} leaf slots, "
          f"{coefficient_count} coefficient slots, {scalar_count} scalar slots")


def generate():
    fixtures = []
    words = []

    def fixture(tag, raw, good=True):
        fixtures.append(f"{tag} {int(good)} {raw.hex()}")

    def boundary_fixture(tag, raw, good):
        fixture(tag, raw, good)
        if tag == "s":
            words.append(raw)

    def historical_fixture(tag, raw):
        fixture(tag, raw)
        words.extend(raw[i:i+20] for i in range(0, len(raw), 20))

    boundary(boundary_fixture)
    walk(historical_fixture)
    assert len(fixtures) == FIXTURE_COUNT
    assert len(words) == JS_WORD_COUNT
    return fixtures, words
