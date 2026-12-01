"""Readings of 1.3.33: with guessing on, the model guesses only for a word
the call without guessing leaves unanswered (#161), and the crasis words and
corrected forms read in their places in the corpus (#161, #162)."""

import contextvars
import threading
import unicodedata

import pytest

from dilemma import core
from dilemma.crasis import CRASIS_TABLE, resolve_crasis
from dilemma.grc_reviewed_forms import GRC_REVIEWED_FORMS


# The order of the calls, with the steps stubbed ------------------------------

def _stub(monkeypatch, answers):
    """A model whose one-pass calls answer from *answers*: word -> (the
    answer without guessing, the answer with it, the fallback step that
    gives the answer without guessing, or None). The step "reading" is a
    reading that replaced a compound answer; "tagged:T", a compound answer
    that a reading of the tagged call replaces under the tag T only. The
    answers in _NOT_WORDS are no lexical heads."""
    model = core.Dilemma.__new__(core.Dilemma)
    calls = []

    def once(words, tags=None, *, attested_only=False, guess=True):
        calls.append((tuple(words), guess))
        if not guess:
            for i, w in enumerate(words):
                step = answers[w][2] or ""
                if step == "reading":
                    model._note_step(w, "compound")
                    model._note_reading(w)
                elif step.startswith("tagged:"):
                    model._note_step(w, "compound")
                    if tags is not None and tags[i] == step[7:]:
                        model._note_reading(w, tags[i])
                else:
                    model._note_step(w, step or None)
        return [answers[w][1 if guess else 0] for w in words]

    def once_pos(words, tags, *, attested_only=False, guess=True):
        return once(words, tags, guess=guess)

    def one(word, *, attested_only=False, guess=True):
        return once([word], guess=guess)[0]

    def one_pos(word, upos, *, attested_only=False, guess=True):
        return once([word], [upos], guess=guess)[0]

    monkeypatch.setattr(model, "_is_lexical_head",
                        lambda lemma, ancient_only=False:
                        lemma not in _NOT_WORDS, raising=False)

    monkeypatch.setattr(model, "_lemmatize_batch_once", once, raising=False)
    monkeypatch.setattr(model, "_lemmatize_batch_pos_once", once_pos,
                        raising=False)
    def verbose(word, prev_word, *, guess):
        lemma = once([word], guess=guess)[0]
        return [core.LemmaCandidate(lemma=lemma)] if lemma else []

    monkeypatch.setattr(model, "_fixed_verbose_candidates", verbose,
                        raising=False)
    monkeypatch.setattr(model, "_is_skipped_ordinal", lambda word: False,
                        raising=False)
    monkeypatch.setattr(model, "_lemmatize_once", one, raising=False)
    monkeypatch.setattr(model, "_lemmatize_pos_once", one_pos, raising=False)
    return model, calls


_ANSWERS = {
    "κᾀπὶ": ("ἐπί", "Ἀπί", None),           # a table answer, and a guess
    "ἀγνωστον": (None, "ἄγνωστος", None),    # no answer without guessing
    "οὐδέν": ("οὐδείς", "οὐδείς", None),
    # An answer of compound decomposition, which a guess outranks, and the
    # same answer for a word in capitals, which it does not.
    "εἰσάξαι": ("εἰσᾴττω", "εἰσάγω", "compound"),
    "ΦΙΛΟΣΤΡΑΤΟΥ": ("Φιλόστρατος", "ΚΟ", "compound"),
    # An answer of the participle step, which comes before a guess.
    "ὑπαροῦντες": ("ὑπαρόω", "ὑπαίρω", "participle"),
    # An answer of the heavy normalization for a word in capitals, which a
    # guess outranks as elsewhere.
    "ΙΣΤΡΟΝ": ("οἶστρος", "Ἴστρος", "byzantine_heavy"),
    # Answers of the light normalization: one the tag allows, and one that
    # plainly disagrees with it, which a guess outranks in a tagged call.
    "Ὁμήρωι": ("Ὅμηρος", "Ὁμήρως", "byzantine"),
    "λέγωι": ("λέγος", "λέγω", "byzantine"),
    # A 1.3.32 reading that replaced the answer of an outranked step.
    "κᾀκεινων": ("ἐκεῖνος", "Κακεινων", "reading"),
    # An answer of the light normalization that is no word.
    "ὑπηχῶι": ("ὑπηχῶ", "ὑπηχέω", "byzantine"),
    # Answers of the light normalization that only a Modern list heads.
    "ἐκδίδωι": ("εκδίδω", "ἐκδίδωμι", "byzantine"),
    "ανεβαινει": ("ανεβαίνω", "αναβαίνω", "byzantine"),
    # ... and one written with an ι adscript but no polytonic mark.
    "κατακρατήσωι": ("κατακρατώ", "κατακρατέω", "byzantine"),
    "κατακρατήσωι\u00b4": ("κατακρατώ", "κατακρατέω", "byzantine"),
    # A compound answer that a reading replaces under NOUN only (an
    # invented word).
    "λογείαν": ("λογεία", "λογεύω", "tagged:NOUN"),
}
_NOT_WORDS = {"ὑπηχῶ"}
_WORDS = ["κᾀπὶ", "ἀγνωστον", "οὐδέν"]


