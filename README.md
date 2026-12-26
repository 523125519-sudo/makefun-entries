# Fastest Run-Length Decoder in Python 3.13

Decodes one run-length encoded line — pairs of a lowercase letter and a
decimal count, e.g. `a3b2c1` — into the expanded string (`aaabbc`)
followed by a single LF, using as little CPU time as possible.

## How it runs

`main.py` at the repository root is run as `python3 -P -s /bot/main.py`
(standard library only, no network). Each run handles one test: it reads
the only file in the input directory (`$MAKEFUN_INPUT_DIR`, default
`/input`, named `<id>.in`) and writes the answer to `<id>.out` in the
output directory (`$MAKEFUN_OUTPUT_DIR`, default `/output`).

## Method

Scoring is total CPU time net of a do-nothing program, so what the
program loads counts as much as how it decodes. The program imports
only `os` and `operator` (both already loaded by the interpreter) and
`_pickle` (a small C module), and avoids `re` entirely. Every stage is
a C-level bulk operation; there is no per-pair Python bytecode.

1. **Letters.** One `bytes.translate` pass deletes the digits and the
   trailing LF, and the result is decoded to a `str` holding one
   letter per pair. Iterating it yields the interpreter's cached
   one-character strings.
2. **Counts.** A second `bytes.translate` pass turns each letter into
   a space, so `a3b12c1` becomes `" 3 12 1\n"`. Replacing each space
   with `"\nI"` and framing the result as `"(I3\nI12\nI1\nl."` makes
   it a pickle (protocol 0) encoding of the list of counts, which the
   C unpickler parses much faster than `split()` plus `int()` per
   token. The payload is built only from the translated bytes, whose
   alphabet is digits, spaces and the final LF, so no pickle opcode
   other than the framing added here can occur in it.
3. **Runs.** `map(mul, letters, counts)` repeats each letter in a C
   loop, `str.join` assembles the answer, and it is encoded to bytes
   for writing.

Adjacent pairs with the same letter, counts with internal or trailing
zeros, a single pair with count 1,000,000, and 100,000 pairs decoding
to 1,000,000 letters are all handled; output is byte-exact (decoded
string plus one LF).
