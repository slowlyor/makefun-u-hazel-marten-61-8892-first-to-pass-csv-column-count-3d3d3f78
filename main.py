"""Count CSV fields per line by the brief's quote-toggle scanner.

A double-quote toggles the in-quotes flag, except that a doubled
double-quote inside quotes is one literal quote and leaves the flag on.
A comma outside quotes is a field boundary; the field count of a line
is one more than its outside-quote commas (an empty line has one field).

Key simplification: an escaped pair consumes two quotes and leaves the
flag unchanged, and every other quote flips it.  So after any prefix of
a line the flag is on exactly when that prefix holds an odd number of
double-quotes.  Hence a comma is a boundary exactly when an even number
of double-quotes precede it in its line, which is the same as counting
commas in the even-indexed pieces of the line split at double-quotes.

Working on bytes keeps this exact: only the ASCII bytes for comma,
double-quote and LF mean anything, and every other byte of the UTF-8
input (BOM, NUL, unicode separators, look-alike punctuation) is inert
content.  Lines end at LF and nowhere else.
"""

import os

COMMA = b","
QUOTE = b'"'
LF = b"\n"


def field_count(line):
    """Return the number of fields in one line (without its LF)."""
    if QUOTE not in line:
        # No quotes: every comma is a boundary.
        return line.count(COMMA) + 1
    if COMMA not in line:
        # No commas: one field however the quotes fall.
        return 1
    # Pieces at even indexes sit outside quotes (even quote parity),
    # pieces at odd indexes sit inside.  Only outside commas count.
    pieces = line.split(QUOTE)
    outside_commas = 0
    for index in range(0, len(pieces), 2):
        outside_commas += pieces[index].count(COMMA)
    return outside_commas + 1


def solve(data):
    """Return the answer bytes for the whole input file's bytes."""
    if not data:
        return b""
    lines = data.split(LF)
    if data.endswith(LF):
        # The piece after the final LF is not a line; dropping exactly
        # one piece keeps a genuinely empty last line (file ending in
        # two LFs) and every empty line elsewhere.
        lines.pop()
    answers = [str(field_count(line)) for line in lines]
    return ("\n".join(answers) + "\n").encode("ascii")


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    names.sort()
    os.makedirs(output_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(input_dir, name), "rb") as handle:
            data = handle.read()
        result = solve(data)
        out_name = name[:-3] + ".out"
        with open(os.path.join(output_dir, out_name), "wb") as handle:
            handle.write(result)


if __name__ == "__main__":
    main()
