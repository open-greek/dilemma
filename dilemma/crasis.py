"""Crasis resolution for Ancient Greek.

Crasis is the contraction of two words into one, typically an article
or καί + the following word. For example:
  τοὔνομα = τό + ὄνομα  -> lemma: ὄνομα
  κἀγώ = καί + ἐγώ      -> lemma: κἀγώ (has its own entry)
  τἀνδρός = τοῦ + ἀνδρός -> lemma: ἀνήρ

Rules:
  1. If the crasis form has its own Wiktionary entry with no clear
     main word, return the crasis form itself as the lemma.
  2. For τ- crasis (article + noun), return the lemma of the noun.
  3. For κ- crasis (καί + X), return the lemma of X if identifiable.
  4. For forms not in the table, return None (let caller handle it).
"""

import unicodedata

# Hand-curated crasis table: form -> lemma of the main content word.
# Sources: EN Wiktionary AG entries with "crasis" or "contraction of"
# in the gloss, plus standard Greek grammar references.
CRASIS_TABLE = {
    # τ- crasis: article + noun/adjective -> noun lemma
    "τοὔνομα": "ὄνομα",
    "τοὔνεκα": "τοὔνεκα",       # adverb, has own entry ("for that reason")
    "τοὐναντίον": "ἐναντίος",
    "τοὐμόν": "ἐμός",
    "τοὐμπαλιν": "ἔμπαλιν",
    "τἀργύριον": "ἀργύριον",
    "τἀδικήματα": "ἀδίκημα",
    "τἀναγκαῖα": "ἀναγκαῖος",
    "τἀνδρός": "ἀνήρ",
    "τἀνδρί": "ἀνήρ",
    "τἆλλα": "ἄλλος",
    "τἀκεῖ": "ἐκεῖ",
    "τὠνόματα": "ὄνομα",
    "τὠυτό": "αὐτός",
    "ταὐτός": "αὐτός",
    "ταὐτά": "αὐτός",
    "θάτερα": "ἕτερος",

    # κ- crasis: καί + X -> lemma of X or self if established word
    "κἀγώ": "ἐγώ",
    "κἀγαθός": "ἀγαθός",
    "κἀκ": "ἐκ",
    "κἀν": "ἐν",
    "κἄν": "ἄν",
    "κἀκείνων": "ἐκεῖνος",
    "κἀκεῖθεν": "ἐκεῖθεν",
    "κἀνταῦθα": "ἐνταῦθα",
    "κεἰς": "εἰς",
    "καὐτός": "αὐτός",

    # ὁ/ἡ + X crasis
    "αὑτή": "αὐτός",
    "αὑτοῦ": "αὐτός",
    "οὑκ": "ἐκ",
    "ἁνήρ": "ἀνήρ",
    "ὡνήρ": "ἀνήρ",
    "ὦνερ": "ἀνήρ",
    "ἅνδρες": "ἀνήρ",
    "ἇνδρες": "ἀνήρ",
    "ὧνδρες": "ἀνήρ",
    "ὦνδρες": "ἀνήρ",
    "ὤριστος": "ἄριστος",

    # μέντοι + ἄν
    "μεντἄν": "ἄν",
}