def test_batch_guesses_only_for_unanswered_words(monkeypatch):
    model, calls = _stub(monkeypatch, _ANSWERS)
    assert model.lemmatize_batch(_WORDS) == ["ἐπί", "ἄγνωστος", "οὐδείς"]
    assert calls == [(tuple(_WORDS), False), (("ἀγνωστον",), True)]
    calls.clear()
    assert model.lemmatize_batch(_WORDS, guess=False) == ["ἐπί", None, "οὐδείς"]
    assert calls == [(tuple(_WORDS), False)]


def test_tagged_batch_guesses_only_for_unanswered_words(monkeypatch):
    model, calls = _stub(monkeypatch, _ANSWERS)
    tags = ["ADP", "ADJ", "PRON"]
    assert model.lemmatize_batch_pos(_WORDS, tags) == ["ἐπί", "ἄγνωστος",
                                                       "οὐδείς"]
    assert calls == [(tuple(_WORDS), False), (("ἀγνωστον",), True)]


def test_single_calls_guess_only_for_unanswered_words(monkeypatch):
    model, calls = _stub(monkeypatch, _ANSWERS)
    assert model.lemmatize("κᾀπὶ") == "ἐπί"
    assert model.lemmatize_pos("κᾀπὶ", "ADP") == "ἐπί"
    assert calls == [(("κᾀπὶ",), False)] * 2
    calls.clear()
    assert model.lemmatize("ἀγνωστον") == "ἄγνωστος"
    assert model.lemmatize_pos("ἀγνωστον", "ADJ") == "ἄγνωστος"
    assert calls == [(("ἀγνωστον",), False), (("ἀγνωστον",), True)] * 2
    assert model.lemmatize("ἀγνωστον", guess=False) is None


def test_a_guess_outranks_some_fallback_steps(monkeypatch):
    model, calls = _stub(monkeypatch, _ANSWERS)
    words = ["εἰσάξαι", "ΦΙΛΟΣΤΡΑΤΟΥ", "ὑπαροῦντες"]
    assert model.lemmatize_batch(words) == ["εἰσάγω", "Φιλόστρατος", "ὑπαρόω"]
    assert calls == [(tuple(words), False), (("εἰσάξαι",), True)]
    assert model.lemmatize_batch_pos(words, ["VERB", "PROPN", "VERB"]) == [
        "εἰσάγω", "Φιλόστρατος", "ὑπαρόω"]
    assert [model.lemmatize(w) for w in words] == ["εἰσάγω", "Φιλόστρατος",
                                                   "ὑπαρόω"]
    assert model.lemmatize_batch(words, guess=False) == [
        "εἰσᾴττω", "Φιλόστρατος", "ὑπαρόω"]
    # The notes of one call do not outlive it.
    assert core._READING.get() is None


def test_capitals_and_tags(monkeypatch):
    model, calls = _stub(monkeypatch, _ANSWERS)
    # In capitals the heavy normalization still yields to a guess.
    assert model.lemmatize("ΙΣΤΡΟΝ") == "Ἴστρος"
    # A tagged call sends a light normalization's answer that the tag
    # rejects to the guess; an untagged call and an agreeing tag keep it.
    words = ["Ὁμήρωι", "λέγωι"]
    assert model.lemmatize_batch_pos(words, ["PROPN", "VERB"]) == [
        "Ὅμηρος", "λέγω"]
    assert model.lemmatize_pos("λέγωι", "VERB") == "λέγω"
    assert model.lemmatize_pos("λέγωι", "NOUN") == "λέγος"
    assert model.lemmatize_batch(words) == ["Ὅμηρος", "λέγος"]
    # A reading that replaced an outranked step's answer stands.
    assert model.lemmatize("κᾀκεινων") == "ἐκεῖνος"


def test_answers_that_are_no_words(monkeypatch):
    model, calls = _stub(monkeypatch, _ANSWERS)
    # A light normalization's answer that is no word goes to the guess,
    # tagged or not.
    assert model.lemmatize("ὑπηχῶι") == "ὑπηχέω"
    assert model.lemmatize_batch_pos(["ὑπηχῶι"], ["VERB"]) == ["ὑπηχέω"]
    assert model.lemmatize("ὑπηχῶι", guess=False) == "ὑπηχῶ"
    assert model.lemmatize_verbose("ὑπηχῶι")[0].lemma == "ὑπηχέω"


def test_verbose_keeps_an_answer_before_a_guess(monkeypatch):
    model, calls = _stub(monkeypatch, _ANSWERS)
    # lemmatize_verbose() tests its first candidate as the others test their
    # answer: a table answer, a light normalization's and a participle's
    # stand; an outranked step's and no answer go to the guess.
    for word, want in [("κᾀπὶ", "ἐπί"), ("Ὁμήρωι", "Ὅμηρος"),
                       ("ὑπαροῦντες", "ὑπαρόω"), ("εἰσάξαι", "εἰσάγω"),
                       ("ἀγνωστον", "ἄγνωστος"),
                       ("ΦΙΛΟΣΤΡΑΤΟΥ", "Φιλόστρατος")]:
        assert model.lemmatize_verbose(word)[0].lemma == want, word
    assert model.lemmatize_verbose("ἀγνωστον", guess=False) == []


