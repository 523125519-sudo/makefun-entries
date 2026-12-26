"""Fastest run-length decoder.

Input:  one line of pairs (lowercase letter + decimal count), LF at end.
Output: each letter repeated its count of times, then a single LF.

The input file is the only file in the input directory
($MAKEFUN_INPUT_DIR, default /input); the answer goes to the same
stem with a .out suffix in the output directory
($MAKEFUN_OUTPUT_DIR, default /output).

Method (v2): scoring is CPU time net of a do-nothing program, so the
program loads almost nothing (os and operator are already loaded by
the interpreter; _pickle is a small C module) and pushes every stage
into C-level bulk operations:

1. Letters: one bytes.translate pass deletes digits and the trailing
   LF, and the result is decoded to a str of one letter per pair.
   Iterating it yields the interpreter's cached one-character strings.
2. Counts: a second translate turns each letter into a space, giving
   " 3 12 1\n" for a3b12c1. Replacing each space with "\nI" and
   framing the result as "(I3\nI12\nI1\nl." makes it a pickle
   (protocol 0) encoding of the list of counts, which the C
   unpickler parses far faster than split() plus int() per token.
   The payload is built only from the translated bytes, whose
   alphabet is digits, spaces and the final LF, so no other pickle
   opcode can occur in it.
3. Runs: map(mul, letters, counts) repeats each letter in a C loop,
   and str.join assembles the answer, which is encoded to bytes.
"""

import os
from _pickle import loads
from operator import mul

# Letters become spaces; digits and the trailing LF are kept, so
# b"a3b12c1\n" becomes b" 3 12 1\n".
SPACE_TABLE = bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz", b" " * 26)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(input_dir)[0]
    with open(os.path.join(input_dir, name), "rb") as f:
        data = f.read()

    letters = data.translate(None, b"0123456789\n").decode()

    # b" 3 12 1\n" -> b"\nI3\nI12\nI1\n" -> b"(I3\nI12\nI1\nl."
    payload = bytearray(data.translate(SPACE_TABLE).replace(b" ", b"\nI"))
    payload[0] = 40  # '(' MARK, replacing the leading newline
    payload += b"l."  # LIST, STOP
    counts = loads(payload)

    runs = list(map(mul, letters, counts))
    runs.append("\n")
    out = "".join(runs).encode()

    with open(os.path.join(output_dir, name[:-3] + ".out"), "wb") as f:
        f.write(out)


main()
