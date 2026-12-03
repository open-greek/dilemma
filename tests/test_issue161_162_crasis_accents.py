"""Readings of 1.3.34: crasis words read alike whatever their accent, and the
corrected corpus words and wrong answers left after 1.3.33 (#161, #162)."""

import unicodedata
from collections import defaultdict
from types import SimpleNamespace

import pytest

from dilemma import core
from dilemma.crasis import (CRASIS_EVERY_TAG, CRASIS_READ_IN_PLACE,
                            CRASIS_TABLE, _GRAVE_LETTERS, _grave_as_acute,
                            read_in_place, reads_under_every_tag,
                            resolve_crasis, tagged_crasis)
from dilemma.grc_reviewed_forms import GRC_REVIEWED_FORM_RECORDS, GRC_REVIEWED_FORMS
from dilemma.grc_reviewed_respellings import contracted_noeo_reading, respelled_lemma


def _nfc(text):
    return unicodedata.normalize("NFC", text) if isinstance(text, str) else text


# Helpers that need no data ---------------------------------------------------

@pytest.mark.parametrize("table", [CRASIS_TABLE, CRASIS_READ_IN_PLACE,
                                   CRASIS_EVERY_TAG])
def test_folded_spellings_agree(table):
    # The table is read with a grave as an acute and a capital consonant
    # as its lowercase letter, so two entries that meet there must agree.
    folded = defaultdict(set)
    for form, lemma in table.items():
        key = _grave_as_acute(form)
        folded[key[:1].lower() + key[1:]].add(lemma)
    assert {key: lemmas for key, lemmas in folded.items() if len(lemmas) > 1} == {}


@pytest.mark.parametrize("form, lemma", [
    # καὶ ἄν, καὶ ἐάν under every accent, case and spelling (#161).
    ("κἄν", "κἄν"), ("κἂν", "κἄν"), ("Κἂν", "κἄν"), ("Κἄν", "κἄν"),
    ("κᾶν", "κἄν"), ("Κᾶν", "κἄν"), ("κᾂν", "κἄν"), ("κᾄν", "κἄν"),
    ("κἆν", "κἄν"), ("κἅν", "κἄν"), ("κἃν", "κἄν"), ("κἇν", "κἄν"),
    ("κᾷν", "κἄν"),
    ("κἀν", "ἐν"), ("Κἀν", "ἐν"),
    ("χἄν", "χἄν"), ("χἂν", "χἄν"), ("Χἂν", "χἄν"),
    ("τἀγαθά", "ἀγαθός"), ("τἀγαθὰ", "ἀγαθός"), ("τἀγαθόν", "ἀγαθός"),
    ("τἀγαθὸν", "ἀγαθός"), ("Τἀγαθὸν", "ἀγαθός"),
    ("κἤν", "ἐάν"), ("κἢν", "ἐάν"), ("τἄν", "ἄν"), ("τἂν", "ἄν"),
    ("κἀπί", "ἐπί"), ("τοὐπί", "ἐπί"), ("τοὐμφανές", "ἐμφανής"),
    ("τωὐτό", "αὐτός"), ("τὠφθαλμώ", "ὀφθαλμός"),
    ("ταὐτό", "αὐτός"), ("ταὐτὸ", "αὐτός"),
    ("ταὐτά", "ταὐτός"), ("ταὐτὰ", "ταὐτός"), ("ταὐτόν", "ταὐτός"),
    ("ταὐτὸν", "ταὐτός"), ("Ταὐτὸν", "ταὐτός"),
    ("κᾀμοί", "ἐγώ"), ("κᾀμοὶ", "ἐγώ"), ("κἀχθές", "ἐχθές"),
    # κἀκεί with an acute is the first half of a divided κἀκείνους (1.3.35).
    ("κἀκεί", "ἐκεῖνος"), ("κἀκεὶ", "ἐκεῖ"),
    ("μεντἄν", "μέντοι"), ("μεντἂν", "μέντοι"),
    # Wrong answers of 1.3.33 (#161).
    ("κᾀκεῖ", "ἐκεῖ"), ("κᾀπ’", "ἐπί"), ("κᾀπ", "ἐπί"), ("κᾀθ᾿", "εἶτα"),
    ("κᾀθ’", "εἶτα"), ("τοὐπίσω", "ὀπίσω"), ("τοὔπισω", "ὀπίσω"),
    ("τοὔμπροσθεν", "ἔμπροσθεν"), ("τοὐντεῦθεν", "ἐντεῦθεν"),
    ("Τοὐντεῦθεν", "ἐντεῦθεν"),
    # Not crasis words of the table: κὰν is Pindar's κατά.
    ("κὰν", None), ("κάν", None), ("λόγος", None),
    # A capitalized vowel is left to the lookup (Οὐκ misprinted, the
    # reflexive Αὑτοῦ); the lowercase spellings are in the table.
    ("Οὑκ", None), ("Αὑτοῦ", None), ("οὑκ", "ἐκ"), ("αὑτοῦ", "αὐτός"),
])
def test_resolve_crasis(form, lemma):
    assert resolve_crasis(_nfc(form)) == _nfc(lemma)


