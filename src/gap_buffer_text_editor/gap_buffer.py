"""A gap buffer - the classic text-editor data structure that
keeps an empty "gap" of unused slots sitting at the current cursor
position - built from scratch. Typing characters fills the gap
from its left edge; moving the cursor shifts the gap itself (by
copying the characters it jumps over) rather than moving the rest
of the text - this makes repeated typing at one spot O(1) per
character, which is the common case in real editing, at the cost
of an O(distance) cursor move whenever the cursor actually jumps
somewhere else."""

from __future__ import annotations

__all__ = ["GapBuffer"]

_INITIAL_GAP_SIZE = 16
_GROWTH_FACTOR = 2


class GapBuffer:
    """A text buffer with a single movable insertion point
    (cursor), backed by one list with a gap of empty slots at the
    cursor position.

    The buffer's actual text is always `buffer[:gap_start] +
    buffer[gap_end:]`; `gap_start` is exactly where the cursor
    currently sits. Growing the gap (when it fills up) happens by
    allocating a new, larger gap and copying everything around it
    into place - an O(n) operation, but one that happens rarely
    relative to how many O(1) individual insertions it amortizes
    over.
    """

    def __init__(self, initial_text: str = "") -> None:
        self._buffer: list[str] = [""] * _INITIAL_GAP_SIZE
        self._gap_start = 0
        self._gap_end = _INITIAL_GAP_SIZE
        for character in initial_text:
            self.insert(character)

    def __len__(self) -> int:
        return len(self._buffer) - (self._gap_end - self._gap_start)

    def _grow_gap(self) -> None:
        old_length = len(self)
        new_capacity = max(_INITIAL_GAP_SIZE, old_length * _GROWTH_FACTOR)
        new_gap_size = new_capacity - old_length

        new_buffer = (
            self._buffer[: self._gap_start]
            + [""] * new_gap_size
            + self._buffer[self._gap_end :]
        )
        self._buffer = new_buffer
        self._gap_end = self._gap_start + new_gap_size

    def insert(self, character: str) -> None:
        """Inserts `character` at the current cursor position,
        advancing the cursor past it."""
        if self._gap_start == self._gap_end:
            self._grow_gap()

        self._buffer[self._gap_start] = character
        self._gap_start += 1

    def delete_backward(self) -> None:
        """Deletes the character immediately before the cursor,
        if any (a no-op at the start of the buffer)."""
        if self._gap_start > 0:
            self._gap_start -= 1

    def move_cursor(self, position: int) -> None:
        """Moves the cursor to `position` (a 0-indexed offset into
        the visible text), shifting the gap by copying whichever
        characters it jumps over to the other side."""
        if not (0 <= position <= len(self)):
            raise IndexError(f"cursor position {position} is out of bounds")

        while position < self._gap_start:
            self._gap_start -= 1
            self._gap_end -= 1
            self._buffer[self._gap_end] = self._buffer[self._gap_start]

        while position > self._gap_start:
            self._buffer[self._gap_start] = self._buffer[self._gap_end]
            self._gap_start += 1
            self._gap_end += 1

    def cursor_position(self) -> int:
        return self._gap_start

    def to_text(self) -> str:
        return "".join(self._buffer[: self._gap_start]) + "".join(
            self._buffer[self._gap_end :]
        )
