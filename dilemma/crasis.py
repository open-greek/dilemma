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
    # τὰ αὐτά as ταὐτὰ reads (2,308 places against 569) and as the lookup
    # reads ταὐτόν, ταὐτῷ and the other cases; the treebanks lemmatize
    # ταὐτά and ταὐτὰ ταὐτός 14 times, αὐτός 8 (#161). Was αὐτός.
    "ταὐτά": "ταὐτός",
    # τὸ αὐτόν, as ταὐτὸν (6,411 places) and ταὐτόν (2,157) read and as the
    # treebanks lemmatize them (ταὐτός 27 times, αὐτός 6); Ταὐτὸν (46) read
    # αὐτός (#161).
    "ταὐτόν": "ταὐτός",
    "θάτερα": "ἕτερος",

    # κ- crasis: καί + X -> lemma of X or self if established word
    "κἀγώ": "ἐγώ",
    "κἀγαθός": "ἀγαθός",
    "κἀκ": "ἐκ",
    "κἀν": "ἐν",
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

    # μέντοι + ἄν: μέντοι, as μεντἂν reads (52 places against 14) and as
    # the treebanks lemmatize μεντἂν and μεντἄν (the AGDT and the Gorman
    # trees, three times; #161). Was ἄν.
    "μεντἄν": "μέντοι",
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
    # κἀκεῖ printed without its coronis, or with the coronis as an accent,
    # which the reduplication step read as κέω (κα-κει, as κε-κει): Ὧδε
    # κάκει περιφερομένους (Athanasius), Κάκει εὗρον ὁ ἑκατονταρχος
    # (Chrysostom), ἦλθον κακεῖ σαλεύοντες (Theophylact), κάκεῖ καταδραθεῖν
    # (Eustathius), ὧδε κἄκει (Hippiatrica), and the unaccented κακει μεν
    # (scholia on Aphthonius). Of the 221 places of κάκει, 9 are κἀκεῖ- of
    # κἀκεῖνος divided at a line end, read so as κἀκεῖ is (#161).
    "κάκει": "ἐκεῖ",
    "κακεῖ": "ἐκεῖ",
    "κακεί": "ἐκεῖ",
    "κάκεῖ": "ἐκεῖ",
    "κάκεί": "ἐκεῖ",
    "κἄκει": "ἐκεῖ",
    "κακει": "ἐκεῖ",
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
    # τὸ ὀπίσω (LSJ τοὔπισω, crasis for τὸ ὀπίσω) and τὸ ἔμπροσθεν, as
    # τἀπίσω, τοὔπισθεν and τοὔμπρος read (#161). τοὐπίσω (574 places) and
    # τοὔμπροσθεν (176) read themselves; τοὔπισω had no answer.
    "τοὐπίσω": "ὀπίσω",
    "τοὔπισω": "ὀπίσω",
    "τοὔμπροσθεν": "ἔμπροσθεν",
    # τὸ ἐντεῦθεν (LSJ τοὐντεῦθεν, Att. crasis for τὸ ἐντεῦθεν), as
    # Τοὐντεῦθεν read and as the treebanks lemmatize it (GLAUx and the AGDT,
    # ἐντεῦθεν 137 times). τοὐντεῦθεν (180 places) read itself.
    "τοὐντεῦθεν": "ἐντεῦθεν",
    # καὶ ἐκεῖ, καὶ ἐπ’ and καὶ εἶθ’ with καί's ι under the vowel, as κᾀκεῖνος,
    # κᾀπὶ and κᾆτα read (#161): ἀλλὰ κᾀκεῖ τὴν πρώτην (Galen, De usu
    # partium; was ἀικής), ὥς γε κᾀπ’ αὐτῶν (Galen; was ΚΑΠ), κᾀθ’ οὕτω
    # πρὸς τὴν βασιλεύουσαν (Anna Comnena, five places; was κατά). κᾀγώ
    # and κᾀπί, which the lookup reads ἐγώ and ἐπί (κᾀπί with the acute
    # had no answer), are in the table for CRASIS_EVERY_TAG below.
    "κᾀκεῖ": "ἐκεῖ",
    "κᾀπ’": "ἐπί",
    "κᾀπ": "ἐπί",
    "κᾀθ’": "εἶτα",
    "κᾀγώ": "ἐγώ",
    "κᾀπί": "ἐπί",
    "τἄρρητα": "ἄρρητος",  # τί τἄρρητα (Sch. E. Or.), not θάρρος
    "τἀληθὲ": "ἀληθής",    # τἀληθὲ<ς> (Phld. Rh.), not ἀλήθω
    "τἀφ’": "ἀπό",         # τὰ ἀφ’ Ἑλλάδος (euripides.tlg0006-tlg013 540), not ἐπί
    "τἀφ": "ἀπό",
    "τοὐπ’": "ἐπί",        # τὸ ἐπ’ ἐμέ (E. Or. 1345, IA 1557; Lys. 12.17), not ὑπό
    "τοὐπ": "ἐπί",
    # τὸ ἔμπροσθεν: ἐς τοὔμπρος θεν, divided by a space (Aretaeus, two
    # places), and εἰς τοὔμπρος (Photius, Lexicon), not the vernacular ὀμπρός.
    "τοὔμπρος": "ἔμπροσθεν",
    # τοὔνεκα, τοὔνεκεν and their elided and enclitic spellings, under
    # every tag, as the AGDT lemmatizes τοὔνεκα, τοὔνεκά and τοὔνεκ’ (28
    # times). In 1.3.33 τοὔνεκά ADV, τοὔνεκεν ADP and τοὔνεκέν ADP read
    # ἕνεκα from POS cells, while τοὔνεκα ADV read τοὔνεκα.
    "τοὔνεκα": "τοὔνεκα",
    "τοὔνεκά": "τοὔνεκα",
    "τοὔνεκεν": "τοὔνεκα",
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
    # Crasis words whose reading depended on the accent alone (#161). The
    # table is read with a grave as an acute (see _table_entry), so each
    # entry holds for both accents; the reading is that of the spelling the
    # corpus has most and of the treebanks.
    # καὶ ἄν, καὶ ἐάν: a word of its own, as LSJ heads it and as the
    # treebanks lemmatize κἂν (AGDT κἀν 34 times, ἐάν 5, ἄν 4; Gorman κἀν
    # and κἄν 13, ἐάν 7). κἂν was κἀν (an AGDT row; LSJ κἀν is καὶ ἐν), κἄν
    # ἄν. Under a tag the reading holds too (κἂν INTJ was ἄν).
    "κἄν": "κἄν",
    # κἄν printed without its coronis: δεῖ ... κᾶν πάνυ (Suda), Κᾶν ἁμαρτωλὸς
    # ἦς (Chrysostom); LSJ "κἄν (not κᾶν)". Was κάω.
    "κᾶν": "κἄν",
    # κἄν with καί's ι under the vowel (κᾂν τῇ χρείᾳ δεύτερον ᾖ, Galen, Ad
    # Glauconem, 1,051 places; κᾄν γὰρ εὕροι, Clementine Homilies) or with
    # its breathing or accent misprinted (κἆν προσελθών τις, Libanius; κἅν,
    # κἇν). Untagged they read κἄν already; under a tag they read ἐν (ADP),
    # καν (PART), κἀν (CCONJ) or ἄν (INTJ).
    "κᾂν": "κἄν",
    "κᾄν": "κἄν",
    "κᾷν": "κἄν",
    "κἆν": "κἄν",
    "κἇν": "κἄν",
    "κἅν": "κἄν",
    # καὶ ἐν (LSJ κἀν), as the table above reads it, under a tag too (but
    # see CRASIS_BY_TAG): κἀν PART read καν, the cell of the unaccented
    # letters, which is no word.
    "κἀν": "ἐν",
    # καὶ ἃ ἄν (S. OC 13), as the VLG and the Perseus lexica head it; LSJ
    # does not. In the corpus nearly every χἂν and χἄν is κἂν misread (χἂν
    # νόσος, χἂν συκοφαντία, Chrysostom), but the letters read no other
    # word. χἂν was εἷς (a Diorisis row), χἄν itself. The one word here that
    # does not take the reading of its commoner spelling (χἂν): εἷς is no
    # reading of these letters, and the treebanks lack the word.
    "χἄν": "χἄν",
    # τὰ ἀγαθά, τὸ ἀγαθόν, as τἀγαθὰ and τἀγαθὸν read and as the treebanks
    # lemmatize them (AGDT τἀγαθά, τἀγαθὸν ἀγαθός); were themselves.
    "τἀγαθά": "ἀγαθός",
    "τἀγαθόν": "ἀγαθός",
    # καὶ ἤν, Ionic ἐάν, as κἢν (265 places) and κᾒν read: κἤν τινες αὐτέων
    # μὴ πολλὰ γινώσκωσιν (Hp. Decent. 18). κἤν was itself.
    "κἤν": "ἐάν",
    # τοι ἄν (LSJ τἄν), as τἂν reads and as the AGDT lemmatizes it: γένοιτό
    # τἄν πόλλ’ (E. fr.). τἄν was itself.
    "τἄν": "ἄν",
    # καὶ ἐπί, τὸ ἐπί, as κἀπὶ and τοὐπὶ read: κἀπί τι γνώριμον (Gregoras),
    # τοὐπί σ’ (E. Hec. 397). Were themselves.
    "κἀπί": "ἐπί",
    "τοὐπί": "ἐπί",
    # τὸ ἐμφανές, τὸ αὐτό (Ionic), τὼ ὀφθαλμώ, as their grave spellings read
    # (AGDT τοὐμφανὲς ἐμφανής): εἰς τωὐτό (Hp. Epid.), ἐκκαυθήσεται
    # τὠφθαλμώ (Pl. R. 362a). Were themselves.
    "τοὐμφανές": "ἐμφανής",
    "τωὐτό": "αὐτός",
    "τὠφθαλμώ": "ὀφθαλμός",
    # τὸ αὐτό, as ταὐτὸ reads (1,851 places) and as the treebanks lemmatize
    # ταὐτό and ταὐτὸ (AGDT and Gorman, 33 times αὐτός); LSJ ταὐτό "crasis
    # for τὸ αὐτό". ταὐτό was ταὐτός.
    "ταὐτό": "αὐτός",
    # καὶ ἐμοί, as κᾀμοὶ reads: ὤφθη κᾀμοί (Irenaeus). Was κάμνω.
    "κᾀμοί": "ἐγώ",
    # καὶ ἐχθές: the coronis stands for the ἐ- of ἐχθές (οὐ γάρ τι νῦν γε
    # κἀχθές, S. Ant. 456; AGDT ἐχθές). κἀχθὲς was χθές.
    "κἀχθές": "ἐχθές",
}
CRASIS_TABLE.update(CRASIS_READ_IN_PLACE)