@pytest.mark.parametrize("form, expected", [
    ("κἄν", True), ("κἂν", True), ("Κἂν", True), ("κᾂν", True),
    ("κἀν", True), ("χἂν", True), ("τἀγαθὸν", True), ("κᾀγὼ", True),
    ("κᾀπὶ", True), ("κὰν", False), ("ταὐτὰ", False), ("κἀγώ", False), (None, False),
])
def test_read_in_place(form, expected):
    assert bool(read_in_place(_nfc(form))) is expected


@pytest.mark.parametrize("spelling, expected", [
    ("κἄν", True), ("χἄν", True), ("ταὐτός", True), ("κἀν", True),
    ("αὐτός", False), ("ἄν", False), ("ἐν", False), ("ἀγαθός", False),
])
def test_has_coronis(spelling, expected):
    assert core._has_coronis(_nfc(spelling)) is expected


@pytest.mark.parametrize("word, source, lemma, expected", [
    # A crasis read in its places whose lemma keeps the coronis is a word of
    # its own under every tag.
    ("κἂν", "crasis", "κἄν", True), ("Κἂν", "crasis", "κἄν", True),
    ("χἂν", "crasis", "χἄν", True),
    # A crasis word whose reading no tag changes (crasis.CRASIS_EVERY_TAG).
    ("κἀγὼ", "crasis", "ἐγώ", True), ("κᾀπὶ", "crasis", "ἐπί", True),
    ("Τἀκεῖ", "crasis", "ἐκεῖ", True),
    # Read as another word, or not from the crasis table.
    ("κἀν", "crasis", "ἐν", False), ("τἀγαθὸν", "crasis", "ἀγαθός", False),
    ("κἂν", "lookup", "κἄν", False), ("κἀγὼ", "lookup", "ἐγώ", False),
    # Not read in its places.
    ("ταὐτὰ", "crasis", "ταὐτός", False),
])
def test_crasis_word_of_its_own(word, source, lemma, expected):
    candidate = SimpleNamespace(source=source, lemma=_nfc(lemma))
    assert core.Dilemma._crasis_word_of_its_own(_nfc(word), candidate) is expected


