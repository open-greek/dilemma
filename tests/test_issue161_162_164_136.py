"""Readings of 1.3.36: lemma strings with characters no Greek word has
(#164), and wrong lemmas of the corpus tables that the lookup gives well-formed
words (ἄξιος read as the river Ἀξιός, οὔκουν and κεῖμαι as κέω, κἄν as κἀν,
ἅγιος as the name Ἁγίας, ὕδρα as ὐδρος, Zeus as Διί or διά; #161, #162)."""

import unicodedata

import pytest

from dilemma import core
from dilemma.citation import foreign_character
from dilemma.grc_reviewed_forms import GRC_REVIEWED_FORMS
from dilemma.grc_reviewed_respellings import respelled_lemma


def _nfc(text):
    return unicodedata.normalize("NFC", text) if isinstance(text, str) else text


# Helpers that need no data ---------------------------------------------------

@pytest.mark.parametrize("lemma, char", [
    # A Latin letter, a slash, brackets, a percent sign, a dot, a digit
    # after a letter, a Beta Code tilde, an asterisk, a mark of another
    # block, Greek punctuation and a space that joins no two words (#164).
    ("ἔπεiθ", "i"), ("ἐπαρέσσω/ήγω", "/"), ("ὁμοκο<υ>ρίτης", "<"),
    ("πριμ(μ)ικήριος", "("), ("ὑπερσχέθω%", "%"), ("εἴκοσι.τρεῖς", "."),
    ("ἀ1β", "1"), ("γλαυκω~πις", "~"), ("*εἴκω", "*"), ("ʽἁλοσύδνη", "ʽ"),
    ("ἀπoβρέχω", "o"), ("ἐνFοικέω", "F"), ("Kοννᾶς", "K"), ("ἐστί;", ";"),
    ("·εἰμί", "·"), ("ὁ·", "·"), ("νύξ ", " "), ("ἀμφιλύκη  νύξ", " "),
    ("ἐπι⏑", "⏑"),
    # Greek words, numerals with their signs, elided and hyphenated lemmas,
    # the spacing marks of the Greek blocks, a phrase, a mark after a space,
    # which the whole-word readings mend, and the Modern Greek ordinals and
    # compounds written with digits.
    ("ἔπειτα", None), ("ϟϛʹ", None), ("ιβ´", None), ("͵α", None),
    ("γ∠", None), ("ΑΒΓ𐅵", None), ("ἀλλ’", None), ("ἐν-ὑπάρχω", None),
    ("῾", None), ("ΙΓ῾", None), ("Κοίλη Συρία", None),
    ("Βρισηΐ ̈ς", None), ("Ἀξιός", None),
    # A lemma with no Greek letter is no Greek lemma and is not checked.
    ("que", None), ("12", None), (";", None),
])
def test_foreign_character(lemma, char):
    assert foreign_character(_nfc(lemma)) == char
    assert foreign_character(_nfc(lemma), modern=True) == char


@pytest.mark.parametrize("lemma, ancient, modern", [
    # Digits at the head of a word: a Modern Greek ordinal or compound
    # written with a numeral, or in Ancient Greek a line number or numeral
    # joined to the next word (#164).
    ("1ος", "1", None), ("22χρονος", "2", None), ("20ος", "2", None),
    ("3ετής", "3", None),
    # A digit after a letter is refused in both.
    ("ἀ1β", "1", "1"), ("12ος3", "1", "3"),
])
def test_foreign_digits(lemma, ancient, modern):
    assert foreign_character(_nfc(lemma)) == ancient
    assert foreign_character(_nfc(lemma), modern=True) == modern