# The first halves of words divided at a line end that a crasis entry of
# the table would read as another word, read by their exact spelling (no
# grave is read as an acute; a capital consonant as its lowercase letter).
# κἀκεί, with the acute of κἀκείνους, κἀκείνων, κἀκείνην on its last
# syllable, is such a half in all six places of the corpus (σέ τε κἀκεί νην,
# Glycas; κἀκεί- νους, Libanius), not the adverb κἀκεῖ, which no spelling
# writes with an acute there; κἀκεὶ, with a grave, keeps ἐκεῖ (#161).
CRASIS_FIRST_HALVES = {
    "κἀκεί": "ἐκεῖνος",
}

# Crasis spellings that read another word under some tags (#161). The
# unaccented κἀν is LSJ's κἀν, καὶ ἐν, which the tagger tags ADP (κἀν τούτῳ,
# 4,439 places); tagged as a conjunction, a particle or an adverb it is κἄν
# with its accent lost: κἀν μὴ ὄντως δίκαιον ᾖ, κἀν γὰρ ὑποθώμεθα (SCONJ,
# 20 of 22 places), κἀν ἐπ’ ἄπειρον λεπτύνηται, Κἀν δὲ μεταθῇς (CCONJ, 5
# of 6), κἀν εἰ στάδια ἑκατόν, κἀν γένοιτο (PART, 5 of 5), κἀν ὁρᾷ ἡ ὄψις
# (ADV, 3 of 4). Under these tags κἀν read ἐν or, as PART, καν. The other
# four places are καὶ ἐν and read κἄν as well (κἀν τούτῳ and κἀν μυχῷ,
# SCONJ; κἀν τοῖς ἐφεξῆς, CCONJ; Κἀν τούτῳ, ADV). κᾀν, with καί's ι under
# the vowel, is καὶ ἐν under every tag it has in the corpus (κᾀν τοῖς
# ἐφεξῆς, CCONJ; κᾀν τούτῳ, VERB).
CRASIS_BY_TAG = {
    "κἀν": (frozenset(("SCONJ", "CCONJ", "PART", "ADV")), "κἄν"),
}

