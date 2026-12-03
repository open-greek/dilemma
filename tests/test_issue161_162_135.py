"""Readings of 1.3.35: the wrong and doubtful answers of 1.3.34, the forms
of corrected corpus readings it left without an answer, and καὶ ἐν read
from the word that follows (#161, #162)."""

import unicodedata

import pytest

from dilemma import core
from dilemma.crasis import (CRASIS_FIRST_HALVES, CRASIS_TABLE,
                            crasis_in_context, read_in_place, resolve_crasis)
from dilemma.grc_reviewed_forms import GRC_REVIEWED_FORMS
from dilemma.grc_reviewed_respellings import respelled_lemma
from dilemma.nonlexical import classify_nonlexical


def _nfc(text):
    return unicodedata.normalize("NFC", text) if isinstance(text, str) else text


# Helpers that need no data ---------------------------------------------------

@pytest.mark.parametrize("form, lemma", [
    # The first half of a divided κἀκείνους, κἀκείνων, κἀκείνην.
    ("κἀκεί", "ἐκεῖνος"), ("Κἀκεί", "ἐκεῖνος"),
    # κἀκεῖ with a grave, and κἀκεῖ without its coronis (κἀκεῖ itself is
    # read through its monotonic spelling, κακεί).
    ("κἀκεὶ", "ἐκεῖ"),
    ("κάκει", "ἐκεῖ"), ("Κάκει", "ἐκεῖ"), ("κακεῖ", "ἐκεῖ"), ("κακεί", "ἐκεῖ"),
    ("κακεὶ", "ἐκεῖ"), ("κάκεῖ", "ἐκεῖ"), ("Κάκεῖ", "ἐκεῖ"), ("κάκεί", "ἐκεῖ"),
    ("κἄκει", "ἐκεῖ"), ("κακει", "ἐκεῖ"),
    # Not in the tables.
    ("κακεῖνο", None), ("κακός", None),
])
def test_kakei(form, lemma):
    assert resolve_crasis(_nfc(form)) == _nfc(lemma)


def test_first_halves_are_read_exactly():
    # A grave is not read as an acute here, so the table's κἀκεὶ keeps ἐκεῖ.
    for form, lemma in CRASIS_FIRST_HALVES.items():
        assert resolve_crasis(form) == lemma
        assert read_in_place(form)
        grave = unicodedata.normalize(
            "NFC", unicodedata.normalize("NFD", form).replace("́", "̀"))
        assert resolve_crasis(grave) == CRASIS_TABLE[grave]
    assert read_in_place("κάκει") and read_in_place("Κάκει")


@pytest.mark.parametrize("form, upos, following, lemma", [
    # καὶ ἐν before the dative of the article or of a demonstrative.
    ("κἀν", "CCONJ", "τοῖς", "ἐν"), ("Κἀν", "ADV", "τούτῳ", "ἐν"),
    ("κἀν", "SCONJ", "τῷ", "ἐν"), ("κᾀν", "VERB", "τούτῳ", "ἐν"),
    ("κἀν", "ADP", "ταῖς", "ἐν"), ("κἀν", None, "ἐκείνῳ", "ἐν"),
    ("κἃν", "ADP", "τούτῳ", "ἐν"), ("κᾶν", "ADP", "τῷ", "ἐν"),
    ("κἂν", "ADP", "Τοῖς", "ἐν"), ("κἀν", "CCONJ", "τοῖσι", "ἐν"),
    ("κἀν", "CCONJ", "τῷδε", "ἐν"), ("κᾀν", "ADV", "τοῖν", "ἐν"),
    # Accented spellings under another tag, and other next words: the call
    # for the word alone stands.
    ("κἂν", "SCONJ", "τούτῳ", None), ("κἄν", "PART", "τοῖς", None),
    ("κἆν", "ADP", "δέοντι", None), ("κἀν", "SCONJ", "μὴ", None),
    ("κἀν", "CCONJ", "ἐπ’", None), ("κὰν", "ADP", "τῷ", None),
    ("καί", "CCONJ", "τῷ", None), ("κἀν", "CCONJ", None, None),
    (None, "ADP", "τῷ", None), ("κἀν", "ADP", "", None),
])
def test_crasis_in_context(form, upos, following, lemma):
    assert crasis_in_context(_nfc(form), upos, _nfc(following)) == _nfc(lemma)


