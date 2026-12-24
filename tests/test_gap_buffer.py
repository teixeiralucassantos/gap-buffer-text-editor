import random

import pytest

from gap_buffer_text_editor import GapBuffer


class TestGapBuffer:
    def test_initial_text_is_preserved_with_cursor_at_the_end(self):
        buffer = GapBuffer("hello")
        assert buffer.to_text() == "hello"
        assert len(buffer) == 5
        assert buffer.cursor_position() == 5

    def test_inserting_at_the_start_prepends_text(self):
        buffer = GapBuffer("hello")
        buffer.move_cursor(0)
        buffer.insert("X")
        assert buffer.to_text() == "Xhello"

    def test_delete_backward_removes_the_character_before_the_cursor(self):
        buffer = GapBuffer("hello")
        buffer.move_cursor(5)
        buffer.delete_backward()
        assert buffer.to_text() == "hell"

    def test_delete_backward_at_the_start_is_a_no_op(self):
        buffer = GapBuffer("hello")
        buffer.move_cursor(0)
        buffer.delete_backward()
        assert buffer.to_text() == "hello"

    def test_inserting_in_the_middle_splices_text_correctly(self):
        buffer = GapBuffer("abcdef")
        buffer.move_cursor(3)
        buffer.insert("Z")
        assert buffer.to_text() == "abcZdef"

    def test_moving_the_cursor_back_and_forth_does_not_corrupt_the_text(self):
        buffer = GapBuffer("abcdef")
        buffer.move_cursor(2)
        buffer.move_cursor(5)
        buffer.move_cursor(0)
        buffer.move_cursor(3)
        assert buffer.to_text() == "abcdef"

    def test_moving_the_cursor_out_of_bounds_raises(self):
        buffer = GapBuffer("abc")
        with pytest.raises(IndexError):
            buffer.move_cursor(999)
        with pytest.raises(IndexError):
            buffer.move_cursor(-1)

    def test_many_insertions_grow_the_gap_without_losing_text(self):
        buffer = GapBuffer()
        for character in "x" * 100:
            buffer.insert(character)
        assert buffer.to_text() == "x" * 100


class TestRandomStressAgainstPlainStringReference:
    def test_many_random_edit_sequences_match_a_plain_string_reference(self):
        """The core correctness property: a random sequence of
        inserts, backward deletes, and cursor moves must leave the
        gap buffer's text and cursor position identical to what
        the same operations would produce on a plain Python
        string, across many random sequences - this exercises the
        gap-shifting logic in both directions repeatedly."""
        rng = random.Random(1)
        for _ in range(50):
            buffer = GapBuffer()
            reference = ""
            cursor = 0

            for _ in range(200):
                choice = rng.random()
                if choice < 0.5:
                    character = rng.choice("abcde")
                    buffer.move_cursor(cursor)
                    buffer.insert(character)
                    reference = reference[:cursor] + character + reference[cursor:]
                    cursor += 1
                elif choice < 0.75 and cursor > 0:
                    buffer.move_cursor(cursor)
                    buffer.delete_backward()
                    reference = reference[: cursor - 1] + reference[cursor:]
                    cursor -= 1
                else:
                    cursor = rng.randint(0, len(reference))
                    buffer.move_cursor(cursor)

                assert buffer.to_text() == reference
                assert buffer.cursor_position() == cursor