# Crasis words whose reading no tag changes (#161): καί, μέντοι or the
# article with ἐγώ, a preposition, a conjunction or an adverb. A POS cell
# that gives one of them another lemma under some tag reads a mistagged
# place (κἀπὶ NOUN ἄπιος, κἆτα NOUN ἄτη, κἤν ADP ἐν, κἀγὼ NOUN ἀγός,
# τοὐπίσω ADJ ἔπισος, τἀκεῖ VERB ἀκέομαι), the word read as two (μεντἂν
# INTJ ἄν, beside PART μέντοι) or another treebank's head (κἀχθές ADV
# χθές). The AGDT and the Gorman trees lemmatize so those they have (the
# AGDT κἀγὼ ἐγώ 35 times, κἀπὶ ἐπί 20, κἀχθές ἐχθές; the Gorman trees
# κἀγὼ ἐγώ 6, μεντἂν μέντοι); the other lemmas are cells of the other
# sources (GLAUx κἀπὶ NOUN ἄπιος, κἤν ADP ἐν). τἄν stays out (the AGDT
# reads one τἂν as τὰ ἐν), and so do ταὐτό and αὑτοῦ, whose tags choose
# between the treebanks' heads (ταὐτό ADJ ταὐτός, untagged αὐτός; αὑτοῦ
# PRON ἑαυτοῦ). The table is read as CRASIS_TABLE is, and each entry reads
# as it does there. It is a list, not a test of the letters: crasis words
# the lookup reads (κἀμέ) are outside it.
CRASIS_EVERY_TAG = {
    "κἀγώ": "ἐγώ",
    "κἀπί": "ἐπί",
    "κἤν": "ἐάν",
    "κᾷτα": "εἶτα",
    "κᾆτα": "εἶτα",
    "κἆτα": "εἶτα",
    "κἀχθές": "ἐχθές",
    "τοὐπίσω": "ὀπίσω",
    "τοὔπισω": "ὀπίσω",
    "μεντἄν": "μέντοι",
    "τἀκεῖ": "ἐκεῖ",
    "κᾀγώ": "ἐγώ",
    "κᾀπί": "ἐπί",
}