# Crasis words read in their places in the corpus (#161, #162). A POS cell
# that other words of the same letters have (found under the monotonic key,
# which drops the coronis) does not replace these readings.
CRASIS_READ_IN_PLACE = {
    # Where the crasis reading below or a row of the lookup gives another
    # word. An elided form is listed with ’.
    "κᾒν": "ἐάν",          # καὶ ἤν, Ionic ἐάν: κᾒν μὲν στρόφον ἔχῃ (Hp. Aph. 5.41, in Galen), not ἐν
    "κᾦνον": "οἶνος",      # καὶ οἶνον (Ar. Ra. 511; Suda κ 2278), not ὦνος
    "κἄγαθος": "ἀγαθός",   # ὀ δὲ κἄγαθος (Sappho fr. 50), not the name Ἄγαθος
    "κἀγαθοῖ": "ἀγαθός",   # καλοὶ κἀγαθοῖ (Divisiones Aristoteleae), not ἀγαθόω
    "κἀντραγεῖν": "ἐντρώγω",  # καὶ ἐντραγεῖν (Phrynichus, Pherecrates, in Athenaeus), not the infinitive
    # καὶ ἄλλον, as the letters read, not εἴλλω. Its one place in the corpus
    # (ἡ κἆλλον ὑψοῖ, καὶ οὐκ ἐλαττοῖ: Theophylact, In Ioannem) is μᾶλλον
    # misread, where no reading of these letters is right.
    "κἆλλον": "ἄλλος",
    "κἀξια": "ἄξιος",      # οὐ κἀξια οὐδ’ αὐτῶν (apparatus, Excerpta de virtutibus), not ἐξιάομαι
    # καὶ εἶτα, under every tag (Aelius Aristides, Eunapius, Sch. Ar. Ach.),
    # not κάτος ADJ or καί CCONJ.
    "κᾷτα": "εἶτα",
    "κᾆτα": "εἶτα",
    "κἆτα": "εἶτα",
    "κᾷνταῦθα": "ἐνταῦθα",  # ἀλλὰ κᾷνταῦθα πάλιν (Galen, De placitis 9.4), not ε͂νταῦθα
    # καλο- κἀγαθίας, divided at a line end, in both places (Libanius,
    # Declamatio 1.154, Epistula 757.3), not the name Ἀγαθίας.
    "κἀγαθίας": "καλοκἀγαθία",
    # κἀδόκουν (καὶ ἐδόκουν) in Solon's lines, printed κἀδόκους: ἐλπίδ’ εἶχον
    # ἀφνεὰν κἀδόκους ἕκαστος (Ath. Pol. 12), not δοκόω.
    "κἀδόκους": "δοκέω",
    # καὶ ἐκ, καὶ ἐξ and καὶ ἐκτός with καί's ι under the vowel or with
    # the coronis printed as an accent, as κἀκ reads (Galen, Ars medica, De
    # anatomicis administrationibus; Cassius Dio; Aristides Quintilianus),
    # not κατά, the name Καξ or κάκτος.
    "κᾀκ": "ἐκ",
    "κἄκ": "ἐκ",
    "κἂκ": "ἐκ",
    "κᾀξ": "ἐκ",
    "κᾀκτὸς": "ἐκτός",
    "κᾀκτός": "ἐκτός",
    "κἀκεὶ": "ἐκεῖ",       # κἀκεῖ with a grave: κἀκεὶ θεοὶ τὸν γάμον (Apollod.), not κέω
    "καὐτῶν": "αὐτός",     # καὶ αὐτῶν (Proclus, In Rem publicam; Cedrenus), not καυτός, burnt
    "Καὐτῶν": "αὐτός",
    # ἀλλά after a stray Κ of the Patrologia text, as it prints Κἐκείνου:
    # οὐ μόνον ἔφαγεν, Κἀλλὰ καὶ (Photius, In Matthaeum), and «ἀλλὰ τὸν υἱὸν
    # read κἀλλὰ (Herodian, Περὶ παθῶν, Il. 4.400); not καλλά or κάλλος.
    "κἀλλά": "ἀλλά",
    "κἀλλὰ": "ἀλλά",
    "Κἀλλά": "ἀλλά",
    "Κἀλλὰ": "ἀλλά",
    "κἀλλ’": "ἀλλά",       # Κἀλλ´ οὐδὲ ἡ Πέτρου (PG), read through its lowercase
    "Κἀλλ’": "ἀλλά",
    "τἀλλά": "ἄλλος",      # τἆλλα: πάντα τἀλλὰ οἱ παρῆν (Hdt. 3.132, in the Excerpta), not ἀλλά
    "τἀλλὰ": "ἄλλος",
    "τἆργον": "ἔργον",     # τὸ ἔργον (A. D. Conj. 495), not Ἄργος
    "τἀπίσω": "ὀπίσω",     # τὰ ὀπίσω (Sch. E. Or. 1278), not ἔπισος
    "τἄρρητα": "ἄρρητος",  # τί τἄρρητα (Sch. E. Or.), not θάρρος
    "τἀληθὲ": "ἀληθής",    # τἀληθὲ<ς> (Phld. Rh.), not ἀλήθω
    "τἀφ’": "ἀπό",         # τὰ ἀφ’ Ἑλλάδος (euripides.tlg0006-tlg013 540), not ἐπί
    "τἀφ": "ἀπό",
    "τοὐπ’": "ἐπί",        # τὸ ἐπ’ ἐμέ (E. Or. 1345, IA 1557; Lys. 12.17), not ὑπό
    "τοὐπ": "ἐπί",
    # τὸ ἔμπροσθεν: ἐς τοὔμπρος θεν, divided by a space (Aretaeus, two
    # places), and εἰς τοὔμπρος (Photius, Lexicon), not the vernacular ὀμπρός.
    "τοὔμπρος": "ἔμπροσθεν",
    # The elided and the enclitic τοὔνεκα read as τοὔνεκα reads.
    "τοὔνεκ": "τοὔνεκα",
    "τοὔνεκ’": "τοὔνεκα",
    "τοὔνεκέν": "τοὔνεκα",
    # τὸ ἐναντίον with the accent of the crasis misplaced, as τοὐναντίον
    # reads, not the adverb ἐναντίον.
    "τοὔναντίον": "ἐναντίος",
    "τοὔναντιον": "ἐναντίος",
    "τἀναντίον": "ἐναντίος",
    # τὸ αὐτόματον, as ταὐτομάτου and ταὐτόματα read: the dictionaries
    # head αὐτόματος (ταὐτόματον ἐστι τῷ βίῳ, Stobaeus).
    "ταὐτόματον": "αὐτόματος",
    "ταὐτόματόν": "αὐτόματος",
    # ταύτην printed with a smooth breathing in all twelve places of the
    # corpus (τὴν σφραγῖδα ταὐτην, Epiph. Ancoratus), not τὴν αὐτήν.
    "ταὐτην": "οὗτος",
}
CRASIS_TABLE.update(CRASIS_READ_IN_PLACE)