def test_polytonic_words_take_ancient_heads(monkeypatch):
    model, calls = _stub(monkeypatch, _ANSWERS)
    heads = {"ἐκδίδωμι", "Ὅμηρος"}
    monkeypatch.setattr(model, "_is_ancient_headword",
                        lambda lemma: lemma in heads, raising=False)
    monkeypatch.setattr(core, "_lexical_heads",
                        lambda lang: frozenset({"εκδίδω", "ανεβαίνω"}))
    monkeypatch.delattr(model, "_is_lexical_head")
    # A Modern head is no answer for a word with a breathing, a circumflex,
    # a grave or an iota subscript (here the breathing of ἐκδίδωι), and
    # stands for a monotonic one, and under lang="el".
    assert model.lemmatize("ἐκδίδωι") == "ἐκδίδωμι"
    assert model.lemmatize("Ὁμήρωι") == "Ὅμηρος"
    assert model.lemmatize("ανεβαινει") == "ανεβαίνω"
    model.lang = "el"
    assert model.lemmatize("ἐκδίδωι") == "εκδίδω"


def test_iota_adscript_words_take_ancient_heads(monkeypatch):
    model, calls = _stub(monkeypatch, _ANSWERS)
    monkeypatch.setattr(model, "_is_ancient_headword",
                        lambda lemma: lemma == "κατακρατέω", raising=False)
    monkeypatch.setattr(core, "_lexical_heads",
                        lambda lang: frozenset({"κατακρατώ"}))
    monkeypatch.delattr(model, "_is_lexical_head")
    # κατακρατήσωι has no polytonic mark, but its ι adscript is no Modern
    # spelling: the Modern head of the light normalization goes to the
    # guess.
    assert model.lemmatize("κατακρατήσωι") == "κατακρατέω"
    # The same with a stray mark after it, as the tagged calls read it.
    assert model.lemmatize_batch(["κατακρατήσωι\u00b4"]) == ["κατακρατέω"]
    model.lang = "el"
    assert model.lemmatize("κατακρατήσωι") == "κατακρατώ"


def test_iota_adscript_ending():
    for word in ("κατακρατήσωι", "ἀπάντηι", "Μακάριωι", "ΤΩΙ", "τῶι",
                 "λόγωι’"):
        assert core._ends_in_iota_adscript(word), word
    for word in ("πρωί", "πρωϊ", "λόγῳ", "καί", "ἦϊ", "ι", "ωιδή", "",
                 "χώραι", "ΚΑΙ", "και", "ἀγαθοί", "λόγοι"):
        assert not core._ends_in_iota_adscript(word), word


def test_a_tagged_reading_stands_under_its_tag(monkeypatch):
    model, calls = _stub(monkeypatch, _ANSWERS)
    # A reading replaced the answer under NOUN: it stands before a guess
    # there, and only there.
    words = ["λογείαν", "λογείαν"]
    assert model.lemmatize_batch_pos(words, ["NOUN", "ADJ"]) == [
        "λογεία", "λογεύω"]
    assert calls == [(tuple(words), False), (("λογείαν",), True)]
    assert model.lemmatize_pos("λογείαν", "NOUN") == "λογεία"
    assert model.lemmatize_pos("λογείαν", "ADJ") == "λογεύω"
    assert model.lemmatize("λογείαν") == "λογεύω"


def test_tag_disagreement():
    assert core._tag_disagrees("VERB", "λέγος")
    assert core._tag_disagrees("ADJ", "ἀκριβόω")
    for upos, lemma in [("VERB", "λέγω"), ("VERB", "εἰμί"), ("VERB", "φημί"),
                        ("VERB", "οἶδα"), ("VERB", "σύνοιδα"),
                        ("VERB", "χρή"), ("ADJ", "ἀκριβής"),
                        ("PRON", "ἄμφω"), ("ADV", "ἄνω"), ("ADP", "ὑπεράνω"),
                        ("ADV", "οὐδέπω"), ("ADV", "ὀπίσσω"), ("ADP", "μέσω"),
                        ("ADV", "είσω"), ("ADV", "ουδέπω"), ("ADV", "άφνω"),
                        ("ADV", "παραπάνω"), ("ADV", "απέξω"),
                        ("ADV", "περαιτέρω"), ("NOUN", None), ("X", "λέγω")]:
        assert not core._tag_disagrees(upos, lemma), (upos, lemma)