def reads_under_every_tag(form: str) -> bool:
    """Whether *form*, or its lowercase spelling, is a crasis word whose
    reading no tag changes (CRASIS_EVERY_TAG)."""
    if not isinstance(form, str) or not form:
        return False
    return any(_table_entry(CRASIS_EVERY_TAG, spelling) is not None
               for spelling in (form, form[:1].lower() + form[1:]))


def tagged_crasis(form: str, upos: str) -> str | None:
    """The reading of *form* (or its lowercase spelling) under the tag
    *upos* where that tag makes a crasis spelling another word
    (CRASIS_BY_TAG), or None."""
    if not isinstance(form, str) or not form:
        return None
    for spelling in (form, form[:1].lower() + form[1:]):
        entry = CRASIS_BY_TAG.get(spelling)
        if entry is not None:
            return entry[1] if upos in entry[0] else None
    return None

# καὶ ἐν before a dative (#161). A call
# for one word reads κἂν, κᾶν, κἆν and the other accented spellings as κἄν
# under every tag, and the unaccented κἀν as κἄν under SCONJ, CCONJ, PART
# and ADV (CRASIS_BY_TAG), as most of their places are; with the word that
# follows, a caller can tell the places that are καὶ ἐν. The accented
# spellings tagged ADP and the unaccented κἀν and κᾀν under any tag are
# καὶ ἐν before the dative of the article or of a demonstrative (οὗτος,
# ἐκεῖνος, ὅδε, the duals among them): κἀν τοῖς ἐφεξῆς (Galen, CCONJ),
# Κἀν τούτῳ δὴ μάλιστα θαυμάσαι (Cyril, ADV), κἃν τούτῳ (Cyril, ADP), κᾶν
# τῷ τέλει τῆς περὶ ψυχῆς (Psellus, ADP). In the corpus annotations
# (corpus-2026-12-03) the rule changes five of the tokens whose lemma
# Dilemma gave, four rightly; the fifth is κἂν with an optative, κἃν τῷ
# Βελλεροφόντῃ σωφροσύνης ἀμφισβητήσαιμι (Suda, ADP). Of the lemmas from
# GLAUx it changes one gold token, κἀν τούτῳ SCONJ (Thucydides 1.81.5),
# lemmatized ἐάν. Before another word the tag alone decides (κἆν δέοντι,
# καὶ ἐν δέοντι, Suda, stays κἄν).
_KAI_EN_DATIVES = frozenset(unicodedata.normalize("NFC", word) for word in (
    "τῷ", "τῇ", "τοῖς", "ταῖς", "τοῖσι", "τοῖσιν", "τῇσι", "τῇσιν",
    "ταῖσι", "ταῖσιν", "τῶι", "τῆι",
    "τούτῳ", "ταύτῃ", "τούτοις", "ταύταις", "τούτοισι", "τούτοισιν",
    "τούτωι", "ταύτηι",
    "ἐκείνῳ", "ἐκείνῃ", "ἐκείνοις", "ἐκείναις", "ἐκείνοισι", "ἐκείνοισιν",
    "ἐκείνωι", "ἐκείνηι",
    "τῷδε", "τῇδε", "τοῖσδε", "ταῖσδε", "τοῖσδεσι", "τοῖσδεσσι", "τοισίδε",
    "τῶιδε", "τῆιδε",
    "τοῖν", "ταῖν", "τοῖνδε", "ταῖνδε", "τούτοιν", "ταύταιν", "ἐκείνοιν",
    "ἐκείναιν",
))
_KAI_EN_UNACCENTED = frozenset(unicodedata.normalize("NFC", word)
                               for word in ("κἀν", "κᾀν"))
