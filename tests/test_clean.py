from __future__ import annotations

import pytest

_NBSP = '\u00a0'
_RSQUO = '\u2019'


class TestGuillemets:
    def test_basic(self):
        from pipeline.clean import clean
        assert clean('"Bonjour"') == '\u00abBonjour\u00bb'

    def test_multiple(self):
        from pipeline.clean import clean
        result = clean('"un" et "deux"')
        assert result == '\u00abun\u00bb et \u00abdeux\u00bb'

    def test_no_unmatched_quote(self):
        from pipeline.clean import clean
        # Unmatched quote is left as-is
        assert clean('dit "bonjour') == 'dit "bonjour'

    def test_empty_quotes(self):
        from pipeline.clean import clean
        assert clean('""') == '\u00ab\u00bb'


class TestApostrophe:
    def test_basic(self):
        from pipeline.clean import clean
        assert clean("l'eau") == 'l\u2019eau'

    def test_multiple(self):
        from pipeline.clean import clean
        result = clean("c'est l'homme")
        assert result == 'c\u2019est l\u2019homme'

    def test_already_curly_unchanged(self):
        from pipeline.clean import clean
        # curly apostrophe already present - not a straight quote
        s = 'l\u2019eau'
        assert clean(s) == s


class TestNonBreakingSpaces:
    def test_before_colon(self):
        from pipeline.clean import clean
        assert clean('comme suit :') == 'comme suit\u00a0:'

    def test_before_semicolon(self):
        from pipeline.clean import clean
        assert clean('un ; deux') == 'un\u00a0; deux'

    def test_before_exclamation(self):
        from pipeline.clean import clean
        assert clean('Bravo !') == 'Bravo\u00a0!'

    def test_before_question(self):
        from pipeline.clean import clean
        assert clean('Vraiment ?') == 'Vraiment\u00a0?'

    def test_no_space_no_change(self):
        from pipeline.clean import clean
        # No preceding space -> no change
        assert clean('OK:') == 'OK:'


class TestCombined:
    def test_full_sentence(self):
        from pipeline.clean import clean
        inp = '"Bonjour" dit-il ; vraiment !'
        out = clean(inp)
        assert '\u00ab' in out  # guillemet
        assert '\u00a0;' in out  # nbsp before ;
        assert '\u00a0!' in out  # nbsp before !

    def test_apostrophe_inside_guillemets(self):
        from pipeline.clean import clean
        result = clean('"c\'est vrai"')
        assert result.startswith('\u00ab')
        assert '\u2019' in result
        assert result.endswith('\u00bb')

    def test_no_change_on_plain_text(self):
        from pipeline.clean import clean
        plain = 'Texte sans ponctuation speciale'
        assert clean(plain) == plain
