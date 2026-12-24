# gap-buffer-text-editor

A gap buffer - the classic text-editor data structure that keeps
an empty "gap" of unused slots sitting at the current cursor
position - built entirely from scratch.

## Decisions worth knowing

- **The buffer's text is always `buffer[:gap_start] +
  buffer[gap_end:]`** - everything between those two indices is
  unused space, and `gap_start` is exactly where the cursor
  currently sits. Typing a character fills one slot from the
  gap's left edge, which is O(1) regardless of how large the rest
  of the document is.
- **Moving the cursor shifts the gap itself**, by copying whatever
  characters it jumps over from one side to the other - this is
  O(distance moved), not O(document size), and it is what lets
  repeated typing at one spot (the common editing pattern) stay
  cheap: only an actual cursor *jump* costs anything proportional
  to how far it jumps.
- **The gap grows (doubling, never shrinking) only when it fills
  up completely** - reallocating and copying everything around the
  gap is O(n), but amortized over all the O(1) insertions it
  enables between reallocations, exactly like a dynamic array's
  own amortized-O(1) append.
- **A bug found while testing this project**: the constructor
  originally built up the initial text character by character via
  repeated `insert` calls (correctly leaving the cursor at the
  end), but then called `move_cursor(0)` immediately afterward -
  leftover from an earlier draft - which silently reset the
  cursor to the start every time. A random stress test comparing
  `cursor_position()` against an independently tracked cursor
  variable caught this on the very first assertion; the fix was
  simply removing that stray call.

## Usage

```python
from gap_buffer_text_editor import GapBuffer

editor = GapBuffer("The quick brown fox")
editor.move_cursor(len("The quick"))
editor.insert(",")
editor.to_text()   # "The quick, brown fox"
```

## Tests

`pytest` (9 tests) plus an end-to-end demo: an editing-session
scenario (insert, fix a typo, append more text), boundary and
out-of-range cursor cases, a gap-growth case, and 50 random edit
sequences (200 operations each, mixing inserts, backward deletes,
and cursor jumps) matched against a plain Python string used as a
reference.

- `test_many_random_edit_sequences_match_a_plain_string_reference`
  is the strongest available correctness check, and the one that
  caught the constructor bug described above - confirming both the
  resulting text and the cursor position stay correct through many
  random sequences of edits.

## Known limitations

- Single-cursor only - no support for multiple cursors or
  selections, which a real text editor typically needs.
- `delete_backward` is the only deletion operation; there is no
  forward delete (deleting the character *after* the cursor).