_KAN_ACCENTED = frozenset(unicodedata.normalize("NFC", word) for word in (
    "κἄν", "κἂν", "κᾶν", "κᾂν", "κᾄν", "κᾷν", "κἆν", "κἇν", "κἅν", "κἃν"))


def crasis_in_context(form: str, upos: str | None,
                      next_word: str | None) -> str | None:
    """The reading of a κἄν-shaped crasis word that the word after it
    decides, or None where the call for the word alone stands.

    *form* is the crasis word as printed, *upos* its tag (or None) and
    *next_word* the token that follows it. The unaccented κἀν (κᾀν) under
    any tag, and an accented κἄν spelling tagged ADP, read ἐν, καὶ ἐν,
    before the dative of the article or of a demonstrative (see above).
    """
    if not isinstance(form, str) or not form or not isinstance(next_word, str):
        return None
    form = unicodedata.normalize("NFC", form)
    form = form[:1].lower() + form[1:]
    following = unicodedata.normalize("NFC", next_word.strip())
    following = following[:1].lower() + following[1:]
    if following not in _KAI_EN_DATIVES:
        return None
    if form in _KAI_EN_UNACCENTED:
        return "ἐν"
    if upos == "ADP" and form in _KAN_ACCENTED:
        return "ἐν"
    return None


# Apostrophe-shaped marks an elided form may end with; the table lists ’.
_ELISION_MARKS = ("\u2019", "\u02bc", "\u1fbd", "\u1fbf", "'", "\u0384",
                  "\u00b4")