def test_line_division_join():
    model = core.Dilemma.__new__(core.Dilemma)
    model.lang = "all"
    for word, joined in [("αὐ-τοῦ", "αὐτοῦ"), ("ἐ̣-πί", "ἐ̣πί"),
                         ("ὕ-ψει", "ὕψει"), ("ΑΥ-ΤΟΥ", "ΑΥΤΟΥ"),
                         ("Πα-τρός", "Πατρός"), ("ἄῤ-ῥητος", "ἄῤῥητος"),
                         ("ἄν-δρῶν", "ἄνδρῶν"),
                         ("κα-λοῦσιν’", "καλοῦσιν’"), ("οὐ-δ’", "οὐδ’"),
                         ("ἐκτε-τέλεστ'", "ἐκτετέλεστ'"), ("ὡς-περ", "ὡσπερ"),
                         ("προς-έχειν", "προσέχειν"), ("ὡς-τ’", "ὡστ’"),
                         ("προϲ-έχειν", "προϲέχειν")]:
        assert model._joined_division(word) == joined, word
    # Not a word divided at a line end: two words (a breathing or a capital
    # after the hyphen), a movable ν or a numeral set off, a Modern name in
    # two parts, a doubled word, a Modern ε after a final sigma, more than
    # one hyphen, other characters.
    for word in ("δι-", "-ον", "Α-1", "λόγος", "-", "ἑνα-αὐτῶν", "Μηφρα-ὁ",
                 "Μεν-Ἄμα", "Γραταν-Βοιωτίας", "θέλημα-ν", "Δ-ωι",
                 "Αυστρο-Ουγγαρία", "σιγά-σιγά", "τοῦ-του", "λυ-υλυυ-υυ-υ",
                 "συν-ἐφ’", "γ-ε'", "μας-ε", "μαϲ-ε", "ΜΑΣ-Ε",
                 "<—ἰσ-σειν>"):
        assert model._joined_division(word) == word, word
    # A lowercase Modern compound is joined under lang="all", not "el".
    assert model._joined_division("ελληνο-τουρκικός") == "ελληνοτουρκικός"
    model.lang = "el"
    assert model._joined_division("ελληνο-τουρκικός") == "ελληνο-τουρκικός"
    assert model._joined_division("κυ-βέρνηση") == "κυ-βέρνηση"


def test_participle_head_twins():
    model = core.Dilemma.__new__(core.Dilemma)
    heads = {"συνίστημι", "ἀποδίδωμι"}
    model._dictionary_heads = frozenset(heads)
    twin = model._participle_head_twin
    assert twin("συνιστωντος", "συνιστάω") == "συνίστημι"
    assert twin("αποδωσαι", "ἀποδέω") == "ἀποδίδωμι"
    # A twin the dictionaries do not head is no answer (here διίστημι,
    # left out of the heads above), and an -έω verb's own forms keep it.
    assert twin("διιστωντες", "διιστάω") == "διιστάω"
    assert twin("αποδουντες", "ἀποδέω") == "ἀποδέω"


def test_uncontracted_eo_compounds():
    for lemma in ("νέω", "ἀπονέω", "παρανέω", "ἐννέω", "ὑπονέω", "ἐκνέω",
                  "ἀναπλέω", "ἐκπνέω", "ἐμπνέω", "συμπλέω", "ἐπεκπλέω",
                  "παρεκπλέω", "διεκπλέω", "διαναπνέω", "καταντιπνέω",
                  "ἐξαναπλέω", "ξυμπλέω", "ξυννέω"):
        assert core._uncontracted_eo_compound(lemma), lemma
    # Verbs that end in -νέω, -πλέω or -πνέω but are of other stems: πονέω,
    # ὑμνέω and their compounds (καταπονέω could be split κατ-απο-νέω,
    # προσυμνέω προ-συμ-νέω, so these test the rule that leaves them out),
    # κινέω, ἐπαινέω, ἀποκνέω, εὐοπλέω.
    for lemma in ("καταπονέω", "διαπονέω", "προσυμνέω", "πονέω", "ἐκπονέω",
                  "ὑμνέω", "ἐξυμνέω", "κινέω", "φρονέω", "ἐπαινέω",
                  "καταινέω", "ἀσθενέω", "ἀποκνέω", "εὐοπλέω", "ὀκνέω",
                  "διακονέω"):
        assert core.strip_accents(lemma).endswith(
            ("νεω", "πλεω", "πνεω")), lemma
        assert not core._uncontracted_eo_compound(lemma), lemma
    # Known misses: compounds whose first part is no preverb, and the
    # poetic ἀμπνέω and παρπνέω.
    for lemma in ("δυσπνέω", "πυρπνέω", "ἀμπνέω", "παρπνέω"):
        assert not core._uncontracted_eo_compound(lemma), lemma
    # Other endings, among them θέω, ῥέω and χέω, which are left out.
    for lemma in ("ἀπορέω", "ἀνθέω", "ἀπονοέω", "ἀναπλόω", "ἐπιπροσθέω",
                  "ἐπιθέω", "προχέω", "ἐκχέω", "ἐπιρρέω", "ἀναρρέω", "ῥέω",
                  "", "νε"):
        assert not core._uncontracted_eo_compound(lemma), lemma


