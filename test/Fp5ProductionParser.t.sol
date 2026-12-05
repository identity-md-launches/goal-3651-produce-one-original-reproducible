// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

/// EVM regression harness for the MIT coefficient loop in LeanPcs8288Verifier.sol.
/// The wrapper supplies the production profile and checks the theorem's physical slice premises.
contract Fp5ProductionParserTest {
    uint256 internal constant P = 2130706433;
    uint256 internal constant SIGN5 = 0x0000000000000000000000008000000080000000800000008000000080000000;
    uint256 internal constant BIAS5 = 0x00000000000000000000000000ffffff00ffffff00ffffff00ffffff00ffffff;

    function readProduction(bytes calldata input, uint256 start, uint256 end)
        external
        pure
        returns (uint256, uint256[64] memory)
    {
        require(start <= end && end <= input.length);
        assembly {
            function fail(code) {
                mstore(0x00, shl(224, code))
                revert(0x00, 4)
            }
            let cdPtr := add(input.offset, start)
            mstore(0xa60, 6)
            mstore(0x7e0, add(input.offset, end))
            let numFinal := shl(mload(0xa60), 1)
            let byteLen := mul(numFinal, 20)
            let cdEnd := mload(0x7e0)
            if gt(add(cdPtr, byteLen), cdEnd) { fail(0x82880009) }
            mstore(0x5e00, mload(0x860))
            calldatacopy(0x5e20, cdPtr, byteLen)
            mstore(0x860, keccak256(0x5e00, add(32, byteLen)))
            for { let i := 0 } lt(i, numFinal) { i := add(i, 1) } {
                let w := shr(96, mload(add(0x5e20, mul(i, 20))))
                if or(and(w, SIGN5), and(add(w, BIAS5), SIGN5)) { fail(0x82880009) }
                mstore(add(0x5600, shl(5, i)), w)
            }
            cdPtr := add(cdPtr, byteLen)
            // ABI return a relative cursor followed by the 64 stored words.
            mstore(0x55e0, sub(cdPtr, input.offset))
            return(0x55e0, 2080)
        }
    }

    function testExactEndAndOrderedStores() public view {
        uint256 start = 3;
        uint256 end = start + 1280;
        bytes memory input = new bytes(end + 12);
        uint256[64] memory expected;
        for (uint256 s; s < 64; s++) {
            for (uint256 lane; lane < 5; lane++) {
                uint32 limb = uint32(P - 1 - 5 * s - lane);
                expected[s] = expected[s] << 32 | limb;
                for (uint256 k; k < 4; k++) {
                    input[start + 20 * s + 4 * lane + k] = bytes4(limb)[k];
                }
            }
        }
        for (uint256 k = end; k < input.length; k++) {
            input[k] = 0xff;
        }
        (uint256 next, uint256[64] memory decoded) = this.readProduction(input, start, end);
        require(next == end && keccak256(abi.encode(decoded)) == keccak256(abi.encode(expected)));
    }

    function testZeroWitness() public view {
        (uint256 next, uint256[64] memory words) = this.readProduction(new bytes(1280), 0, 1280);
        require(next == 1280);
        for (uint256 s; s < 64; s++) {
            require(words[s] == 0);
        }
    }

    function expectParserRejection(bytes memory input, uint256 end) private view {
        try this.readProduction(input, 0, end) {
            revert("unexpected parser acceptance");
        } catch (bytes memory reason) {
            require(reason.length == 4 && bytes4(reason) == 0x82880009);
        }
    }

    function testShortAndLateInvalid() public view {
        bytes memory input = new bytes(1280);
        expectParserRejection(input, 1279);
        expectParserRejection(new bytes(1279), 1279);
        for (uint256 k; k < 4; k++) {
            input[1276 + k] = bytes4(uint32(P))[k];
        }
        expectParserRejection(input, 1280);
        input[1276] = 0xff;
        expectParserRejection(input, 1280);
    }

    function testFuzzFiveLimbPredicate(uint8 position, bytes20 slot) public view {
        bytes memory input = new bytes(1280);
        uint256 s = uint256(position) % 64;
        for (uint256 k; k < 20; k++) {
            input[20 * s + k] = slot[k];
        }
        uint160 w = uint160(slot);
        for (uint256 lane; lane < 5; lane++) {
            if (uint32(w >> (32 * lane)) >= P) {
                expectParserRejection(input, 1280);
                return;
            }
        }
        (uint256 next, uint256[64] memory words) = this.readProduction(input, 0, 1280);
        require(next == 1280 && words[s] == uint256(w));
    }
}
