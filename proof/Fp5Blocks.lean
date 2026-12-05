import Fp5Scalar

namespace Fp5

-- Parser loops of LeanPcs8288Verifier.sol at the pin in Fp5Lanes.
-- The production profiles have the same coefficient count and layout.
abbrev Block := Fin 3

def Block.leaf : Block := 0
def Block.demoCoefficients : Block := 1
def Block.productionCoefficients : Block := 2

def Block.count (b : Block) : Nat :=
  if b = Block.leaf then 16 else if b = Block.demoCoefficients then 1 else 64

def Block.src (b : Block) : Nat := if b = Block.leaf then 0x100 else 0x5e20

def Block.dst (b : Block) : Nat := if b = Block.leaf then 0x240 else 0x5600

def Block.bytes (b : Block) : Nat := 20*b.count

theorem Block.separation (b : Block) :
    b.src+b.bytes ≤ b.dst ∨ b.dst+32*b.count ≤ b.src := by
  revert b
  decide

-- Only the values of the pre-loop Yul writes are parameters. Hashing and
-- query-index generation are outside the parser-block claim.
structure Setup where
  q : Nat
  queryIndex : Nat
  leafHash : Nat
  oldTranscript : Nat
  newTranscript : Nat

def prepare (b : Block) (setup : Setup) (mem data : Bytes) (ptr : Nat) : Bytes :=
  if b = Block.leaf then
    let mem := copyBytes mem data b.src ptr b.bytes
    let mem := storeWord mem (0x3800+32*setup.q) setup.queryIndex
    storeWord mem (0x4200+32*setup.q) setup.leafHash
  else
    let mem := storeWord mem 0x5e00 setup.oldTranscript
    let mem := copyBytes mem data b.src ptr b.bytes
    storeWord mem 0x860 setup.newTranscript

private theorem prepare_copied (b : Block) (setup : Setup) (mem data : Bytes)
    (ptr p : Nat) (hl : b.src ≤ p) (hr : p < b.src+b.bytes) :
    prepare b setup mem data ptr p = copyBytes mem data b.src ptr b.bytes p := by
  by_cases hb : b = Block.leaf
  · have hlo : 0x100 ≤ p := by simpa [Block.src, hb] using hl
    have hhi : p < 0x100+320 := by simpa [Block.src, Block.bytes, Block.count, hb] using hr
    simp only [prepare, hb, ↓reduceIte]
    rw [storeWord_outside _ _ _ _ (by omega), storeWord_outside _ _ _ _ (by omega)]
  · have hlo : 0x5e20 ≤ p := by simpa [Block.src, hb] using hl
    simp only [prepare, hb, ↓reduceIte]
    rw [storeWord_outside _ _ _ _ (by omega)]
    simp [copyBytes, hl, hr]

def Copied (b : Block) (mem data : Bytes) (ptr : Nat) : Prop :=
  ∀ p, b.src ≤ p → p < b.src+b.bytes → mem p = data (ptr+(p-b.src))

private theorem prepare_preserves (b : Block) (setup : Setup) (mem data : Bytes)
    (ptr : Nat) : Copied b (prepare b setup mem data ptr) data ptr := by
  intro p hl hr
  rw [prepare_copied b setup mem data ptr p hl hr]
  simp [copyBytes, hl, hr]

theorem store_preserves (b : Block) (mem data : Bytes) (ptr i w : Nat)
    (hi : i < b.count) (h : Copied b mem data ptr) :
    Copied b (storeWord mem (b.dst+32*i) w) data ptr := by
  intro p hl hr
  rw [storeWord_outside _ _ _ _ ?_, h p hl hr]
  rcases b.separation with hsep | hsep <;> omega

theorem block_load (b : Block) (mem data : Bytes) (ptr i : Nat)
    (hi : i < b.count) (h : Copied b mem data ptr) :
    loadWord mem (b.src+20*i) = be data (ptr+20*i) 20 := by
  have hoff : 20*i+20 ≤ b.bytes := by unfold Block.bytes; omega
  rw [← loadWord_copy mem data b.src ptr b.bytes (20*i) hoff]
  apply loadWord_congr
  intro p hl hr
  have hstart : b.src ≤ p := by omega
  have hend : p < b.src+b.bytes := by omega
  rw [h p hstart hend]
  simp [copyBytes, hstart, hend]

def scan (b : Block) (n i : Nat) (mem : Bytes) : Option (List Nat × Bytes) :=
  Nat.rec (motive := fun _ => Nat → Bytes → Option (List Nat × Bytes))
    (fun _ m => some ([], m))
    (fun _ remaining idx m =>
      let w := loadWord m (b.src+20*idx)
      if mask w = 0 then
        (remaining (idx+1) (storeWord m (b.dst+32*idx) w)).map (fun r => (w::r.1, r.2))
      else none)
    n i mem