def test_contract_twins_never_give_uncontracted_verbs(monkeypatch):
    model = core.Dilemma.__new__(core.Dilemma)
    model._dictionary_heads = frozenset({"ἀναπλόω", "ἀναπλέω", "ἀξιόω",
                                         "ἀξιέω", "παρανοέω"})
    counts = {"ἀναπλόω": 5, "ἀναπλέω": 50, "ἀξιόω": 5, "ἀξιέω": 50}
    monkeypatch.setattr(
        model, "attestation",
        lambda head: ({"source_counts": {"glaux": counts[head]}}
                      if head in counts else None), raising=False)
    # The better attested spelling of a contract verb, but never one of
    # νέω's kin, which have no -ου- (the enclitic step's choice).
    assert model._better_attested_contract_twin("ἀξιόω") == "ἀξιέω"
    assert model._better_attested_contract_twin("ἀναπλόω") == "ἀναπλόω"
    # An -ουντ- form read as an -άω verb of another stem reads the -όω or
    # -έω of its own letters that a list heads; for one of νέω's kin, the
    # -οέω or -όω twin, or nothing.
    monkeypatch.setattr(model, "_is_ancient_headword",
                        lambda lemma: lemma in {"παρανέω", "ἀποπλέω"},
                        raising=False)
    assert model._contract_participle_verb("παρανοῦντες", "ἀνάω") == "παρανοέω"
    assert model._contract_participle_verb("ἀποπλοῦντες", "ἀνάω") is None


def test_contracted_ou_twins(monkeypatch):
    model = core.Dilemma.__new__(core.Dilemma)
    model._dictionary_heads = frozenset({"ἀπονοέω", "ἀναπλόω", "ἐννοέω",
                                         "ἐκπνοέω", "ἐκπνόω"})
    counts = {"ἐκπνοέω": 3, "ἐκπνόω": 12}
    monkeypatch.setattr(
        model, "attestation",
        lambda head: ({"source_counts": {"glaux": counts[head]}}
                      if head in counts else None), raising=False)
    twin = model._contracted_ou_twin
    assert twin("ἀπονέω") == "ἀπονοέω"
    assert twin("ἐννέω") == "ἐννοέω"
    assert twin("ἀναπλέω") == "ἀναπλόω"
    # Both twins headed: the better attested.
    assert twin("ἐκπνέω") == "ἐκπνόω"
    # No twin the dictionaries head: no answer.
    assert twin("ἀποπλέω") is None
    # Not a verb in -έω.
    assert twin("ἀπονέομαι") is None


def test_inner_calls_read_in_one_pass(monkeypatch):
    # lemmatize_batch_pos() reads its baseline with lemmatize_batch(), as
    # before 1.3.33: inside a reading that call reads once, not twice again.
    model, calls = _stub(monkeypatch, _ANSWERS)

    def once_pos(words, tags, *, attested_only=False, guess=True):
        return model.lemmatize_batch(words, attested_only=attested_only,
                                     guess=guess)

    monkeypatch.setattr(model, "_lemmatize_batch_pos_once", once_pos,
                        raising=False)
    assert model.lemmatize_batch_pos(_WORDS, ["ADP", "ADJ", "PRON"]) == [
        "ἐπί", "ἄγνωστος", "οὐδείς"]
    assert calls == [(tuple(_WORDS), False), (("ἀγνωστον",), True)]
    assert not model._in_one_reading()


def test_a_reading_belongs_to_its_thread(monkeypatch):
    model, _ = _stub(monkeypatch, _ANSWERS)
    seen = []
    once = model._lemmatize_once

    def watched(word, *, attested_only=False, guess=True):
        def look():
            seen.append(model._in_one_reading())
        other = threading.Thread(target=look)
        other.start()
        other.join()
        # A thread that inherits the context, as threads do by default on
        # free-threaded Python 3.14, is not in the reading either.
        inherited = threading.Thread(target=contextvars.copy_context().run,
                                     args=(look,))
        inherited.start()
        inherited.join()
        seen.append(model._in_one_reading())
        return once(word, attested_only=attested_only, guess=guess)

    monkeypatch.setattr(model, "_lemmatize_once", watched, raising=False)
    assert model.lemmatize("ἀγνωστον") == "ἄγνωστος"
    # Each pass runs inside a reading of this thread only.
    assert seen == [False, False, True, False, False, True]
    assert not model._in_one_reading()


def test_a_failed_reading_leaves_no_state(monkeypatch):
    model, _ = _stub(monkeypatch, _ANSWERS)

    def fail(word, *, attested_only=False, guess=True):
        raise RuntimeError("no model")

    monkeypatch.setattr(model, "_lemmatize_once", fail, raising=False)
    with pytest.raises(RuntimeError):
        model.lemmatize("κᾀπὶ")
    assert not model._in_one_reading()
    assert core._READING.get() is None


def test_words_in_capitals():
    assert core._in_capitals("ΦΙΛΟΣΤΡΑΤΟΥ") and core._in_capitals("ΚΟ")
    assert not core._in_capitals("Φιλοστράτου")
    assert not core._in_capitals("Α")      # one letter: a numeral or initial
    assert not core._in_capitals("Α΄")