@pytest.mark.parametrize("form, given, lemma", [
    # The lemmas with a Latin i, Zeus, κἀν.
    ("ἔπειθ", "ἔπεiθ", "ἔπειτα"), ("ἕστιν", "ἕστiν", "εἰμί"),
    ("Διί", "Διί", "Ζεύς"), ("διὶ", "Διί", "Ζεύς"), ("Δἴ", "Δἴ", "Ζεύς"),
    ("καν", "κἀν", "κἄν"), ("ΚΑΝ", "κἀν", "κἄν"),
    # κέω.
    ("Οὕκουν", "κέω", "οὔκουν"), ("οὕκουν", "κέω", "οὔκουν"),
    ("Οὕχουν", "κέω", "κέω"),
    ("Κείσθω", "κέω", "κεῖμαι"), ("κοι", "κέω", "κέω"), ("κῆς", "κέω", "κέω"),
    # The name Ἁγίας, ὐδρος.
    ("Ἁγίας", "Ἁγίας", "ἅγιος"), ("Ἁγίαν", "Ἁγίας", "ἅγιος"),
    ("Ἁγίᾳ", "Ἁγίας", "ἅγιος"), ("Ὑδρα", "ὐδρος", "ὕδρα"),
    ("ὑδρα", "ὐδρος", "ὕδρα"),
    # ἐπαρέσσω/ήγω: ἤγουν and ἡγέομαι, and the forms left to the other steps.
    ("ἤγουσιν", "ἐπαρέσσω/ήγω", "ἤγουν"), ("ἥγουσι", "ἐπαρέσσω/ήγω", "ἤγουν"),
    ("ἢγουσιν", "ἐπαρέσσω/ήγω", "ἤγουν"), ("Ἦγουσιν", "ἐπαρέσσω/ήγω", "ἤγουν"),
    ("ἡγουσιν", "ἐπαρέσσω/ήγω", "ἤγουν"), ("ἤγων", "ἐπαρέσσω/ήγω", "ἤγουν"),
    ("ἥγων", "ἐπαρέσσω/ήγω", "ἤγουν"), ("ἤγεται", "ἐπαρέσσω/ήγω", "ἡγέομαι"),
    ("ἥγεται", "ἐπαρέσσω/ήγω", "ἡγέομαι"),
    ("ἠγέσθαι", "ἐπαρέσσω/ήγω", "ἡγέομαι"),
    ("ἡγεσθαι", "ἐπαρέσσω/ήγω", "ἡγέομαι"),
    ("ἢγων", "ἐπαρέσσω/ήγω", "ἤγουν"),
    ("ηγουσιν", "ἐπαρέσσω/ήγω", "ἤγουν"), ("ἦγουσι", "ἐπαρέσσω/ήγω", "ἤγουν"),
    # The respelling of ἡγεῖσ and ἠγούσιν, which the lookup does not reach
    # with this row: ἡγεῖσ reads ἄγω and ἠγούσιν ἤγουν (test_untagged_answers).
    ("ἡγεῖσ", "ἐπαρέσσω/ήγω", "ἡγέομαι"),
    # Forms of other words, left to the steps after the lookup.
    ("ἠγούσιν", "ἐπαρέσσω/ήγω", "ἐπαρέσσω/ήγω"),
    ("ἠγοῦσι", "ἐπαρέσσω/ήγω", "ἐπαρέσσω/ήγω"),
    ("ἠγέσθω", "ἐπαρέσσω/ήγω", "ἐπαρέσσω/ήγω"),
    ("ἤγει", "ἐπαρέσσω/ήγω", "ἐπαρέσσω/ήγω"),
    ("ἤγουσα", "ἐπαρέσσω/ήγω", "ἐπαρέσσω/ήγω"),
    # Other rows keep their lemmas.
    ("Ἁγία", "Ἁγία", "Ἁγία"), ("ὕδρου", "ὕδρος", "ὕδρος"),
    ("ἡγεῖται", "ἡγέομαι", "ἡγέομαι"), ("Κεῖσθαι", "κεῖμαι", "κεῖμαι"),
])
def test_reviewed_readings_136(form, given, lemma):
    assert respelled_lemma(_nfc(form), _nfc(given)) == _nfc(lemma)


def test_reviewed_forms_of_136_are_listed():
    # That no table has a row of its own for them is tested for every
    # reviewed form (test_reviewed_forms_have_no_row_of_their_own).
    for form in ("ἀξίος", "ἀξιος", "ἀξίός"):
        assert GRC_REVIEWED_FORMS[_nfc(form)] == "ἄξιος"