@pytest.mark.parametrize("form, given, lemma", [
    # ὁλκή, pull, weight, dose: the feminine singular (#162).
    ("ὁλκή", "ὁλκός", "ὁλκή"), ("ὁλκῆς", "ὁλκός", "ὁλκή"),
    ("ὁλκῇ", "ὁλκός", "ὁλκή"), ("ὁλκήν", "ὁλκός", "ὁλκή"),
    ("ὁλκὴν", "ὁλκός", "ὁλκή"), ("Ὁλκῇ", "ὁλκός", "ὁλκή"),
    # One word under two heads (#161).
    ("ἐϋσκόπῳ", "ἐΰσκοπος", "εὔσκοπος"), ("ἐϋστρεφὲς", "ἐυστρεφής", "ἐϋστρεφής"),
    ("κάββαλλε", "καββάλλω", "καταβάλλω"), ("ἐντραγών", "ἐντραγεῖν", "ἐντρώγω"),
    ("ἐντραγεῖν", "ἐντραγεῖν", "ἐντρώγω"),
    # The late -ιστάω of an -ίστημι (#161).
    ("συνιστῶν", "συνιστάω", "συνίστημι"), ("καθιστῶν", "καθιστάω", "καθίστημι"),
    ("ἀποκαθιστῶν", "ἀποκαθιστάω", "ἀποκαθίστημι"),
    ("ἐφιστῶν", "ἐφιστάω", "ἐφίστημι"), ("ἀφιστῶν", "ἀφιστάω", "ἀφίστημι"),
    ("ὑφιστᾷ", "ὑφιστάω", "ὑφίστημι"), ("διιστῶν", "διιστάω", "διίστημι"),
    ("ἀντιπεριιστάμενα", "ἀντιπεριιστάω", "ἀντιπεριίστημι"),
    ("ἀποδιιστάς", "ἀποδιιστάω", "ἀποδιίστημι"),
    ("κατεξανιστῶν", "κατεξανιστάω", "κατεξανίστημι"),
    ("προϋφιστῶν", "προϋφιστάω", "προϋφίστημι"),
    ("ἐξιστῶν", "ἐξιστάω", "ἐξίστημι"), ("ἀνιστῶν", "ἀνιστάω", "ἀνίστημι"),
    ("διϊστῶν", "διϊστάω", "διίστημι"), ("περιιστᾷ", "περιϊστάω", "περιίστημι"),
    ("συνδιίσταται", "συνδιϊστάω", "συνδιίστημι"),
    # The contracted -νου- is -νοέω's, not νέω's (#161, #162).
    ("παρανοῦμεν", "παρανέω", "παρανοέω"), ("ἐπινοῦσιν", "ἐπινέω", "ἐπινοέω"),
    ("ἐπινούσιν", "ἐπινέω", "ἐπινοέω"), ("νοῦν", "νέω", "νοέω"),
    ("ἐπινουμένου", "ἐπινέω", "ἐπινοέω"), ("νουσιν", "νέω", "νοέω"),
    ("προνοῦν", "προνέω", "προνοέω"), ("ἔννοῦν", "ἐννέω", "ἐννοέω"),
    # A stem reading of a -νέω still applies to a form without the -νου-:
    # παραινοῦντι παραινέω, not the παρανέω of its row (#159).
    ("παραινοῦντα", "παρανέω", "παραινέω"), ("παραινοῦντι", "παρανέω", "παραινέω"),
])
def test_reviewed_readings(form, given, lemma):
    assert respelled_lemma(_nfc(form), _nfc(given)) == _nfc(lemma)


@pytest.mark.parametrize("form, lemma", [
    # The plural and the masculine of ὁλκός keep it (ταῖς ὁλκαῖς νοήσεσι).
    ("ὁλκαῖς", "ὁλκός"), ("ὁλκοῦ", "ὁλκός"), ("ὁλκόν", "ὁλκός"),
    ("ὁλκός", "ὁλκός"),
    # -νέω forms without the contracted -ου- keep the verb.
    ("παρανέομεν", "παρανέω"), ("νέουσι", "νέω"), ("ἐπινεῖν", "ἐπινέω"),
    # ἀριστάω, to breakfast, κυβιστάω, to tumble, and their compounds are
    # no compounds of ἵστημι; the rows of ἐπιστάω are mostly ἐπίσταμαι
    # misread.
    ("ἀριστῶν", "ἀριστάω"), ("συναριστῶν", "συναριστάω"),
    ("κυβιστῶν", "κυβιστάω"), ("ἐπιστῶν", "ἐπιστάω"),
    ("προαριστῶν", "προαριστάω"), ("ἐκκυβιστῶν", "ἐκκυβιστάω"),
])
def test_reviewed_readings_leave_other_forms(form, lemma):
    assert respelled_lemma(_nfc(form), _nfc(lemma)) == _nfc(lemma)