@[simp] theorem scan_zero (b : Block) (i : Nat) (mem : Bytes) :
    scan b 0 i mem = some ([], mem) := rfl

theorem scan_succ (b : Block) (n i : Nat) (mem : Bytes) :
    scan b (n+1) i mem =
      let w := loadWord mem (b.src+20*i)
      if mask w = 0 then
        (scan b n (i+1) (storeWord mem (b.dst+32*i) w)).map (fun r => (w::r.1, r.2))
      else none := rfl

def expected (b : Block) (data : Bytes) (ptr : Nat) : Nat → Nat → Bytes → List Nat × Bytes
  | 0, _, mem => ([], mem)
  | n+1, i, mem =>
    let w := be data (ptr+20*i) 20
    let (ws, out) := expected b data ptr n (i+1) (storeWord mem (b.dst+32*i) w)
    (w::ws, out)

def ValidSlots (data : Bytes) (ptr i n : Nat) : Prop :=
  ∀ s : Fin n, canonical data (ptr+20*(i+s.val))

instance (data : Bytes) (ptr i n : Nat) : Decidable (ValidSlots data ptr i n) := by
  unfold ValidSlots
  infer_instance

private theorem validSlots_succ (data : Bytes) (ptr i n : Nat) :
    ValidSlots data ptr i (n+1) ↔ canonical data (ptr+20*i) ∧ ValidSlots data ptr (i+1) n := by
  constructor
  · intro h
    refine ⟨?_, ?_⟩
    · simpa using h ⟨0, by omega⟩
    · intro s
      have hh := h s.succ
      simpa only [Fin.val_succ, Nat.add_assoc, Nat.add_comm s.val 1] using hh
  · rintro ⟨h0, hs⟩ ⟨s, hsn⟩
    cases s with
    | zero => simpa
    | succ s =>
      have hh := hs ⟨s, by omega⟩
      simpa only [Nat.succ_eq_add_one, Nat.add_assoc, Nat.add_comm s 1] using hh

theorem scan_spec (b : Block) (data : Bytes) (ptr n i : Nat) (mem : Bytes)
    (hn : i+n ≤ b.count) (h : Copied b mem data ptr) :
    scan b n i mem =
      if ValidSlots data ptr i n then some (expected b data ptr n i mem) else none := by
  induction n generalizing i mem with
  | zero =>
    have hv : ValidSlots data ptr i 0 := fun s => Fin.elim0 s
    simp [expected, hv]
  | succ n ih =>
    have hi : i < b.count := by omega
    simp only [scan_succ, block_load b mem data ptr i hi h, word_canonical]
    by_cases hw : canonical data (ptr+20*i)
    · rw [ite_eq_left hw, ih _ _ (by omega) (store_preserves b mem data ptr i _ hi h)]
      simp only [validSlots_succ, hw, true_and, expected]
      split <;> rfl
    · rw [ite_eq_right hw, ite_eq_right]
      intro hv
      exact hw ((validSlots_succ data ptr i n).1 hv).1

structure BlockResult where
  words : List Nat
  memory : Bytes
  nextPtr : Nat

def parseBlock (b : Block) (setup : Setup) (mem : Bytes) (a : List UInt8)
    (ptr endPtr : Nat) : Option BlockResult :=
  let nextPtr := (ptr+b.bytes) % U
  if nextPtr > endPtr then none
  else (scan b b.count 0 (prepare b setup mem (calldata a) ptr)).map
    (fun (words, out) => ⟨words, out, nextPtr⟩)

def referenceBlock (b : Block) (setup : Setup) (mem data : Bytes)
    (ptr endPtr : Nat) : Option BlockResult :=
  if ptr+b.bytes ≤ endPtr ∧ ValidSlots data ptr 0 b.count then
    let (ws, out) := expected b data ptr b.count 0 (prepare b setup mem data ptr)
    some ⟨ws, out, ptr+b.bytes⟩
  else none