@pytest.mark.parametrize("word, accented", [
    ("Δἴ", True), ("δἴ", True), ("οὔ", True),
    ("Δι’", False), ("Δί’", False), ("δι’", False), ("ἤ", False),
    ("ἀλλ̓", False), ("Διί", False),
])
def test_accented_psili_vowel(word, accented):
    assert core._accented_psili_vowel(_nfc(word)) is accented


def test_accented_psili_is_checked_after_an_elision_only():
    # The function words read through their elided stems are the only ones
    # the check can refuse: οὔ and ἤ keep their breathing and accent and
    # have no elision to strip.
    for word in ("οὔ", "Οὔ", "ἤ", "ἄν", "εἴ"):
        assert core._strip_elision(_nfc(word)) is None
    assert core._strip_elision(_nfc("Δἴ")) == "Δι"


# Readings of the shipped data ------------------------------------------------

_MODELS = {}


def _model(lang):
    if not core.LOOKUP_DB_PATH.exists():
        pytest.skip("Shipped Dilemma data is not installed")
    if lang not in _MODELS:
        _MODELS.clear()
        _MODELS[lang] = (core.Dilemma(lang="all", resolve_articles=True)
                         if lang == "all" else
                         core.Dilemma(lang="grc", skip_numeral_ordinals=True))
    return _MODELS[lang]


# (form, lemma) read untagged with lang="grc", as the corpus lemma step reads
# its vocabulary, without guessing.
_UNTAGGED = [
    ("ἔπειθ", "ἔπειτα"), ("Ἔπειθ", "ἔπειτα"), ("ἕστιν", "εἰμί"),
    ("Ἕστιν", "εἰμί"), ("ἓστιν", "εἰμί"),
    ("ἤγουσιν", "ἤγουν"), ("ἥγουσιν", "ἤγουν"), ("Ἦγουσιν", "ἤγουν"),
    ("ἤγων", "ἤγουν"), ("ἤγεται", "ἡγέομαι"), ("ἥγεται", "ἡγέομαι"),
    ("ἀξίος", "ἄξιος"), ("ἀξιος", "ἄξιος"), ("ἀξίός", "ἄξιος"),
    ("ἀξὶος", "ἄξιος"),
    ("Οὕκουν", "οὔκουν"), ("Κείσθω", "κεῖμαι"),
    ("καν", "κἄν"), ("ΚΑΝ", "κἄν"), ("κΑν", "κἄν"),
    ("Ἁγίας", "ἅγιος"), ("Ἁγίαν", "ἅγιος"), ("Ἁγίᾳ", "ἅγιος"),
    ("Ὑδρα", "ὕδρα"), ("ὑδρα", "ὕδρα"),
    ("Διί", "Ζεύς"), ("Διῖ", "Ζεύς"), ("διὶ", "Ζεύς"), ("Δἴ", "Ζεύς"),
    # Lemmas with characters no Greek word has get no answer, or the
    # answer of the steps after the lookup.
    ("εὐπειθ", None), ("ριτῶν", None), ("εἴκοσιτρεῖς", None),
    ("ἀποβρέξαντες", "ἀποβρέχω"), ("ὑπερέσχεθεν", "ὑπερέχω"),
    ("ἁλοσύδνης", "ἁλοσύδνη"),
    # κέω through the Byzantine respellings: Οὕχουν, which is οὐκοῦν or
    # οὔκουν, is left without an answer.
    ("Οὕχουν", None),
    # Unchanged: the river, the numerals, the words with a diaeresis that
    # the whole-word readings mend, κἂν and κἀν, οὔκουν, ὕδρα, ἅγιος.
    ("Ἀξιοῦ", "Ἀξιός"), ("Ἀξιός", "Ἀξιός"), ("ἄξιος", "ἄξιος"),
    ("ϟϛʹ", "ϟϛʹ"), ("υϟ", "υϟ"), ("Βρισηὶς", "Βρισηΐς"),
    ("Τρωίλον", "Τρωΐλος"), ("κἂν", "κἄν"), ("κἀν", "ἐν"),
    ("οὔκουν", "οὔκουν"), ("κείσθω", "κεῖμαι"), ("ὕδρα", "ὕδρα"),
    ("ἁγίας", "ἅγιος"), ("Δία", "Ζεύς"), ("δι’", "διά"), ("ἤγουν", "ἤγουν"),
    # Phrases and the numerals with a half sign keep their answers.
    ("Κοίλη Συρία", "Κοίλη Συρία"), ("γ∠", "γ∠"), ("ΑΒΓ𐅵", "ΑΒΓ∠"),
    # A numeral joined to the next word is no lemma (#164); Modern Greek
    # reads 1η as 1ος (test_modern_ordinals_with_digits).
    ("20ὁ", None), ("1η", None), ("131.κατέπηξε", None), ("ἡμ[ῖν", None),
    # The words that a compound reconstruction now reads through ἡγέομαι
    # and ἔπειτα.
    ("διηγέσθαι", "διηγέομαι"), ("εἰσῄγεται", "εἰσηγέομαι"),
    ("κᾄπειθ", "ἔπειτα"),
    # Forms of ἐπαρέσσω/ήγω read by other steps (Known gaps): ἡγεῖσ, the
    # final-sigma respelling ἡγεῖς, keeps the row's lemma and reads ἄγω;
    # ἠγούσιν reads ἤγουν through the lookup without accents.
    ("ἡγεῖσ", "ἄγω"), ("ἠγούσιν", "ἤγουν"),
    # Punctuation and asterisks joined to a word get no answer.
    (";αὐτοῖς", None), ("·ἔσεσθαι", None), ("*εἰκέσθω", None),
]