@pytest.mark.parametrize("form, lemma", [
    ("κἀνιδρύουσα", "ἐνιδρύω"), ("αὔελλαι", "ἄελλα"), ("αὐέρα", "ἀήρ"),
    ("προαναφωνήσῃ", "προαναφωνέω"), ("προϋπεδηλώθη", "προϋποδηλόω"),
    ("στύλλαν", "Στύλλα"), ("ἀριόχον", "Ἀριόχος"), ("ἀριόχος", "Ἀριόχος"),
    ("ἀριόχῳ", "Ἀριόχος"), ("ὑσαεῖς", "Ὑσαεῖς"),
    ("ἀραβαιγύπτιοι", "Ἀραβαιγύπτιος"), ("ἐΰτρεφον", "τρέφω"),
    ("ἀάβυκτον", "ἀάβακτος"), ("συνιστῶντας", "συνίστημι"),
])
def test_reviewed_forms(form, lemma):
    form = _nfc(form)
    assert GRC_REVIEWED_FORMS[form] == _nfc(lemma)
    assert "#161" in GRC_REVIEWED_FORM_RECORDS[form]["evidence"]


@pytest.mark.parametrize("form, lemma", [
    # Wrong answers and words without one listed on #162.
    ("καταλειβόμενοι", "καταλείβω"), ("καταλειβομένου", "καταλείβω"),
    ("κεκάδοντος", "χάζω"), ("οἷόπερ", "οἷος"), ("ἐπίταδέ", "ἐπίταδε"),
    ("λείψαντά", "λείπω"),
])
def test_reviewed_forms_162(form, lemma):
    form = _nfc(form)
    assert GRC_REVIEWED_FORMS[form] == _nfc(lemma)
    assert "#162" in GRC_REVIEWED_FORM_RECORDS[form]["evidence"]


@pytest.mark.parametrize("form, upos, lemma", [
    # κἀν, καὶ ἐν, tagged as a conjunction, a particle or an adverb is κἄν
    # with its accent lost (#161).
    ("κἀν", "SCONJ", "κἄν"), ("κἀν", "PART", "κἄν"), ("κἀν", "ADV", "κἄν"),
    ("Κἀν", "ADV", "κἄν"), ("κἀν", "CCONJ", "κἄν"), ("κἀν", "ADP", None),
    ("Κἀν", "PROPN", None), ("κἀν", "VERB", None), ("κᾀν", "SCONJ", None),
    ("κἂν", "SCONJ", None), ("καν", "SCONJ", None),
    ("", "SCONJ", None), (None, "SCONJ", None),
])
def test_tagged_crasis(form, upos, lemma):
    assert tagged_crasis(_nfc(form), upos) == _nfc(lemma)


def test_every_tag_entries_read_as_the_table():
    # Each word whose reading no tag changes has the reading the crasis
    # table gives it; _TAGGED below reads it under every tag.
    assert {form: resolve_crasis(form) for form in CRASIS_EVERY_TAG} == CRASIS_EVERY_TAG


@pytest.mark.parametrize("form, expected", [
    ("κἀγὼ", True), ("Κἀγὼ", True), ("κἀπὶ", True), ("κἢν", True),
    ("κἀχθὲς", True), ("μεντἂν", True), ("τοὐπίσω", True), ("κᾆτα", True),
    ("τοὔπισω", True), ("τἀκεῖ", True), ("κᾀγὼ", True), ("κᾀπὶ", True),
    # The tags choose between the treebanks' heads, or the letters read
    # another word under some tag (τἂν, τὰ ἐν).
    ("τἂν", False), ("ταὐτὸ", False), ("αὑτοῦ", False), ("κἀν", False),
    ("κἂν", False), ("λόγος", False), ("", False), (None, False),
])
def test_reads_under_every_tag(form, expected):
    assert reads_under_every_tag(_nfc(form)) is expected


def test_grave_letters():
    assert {"ὰ", "ὲ", "ὸ", "ὂ", "ῒ", "ᾲ", "\u0300"} <= _GRAVE_LETTERS
    assert _GRAVE_LETTERS.isdisjoint("άέόὄΐᾴ\u0301\u0342αβ")


