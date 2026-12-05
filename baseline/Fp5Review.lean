import Fp5Certificate

open Fp5

private def hexDigit (c : Char) : Option Nat :=
  if '0' ≤ c && c ≤ '9' then some (c.toNat - '0'.toNat)
  else if 'a' ≤ c && c ≤ 'f' then some (10 + c.toNat - 'a'.toNat)
  else none

private def hexBytes : List Char → Option (List UInt8)
  | [] => some []
  | a::b::cs => do
    let x ← hexDigit a
    let y ← hexDigit b
    let tail ← hexBytes cs
    return UInt8.ofNat (16*x+y) :: tail
  | [_] => none

private def foldBE (data : List UInt8) : Nat :=
  data.foldl (fun w b => 256*w+b.toNat) 0

private def isBlock (kind : String) : Option Block :=
  match kind with
  | "1" => some Block.demoCoefficients
  | "16" => some Block.leaf
  | "64" => some Block.productionCoefficients
  | _ => none

private def verifyLine (line : String) : Bool := Id.run do
  let [tag, accepted, hex] := line.splitOn " " | return false
  let some bytes := hexBytes hex.toList | return false
  if accepted != "0" && accepted != "1" then return false
  let good := accepted == "1"
  let tail : List UInt8 := List.replicate 12 255
  let padded := [171, 205, 239] ++ bytes
  let endPtr := padded.length
  if tag == "s" then
    let expected := (foldBE bytes, endPtr, if good then 1 else 0)
    return bytes.length == 20 &&
      readFp5 padded 3 endPtr == expected &&
      readFp5 (padded ++ tail) 3 endPtr == expected &&
      readFp5 (padded.take (endPtr-1)) 3 (endPtr-1) == (0, endPtr, 0) &&
      readFp5 (padded ++ tail) 3 (endPtr-1) == (0, endPtr, 0)
  let some block := isBlock tag | return false
  let setup : Setup := ⟨55, 42, U-1, 0, U-1⟩
  if bytes.length != block.bytes then return false
  let clean : Bytes := fun _ => 0
  let dirty : Bytes := fun i => UInt8.ofNat (i+97)
  let check (mem : Bytes) (input : List UInt8) : Bool :=
    (parseBlock block setup mem input 3 (endPtr-1)).isNone &&
    match parseBlock block setup mem input 3 endPtr with
    | none => !good
    | some out =>
      let words := (List.range block.count).map (fun s => foldBE ((bytes.drop (20*s)).take 20))
      good && out.nextPtr == endPtr && out.words == words &&
        (List.range block.count).all (fun s =>
          (List.range 32).all (fun k =>
            out.memory (block.dst+32*s+k) ==
              (if k < 12 then 0 else bytes[20*s+(k-12)]?.getD 0)))
  return (parseBlock block setup dirty (padded.take (endPtr-1)) 3 (endPtr-1)).isNone &&
    check clean padded && check dirty padded && check dirty (padded ++ tail)

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected one fixture file")
  let lines ← IO.FS.lines path
  unless lines.size == 1864 do
    throw (IO.userError s!"expected 1864 fixtures, got {lines.size}")
  for i in [:lines.size] do
    unless verifyLine lines[i]! do
      throw (IO.userError s!"fixture {i+1} failed")
  IO.println s!"PASS {lines.size} Lean model fixtures, including changed suffix, short bounds, dirty memory, and exact destination bytes"