# Apostrophe-shaped marks an elided form may end with; the table lists ’.
_ELISION_MARKS = ("\u2019", "\u02bc", "\u1fbd", "\u1fbf", "'", "\u0384",
                  "\u00b4")


def resolve_crasis(form: str) -> str | None:
    """Resolve a crasis form to the lemma of its main content word.

    Returns the lemma if known, or None if the form is not recognized
    as crasis.
    """
    return _table_entry(CRASIS_TABLE, form)


def read_in_place(form: str) -> bool:
    """Whether *form*, or its lowercase spelling, is one of the crasis words
    read in their places in the corpus (CRASIS_READ_IN_PLACE)."""
    if not isinstance(form, str):
        return False
    return any(_table_entry(CRASIS_READ_IN_PLACE, spelling) is not None
               for spelling in (form, form[:1].lower() + form[1:]))


def _table_entry(table: dict, form: str) -> str | None:
    if not isinstance(form, str):
        return None
    lemma = table.get(form)
    if lemma is None and form[-1:] in _ELISION_MARKS and len(form) > 1:
        lemma = table.get(form[:-1] + "\u2019")
    return lemma


# ---- Crasis restoration (#161, #162) -----------------------------------------
#
# A crasis of καί or of the article with a word that opens with a vowel writes
# the merged vowel with a coronis (a smooth breathing inside the word): κἀκεῖ
# (καὶ ἐκεῖ), κᾄπειτα (καὶ ἔπειτα), τοὐπιχειρεῖν (τὸ ἐπιχειρεῖν), τἀμφίβληστρα
# (τὰ ἀμφίβληστρα). The word's lemma is the second word's, which the table
# above lists for the common forms. crasis_restorations() gives the spellings
# the second word may have had, in tiers: the caller reads them against the
# lookup and takes an answer only when one tier gives a single headword.

