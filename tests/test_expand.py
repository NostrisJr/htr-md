import sys
sys.path.insert(0, '.')
import pytest
from pipeline.expand import expand


class TestFixedAbbreviations:
    def test_claquer(self):
        assert expand('cla\ua757r') == 'claquer'

    def test_quelques(self):
        assert expand('\ua757lques') == 'quelques'

    def test_comment(self):
        # \u0109 (ĉ) + 'nt' -> 'comme' + 'nt' = 'comment'
        assert expand('\u0109nt') == 'comment'

    def test_comme_standalone(self):
        assert expand('\u0109 je le dis') == 'comme je le dis'

    def test_hommes(self):
        assert expand('\u0125s') == 'hommes'

    def test_homme_standalone(self):
        assert expand('\u0125') == 'homme'

    def test_femmes(self):
        # f + combining circumflex (\u0302) + 's'
        assert expand('f\u0302s') == 'femmes'

    def test_femme_standalone(self):
        assert expand('f\u0302') == 'femme'

    def test_multiple_in_sentence(self):
        # ĉnt ĥ → comment homme
        assert expand('\u0109nt \u0125') == 'comment homme'


class TestIonExpansion:
    def test_exception(self):
        assert expand('except\u00b0') == 'exception'

    def test_revolution(self):
        assert expand('r\u00e9volut\u00b0') == 'r\u00e9volution'

    def test_no_expansion_after_digit(self):
        # '20°' should not expand (digit precedes °)
        assert expand('20\u00b0') == '20\u00b0'

    def test_no_expansion_at_start(self):
        assert expand('\u00b0C') == '\u00b0C'

    def test_after_accented_letter(self):
        # \u00e9 (é) is in the character class
        assert expand('donn\u00e9\u00b0') == 'donn\u00e9ion'


class TestReservedChars:
    def test_schwa_preserved(self):
        # \u0259 (ə) not in expansions.json -> left intact
        assert expand('franch\u0259') == 'franch\u0259'

    def test_beta_preserved(self):
        # \u03b2 (β) -> left intact
        assert expand('aff\u03b2') == 'aff\u03b2'

    def test_schwa_in_sentence(self):
        result = expand('Il dit \u0109 c\u2019est \u00e9tonn\u0259')
        assert '\u0259' in result  # ə preserved
        assert 'comme' in result   # ĉ expanded


class TestDictExpansion:
    def test_basic_dict_entry(self):
        d = {'franch\u0259': 'franchement'}
        assert expand('franch\u0259', _expansions=d) == 'franchement'

    def test_dict_before_regex(self):
        # Dict entry wins over ĉ regex if the key contains ĉ
        d = {'\u0109nt': 'vraiment'}  # overrides normal 'comment'
        assert expand('\u0109nt', _expansions=d) == 'vraiment'

    def test_longest_key_first(self):
        d = {
            '\u00e9tonn\u0259': 'étonnamment',
            '\u00e9tonn\u0259m\u0259': 'SHOULD_WIN',
        }
        assert expand('\u00e9tonn\u0259m\u0259', _expansions=d) == 'SHOULD_WIN'

    def test_empty_dict_no_change(self):
        text = 'franch\u0259'
        assert expand(text, _expansions={}) == text

    def test_multiple_dict_entries(self):
        d = {
            'franch\u0259': 'franchement',
            'aff\u03b2': 'affable',
        }
        result = expand('aff\u03b2 franch\u0259', _expansions=d)
        assert result == 'affable franchement'


class TestInteraction:
    def test_dict_and_fixed_same_text(self):
        # Dict resolves ə, fixed resolves ĉ, they coexist
        d = {'\u00e9tonn\u0259': 'étonnamment'}
        result = expand('\u0109 \u00e9tonn\u0259', _expansions=d)
        assert result == 'comme étonnamment'

    def test_ion_after_fixed_expansion(self):
        # ĉnt expands to 'comment' (no ° involved)
        assert expand('\u0109nt') == 'comment'

    def test_no_false_positive_on_uppercase_before_ion(self):
        # 'T°' (uppercase T not in class [a-z...]) -> not expanded
        assert expand('T\u00b0') == 'T\u00b0'