def resolve_crasis(form: str) -> str | None:
    """Resolve a crasis form to the lemma of its main content word.

    Returns the lemma if known, or None if the form is not recognized
    as crasis. The table is read with a grave as an acute and, for a
    capitalized word that opens with a consonant, under its lowercase
    spelling, so that a crasis word reads alike whatever its accent and
    case (κἂν, κἄν, Κἂν κἄν; Ταὐτὸν as ταὐτὸν; #161). A capitalized word
    that opens with a vowel is left to the lookup: at the head of a
    sentence Οὑκ is mostly Οὐκ misprinted, and Αὑτοῦ the reflexive.
    """
    if not isinstance(form, str):
        return None
    half = _first_half(form)
    if half is not None:
        return half
    lemma = _table_entry(CRASIS_TABLE, form)
    if (lemma is None and form[:1] != form[:1].lower()
            and _opens_with_consonant(form)):
        lemma = _table_entry(CRASIS_TABLE, form[:1].lower() + form[1:])
    return lemma


def _first_half(form: str) -> str | None:
    """The reading of *form*, or of its lowercase spelling for a capital
    consonant, in CRASIS_FIRST_HALVES (exact spellings only)."""
    if not form:
        return None
    form = unicodedata.normalize("NFC", form)
    lemma = CRASIS_FIRST_HALVES.get(form)
    if (lemma is None and form[:1] != form[:1].lower()
            and _opens_with_consonant(form)):
        lemma = CRASIS_FIRST_HALVES.get(form[:1].lower() + form[1:])
    return lemma


def _opens_with_consonant(form: str) -> bool:
    first = unicodedata.normalize("NFD", form[:1])[:1].lower()
    return bool(first) and first.isalpha() and first not in "αεηιουω"


def read_in_place(form: str) -> bool:
    """Whether *form*, or its lowercase spelling, is one of the crasis words
    read in their places in the corpus (CRASIS_READ_IN_PLACE) or one of the
    first halves of divided words (CRASIS_FIRST_HALVES)."""
    if not isinstance(form, str):
        return False
    if _first_half(form) is not None:
        return True
    return any(_table_entry(CRASIS_READ_IN_PLACE, spelling) is not None
               for spelling in (form, form[:1].lower() + form[1:]))


def _table_entry(table: dict, form: str) -> str | None:
    if not isinstance(form, str) or not form:
        return None
    spellings = [form]
    if form[-1:] in _ELISION_MARKS and len(form) > 1:
        spellings.append(form[:-1] + "\u2019")
    for spelling in spellings:
        lemma = table.get(spelling)
        if lemma is None:
            # A grave is the acute of a word followed by another: the
            # table holds one spelling for both (κἂν as κἄν, τἀγαθὰ as
            # τἀγαθά). A spelling in NFC without a grave is its own key.
            if (_GRAVE_LETTERS.isdisjoint(spelling)
                    and unicodedata.is_normalized("NFC", spelling)):
                key = spelling
            else:
                key = _grave_as_acute(spelling)
            lemma = _grave_folded(table).get(key)
        if lemma is not None:
            return lemma
    return None


# The characters that are or carry a grave, so that a word without one is
# not normalized twice on every miss of the table.
_GRAVE_LETTERS = frozenset(
    chr(code) for code in range(0x0300, 0x2000)
    if "\u0300" in unicodedata.normalize("NFD", chr(code)))


def _grave_as_acute(form: str) -> str:
    return unicodedata.normalize(
        "NFC", unicodedata.normalize("NFD", form).replace("\u0300", "\u0301"))


_FOLDED_TABLES: dict = {}


def _grave_folded(table: dict) -> dict:
    """*table* keyed by the spellings with a grave read as an acute. Two
    entries that differ only so must read alike (tests check it)."""
    folded = _FOLDED_TABLES.get(id(table))
    if folded is None or folded[0] is not table or folded[1] != len(table):
        index = {}
        for key, lemma in table.items():
            index.setdefault(_grave_as_acute(key), lemma)
        folded = (table, len(table), index)
        _FOLDED_TABLES[id(table)] = folded
    return folded[2]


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