# Readings of the shipped data; the calls with guessing need the model -------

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
# its vocabulary.
_UNTAGGED = [
    ("κἂν", "κἄν"), ("Κἂν", "κἄν"), ("κἄν", "κἄν"), ("Κἄν", "κἄν"),
    ("κἆν", "κἄν"), ("κᾶν", "κἄν"), ("κᾂν", "κἄν"), ("κἀν", "ἐν"),
    ("χἂν", "χἄν"), ("χἄν", "χἄν"),
    ("τἀγαθά", "ἀγαθός"), ("τἀγαθὰ", "ἀγαθός"), ("τἀγαθόν", "ἀγαθός"),
    ("τἀγαθὸν", "ἀγαθός"),
    ("ταὐτά", "ταὐτός"), ("ταὐτὰ", "ταὐτός"), ("Ταὐτὸν", "ταὐτός"),
    ("ταὐτὸν", "ταὐτός"), ("ταὐτό", "αὐτός"), ("ταὐτὸ", "αὐτός"),
    ("κᾀκεῖ", "ἐκεῖ"), ("κᾀπ", "ἐπί"), ("κᾀθ᾿", "εἶτα"),
    ("τοὐπίσω", "ὀπίσω"), ("τοὔπισω", "ὀπίσω"), ("τοὔμπροσθεν", "ἔμπροσθεν"),
    ("τοὐντεῦθεν", "ἐντεῦθεν"), ("Τοὐντεῦθεν", "ἐντεῦθεν"),
    ("κἀνιδρύουσα", "ἐνιδρύω"), ("μεντἄν", "μέντοι"), ("μεντἂν", "μέντοι"),
    ("ὁλκῇ", "ὁλκή"), ("ὁλκῆς", "ὁλκή"), ("ὁλκήν", "ὁλκή"), ("Ὁλκῇ", "ὁλκή"),
    ("ὁλκαῖς", "ὁλκός"), ("ὁλκοῦ", "ὁλκός"),
    ("Αὔελλαι", "ἄελλα"), ("αὐέρα", "ἀήρ"), ("προαναφωνήσῃ", "προαναφωνέω"),
    ("προϋπεδηλώθη", "προϋποδηλόω"), ("Στύλλαν", "Στύλλα"),
    ("Ἀριόχον", "Ἀριόχος"), ("Ὑσαεῖς", "Ὑσαεῖς"),
    ("Ἀραβαιγύπτιοι", "Ἀραβαιγύπτιος"), ("ἐΰτρεφον", "τρέφω"),
    ("ἐϋσκόπῳ", "εὔσκοπος"), ("ἐϋστρεφὲς", "ἐϋστρεφής"),
    ("κάββαλλε", "καταβάλλω"), ("κάββαλε", "καταβάλλω"),
    ("ἐντραγεῖν", "ἐντρώγω"), ("συνιστῶν", "συνίστημι"),
    ("καθιστῶν", "καθίστημι"), ("συνιστῶντες", "συνίστημι"),
    ("ἐφιστῶν", "ἐφίστημι"), ("ἐφιστῶντες", "ἐφίστημι"),
    ("συνιστῶντας", "συνίστημι"), ("συνιστῶντος", "συνίστημι"),
    ("παρανοῦμεν", "παρανοέω"), ("ἐπινούσιν", "ἐπινοέω"),
    ("παραινοῦντα", "παραινέω"), ("παραινοῦντι", "παραινέω"),
    ("ἀάβυκτον", "ἀάβακτος"),
    # #162: καταλειβόμενοι and ἐπίταδέ had no answer, Κεκάδοντος none
    # capitalized; οἷόπερ read itself and λείψαντά λείβω.
    ("καταλειβόμενοι", "καταλείβω"), ("καταλειβομένου", "καταλείβω"),
    ("Κεκάδοντος", "χάζω"), ("κεκάδοντος", "χάζω"), ("οἷόπερ", "οἷος"),
    ("ἐπίταδέ", "ἐπίταδε"), ("λείψαντά", "λείπω"),
    # The -ιστάω spelled with a diaeresis (DGE διϊστάω, LBG περιϊστάω,
    # συνδιϊστάω).
    ("διϊστῶν", "διίστημι"), ("περιιστᾷ", "περιίστημι"),
    ("συνδιίσταται", "συνδιίστημι"),
    # Νοουάνται, as Ptolemy, whom Marcian follows, names the people
    # (1.3.35; 1.3.34 left it without an answer). The nominative of
    # Marcian's own spelling is not attested.
    ("Νεουάντων", "Νοουάνται"),
]