@pytest.mark.parametrize("form, given, lemma", [
    # ὁλκή's four forms, whole, whatever the breathing and the grave.
    ("ὁλκή", "ὁλκός", "ὁλκή"), ("ὁλκῆς", "ὁλκός", "ὁλκή"),
    ("ὁλκῇ", "ὁλκός", "ὁλκή"), ("ὁλκήν", "ὁλκός", "ὁλκή"),
    ("ὁλκὴν", "ὁλκός", "ὁλκή"), ("Ὀλκὴ", "ὁλκός", "ὁλκή"),
    ("ὀλκῆς", "ὁλκός", "ὁλκή"), ("ὁλκῆ", "ὁλκός", "ὁλκή"),
    # No form of ὁλκή: ὀλκὴς (ὁλκὸς misread) and other words in ὁλκή-.
    ("ὀλκὴς", "ὁλκός", "ὁλκός"), ("ὁλκής", "ὁλκός", "ὁλκός"),
    ("ὁλκήνα", "ὁλκός", "ὁλκός"), ("ὁλκαῖς", "ὁλκός", "ὁλκός"),
    # ὀλκὴς reads ὁλκός also where a POS cell gives ὁλκή or ὁλκεύς.
    ("ὀλκὴς", "ὁλκή", "ὁλκός"), ("ὀλκὴς", "ὁλκεύς", "ὁλκός"),
    ("ὁλκῆς", "ὁλκή", "ὁλκή"), ("ὁλκέως", "ὁλκεύς", "ὁλκεύς"),
    # κεδρῶν and ἀθανατοῖς, misaccented, are no verb forms in their places.
    ("κεδρῶν", "κεδρόω", "κέδρος"), ("κεδροῦν", "κεδρόω", "κεδρόω"),
    ("κέδρων", "κεδρόω", "κεδρόω"),
    ("ἀθανατοῖς", "ἀθανατόω", "ἀθάνατος"), ("ἀθανατοῖ", "ἀθανατόω", "ἀθανατόω"),
    ("ἀθανάτοις", "ἀθανατόω", "ἀθανατόω"),
    # Rows wrong in every place (#162): λείψαντα is λείπω, Μέλαινά μέλας.
    ("λείψαντα", "λείβω", "λείπω"), ("Λείψαντα", "λείβω", "λείπω"),
    ("λείψας", "λείβω", "λείβω"), ("Μέλαινά", "Μελαίνα", "μέλας"),
    ("Μελαίνα", "Μελαίνα", "Μελαίνα"),
    # ἐμβάτη, a head of no lexicon: ἐμβάτης, ἐμβατός or ἐμβαίνω by accent.
    ("ἐμβάτας", "ἐμβάτη", "ἐμβάτης"), ("Ἐμβάτα", "ἐμβάτη", "ἐμβάτης"),
    ("ἐμβατῶν", "ἐμβάτη", "ἐμβάτης"), ("ἐμβάτῃ", "ἐμβάτη", "ἐμβάτης"),
    ("ἐμβατα", "ἐμβάτη", "ἐμβατός"), ("ἔμβατα", "ἐμβάτη", "ἐμβατός"),
    ("ἐμβατὴν", "ἐμβάτη", "ἐμβατός"), ("ἐμβάς", "ἐμβάτη", "ἐμβαίνω"),
    ("ενβάτης", "ἐμβάτη", "ἐμβάτης"), ("ἐνβάτης", "ἐμβάτη", "ἐμβάτης"),
    ("εμβατών", "ἐμβάτη", "ἐμβάτης"), ("ἐμβάσει", "ἐμβάτη", "ἐμβάτη"),
    # A key without accents is left to the word as written.
    ("εμβατην", "ἐμβάτη", "ἐμβάτη"), ("εμβατου", "ἐμβάτη", "ἐμβάτη"),
    ("εμβας", "ἐμβάτη", "ἐμβάτη"),
    # The whole-word readings by bare letters still hold (εὐοῖ).
    ("εὐοΐ", "εὕω", "εὐοῖ"), ("εὕοιμι", "εὕω", "εὕω"),
])
def test_whole_word_readings(form, given, lemma):
    assert respelled_lemma(_nfc(form), _nfc(given)) == _nfc(lemma)