theorem parseBlock_spec (b : Block) (setup : Setup) (mem : Bytes) (a : List UInt8)
    (ptr endPtr : Nat) (hwrap : ptr+b.bytes < U) :
    parseBlock b setup mem a ptr endPtr = referenceBlock b setup mem (calldata a) ptr endPtr := by
  unfold parseBlock referenceBlock
  rw [Nat.mod_eq_of_lt hwrap]
  by_cases hb : ptr+b.bytes ≤ endPtr
  · simp only [Nat.not_lt.mpr hb, ↓reduceIte, hb, true_and]
    rw [scan_spec b (calldata a) ptr b.count 0 _ (by simp) (prepare_preserves b setup mem (calldata a) ptr)]
    split <;> rfl
  · have hb' : endPtr < ptr+b.bytes := by omega
    simp [hb, hb']

theorem parseBlock_pass (b : Block) (setup : Setup) (mem : Bytes) (a : List UInt8)
    (ptr endPtr : Nat) (hwrap : ptr+b.bytes < U) :
    (parseBlock b setup mem a ptr endPtr).isSome = true ↔
      ptr+b.bytes ≤ endPtr ∧ ∀ s : Fin b.count, canonical (calldata a) (ptr+20*s.val) := by
  rw [parseBlock_spec b setup mem a ptr endPtr hwrap, referenceBlock]
  simp only [ValidSlots, Nat.zero_add]
  split <;> simp_all


theorem expected_words (b : Block) (data : Bytes) (ptr n i : Nat) (mem : Bytes) :
    (expected b data ptr n i mem).1 =
      (List.range' i n).map (fun s => be data (ptr+20*s) 20) := by
  induction n generalizing i mem with
  | zero => rfl
  | succ n ih =>
    simp only [expected, List.range'_succ, List.map_cons]
    rw [← ih (i+1)]

theorem expected_preserves_before (b : Block) (data : Bytes) (ptr n i : Nat) (mem : Bytes)
    (p : Nat) (hp : p < b.dst+32*i) : (expected b data ptr n i mem).2 p = mem p := by
  induction n generalizing i mem with
  | zero => rfl
  | succ n ih =>
    change (expected b data ptr n (i+1)
      (storeWord mem (b.dst+32*i) (be data (ptr+20*i) 20))).2 p = mem p
    rw [ih (i+1) _ (by omega)]
    exact storeWord_outside _ _ _ _ (Or.inl hp)

theorem expected_memory (b : Block) (data : Bytes) (ptr n i : Nat) (mem : Bytes)
    (s k : Nat) (hs : s < n) (hk : k < 32) :
    (expected b data ptr n i mem).2 (b.dst+32*(i+s)+k) =
      UInt8.ofNat (be data (ptr+20*(i+s)) 20 / 256^(31-k)) := by
  induction n generalizing i mem s with
  | zero => omega
  | succ n ih =>
    change (expected b data ptr n (i+1)
      (storeWord mem (b.dst+32*i) (be data (ptr+20*i) 20))).2 _ = _
    cases s with
    | zero =>
      simp only [Nat.add_zero]
      rw [expected_preserves_before _ _ _ _ _ _ _ (by omega)]
      simp [storeWord, hk]
    | succ s =>
      simpa only [Nat.succ_eq_add_one, Nat.add_assoc, Nat.add_comm s 1] using
        ih (i+1) (storeWord mem (b.dst+32*i) (be data (ptr+20*i) 20)) s (by omega)

theorem leading_store_zero (data : Bytes) (ptr k : Nat) (hk : k < 12) :
    UInt8.ofNat (be data ptr 20 / 256^(31-k)) = 0 := by
  have hb := be_bound data ptr 20
  have hpow : (256:Nat)^20 ≤ 256^(31-k) :=
    Nat.pow_le_pow_right (by decide) (by omega)
  rw [Nat.div_eq_of_lt (Nat.lt_of_lt_of_le hb hpow)]
  rfl

theorem parseBlock_output (b : Block) (setup : Setup) (mem : Bytes) (a : List UInt8)
    (ptr endPtr : Nat) (hwrap : ptr+b.bytes < U) (out : BlockResult)
    (h : parseBlock b setup mem a ptr endPtr = some out) :
    out.nextPtr = ptr+b.bytes ∧
    out.words = (List.range' 0 b.count).map (fun s => be (calldata a) (ptr+20*s) 20) ∧
    ∀ s < b.count, ∀ k < 32, out.memory (b.dst+32*s+k) =
      UInt8.ofNat (be (calldata a) (ptr+20*s) 20 / 256^(31-k)) := by
  rw [parseBlock_spec b setup mem a ptr endPtr hwrap, referenceBlock] at h
  split at h
  · have hh := Option.some.inj h
    cases hh
    refine ⟨rfl, expected_words .., ?_⟩
    intro s hs k hk
    simpa using expected_memory b (calldata a) ptr b.count 0
      (prepare b setup mem (calldata a) ptr) s k hs hk
  · contradiction

end Fp5