def test_untagged_answers():
    model = _model("grc")
    words = [_nfc(word) for word, _ in _UNTAGGED]
    want = [_nfc(lemma) for _, lemma in _UNTAGGED]
    assert model.lemmatize_batch(words, guess=False) == want
    assert [model.lemmatize(word, guess=False) for word in words] == want
    for word, lemma in zip(words, want):
        candidates = model.lemmatize_verbose(word, guess=False)
        assert (candidates[0].lemma if candidates else None) == lemma, word


_ALL_TAGS = ("ADJ", "ADP", "ADV", "AUX", "CCONJ", "DET", "INTJ", "NOUN",
             "NUM", "PART", "PRON", "PROPN", "PUNCT", "SCONJ", "SYM", "VERB",
             "X")
_KAN_TAGS = ("SCONJ", "CCONJ", "PART", "ADV")

# (form, UPOS, lemma) read with the tag, under lang="all" as the annotations
# read the corpus, and under "grc".
_TAGGED = (
    [(form, upos, "κἄν") for form in ("κἂν", "Κἂν", "κἄν", "Κἄν", "κἆν", "κᾶν",
                                      "Κᾶν", "κᾂν", "κᾄν", "κἅν", "Κἅν", "κἃν",
                                      "κᾷν", "κἇν")
     for upos in _ALL_TAGS]
    + [(form, upos, "κἄν" if upos in _KAN_TAGS else "ἐν")
       for form in ("κἀν", "Κἀν") for upos in _ALL_TAGS]
    + [(form, upos, "χἄν") for form in ("χἂν", "Χἂν", "χἄν")
       for upos in _ALL_TAGS]
    # Crasis words whose reading no tag changes, and τοὔνεκα, a crasis
    # word of its own, in every spelling.
    + [(form, upos, lemma)
       for form, lemma in (("κἀγὼ", "ἐγώ"), ("Κἀγὼ", "ἐγώ"), ("κἀγώ", "ἐγώ"),
                           ("κᾀγὼ", "ἐγώ"), ("κᾀγώ", "ἐγώ"),
                           ("κἀπὶ", "ἐπί"), ("κἀπί", "ἐπί"), ("κᾀπὶ", "ἐπί"),
                           ("κᾀπί", "ἐπί"), ("κἤν", "ἐάν"), ("κἢν", "ἐάν"),
                           ("κἆτα", "εἶτα"), ("κᾷτα", "εἶτα"), ("κᾆτα", "εἶτα"),
                           ("κἀχθές", "ἐχθές"), ("κἀχθὲς", "ἐχθές"),
                           ("τοὐπίσω", "ὀπίσω"), ("τοὔπισω", "ὀπίσω"),
                           ("τἀκεῖ", "ἐκεῖ"), ("μεντἂν", "μέντοι"),
                           ("μεντἄν", "μέντοι"), ("τοὔνεκα", "τοὔνεκα"),
                           ("τοὔνεκά", "τοὔνεκα"), ("Τοὔνεκά", "τοὔνεκα"),
                           ("τοὔνεκεν", "τοὔνεκα"), ("Τοὔνεκεν", "τοὔνεκα"),
                           ("τοὔνεκέν", "τοὔνεκα"), ("τοὔνεκ’", "τοὔνεκα"))
       for upos in _ALL_TAGS]
    + [(form, upos, "ἀγαθός") for form in ("τἀγαθὰ", "τἀγαθόν")
       for upos in ("ADJ", "NOUN", "PRON", "DET")]
    + [
        ("ταὐτὰ", "PRON", "αὐτός"), ("ταὐτά", "PRON", "αὐτός"),
        ("Ταὐτὸν", "PRON", "αὐτός"), ("ταὐτὸν", "ADJ", "ταὐτός"),
        ("τοὔμπροσθεν", "ADV", "ἔμπροσθεν"),
        ("τοὐντεῦθεν", "ADV", "ἐντεῦθεν"), ("κᾀκεῖ", "ADV", "ἐκεῖ"),
        ("ὁλκῇ", "NOUN", "ὁλκή"), ("νοῦν", "VERB", "νοέω"),
        ("συνιστῶν", "VERB", "συνίστημι"), ("ἐφιστῶν", "VERB", "ἐφίστημι"),
        ("παρανοῦμεν", "VERB", "παρανοέω"),
        ("Στύλλαν", "PROPN", "Στύλλα"), ("Ἀριόχον", "PROPN", "Ἀριόχος"),
        ("Ὑσαεῖς", "PROPN", "Ὑσαεῖς"), ("Ἀραβαιγύπτιοι", "ADJ", "Ἀραβαιγύπτιος"),
        ("αὐέρα", "NOUN", "ἀήρ"), ("ἀάβυκτον", "ADJ", "ἀάβακτος"),
        ("Αὔελλαι", "NOUN", "ἄελλα"), ("προαναφωνήσῃ", "VERB", "προαναφωνέω"),
        ("προϋπεδηλώθη", "VERB", "προϋποδηλόω"), ("ἐΰτρεφον", "VERB", "τρέφω"),
        ("παραινοῦντα", "VERB", "παραινέω"),
        ("καταλειβόμενοι", "VERB", "καταλείβω"),
        ("Κεκάδοντος", "PROPN", "χάζω"), ("οἷόπερ", "PRON", "οἷος"),
        ("ἐπίταδέ", "ADV", "ἐπίταδε"), ("λείψαντά", "VERB", "λείπω"),
    ]
)