@pytest.mark.parametrize("token, label", [
    # Numerals that lost their keraia, spelled with koppa or sampi.
    ("υϟ", "numeral"), ("υϟθ", "numeral"), ("ΥϞ", "numeral"),
    ("ϡϟα", "numeral"), ("υϟ\u0374", "numeral"),
    # Not numerals: a breathing, letters out of order, archaic koppa, words.
    ("ὑϟ", None), ("ϟυ", None), ("ϙόρϝα", None), ("λόγος", None),
    ("ϞϠ", "consonant-cluster"), ("δρϟ", "consonant-cluster"),
])
def test_bare_numerals(token, label):
    assert classify_nonlexical(_nfc(token)) == label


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


def test_reviewed_forms_of_135_are_listed():
    # That no table has a row of its own for them is tested for every
    # reviewed form (test_reviewed_forms_have_no_row_of_their_own).
    for form in ("νεουάντων", "ἀρχίαλον", "ἀρχίαλος", "ἀρχίαλῳ", "ἐπαναστάτας",
                 "ὑφεστώτας", "τάλφιτα", "δορῆν", "ἀβεσσα", "ὕφιστον",
                 "ὕφιστος", "ἀπιστάων", "περιίσται", "ἀπισταὼν", "ἀπιστῶντων",
                 "ἐπίνουν", "ὑπὸνουν", "ταλοῖς", "χεδρῶν", "πρόνουν",
                 "πρὸνουν"):
        assert form in GRC_REVIEWED_FORMS