def test_untagged_answers():
    model = _model("grc")
    words = [_nfc(word) for word, _ in _UNTAGGED]
    want = [_nfc(lemma) for _, lemma in _UNTAGGED]
    assert model.lemmatize_batch(words, guess=False) == want
    assert [model.lemmatize(word, guess=False) for word in words] == want


# (form, UPOS, lemma) read with the tag under lang="all", as the annotations
# read the corpus, without guessing.
_TAGGED = [
    ("ἔπειθ", "ADV", "ἔπειτα"), ("ἕστιν", "VERB", "εἰμί"),
    ("ἤγουσιν", "VERB", "ἤγουν"), ("ἥγουσιν", "ADV", "ἤγουν"),
    ("ἀξίος", "ADJ", "ἄξιος"), ("ἀξιος", "ADJ", "ἄξιος"),
    ("Οὕκουν", "ADV", "οὔκουν"), ("Κείσθω", "VERB", "κεῖμαι"),
    ("καν", "SCONJ", "κἄν"),
    ("Ὑδρα", "PROPN", "ὕδρα"), ("ὑδρα", "NOUN", "ὕδρα"),
    ("Διί", "PROPN", "Ζεύς"), ("Διῖ", "PROPN", "Ζεύς"),
    # Δἴ, the elided Δί’, under any tag; Δι’ PROPN stays διά (#159).
    ("Δἴ", "PROPN", "Ζεύς"), ("Δἴ", "NOUN", "Ζεύς"), ("Δί’", "PROPN", "Ζεύς"),
    ("Δι’", "PROPN", "διά"), ("δι’", "ADP", "διά"),
    # A POS cell in Beta Code is no lemma; the untagged reading stands.
    ("γλαυκώπιδος", "ADJ", "γλαυκῶπις"),
    ("Ἀξιοῦ", "PROPN", "Ἀξιός"),
]


def test_tagged_answers():
    model = _model("all")
    words = [_nfc(word) for word, _, _ in _TAGGED]
    tags = [upos for _, upos, _ in _TAGGED]
    want = [_nfc(lemma) for _, _, lemma in _TAGGED]
    assert model.lemmatize_batch_pos(words, tags, guess=False) == want
    assert [model.lemmatize_pos(w, u, guess=False)
            for w, u in zip(words, tags)] == want


def test_modern_ordinals_with_digits():
    if not core.LOOKUP_DB_PATH.exists():
        pytest.skip("Shipped Dilemma data is not installed")
    _MODELS.clear()
    model = core.Dilemma(lang="el")
    words = ["1η", "8ου", "22χρονη", "ἔπειθ"]
    # The Modern tables keep their lemmas; a row of the Ancient table with
    # a Latin letter is refused here too.
    assert model.lemmatize_batch(words, guess=False) == [
        "1ος", "8ος", "22χρονος", None]