def _tagged():
    words = [_nfc(form) for form, _, _ in _TAGGED]
    tags = [upos for _, upos, _ in _TAGGED]
    want = [_nfc(lemma) for _, _, lemma in _TAGGED]
    return words, tags, want


@pytest.mark.parametrize("lang", ["all", "grc"])
def test_tagged_answers(lang):
    words, tags, want = _tagged()
    model = _model(lang)
    got = model.lemmatize_batch_pos(words, tags, guess=False)
    assert [(w, u, g) for w, u, g, x in zip(words, tags, got, want) if g != x] == []
    got = [model.lemmatize_pos(word, upos, guess=False)
           for word, upos in zip(words, tags)]
    assert [(w, u, g) for w, u, g, x in zip(words, tags, got, want) if g != x] == []


@pytest.mark.slow
def test_tagged_answers_with_guessing():
    # The guess comes after the readings above and does not replace them.
    words, tags, want = _tagged()
    model = _model("all")
    got = model.lemmatize_batch_pos(words, tags, guess=True)
    assert [(w, u, g) for w, u, g, x in zip(words, tags, got, want) if g != x] == []
    got = [model.lemmatize_pos(word, upos) for word, upos in zip(words, tags)]
    assert [(w, u, g) for w, u, g, x in zip(words, tags, got, want) if g != x] == []


@pytest.mark.slow
def test_untagged_answers_with_guessing():
    model = _model("grc")
    words = [_nfc(word) for word, lemma in _UNTAGGED if lemma is not None]
    want = [_nfc(lemma) for _, lemma in _UNTAGGED if lemma is not None]
    assert model.lemmatize_batch(words) == want
    assert [model.lemmatize(word) for word in words] == want
    for word, lemma in zip(words, want):
        assert model.lemmatize_verbose(word)[0].lemma == lemma, word