# (form, lemma) read untagged with lang="grc", as the corpus lemma step reads
# its vocabulary, without guessing.
_UNTAGGED = [
    # Forms of corrected corpus readings with no answer in 1.3.34.
    ("Νεουάντων", "Νοουάνται"), ("Ἀρχίαλον", "Ἀγχίαλος"),
    ("Ἀρχίαλος", "Ἀγχίαλος"), ("Ἀρχίαλῳ", "Ἀγχίαλος"),
    ("ἐπαναστάτας", "ἐπαναστάτης"), ("ὑφεστώτας", "ὑφίστημι"),
    ("τάλφιτα", "ἄλφιτον"), ("δορῆν", "δορά"), ("Ἀβεσσα", "Ἀβεσσά"),
    ("υϟ", "υϟ"), ("υϟθ", "υϟθ"),
    # Wrong answers of 1.3.34.
    ("ὀλκὴς", "ὁλκός"), ("κἀκεί", "ἐκεῖνος"), ("κάκει", "ἐκεῖ"),
    ("Κάκει", "ἐκεῖ"), ("κακεῖ", "ἐκεῖ"), ("κεδρῶν", "κέδρος"),
    ("ἀθανατοῖς", "ἀθάνατος"), ("ὕφιστον", "ὕψιστος"), ("ὕφιστος", "ὕψιστος"),
    ("ἀπιστάων", "ἀσπιστής"), ("λείψαντα", "λείπω"),
    ("Μέλαινά", "μέλας"), ("ταλοῖς", "Θεσσαλός"), ("ἐμβάς", "ἐμβαίνω"),
    ("ἐμβάται", "ἐμβάτης"), ("ἐμβατα", "ἐμβατός"), ("ἐμβατή", "ἐμβατός"),
    ("ἐμβατὴν", "ἐμβατός"), ("ἔμβατα", "ἐμβατός"), ("ἐμβατῶν", "ἐμβάτης"),
    ("περιίσται", "περίειμι"), ("ἀπισταὼν", "ἀπιστέω"), ("ἀπιστῶντων", "ἀπιστέω"),
    ("ἐπίνουν", "ἐπαινέω"), ("ὑπὸνουν", "ὑπόνοια"), ("Χεδρῶν", "Χεδρῶν"),
    ("πρόνουν", "πρόνοια"), ("πρὸνουν", "πρόνοια"),
    ("κάκεί", "ἐκεῖ"), ("κακει", "ἐκεῖ"), ("κἄκει", "ἐκεῖ"), ("κὰκεῖ", "ἐκεῖ"),
    ("κάκεῖ", "ἐκεῖ"), ("κακεί", "ἐκεῖ"), ("Κάκεῖ", "ἐκεῖ"),
    # Unchanged: ὁλκή's forms, the name Κεδρῶν, εἱστήκει.
    ("ὁλκῆς", "ὁλκή"), ("ὁλκὴν", "ὁλκή"), ("ὀλκῇ", "ὁλκή"), ("ὁλκαῖς", "ὁλκός"),
    ("Κεδρῶν", "Κεδρῶν"), ("κέδρων", "κέδρος"), ("εἱστήκει", "ἵστημι"),
    ("κἀκεὶ", "ἐκεῖ"), ("κἀκεῖ", "ἐκεῖ"), ("ἐμβὰς", "ἐμβαίνω"),
    ("ἐμβατὸν", "ἐμβατός"), ("Θετταλοῖς", "Θεσσαλός"),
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
    ("Νεουάντων", "PROPN", "Νοουάνται"), ("Ἀρχίαλον", "PROPN", "Ἀγχίαλος"),
    ("Ἀρχίαλος", "PROPN", "Ἀγχίαλος"), ("ἐπαναστάτας", "NOUN", "ἐπαναστάτης"),
    ("ὑφεστώτας", "VERB", "ὑφίστημι"), ("τάλφιτα", "NOUN", "ἄλφιτον"),
    ("δορῆν", "NOUN", "δορά"), ("ὕφιστον", "ADJ", "ὕψιστος"),
    ("ἀπιστάων", "NOUN", "ἀσπιστής"), ("υϟ", "NUM", "υϟ"),
    ("κάκει", "ADV", "ἐκεῖ"), ("κακεῖ", "ADV", "ἐκεῖ"),
    ("κεδρῶν", "NOUN", "κέδρος"), ("ἀθανατοῖς", "ADJ", "ἀθάνατος"),
    ("λείψαντα", "VERB", "λείπω"), ("Μέλαινά", "ADJ", "μέλας"),
    ("ταλοῖς", "PROPN", "Θεσσαλός"), ("ἐμβάται", "NOUN", "ἐμβάτης"),
    ("ἐμβατα", "ADJ", "ἐμβατός"), ("ἐμβάς", "VERB", "ἐμβαίνω"),
    ("ὀλκὴς", "NOUN", "ὁλκός"), ("ὀλκὴς", "ADJ", "ὁλκός"),
    ("ὁλκῆς", "NOUN", "ὁλκή"),
    ("περιίσται", "VERB", "περίειμι"), ("ἀπισταὼν", "VERB", "ἀπιστέω"),
    ("ἐπίνουν", "VERB", "ἐπαινέω"), ("ὑπὸνουν", "NOUN", "ὑπόνοια"),
    ("Χεδρῶν", "PROPN", "Χεδρῶν"), ("πρόνουν", "NOUN", "πρόνοια"),
    ("Μέλαινά", "NOUN", "μέλας"), ("κάκει", "NOUN", "ἐκεῖ"),
    ("κάκει", "VERB", "ἐκεῖ"), ("Κάκει", "PROPN", "ἐκεῖ"),
    ("κάκεῖ", "ADJ", "ἐκεῖ"), ("κἀκεί", "ADP", "ἐκεῖνος"),
]


def test_tagged_answers():
    model = _model("all")
    words = [_nfc(word) for word, _, _ in _TAGGED]
    tags = [upos for _, upos, _ in _TAGGED]
    want = [_nfc(lemma) for _, _, lemma in _TAGGED]
    assert model.lemmatize_batch_pos(words, tags, guess=False) == want
    assert [model.lemmatize_pos(w, u, guess=False)
            for w, u in zip(words, tags)] == want
