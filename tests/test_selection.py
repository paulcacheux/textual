import pytest

from textual.app import App, ComposeResult
from textual.geometry import Offset
from textual.selection import Selection
from textual.widgets import Static


@pytest.mark.parametrize(
    "text,selection,expected",
    [
        ("Hello", Selection(None, None), "Hello"),
        ("Hello\nWorld", Selection(None, None), "Hello\nWorld"),
        ("Hello\nWorld", Selection(Offset(0, 1), None), "World"),
        ("Hello\nWorld", Selection(None, Offset(5, 0)), "Hello"),
        ("Foo", Selection(Offset(0, 0), Offset(1, 0)), "F"),
        ("Foo", Selection(Offset(1, 0), Offset(2, 0)), "o"),
        ("Foo", Selection(Offset(0, 0), Offset(2, 0)), "Fo"),
        ("Foo", Selection(Offset(0, 0), None), "Foo"),
    ],
)
def test_extract(text: str, selection: Selection, expected: str) -> None:
    """Test Selection.extract"""
    assert selection.extract(text) == expected


async def test_double_width():
    """Test that selection works with double width characters."""

    TEXT = """😂❤️👍Select😊🙏😍\nme🔥💯😭😂❤️👍"""

    class TextSelectApp(App):
        def compose(self) -> ComposeResult:
            yield Static(TEXT)

    app = TextSelectApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        assert await pilot.mouse_down(offset=(2, 0))
        await pilot.pause()
        assert await pilot.mouse_up(offset=(7, 1))
        selected_text = app.screen.get_selected_text()
        expected = "❤️👍Select😊🙏😍\nme🔥💯😭😂"

    assert selected_text == expected


async def test_tab_selection():
    """Test that selection works correctly with tab characters.

    The text ``\\thello\\tworld`` expands (tab_size=8) to::

        "        hello   world"
         col 8---^   ^---col 12

    Dragging from column 8 to 12 should select "hello", not shifted text.
    """

    TEXT = "\thello\tworld"

    class TabSelectApp(App):
        def compose(self) -> ComposeResult:
            yield Static(TEXT)

    app = TabSelectApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        assert await pilot.mouse_down(offset=(8, 0))
        await pilot.pause()
        assert await pilot.mouse_up(offset=(12, 0))
        selected_text = app.screen.get_selected_text()

    assert selected_text == "hello"


async def test_tab_selection_second_word():
    """Test that selection after multiple tab expansions is correct."""

    TEXT = "\thello\tworld"

    class TabSelectApp(App):
        def compose(self) -> ComposeResult:
            yield Static(TEXT)

    app = TabSelectApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        assert await pilot.mouse_down(offset=(16, 0))
        await pilot.pause()
        assert await pilot.mouse_up(offset=(20, 0))
        selected_text = app.screen.get_selected_text()

    assert selected_text == "world"