# The crasis table --------------------------------------------------------------

@pytest.mark.parametrize("form, lemma", [
    ("κᾒν", "ἐάν"), ("κᾦνον", "οἶνος"), ("κἄγαθος", "ἀγαθός"),
    ("κἀγαθοῖ", "ἀγαθός"), ("κἀντραγεῖν", "ἐντρώγω"), ("κἆλλον", "ἄλλος"),
    ("τἀλλὰ", "ἄλλος"), ("τἆργον", "ἔργον"), ("τἀπίσω", "ὀπίσω"),
    ("τἀληθὲ", "ἀληθής"), ("ταὐτην", "οὗτος"), ("κἀξια", "ἄξιος"),
    ("κᾷνταῦθα", "ἐνταῦθα"), ("κἀγαθίας", "καλοκἀγαθία"),
    ("κἀδόκους", "δοκέω"), ("τοὔμπρος", "ἔμπροσθεν"), ("τοὔνεκ", "τοὔνεκα"),
    ("τοὔνεκ’", "τοὔνεκα"), ("τοὔνεκ᾽", "τοὔνεκα"), ("τοὔνεκέν", "τοὔνεκα"),
    ("τοὔναντίον", "ἐναντίος"), ("τοὔναντιον", "ἐναντίος"),
    ("τἀναντίον", "ἐναντίος"), ("ταὐτόματον", "αὐτόματος"),
    ("ταὐτόματόν", "αὐτόματος"),
    ("τἀφ", "ἀπό"), ("τἀφ’", "ἀπό"), ("τἀφʼ", "ἀπό"), ("τἀφ᾽", "ἀπό"),
    ("τοὐπ", "ἐπί"), ("τοὐπ’", "ἐπί"), ("τοὐπʼ", "ἐπί"), ("τοὐπ᾽", "ἐπί"),
    ("τοὐπ᾿", "ἐπί"), ("τοὐπ'", "ἐπί"), ("τοὐπ΄", "ἐπί"), ("τοὐπ´", "ἐπί"),
    ("κἀλλ´", "ἀλλά"), ("Κἀλλ´", "ἀλλά"), ("κᾆτα", "εἶτα"),
])
def test_crasis_table_readings(form, lemma):
    assert resolve_crasis(unicodedata.normalize("NFC", form)) == lemma


def test_crasis_table_is_nfc():
    for form in CRASIS_TABLE:
        assert form == unicodedata.normalize("NFC", form)
    # A final mark is not read off a word that is no elided crasis.
    assert resolve_crasis("ἐπ’") is None
    assert resolve_crasis("’") is None


def test_reviewed_forms_of_1_3_33():
    assert GRC_REVIEWED_FORMS["κἀνιδρύουσα"] == "ἐνιδρύω"
    assert GRC_REVIEWED_FORMS["φαρῶσαι"] == "φαρόω"
    assert GRC_REVIEWED_FORMS["ἐννοῦντος"] == "ἐννοέω"
    assert GRC_REVIEWED_FORMS["ἐπινούντες"] == "ἐπινοέω"
    for form in ("περιειλημένος", "περιειλημένη", "περιειλημένων",
                 "περιειλημενος", "περιειλημενον"):
        assert GRC_REVIEWED_FORMS[form] == "περιειλέω"


# Readings of the shipped data and model ---------------------------------------

_MODELS = {}


def _model():
    if not core.LOOKUP_DB_PATH.exists():
        pytest.skip("Shipped Dilemma data is not installed")
    if "all" not in _MODELS:
        _MODELS["all"] = core.Dilemma(lang="all", resolve_articles=True)
    return _MODELS["all"]


# (form, UPOS, lemma): words whose table, reviewed or fallback answer a guess
# replaced in 1.3.32 (κᾀπὶ Ἀπί, τοὔστιν ὅστις, ὑπαροῦντες ὑπαίρω,
# περιειλημένος περιλαμβάνω), and κᾀκ, which read κατά.
_GUESSED_OVER = [
    ("κᾀπὶ", "ADP", "ἐπί"), ("τοὔστιν", "VERB", "εἰμί"),
    ("τοὔστι", "VERB", "εἰμί"), ("κἄνταῦθα", "ADV", "ἐνταῦθα"),
    ("κᾀκεῖναι", "ADJ", "ἐκεῖνος"), ("τοὐμῷ", "ADJ", "ἐμός"),
    ("καὐτὰν", "ADJ", "αὐτός"), ("κᾀν", "ADP", "ἐν"),
    ("κᾄπειτα", "ADV", "ἔπειτα"), ("ὑπαροῦντες", "VERB", "ὑπαρόω"),
    ("ἐννοῦντος", "VERB", "ἐννοέω"), ("φαρῶσαι", "VERB", "φαρόω"),
    ("ΦΙΛΟΣΤΡΑΤΟΥ", "PROPN", "Φιλόστρατος"),
    ("περιειλημένος", "VERB", "περιειλέω"), ("κᾀκ", "ADP", "ἐκ"),
]