def test_guessing_keeps_the_readings_with_a_wrong_model(monkeypatch):
    # The annotations read with guessing on. The model guesses only for a
    # word that nothing else answers, so a stand-in model whose every guess
    # is wrong leaves the readings above as they are. This runs without the
    # model files, in every test run; the slow tests above use the model.
    from collections import OrderedDict

    monkeypatch.setattr(core.Dilemma, "_load_model", lambda self: None)
    monkeypatch.setattr(core.Dilemma, "_predict_uncached",
                        lambda self, words, num_beams=4: ["λόγος"] * len(words))
    unknown = _nfc("ἀγνωστοτατον")
    for lang in ("all", "grc"):
        model = _model(lang)
        monkeypatch.setattr(model, "_prediction_cache", OrderedDict(),
                            raising=False)
        words, tags, want = _tagged()
        got = model.lemmatize_batch_pos(words, tags, guess=True)
        assert [(w, u, g) for w, u, g, x in zip(words, tags, got, want)
                if g != x] == [], lang
        got = [model.lemmatize_pos(word, upos, guess=True)
               for word, upos in zip(words, tags)]
        assert [(w, u, g) for w, u, g, x in zip(words, tags, got, want)
                if g != x] == [], lang
        if lang == "grc":
            words = [_nfc(word) for word, lemma in _UNTAGGED if lemma is not None]
            want = [_nfc(lemma) for _, lemma in _UNTAGGED if lemma is not None]
            assert model.lemmatize_batch(words, guess=True) == want
            assert [model.lemmatize(word, guess=True) for word in words] == want
            for word, lemma in zip(words, want):
                assert model.lemmatize_verbose(word, guess=True)[0].lemma == lemma, word
        # The stand-in does answer a word that nothing else answers, in
        # every call.
        assert model.lemmatize_batch_pos([unknown], ["ADJ"], guess=True) == ["λόγος"], lang
        assert model.lemmatize_pos(unknown, "ADJ", guess=True) == "λόγος", lang
        assert model.lemmatize_batch([unknown], guess=True) == ["λόγος"], lang
        assert model.lemmatize(unknown, guess=True) == "λόγος", lang
        assert model.lemmatize_verbose(unknown, guess=True)[0].lemma == "λόγος", lang


@pytest.mark.parametrize("form, lemma, expected", [
    ("νουσιν", "νοέω", True), ("νοῦσι", "νοέω", True),
    ("παρανοῦμεν", "παρανοέω", True), ("διανουσι", "διανοέω", True),
    # The regular contractions of νοέω, and lemmas no row respells.
    ("νοοῦσι", "νοέω", False), ("νοεῖ", "νοέω", False),
    ("παρανοοῦμεν", "παρανοέω", False), ("ἀγνοοῦσι", "ἀγνοέω", False),
    ("νουσιν", "νέω", False), (None, "νοέω", False), ("νουσιν", None, False),
])
def test_contracted_noeo_reading(form, lemma, expected):
    assert contracted_noeo_reading(_nfc(form), _nfc(lemma)) is expected


def test_no_unlisted_compound_on_a_contracted_noeo(monkeypatch):
    # With guessing, a word the model only echoes goes to the compound step.
    # The -νοέω that νουσιν now reads is no base for an unlisted compound:
    # μαρμαίνουσιν is no μαρμαι- + νοέω, as it was no μαρμαι- + νέω in
    # 1.3.33, and δημαίνουσιν (δειμαίνουσιν misspelled) keeps δειμαίνω.
    from collections import OrderedDict

    monkeypatch.setattr(core.Dilemma, "_load_model", lambda self: None)
    monkeypatch.setattr(core.Dilemma, "_predict_uncached",
                        lambda self, words, num_beams=4: list(words))
    model = _model("all")
    monkeypatch.setattr(model, "_prediction_cache", OrderedDict(), raising=False)
    for word in ("μαρμαίνουσιν", "δημαίνουσιν"):
        word = _nfc(word)
        got = [model.lemmatize_pos(word, "VERB", guess=True),
               model.lemmatize_batch_pos([word], ["VERB"], guess=True)[0],
               model.lemmatize(word, guess=True)]
        got += [c.lemma for c in model.lemmatize_verbose(word, guess=True)]
        assert not [g for g in got if g and g.endswith(_nfc("νοέω"))], (word, got)
    # δημαίνουσιν keeps δειμαίνω, its answer without guessing.
    word = _nfc("δημαίνουσιν")
    assert model.lemmatize_pos(word, "VERB", guess=True) == _nfc("δειμαίνω")
    assert model.lemmatize_batch_pos([word], ["VERB"], guess=True) == [_nfc("δειμαίνω")]
