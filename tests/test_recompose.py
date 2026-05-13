import pytest
from pipeline.recompose import recompose


class TestNormalLines:
    def test_single_line(self):
        assert recompose(["Bonjour tout le monde"]) == "Bonjour tout le monde"

    def test_consecutive_lines_joined_with_space(self):
        assert recompose(["Premier", "deuxième", "troisième"]) == "Premier deuxième troisième"

    def test_empty_line_creates_paragraph_break(self):
        assert recompose(["Paragraphe un.", "", "Paragraphe deux."]) == (
            "Paragraphe un.\n\nParagraphe deux."
        )

    def test_multiple_consecutive_empty_lines_single_break(self):
        result = recompose(["Un.", "", "", "Deux."])
        assert result == "Un.\n\nDeux."

    def test_leading_and_trailing_empty_lines_ignored(self):
        result = recompose(["", "Texte.", ""])
        assert result == "Texte."

    def test_strips_whitespace_from_lines(self):
        assert recompose(["  mot1  ", "  mot2  "]) == "mot1 mot2"


class TestMarkdownMarkers:
    def test_h1_starts_new_block(self):
        assert recompose(["Texte intro.", "# Titre"]) == "Texte intro.\n\n# Titre"

    def test_h2_starts_new_block(self):
        assert recompose(["## Sous-titre", "Texte suivant."]) == "## Sous-titre\n\nTexte suivant."

    def test_h3_starts_new_block(self):
        assert recompose(["### Section", "Corps."]) == "### Section\n\nCorps."

    def test_dash_list_item_starts_new_block(self):
        assert recompose(["Intro.", "- item un", "- item deux"]) == (
            "Intro.\n\n- item un\n\n- item deux"
        )

    def test_star_list_item_starts_new_block(self):
        assert recompose(["Intro.", "* item"]) == "Intro.\n\n* item"

    def test_bold_at_start_of_line_starts_new_block(self):
        assert recompose(["**Important**", "suite du texte"]) == "**Important**\n\nsuite du texte"

    def test_heading_not_in_middle_of_word(self):
        # '##tag' has no space after ## -- should NOT trigger as heading
        result = recompose(["##tag", "suite"])
        assert result == "##tag suite"


class TestDidascalie:
    def test_didascalie_preserved_inline(self):
        result = recompose(["Il dit ||voix forte|| quelque chose."])
        assert result == "Il dit ||voix forte|| quelque chose."

    def test_didascalie_not_a_block_marker(self):
        # ||...|| in the middle of a line does not start a new block
        result = recompose(["Ligne un", "||aparté||"])
        assert result == "Ligne un ||aparté||"

    def test_didascalie_in_joined_lines(self):
        result = recompose(["Il dit ||avec conviction||", "que tout allait bien."])
        assert result == "Il dit ||avec conviction|| que tout allait bien."

    def test_didascalie_at_start_of_line_not_block(self):
        # ||...|| at line start is NOT a markdown block marker
        result = recompose(["||Didascalie.||", "Dialogue."])
        assert result == "||Didascalie.|| Dialogue."


class TestPoetryForm1:
    """§§ vers un / vers deux §§"""

    def test_basic(self):
        assert recompose(["§§ vers un", "vers deux §§"]) == "§§ vers un\nvers deux §§"

    def test_three_lines(self):
        result = recompose(["§§ vers un", "vers deux", "vers trois §§"])
        assert result == "§§ vers un\nvers deux\nvers trois §§"


class TestPoetryForm2:
    """§§ vers un / vers deux / §§"""

    def test_basic(self):
        assert recompose(["§§ vers un", "vers deux", "§§"]) == "§§ vers un\nvers deux\n§§"

    def test_single_verse(self):
        assert recompose(["§§ seul vers", "§§"]) == "§§ seul vers\n§§"


class TestPoetryForm3:
    """§§ alone / verses / §§ alone"""

    def test_basic(self):
        assert recompose(["§§", "vers un", "vers deux", "§§"]) == (
            "§§\nvers un\nvers deux\n§§"
        )

    def test_many_verses(self):
        result = recompose(["§§", "a", "b", "c", "d", "§§"])
        assert result == "§§\na\nb\nc\nd\n§§"


class TestPoetryInContext:
    def test_poetry_preceded_by_prose(self):
        lines = ["Prose before.", "", "§§", "vers un", "§§"]
        result = recompose(lines)
        assert result == "Prose before.\n\n§§\nvers un\n§§"

    def test_poetry_followed_by_prose(self):
        lines = ["§§", "vers", "§§", "", "Prose after."]
        result = recompose(lines)
        assert result == "§§\nvers\n§§\n\nProse after."

    def test_poetry_between_prose_no_blank_lines(self):
        lines = ["Prose.", "§§ vers §§", "Suite."]
        result = recompose(lines)
        assert "§§ vers §§" in result
        assert "Prose." in result
        assert "Suite." in result

    def test_single_line_poetry_block(self):
        assert recompose(["§§ seul vers §§"]) == "§§ seul vers §§"

    def test_poetry_line_breaks_not_joined(self):
        lines = ["§§", "vers a", "vers b", "§§"]
        result = recompose(lines)
        # Verses must NOT be joined with space
        assert "vers a vers b" not in result
        assert "vers a\nvers b" in result

    def test_poetry_surrounding_prose_full(self):
        lines = [
            "Introduction.", "", "§§", "vers un", "vers deux", "§§",
            "", "Conclusion.",
        ]
        result = recompose(lines)
        assert result == "Introduction.\n\n§§\nvers un\nvers deux\n§§\n\nConclusion."