@pytest.mark.slow
def test_guessing_keeps_the_table_answer():
    model = _model()
    words = [w for w, _, _ in _GUESSED_OVER]
    tags = [u for _, u, _ in _GUESSED_OVER]
    want = [lemma for _, _, lemma in _GUESSED_OVER]
    assert model.lemmatize_batch_pos(words, tags) == want
    assert model.lemmatize_batch_pos(words, tags, guess=False) == want
    assert [model.lemmatize_pos(w, u) for w, u in zip(words, tags)] == want
    assert model.lemmatize_batch(words) == want
    assert [model.lemmatize(w) for w in words] == want
    assert [model.lemmatize_verbose(w)[0].lemma for w in words] == want
    # The order matters: the guess of the one-pass call of 1.3.32 differs.
    # (κᾀπὶ, in the crasis table since 1.3.34, reads ἐπί before any guess.)
    for word, want_lemma in [("τοὔστιν", "εἰμί"), ("κἄνταῦθα", "ἐνταῦθα")]:
        assert core.Dilemma._one_reading(
            None, model._lemmatize_once, word, guess=True) != want_lemma


# (form, UPOS, lemma): oblique participles whose nominative's row reads a
# late twin of a -μι verb (_participle_head_twin).
_PARTICIPLE_TWINS = [
    ("συνιστῶντος", "VERB", "συνίστημι"), ("ἐφιστῶντες", "VERB", "ἐφίστημι"),
    ("ἀποδῶσαι", "VERB", "ἀποδίδωμι"), ("ἐκδώσας", "VERB", "ἐκδίδωμι"),
]


# (form, UPOS, lemma): -ουντ- participles whose nominative's row reads a
# verb that does not contract ε with ο (_uncontracted_eo_compound), and
# some that the rule leaves alone.
_CONTRACTED_OU_TWINS = [
    ("παρανοῦντες", "VERB", "παρανοέω"), ("ἀπονοῦντος", "VERB", "ἀπονοέω"),
    ("διανοῦντα", "VERB", "διανοέω"), ("ἐπινοῦντα", "VERB", "ἐπινοέω"),
    ("ὑπονοῦντες", "VERB", "ὑπονοέω"),
    ("ἔννοῦντες", "VERB", "ἐννοέω"), ("ἀναπλοῦντες", "VERB", "ἀναπλόω"),
    # Not νέω's kin: πονέω's compounds, and θέω, ῥέω and χέω, which late
    # Greek contracts, keep their verbs.
    ("καταπονούντος", "VERB", "καταπονέω"),
    ("ἐπιπροσθοῦντας", "VERB", "ἐπιπροσθέω"),
    ("ἐπιρροῦντες", "VERB", "ἐπιρρέω"), ("προχοῦντας", "VERB", "προχέω"),
]


@pytest.mark.slow
def test_contracted_ou_participles():
    model = _model()
    words = [w for w, _, _ in _CONTRACTED_OU_TWINS]
    tags = [u for _, u, _ in _CONTRACTED_OU_TWINS]
    want = [lemma for _, _, lemma in _CONTRACTED_OU_TWINS]
    assert model.lemmatize_batch_pos(words, tags, guess=False) == want
    assert model.lemmatize_batch_pos(words, tags) == want
    assert model.lemmatize_batch(words, guess=False) == want
    assert model.lemmatize_batch(words) == want
    assert [model.lemmatize(w) for w in words] == want
    assert [model.lemmatize_pos(w, u) for w, u in zip(words, tags)] == want
    assert [model.lemmatize_verbose(w)[0].lemma for w in words] == want
    # No -οέω or -όω twin of ἐκπνέω is headed: no answer without guessing,
    # where 1.3.32 read ἐκπνέω.
    assert model.lemmatize_batch(["ἐκπνοῦντες"], guess=False) == [None]
    assert model.lemmatize_pos("ἐκπνοῦντες", "VERB", guess=False) is None


@pytest.mark.slow
def test_participle_twins():
    model = _model()
    words = [w for w, _, _ in _PARTICIPLE_TWINS]
    tags = [u for _, u, _ in _PARTICIPLE_TWINS]
    want = [lemma for _, _, lemma in _PARTICIPLE_TWINS]
    assert model.lemmatize_batch_pos(words, tags, guess=False) == want
    assert model.lemmatize_batch_pos(words, tags) == want
    assert model.lemmatize_batch(words, guess=False) == want


# Words the light normalization or the enclitic step answers without
# guessing, which stand before a guess under every public method.
_LIGHT_ANSWERS = [("λεπτῶι", "ADJ", "λεπτός"), ("πρώιην", "ADV", "πρῴην"),
                  ("ἔνδεός", "ADJ", "ἐνδεής")]


@pytest.mark.slow
def test_light_answers_stand_before_a_guess():
    model = _model()
    words = [w for w, _, _ in _LIGHT_ANSWERS]
    tags = [u for _, u, _ in _LIGHT_ANSWERS]
    want = [lemma for _, _, lemma in _LIGHT_ANSWERS]
    assert [model.lemmatize_verbose(w)[0].lemma for w in words] == want
    assert [model.lemmatize(w) for w in words] == want
    assert model.lemmatize_batch(words) == want
    assert model.lemmatize_batch_pos(words, tags) == want
    assert [model.lemmatize_pos(w, u) for w, u in zip(words, tags)] == want