_PSILI, _DASIA, _SUBSCRIPT = "\u0313", "\u0314", "\u0345"
_ACCENTS = ("\u0301", "\u0300", "\u0342")
_VOWELS = "αεηιουω"

# (consonant, coronis vowel or diphthong, circumflex?) -> tiers of the vowels
# the second word may have opened with. A subscript under the vowel is καί's
# ι: κᾀ is καὶ ἐ- far more often than καὶ ἀ- (κᾀγώ, κᾄπειτα, κᾀκεῖνος).
_KAI_TIERS = {
    "α": (("α", "ε"),), "α_sub": (("ε",), ("α",)), "α_circ": (("ει",), ("α",)),
    "η": (("η", "ε"),), "ω": (("ο", "ω"),),
    "ου": (("ου",),), "αυ": (("αυ",),), "ει": (("ει",),), "οι": (("οι",),),
}
_ARTICLE_TIERS = {
    "α": (("α", "ε"),), "α_sub": (("α", "ε"),), "α_circ": (("α",),),
    "ω": (("ο", "ω"),), "η": (("η", "ε"),),
    "ου": (("ο", "ε", "ου"),), "αυ": (("αυ",),),
}


def _units(word: str) -> list:
    units = []
    for ch in unicodedata.normalize("NFD", word):
        if unicodedata.combining(ch):
            if units:
                units[-1][1].append(ch)
        else:
            units.append([ch, []])
    return units


def is_crasis_shaped(word: str) -> bool:
    """Whether *word* opens with κ or τ and a vowel with a coronis."""
    return bool(crasis_restorations(word))


def crasis_restorations(word: str) -> tuple:
    """The spellings the second word of a crasis *word* may have had, as
    tiers of lowercase NFC spellings; an empty tuple when *word* is no
    crasis of καί or of the article. The second word had a smooth
    breathing: a rough one turns κ and τ into χ and θ (χἠ, θἄτερον)."""
    units = _units(unicodedata.normalize("NFC", word))
    if len(units) < 3 or units[0][0].lower() not in "κτ" or units[0][1]:
        return ()
    first, second = units[1], units[2]
    if first[0].lower() not in _VOWELS:
        return ()
    if _PSILI in first[1] and not first[1].count(_DASIA):
        coronis, marks, rest = first[0].lower(), first[1], units[2:]
    elif (_PSILI in second[1] and not first[1]
          and (first[0] + second[0]).lower() in ("ου", "αυ", "ει", "οι")):
        coronis, marks, rest = (first[0] + second[0]).lower(), second[1], units[3:]
    else:
        return ()
    if not rest or "̈" in marks:
        return ()
    accent = next((mark for mark in marks if mark in _ACCENTS), "")
    key = coronis
    if coronis == "α" and _SUBSCRIPT in marks:
        key = "α_sub"
    if coronis == "α" and accent == "͂":
        key = "α_circ"
    table = _KAI_TIERS if units[0][0].lower() == "κ" else _ARTICLE_TIERS
    tiers = table.get(key)
    if not tiers:
        return ()
    tail = "".join(base + "".join(m) for base, m in rest)
    out = []
    for vowels in tiers:
        tier = []
        for vowel in vowels:
            if accent == "͂" and vowel in ("ε", "ο"):
                continue
            spelling = unicodedata.normalize(
                "NFC", vowel + _PSILI + accent + tail).lower()
            if spelling not in tier:
                tier.append(spelling)
        if tier:
            out.append(tuple(tier))
    return tuple(out)
