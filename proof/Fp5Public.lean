import Fp5Witness

namespace Fp5

-- Public projection of Fp5.fp5_parser_with_witness (Fp5Certificate.lean, Fp5Witness.lean),
-- which stays in the same artifact and is kernel-checked with it. The full canonical
-- statement (35,697 bytes) exceeds the 32,768-byte Policy v7 cap, so this theorem exports
-- exactly: BlockContract at the N=64 production layout (Block.productionCoefficients,
-- bytes = 1280, dst = 0x5600), with all of its premises and clauses, and the 1280-byte
-- production success witness of ParserWitness. Parser semantics are unchanged.
def ProductionParser : Prop :=
  ∀ (setup : Setup) (mem : Bytes) (a : List UInt8) (ptr endPtr : Nat),
    setup.q < 56 → ptr ≤ endPtr → endPtr ≤ a.length → a.length < U → ptr+1280 < U →
    ((parseBlock Block.productionCoefficients setup mem a ptr endPtr).isSome = true ↔
      ptr+1280 ≤ endPtr ∧ ∀ s : Fin 64, canonical (calldata a) (ptr+20*s.val)) ∧
    ∀ out, parseBlock Block.productionCoefficients setup mem a ptr endPtr = some out →
      out.nextPtr = ptr+1280 ∧
      out.words = (List.range' 0 64).map (fun s => be (calldata a) (ptr+20*s) 20) ∧
      ∀ s < 64, ∀ k < 32, out.memory (0x5600+32*s+k) =
        if k < 12 then 0 else calldata a (ptr+20*s+(k-12))

-- Zero setup and memory, 1280 zero calldata bytes, ptr = 0, endPtr = 1280.
def ProductionWitness : Prop :=
  (parseBlock Block.productionCoefficients ⟨0, 0, 0, 0, 0⟩ (fun _ => 0)
    (List.replicate 1280 0) 0 1280).isSome = true

theorem fp5_production_parser : ProductionParser ∧ ProductionWitness :=
  ⟨fun setup mem a ptr endPtr =>
    fp5_parser_with_witness.1.2.2 Block.productionCoefficients setup mem a ptr endPtr,
   fp5_parser_with_witness.2.2.2.2.2.2.2.2.2.2.2⟩

end Fp5

#print axioms Fp5.fp5_production_parser