@pytest.mark.slow
def test_answers_that_are_no_words_go_to_the_guess():
    model = _model()
    # The light normalization reads ὑπηχῶι as ὑπηχῶ, which no list heads.
    assert model.lemmatize_pos("ὑπηχῶι", "VERB", guess=False) == "ὑπηχῶ"
    assert model.lemmatize_pos("ὑπηχῶι", "VERB") == "ὑπηχέω"
    assert model.lemmatize_verbose("ὑπηχῶι")[0].lemma == "ὑπηχέω"
    # A Modern head is no answer for a polytonic word.
    assert model.lemmatize_pos("ἐκδίδωι", "VERB", guess=False) == "εκδίδω"
    assert model.lemmatize_pos("ἐκδίδωι", "VERB") == "ἐκδίδωμι"


# (form, UPOS, the model's guess): words nothing answers without guessing
# (#161). ἀάβυκτον, αὐέρα and Στύλλαν, which 1.3.33 listed here with the
# guesses of 1.3.32, have reviewed answers since 1.3.34. The guess for
# Νεουάντων, whose nominative is not certain, is the form itself.
_UNANSWERED = [
    ("Νεουάντων", "PROPN", "Νεουάντων"),
    ("περιεπλανᾶτο", "VERB", "περιπλανάω"),
    ("γνωμοδοτοῦντι", "VERB", "γνωμοδοτέω"),
]


@pytest.mark.slow
def test_guessing_still_answers_unanswered_words():
    model = _model()
    words = [w for w, _, _ in _UNANSWERED]
    tags = [u for _, u, _ in _UNANSWERED]
    want = [lemma for _, _, lemma in _UNANSWERED]
    assert model.lemmatize_batch(words, guess=False) == [None] * len(words)
    assert [model.lemmatize(w) for w in words] == want
    assert model.lemmatize_batch(words) == want
    assert model.lemmatize_batch_pos(words, tags) == want
    assert [model.lemmatize_pos(w, u) for w, u in zip(words, tags)] == want
    assert [model.lemmatize_verbose(w)[0].lemma for w in words] == want


# (form, UPOS, lemma): words divided at a line end, read joined under their
# tag; the light normalization gave the untagged αὐτοῦ, φαίνεται, χάριν.
_DIVIDED = [
    ("αὐ-τοῦ", "PRON", "αὐτός"), ("φαίνε-ται", "VERB", "φαίνω"),
    ("χά-ριν", "NOUN", "χάρις"), ("τού-των", "DET", "οὗτος"),
]


@pytest.mark.slow
def test_divided_words_read_joined_under_their_tag():
    model = _model()
    words = [w for w, _, _ in _DIVIDED]
    tags = [u for _, u, _ in _DIVIDED]
    want = [lemma for _, _, lemma in _DIVIDED]
    assert model.lemmatize_batch_pos(words, tags) == want
    assert model.lemmatize_batch_pos(words, tags, guess=False) == want
    assert [model.lemmatize_pos(w, u) for w, u in zip(words, tags)] == want


# (form, UPOS, lemma): a crasis reading of the table that a POS cell of
# other words of the same letters replaced in 1.3.32 (ταὐτην ADJ ταὐτός,
# PRON αὐτός; κᾒν ADP ἐν; κἆτα ADJ κάτος, κᾆτα CCONJ καί).
_CRASIS_OVER_LOOSE_CELLS = [
    ("ταὐτην", "ADJ", "οὗτος"), ("ταὐτην", "PRON", "οὗτος"),
    ("κᾒν", "ADP", "ἐάν"), ("κἆτα", "ADJ", "εἶτα"), ("κᾆτα", "CCONJ", "εἶτα"),
    # A cell of the word's own spelling still answers.
    ("ταὐτόματον", "NOUN", "αὐτόματον"),
    # Controls, crasis words not read in their places, as in 1.3.32: an own
    # cell (τοὐναντίον ADV, ταὐτὰ ADJ), and a monotonic cell that still
    # answers (οὑκ ADV, mostly οὐκ).
    ("τοὐναντίον", "ADV", "ἐναντίον"), ("ταὐτὰ", "ADJ", "ταὐτός"),
    ("οὑκ", "ADV", "οὐ"),
]


@pytest.mark.slow
def test_crasis_reading_keeps_against_loose_cells():
    model = _model()
    words = [w for w, _, _ in _CRASIS_OVER_LOOSE_CELLS]
    tags = [u for _, u, _ in _CRASIS_OVER_LOOSE_CELLS]
    want = [lemma for _, _, lemma in _CRASIS_OVER_LOOSE_CELLS]
    assert model.lemmatize_batch_pos(words, tags, guess=False) == want
    assert model.lemmatize_batch_pos(words, tags) == want
    assert [model.lemmatize_pos(w, u, guess=False)
            for w, u in zip(words, tags)] == want
