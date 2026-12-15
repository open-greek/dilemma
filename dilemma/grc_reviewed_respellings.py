"""Reviewed lemma spellings that the lookup and POS-table builds correct.

Some sources give a form a lemma that LSJ spells otherwise, or the lemma of
another verb whose letters are close. ``build_lookup_db.py`` rewrites the
readings of the lookup tables with ``respelled_lemma`` and
``build/build_treebank_pos_lookup.py`` its POS cells, so the lookup and the
POS lookup give the same lemma (#157).
"""

from __future__ import annotations

import unicodedata

# Lemma -> the spelling LSJ heads. λημφθεῖσα and ἀναλημφθεῖσα are the Koine
# spellings of ληφθεῖσα and ἀναληφθεῖσα: λήμπω and ἀναλήμπω are no verbs,
# but expansion rows built from the Koine forms. ὀρθοπνοϊκός, αἱμοπτυϊκός,
# ἐπιληψία and ἐναπόληψις are LSJ's spellings of the other four. (LSJ heads
# the strainer ἡθμός, with the manuscripts' ἠθμός as a variant, so
# ἠθμοῦ keeps the lemma ἡθμός.)
REVIEWED_LEMMA_RESPELLINGS = {
    "λήμπω": "λαμβάνω", "ἀναλήμπω": "ἀναλαμβάνω",
    "ὀρθοπνοικός": "ὀρθοπνοϊκός", "αἱμοπτυικός": "αἱμοπτυϊκός",
    "ἐπιλημψία": "ἐπιληψία", "ἐναπόλημψις": "ἐναπόληψις",
    # LSJ and the DGE head the middle ἀποπλάσσομαι; ἀποπλάσσω came from
    # respelling the treebank cells of ἀποπλήσσω (#159).
    "ἀποπλάσσω": "ἀποπλάσσομαι",
    # GLAUx gives the capitalized Περὶ and Περί the bare letters περι, which
    # no dictionary heads: they are the preposition (#159).
    "περι": "περί",
    # The heads of the προϋ- verbs and adjectives have the diaeresis; rows
    # that drop it give a second, misspelled head beside the right one
    # (προὐπάρχειν προυπάρχω, προὐπάρχων προϋπάρχω; #161). GLAUx's
    # προυφαίνω is the lemma it gives the imperfect προὔφαινε, the crasis
    # of προέφαινε: the verb is προφαίνω (προϋφαίνω, weave before, has the
    # diaeresis; #162).
    "προυπάρχω": "προϋπάρχω", "προυποτίθημι": "προϋποτίθημι",
    "προυπαλείφω": "προϋπαλείφω", "προυφίστημι": "προϋφίστημι",
    "προύπειμι": "προΰπειμι", "πραυντικός": "πραϋντικός",
    "προυφαίνω": "προφαίνω",
    # Rows that read a form as itself, or as a lemma no dictionary heads,
    # where the dictionaries head another spelling (#161): προὐννέπω is the
    # crasis of προεννέπω, προέργου the uncontracted προὔργου, ἆισμα the
    # unsubscripted ᾆσμα, εὐύδροις the dative of εὔυδρος, Ἰάπυγες the
    # plural of Ἰᾶπυξ, τοῦνομα the crasis of τὸ ὄνομα (as τοὔνομα in the
    # crasis table), κυανόχρωτος the stem of κυανόχρως, and προνοοῦμαι
    # the middle of προνοέω, which the lookup reads for προνοοῦμαι itself.
    "προὐννέπω": "προεννέπω", "προέργου": "προὔργου", "ἆισμα": "ᾆσμα",
    "εὐύδροις": "εὔυδρος", "Ἰάπυγες": "Ἰᾶπυξ", "τοῦνομα": "ὄνομα",
    "κυανόχρωτος": "κυανόχρως", "προνοοῦμαι": "προνοέω",
    # One word under two heads (#161): LSJ heads εὔσκοπος (Ep. ἐΰσκ-), which
    # ἐυσκόπῳ reads, where ἐϋσκόπῳ read ἐΰσκοπος; ἐυστρεφής drops the
    # diaeresis of LSJ's and Cunliffe's ἐϋστρεφής; καββάλλω is the apocope of
    # καταβάλλω, which κάββαλε reads (LSJ κάββαλε, Ep. for κατέβαλε; the
    # AGDT lemmatizes so), where κάββαλλε read καββάλλω; ἐντραγεῖν is the
    # aorist infinitive of ἐντρώγω (LSJ), which ἐνέτραγον and κἀντραγεῖν
    # read, where ἐντραγεῖν, ἐντραγών and ἐντραγοῦσαν read the infinitive.
    "ἐΰσκοπος": "εὔσκοπος", "ἐυστρεφής": "ἐϋστρεφής",
    "καββάλλω": "καταβάλλω", "ἐντραγεῖν": "ἐντρώγω",
    # Lemmas of the lookup that are no word (#164). ἔπεiθ and ἕστiν have a
    # Latin i: ἔπειθ is ἔπειθ’, the elided ἔπειτα before a rough breathing,
    # whose mark the tokenizer left apart (ἔπειθ’ ὁ μὲν Ἰξίων, ἔπειθ’ ὅσοι
    # παρῆσαν), as ἔπειθ’ ADV reads; ἕστιν, Ἕστιν and ἓστιν are ἔστιν
    # printed with a rough breathing (οὐκ ἕστιν, ἕστιν οὖν εἰπεῖν), as
    # ἕστιν VERB reads.
    "ἔπεiθ": "ἔπειτα", "ἕστiν": "εἰμί",
    # Zeus: Διί is his dative, which no dictionary heads, and Δἴ the elided
    # Δί’ of νὴ Δί’ and μὰ Δί’ with the apostrophe printed as a smooth
    # breathing (νὴ Δἴ ὅτι, μὰ Δἴ οὐ φαύλων).
    # Διῖ, which the monotonic key reads as Διί, is the same dative.
    "Διί": "Ζεύς", "Δἴ": "Ζεύς",
    # κἀν, καὶ ἐν with its coronis, is no head: the unaccented καν (κΑν,
    # and ΚΑΝ in capitals) that a row reads so is κἄν, καὶ ἄν, as κἂν reads
    # (καν ο τοπος ειη που, in a text printed without accents; καν νῦν παρὰ
    # τῶν ... ἐξευτελίζωμαι, Psellus). The unaccented καν that is καὶ ἐν
    # before a dative in the same text (καν τω συγκατασκευαζομενω) reads
    # κἄν too: crasis_in_context() reads καὶ ἐν only from κἀν with its
    # coronis (#161).
    "κἀν": "κἄν",
    # ἁλοσύδνη written with a spacing rough breathing before its own
    # (Homer's ἁλοσύδνης, of Thetis and Amphitrite).
    "ʽἁλοσύδνη": "ἁλοσύδνη",
}

# The late -ιστάω of an -ίστημι (LSJ ἱστάω, a late form of ἵστημι) reads
# that verb, as the participle step reads it (συνιστῶντος συνίστημι, 1.3.33)
# and as the treebanks mostly lemmatize it (the AGDT and the Gorman trees:
# καθίστημι 9 times against καθιστάω 2, συνίστημι 7 against 3, ἐφίστημι 7
# against none): the rows gave συνιστῶν, καθιστῶν, ἐφιστῶν and συνιστῶντες
# the -ιστάω, where ἐφιστῶντες and συνιστῶντος read the -ίστημι (#161). Some
# rows of these -ιστάω are other words misread, which now read the
# -ίστημι as they read the -ιστάω before (ὕφιστος, mostly ὕψιστος;
# ἀπιστάων, of ἀπιστέω; διανυστὰ, of διανυστός). These are the
# -ιστάω of the lookup and of the dictionaries whose -ίστημι a dictionary
# heads, spelled as the treebanks spell it (διίστημι 45 times, never
# διΐστημι) and as the participle step gives it. ἀριστάω, to breakfast,
# κυβιστάω, to tumble, and their compounds are other verbs, and the rows of
# ἐπιστάω are mostly ἐπίσταμαι misread (ἐπιστᾶσθαι, ἐπίσται).
REVIEWED_LEMMA_RESPELLINGS.update({
    stem + "ιστάω": stem + "ίστημι" for stem in (
        "ἀν", "ἀνθ", "ἀπαν", "ἀποδι", "ἀποκαθ", "ἀποσυν", "ἀφ", "ἀνταν",
        "ἀντεφ", "ἀντικαθ", "ἀντιμεθ", "ἀντιπαρ", "ἀντιπερι", "ἀντισυν",
        "δι", "διαν", "διαφ", "ἐγκαθ", "ἐκδι", "ἐξ", "ἐξαν", "ἐπαν", "ἐπιδι",
        "ἐπικαθ", "ἐπισυν", "ἐφ", "καθ", "κατεξαν", "μεθ", "μεταν", "παρ",
        "παρυφ", "περι", "προεξαν", "προκαθ", "προσ", "προσαφ", "προσεφ",
        "προσκαθ", "προσυφ", "προϋφ", "συμμεθ", "συμπαρ", "συν",
        "συναποκαθ", "συνεξαν", "συνυφ", "ὑπαν", "ὑπεραν", "ὑποκαθ", "ὑφ")})
# The same verbs spelled with a diaeresis, as the DGE heads διϊστάω and the
# LBG περιϊστάω and συνδιϊστάω (διϊστῶν, περιιστᾷ, συνδιίσταται).
REVIEWED_LEMMA_RESPELLINGS.update({
    "διϊστάω": "διίστημι", "περιϊστάω": "περιίστημι",
    "συνδιϊστάω": "συνδιίστημι",
})

# νέω, swim, and its compounds contract ε only with ε and ει (νέομεν,
# νέουσι), so a form that opens with the stem and the -ου- of a contracted
# -νοέω is that verb's: παρανοῦμεν παρανοέω, ἐπινοῦσιν ἐπινοέω, as the
# participle step reads ἐπινούντες and ἐννοῦντος (1.3.33). Expansion rows
# gave the contracted forms to the -νέω (#161, #162). The rows are read by
# their keys, accented or not, so a word that only the lookup's
# accent-blind step matches to such a row reads the verb as it read the
# -νέω (πρόνουν, the adjective πρόνους, as προνοῦν).
_CONTRACTED_NOEO_TWINS = {
    "νέω": "νοέω", "ἀπονέω": "ἀπονοέω", "διανέω": "διανοέω",
    "ἐννέω": "ἐννοέω", "ἐπινέω": "ἐπινοέω", "κατανέω": "κατανοέω",
    "μετανέω": "μετανοέω", "παρανέω": "παρανοέω", "περινέω": "περινοέω",
    "προνέω": "προνοέω", "προσνέω": "προσνοέω", "συννέω": "συννοέω",
    "ὑπονέω": "ὑπονοέω",
}

# (initial letters of the form, lowercase and without marks; the lemma a
# source gives; the lemma). διῃρημένος and διῄρηται, also printed without
# the subscript, are the perfect of διαιρέω; GLAUx gave διηρημένον and
# διήρηται to διερέω.
REVIEWED_STEM_READINGS = (
    (("διηρ",), "διερέω", "διαιρέω"),
    # Expansion rows that gave the forms of one verb to another whose LSJ
    # entry names it (#159): ἀναπλασθῆναι and ἀναπλάσας are ἀναπλάσσω,
    # not ἀναπολάζω; ἀνακεκρᾶσθαι is the perfect of ἀνακεράννυμι (ἀνακράζω
    # has ἀνακέκραγα); προεπίστασθαι and προεπιστάμενος are προεπίσταμαι,
    # know beforehand (προεφίστημι has προεπιστῆσαι); πλειότερος is the
    # comparative of πολύς, not of πλέως; θαυματουργέω is LSJ's own head
    # beside θαυμασιουργέω; καταπνεύσας is καταπνέω, not καταπονέω;
    # διαρραγείς is διαρρήγνυμι, not διαράσσω; ἀποφράξας is ἀποφράσσω, not
    # ἀποφράζω, whose aorist is ἀπέφρασα.
    (("αναπλασ", "ανεπλασ"), "ἀναπολάζω", "ἀναπλάσσω"),
    (("ανακεκρασ", "ανακεκραμ"), "ἀνακράζω", "ἀνακεράννυμι"),
    (("προεπισταμ", "προεπιστασθ", "προεπιστασαι", "προεπιστανται",
      "προεπιστατ"),
     "προεφίστημι", "προεπίσταμαι"),
    (("πλειοτερ", "πλειοτατ"), "πλέως", "πολύς"),
    (("θαυματουργ", "τεθαυματουργ", "εθαυματουργ"), "θαυμασιουργέω",
     "θαυματουργέω"),
    (("καταπνευ", "κατεπνευ"), "καταπονέω", "καταπνέω"),
    (("διαρραγ", "διερραγ"), "διαράσσω", "διαρρήγνυμι"),
    (("αποφραξ", "απεφραξ", "αποφραχθ", "απεφραχθ"), "ἀποφράζω", "ἀποφράσσω"),
    # The folded key επειπερ of the unaccented επείπερ reads ἐπεί, as the
    # tagged cell did before 1.3.30 (#159).
    (("επειπερ",), "ἐπεί", "ἐπείπερ"),
    # The -περ words of the real-OCR evaluation (#159). ὅπερ, as ἅπερ,
    # ὅνπερ and the other cases, is ὅσπερ, LSJ's head and the Gorman
    # trees' lemma, where a Wiktionary row gives ὅπερ and the treebank
    # cells ὅς; ὡσπερ and ὡςπερ are ὥσπερ, not ὡς; and the AGDT cells give
    # ὅτιπερ the ὅ of ὅστις, where LSJ heads ὅτιπερ itself.
    (("οπερ",), "ὅπερ", "ὅσπερ"),
    (("οπερ", "ηπερ", "απερ", "οιπερ", "αιπερ", "ουπερ", "ωπερ", "ησπερ",
      "ονπερ", "ηνπερ", "ωνπερ", "οισπερ", "αισπερ", "ουσπερ", "ασπερ",
      "ανπερ"),
     "ὅς", "ὅσπερ"),
    (("ωσπερ", "ωςπερ"), "ὡς", "ὥσπερ"),
    (("οτιπερ",), "ὅ", "ὅτιπερ"),
    # Rows that read the relative's accented ἅ, αἵ and οἵ as themselves:
    # they are ὅς, as ὅ, ἥ and οἵ are (#159).
    (("α",), "ἅ", "ὅς"), (("αι",), "αἵ", "ὅς"), (("οι",), "οἵ", "ὅς"),
    # Wrong answers of the 1.3.30 corpus generation (#159), each a form of
    # the second verb by its stem: ὑποσχεθείς is the aorist passive of
    # ὑπισχνέομαι, παραδεχθείς of παραδέχομαι, ἀναρρηθείς of ἀνεῖπον and
    # στοιχηθείς of στοιχέω; ἁπλοῦντες is ἁπλόω; εἰρηνεύσας εἰρηνεύω;
    # ἐγχρώσας ἐγχρώννυμι; περιχώσας and συγχῶσαι have the -ωσ- of περιχόω
    # and συγχόω (χέω has ἔχεα); ἐνιζήσας is ἐνιζάνω, συρράξας συρράσσω,
    # ἐπιρρίψας ἐπιρρίπτω, ἐπαφείς ἐπαφίημι, φλοίουσα φλοίω; καταλείψας
    # and ἀπολείψας are the late sigmatic aorist of καταλείπω and ἀπολείπω,
    # παραλειφθείς the aorist passive of παραλείπω; καλλιώτερος is the late
    # comparative of καλός, θάτερος the crasis of ὁ ἕτερος, δάκτυλα the
    # plural of δάκτυλος (δάχτυλο is the Modern word), πορπατοῦσι the
    # vernacular περιπατοῦσι, and απήρασιν the vernacular third plural of
    # the aorist of ἀπαίρω (ἀπῆραν).
    (("υποσχεθ",), "ὑπέχω", "ὑπισχνέομαι"),
    (("παραδεχθ",), "παραδείκνυμι", "παραδέχομαι"),
    (("αναρρηθ",), "ἀναιρέω", "ἀνεῖπον"),
    (("στοιχηθ",), "στοιχίζω", "στοιχέω"),
    (("απλουντ", "απλουσ"), "ἀπολόω", "ἁπλόω"),
    (("ειρηνευσ",), "εἰρηνέω", "εἰρηνεύω"),
    (("εγχρωσ",), "ἐγχράω", "ἐγχρώννυμι"),
    (("περιχωσ",), "περιχέω", "περιχόω"),
    (("συγχωσ",), "συγχέω", "συγχόω"),
    (("ενιζησ",), "ἐνζάω", "ἐνιζάνω"),
    (("συρραξ",), "συναράσσω", "συρράσσω"),
    (("επιρριψ",), "ἐπιρριπτέω", "ἐπιρρίπτω"),
    (("επαφεντ", "επαφεισ"), "ἐφάπτω", "ἐπαφίημι"),
    (("φλοιουσ", "φλοιοντ"), "φλοιόω", "φλοίω"),
    (("καταλειψ",), "καταλείβω", "καταλείπω"),
    (("απολειψ",), "ἀπολείβω", "ἀπολείπω"),
    (("παραλειφθ",), "παραλείφω", "παραλείπω"),
    (("καλλιωτερ",), "κάλλιον", "καλός"),
    (("θατερο",), "θατέρως", "ἕτερος"),
    (("δακτυλ",), "δάχτυλο", "δάκτυλος"),
    (("πορπατ",), "πορπάω", "περιπατέω"),
    (("απηρασι",), "ἀπεράω", "ἀπαίρω"),
    # Rows of the bare spellings the enclitic step reads (#159): συνήσθημεν
    # is the aorist of συνήδομαι, παραινοῦντι παραινέω, and παραλειφθεῖσι
    # the aorist passive of παραλείπω.
    (("συνησθ",), "συνέζομαι", "συνήδομαι"),
    # κᾀντεῦθεν, the crasis of καὶ ἐντεῦθεν, read back as ἐͅντεῦθα.
    (("καντευθεν",), "ἐντεῦθα", "ἐντεῦθεν"),
    (("παραινουντ",), "παρανέω", "παραινέω"),
    (("παραλειφθ",), "παραλαμβάνω", "παραλείπω"),
    # The elided μάλιστ’ and μάλισθ’, and μάλιστα under ADV, are the
    # superlative μάλιστα, which LSJ and Cunliffe head and the untagged
    # lookup reads; GLAUx folds it into μάλα, the Gorman trees and the AGDT
    # do not (μάλιστα and its elided forms: μάλιστα 520 times, μάλα 23 in
    # the Gorman trees; 260 and 45 in the AGDT) (#161).
    (("μαλιστ", "μαλισθ"), "μάλα", "μάλιστα"),
    # Wrong answers of the corpus generation (#161, #162), each a form of
    # the second word by its letters: ἐξηγόρασε is the aorist of ἐξαγοράζω
    # (ἐξηγορέω has -ησ-), συναπιοῦσα the participle of συνάπειμι (εἶμι),
    # περιειλήσας of περιειλέω, προϋποστάσης, with the accent on -στά-,
    # the aorist participle of προϋφίστημι (the Modern noun προϋπόσταση
    # has it on -πό-), the word εὐοῖ alone the Bacchic cry (εὕοι, εὕοιμι
    # are εὕω's optative), πολυσήμαντος LSJ's own head beside πολύσημος,
    # βῆλα the Byzantine βῆλον, curtain (βάλλω has no βηλ-), τιμῶσα, τιμῶσι the
    # participle and the present of τιμάω, φυράσω the future of φυράω
    # (φύρω has φύρσω), ὑδαταινούσῃσιν the participle of ὑδαταίνω (the row
    # reads the crasis artefact ὑδαταινούσει), and παρώσασθε the aorist of
    # παρωθέω.
    (("εξηγορασ",), "ἐξηγορέω", "ἐξαγοράζω"),
    (("συναπι",), "συναπέρχομαι", "συνάπειμι"),
    (("περιειλη",), "περιείλω", "περιειλέω"),
    (("προυποστάσ",), "προϋπόσταση", "προϋφίστημι"),
    (("ευοι$",), "εὕω", "εὐοῖ"),
    (("πολυσημαντ",), "πολύσημος", "πολυσήμαντος"),
    (("βηλ",), "βάλλω", "βῆλον"),
    (("τιμωσ",), "τιμή", "τιμάω"),
    (("φυρασ",), "φύρω", "φυράω"),
    (("υδαταινουσ",), "ὑδαταινούσει", "ὑδαταίνω"),
    (("παρωσ",), "παρόω", "παρωθέω"),
    # ἅνπερ is the Doric accusative of ὅσπερ (ἥνπερ), not ἄνπερ, if (with
    # the rough breathing only; _ROUGH_RELATIVES; #162).
    (("ανπερ",), "ἄνπερ", "ὅσπερ"),
    # The feminine singular ὁλκή, ὁλκῆς, ὁλκῇ, ὁλκήν is the noun ὁλκή,
    # pull, weight, dose (LSJ), which ὁλκὴ and ὁλκὴν read: μνᾶ ὁλκῇ
    # Αἰγιναία (Plutarch), τῇ τοῦ ἡλίου ὁλκῇ (Glycas), and the doses of
    # Dioscorides. A Wiktionary row gave them the adjective ὁλκός, drawing,
    # whose feminine is rare (#162). The plural (ταῖς ὁλκαῖς νοήσεσι,
    # Proclus) and the masculine keep ὁλκός. Only the four forms read so,
    # whole and with their accents (1.3.34 read every word that opens with
    # ὁλκή- or ὁλκῆ-): ὀλκὴς, with the accent on its last syllable, is no
    # form of ὁλκή. In three of its four places it is ὁλκός, the trail,
    # misread: τοῦ θηρίου ὀλκὴς ... συνασπαρμένος (Gregory of Nyssa), with
    # the masculine beside it, and Gregory of Nazianzus' μάταιος ὀλκὴς
    # ἡμερῶν and ὀλκὴς ἀπίστος; the fourth is ὁλκῆς (δραχμὴν ὀλκὴς,
    # Basil). So it reads ὁλκός again (#161), also where a POS cell gives
    # it ὁλκή (NOUN) or ὁλκεύς (ADJ).
    (("ολκή$", "ολκῆς$", "ολκῆ$", "ολκήν$"), "ὁλκός", "ὁλκή"),
    (("ολκής$",), "ὁλκή", "ὁλκός"),
    (("ολκής$",), "ὁλκεύς", "ὁλκός"),
    # Words that a row reads as a verb form but that no place uses so
    # (#161): κεδρῶν, a participle of κεδρόω, is κέδρων of κέδρος misaccented
    # in Eustathius (τοὺς βασιλέων οἴκους ἐκ κεδρῶν ποιοῦσι); in Theodoret
    # (ἐν τῷ χειμάρρῳ κεδρῶν) it is the brook Κεδρών printed in lowercase,
    # which the capitalized Κεδρῶν, keeping its own row, reads as the name. ἀθανατοῖς, of ἀθανατόω, is ἀθανάτοις misaccented
    # in both places (τοῖς ἀθανατοῖς διδόμενον, Etymologicum Gudianum; παρὰ
    # δὲ ἀθανατοῖς, Eustathius).
    (("κεδρῶν$",), "κεδρόω", "κέδρος"),
    (("αθανατοῖς$",), "ἀθανατόω", "ἀθάνατος"),
    # Rows that #162 lists as wrong in the corpus: λείψαντα, which a row
    # reads as the aorist of λείβω, pour, is λείπω in 27 of its 30 places
    # (with λεῖψαντα, which the lookup reads through it): in Diophantus,
    # λείψαντα τὸν γον ποιεῖν □ον (24 places), λείψαντα τὴν τάξιν (Lucian
    # and its scholion), μήτε λείψαντα μήτε πλεονάσαντα (Philoponus), as
    # λείψαντά reads (1.3.34). The other three are λείψανα misprinted or a
    # variant of it (τὰ λείψαντα τούτων, Cedrenus; Philostratus; Photius'
    # apparatus), never λείβω. The capitalized Μέλαινά, which its own row
    # reads as the name Μελαίνα, is μέλας in its four places, as μέλαινά
    # reads: Μέλαινά εἰμι καὶ καλή (Song of Songs 1.5, Origen, Psellus),
    # Μέλαινά τ’ Ἐρινύς (scholia on Aeschylus).
    (("λείψαντα$",), "λείβω", "λείπω"),
    (("μέλαινά$",), "Μελαίνα", "μέλας"),
    # ἐμβάτη, a head that only a Wiktionary list has, read three words
    # (#161): ἐμβάτης, the tragic boot, which LSJ, the DGE, the VLG and
    # the LBG head (καὶ τοὺς ἐμβάτας ἀποτίθεσθαι, Aristides; ἐμβάδες μὲν
    # γὰρ τὰ κωμικὰ ὑποδήματα, ἐμβάται δὲ τὰ τραγικά, Ammonius; ἐπ’ ἐμβάτου
    # ὑψηλοῦ, Lucian; καταβὰς ἀπὸ τῶν ἐμβατῶν, Lucian), the adjective
    # ἐμβατός, accessible (πάντα φιλοχρύσοις ἔμβατα, the Anthology;
    # θάλασσαν ἐμβατὴν, Libanius; σκάφη ἐμβατή, Hesychius), and ἐμβάς, the
    # participle of ἐμβαίνω, which ἐμβὰς reads (εἰς πλοῖον ἐμβάς). In
    # order: the forms with the accent on -βά- (Ἐμβάτα, the grammarians'
    # ἐμβάται misprinted, has the bare letters of ἔμβατα) and the accented
    # ἐμβατῶν and ἐνβάτης as ἐμβάτης, the commonest of the three; the
    # adjective's ἔμβατα and ἐμβατή(ν); the participle. A key without
    # accents (εμβατου, εμβατην), which a word reaches when no accented
    # spelling of it is a row, is left to the word as written: its bare
    # letters cannot tell ἐμβατοῦ or ἐμβατήν from ἐμβάτου or ἐμβάτην.
    (("εμβάτ", "εμβατῶν$", "εμβατών$", "ενβάτ"), "ἐμβάτη", "ἐμβάτης"),
    (("εμβατα$", "εμβατή$", "εμβατήν$"), "ἐμβάτη", "ἐμβατός"),
    (("εμβάς$",), "ἐμβάτη", "ἐμβαίνω"),
    # Rows that read words as κέω, burn (#161): Οὕκουν is οὔκουν printed
    # with a rough breathing, at the head of a sentence (Οὕκουν ἴσον λέγεις
    # τὸ ἀγέννητον; Οὕκουν σαφῶς λέγει περὶ τοῦ Υἱοῦ), and the capitalized
    # Κείσθω the imperative of κεῖμαι, let it be laid down, of the
    # geometers and the logicians (Κείσθω διὰ τὸ β΄ τοῦ α΄ τῶν Εὐκλείδου τῷ
    # Δ ἴσον τὸ ΒΓ, Archimedes; Κείσθω οὖν τὸ Α τῷ μὲν Β ἐξ ἀνάγκης μηδενὶ
    # ὑπάρχειν, Alexander), as the lowercase κείσθω reads. The rest of κέω's
    # forms in the corpus are mostly the ends of words divided at a line
    # (κοι, κῆς, κει), which no answer fits.
    (("ουκουν$",), "κέω", "οὔκουν"),
    (("κεισθ",), "κέω", "κεῖμαι"),
    # The capitalized Ἁγίας, Ἁγίαν and Ἁγίᾳ, which their rows read as the
    # name Ἁγίας, are ἅγιος in the names of churches and saints in all but
    # a few places: τῆς Ἁγίας Σοφίας, εἰς τὴν Ἁγίαν Τριάδα, ἐν τῇ Ἁγίᾳ Σοφίᾳ,
    # τῆς Ἁγίας Εἰρήνης, τῆς Ἁγίας Γραφῆς (68 of 74 places in the corpus;
    # the other six are Plutarch's guest Hagias and the like), as the
    # lowercase ἁγίας, ἁγίαν and ἁγίᾳ read.
    (("αγια",), "Ἁγίας", "ἅγιος"),
    # ὐδρος, with a smooth breathing that no word has on its initial υ, is
    # the lemma a row gives ὑδρα and the capitalized Ὑδρα: they are ὕδρα,
    # the water serpent, the constellation and the town (ἡ κεφαλὴ τῆς
    # Ὕδρας, the scholia on Aratus; ὄνομα δὲ ἦν τῷ πολιχνίῳ Ὕδρα, the
    # proverbs; ὕδρα· ὁ ὕδρος ὄφις, Hesychius), as ὕδρα reads.
    (("υδρα$",), "ὐδρος", "ὕδρα"),
    # ἐπαρέσσω/ήγω, the only reading that a monotonic row gives 43 forms of
    # ἄγω and ἡγέομαι printed with a wrong breathing or accent, is no word
    # (#164). ἤγουσιν, ἥγουσιν, ἢγουσιν, Ἦγουσιν and their -σι, ἡγουσιν
    # and ηγουσιν without an accent, and ἤγων, ἥγων, ἢγων and ἣγων, are
    # ἤγουν, that is, misread in all but a few of their places (mostly the
    # scholia, the lexica and Eustathius: ἤγουσιν πάντας τοὺς ἑαυτοῦ λόγους
    # ἀλλήλοις μίγνυσιν; πηγυλῆς, ἥγουσιν παγετὸς; δρακόντια ἤγουσι τὸ
    # περιεχόμενον; ψιλὸς καθ’ ἡμᾶς, ἤγων θεοφόρος ἄνθρωπος; τῶν
    # ἐπιγραμμάτων, ἥγων διαίρεσις; παρίσοις ἢγων ὁμοιοτελεύτοις); the
    # participle ἄγων at a few places of ἤγων is read so too. ἤγεται,
    # ἥγεται, ἠγέσθαι, ἡγέσθαι, ἡγεσθαι and ἡγεῖσ- are ἡγεῖται and
    # ἡγεῖσθαι (ψιλὰ ψιλῶν ἤγεται καὶ δασέα δασέων; κυριώτατον δ’ ἥγεται τὸ
    # ὑφ’ οὗ; οὔτε μὴν ἠγέσθαι ἐπὶ πολὺ τοῦτο συμβῆναι; τῶν λοιπῶν μέγιστα
    # ἡγέσθαι; ὡς μαινομένην ἡγεῖσ-). The other forms are of either verb,
    # or of neither (ἠγοῦσι is ἠχοῦσι in two glosses, ἠγούσιν and ἠγέσθω
    # stand for other verbs), and keep the row's lemma, which the citation
    # check refuses: the steps after the lookup read them. Two readings are
    # not reached in the corpus: the lookup without accents reaches ἠγούσιν
    # as ηγουσιν, which reads ἤγουν, and the final-sigma respelling reaches
    # ἡγεῖσ as ἡγεῖς, which keeps the row's lemma (it then reads ἄγω).
    (("ηγούσιν$",), "ἐπαρέσσω/ήγω", "ἐπαρέσσω/ήγω"),
    (("ήγουσι", "ῆγουσι", "ηγουσιν$", "ηγων$"), "ἐπαρέσσω/ήγω",
     "ἤγουν"),
    (("ηγεται$", "ηγεσθαι$", "ηγεισ"), "ἐπαρέσσω/ήγω", "ἡγέομαι"),
)

# The perfect of αἱρέω and its compounds has ᾑρη- (ἐξῄρηται, ἐξῃρημένον,
# συνῄρητο), and no form of λέγω or of its compounds has the letters ηρη:
# its perfect is εἴρηκα, εἴλεγμαι. GLAUx and the expansion rows gave these
# perfects to the λέγω compound with the same preverb (#159).
_LEGO_AIREO_COMPOUNDS = {
    "ἐκλέγω": "ἐξαιρέω", "συλλέγω": "συναιρέω", "διαλέγω": "διαιρέω",
    "προλέγω": "προαιρέω", "παραλέγω": "παραιρέω", "ἀναλέγω": "ἀναιρέω",
    "περιλέγω": "περιαιρέω", "καταλέγω": "καθαιρέω", "ἀπολέγω": "ἀφαιρέω",
    "ὑπολέγω": "ὑφαιρέω", "ἐπιλέγω": "ἐφαιρέω", "λέγω": "αἱρέω",
}
_AIREO_PERFECT_LETTERS = "ηρη"

# πλάττω is the Attic spelling of πλάσσω, while the Attic of πλήσσω is
# πλήττω and its aorist passive has πλαγ-: no form of πλήσσω or of its
# compounds has the letters πλαττ. Expansion rows and GLAUx gave πλαττόμεναι,
# πλάττεται and the rest to πλήσσω, and the compounds alike (διαπλάττει
# διαπλήσσω, καταπλάττειν καταπλήσσω, ἐμπλάττεται ἐμπλήσσω).
# The same holds for πλασσ- (ἔπλασσε, καταπλάσσοντα; #159).
_PLASSO_LETTERS, _PLESSO, _PLASSO = ("πλαττ", "πλασσ"), "πλήσσω", "πλάσσω"


def _letters(form: str) -> str:
    nfd = unicodedata.normalize("NFD", form)
    return "".join(ch for ch in nfd if not unicodedata.combining(ch)).lower()


def _accented_letters(form: str) -> str:
    """*form* in lowercase with its accents (a grave read as an acute) and
    no other mark."""
    nfd = unicodedata.normalize("NFD", form.lower()).replace("\u0300", "\u0301")
    return unicodedata.normalize("NFC", "".join(
        ch for ch in nfd
        if not unicodedata.combining(ch) or ch in "\u0301\u0342"))


def _stem_reads(form: str, letters: str, initials: tuple) -> bool:
    """Whether *form* opens with one of a stem reading's *initials*: its
    bare letters, or the letters with their accents for an initial written
    with one (προυποστάσ), or the whole word for one ending in $, by its
    bare letters (ευοι$) or with its accents for one written with them
    (ολκῆς$)."""
    for initial in initials:
        if initial.endswith("$"):
            whole = initial[:-1]
            if (letters if whole == _letters(whole)
                    else _accented_letters(form)) == whole:
                return True
        elif initial != _letters(initial):
            if _accented_letters(form).startswith(initial):
                return True
        elif letters.startswith(initial):
            return True
    return False


_STEM_READING_LEMMAS = frozenset(given for _, given, _ in REVIEWED_STEM_READINGS)


def _without_epsilon_subscript(lemma: str) -> str:
    """*lemma* without the iota subscripts that stand under an ε."""
    out, last = [], ""
    for ch in unicodedata.normalize("NFD", lemma):
        if ch == "\u0345" and last == "ε":
            continue
        if not unicodedata.combining(ch):
            last = ch.lower()
        out.append(ch)
    return unicodedata.normalize("NFC", "".join(out))


# The relative read from its own letters needs the word's rough breathing:
# ἆ and ἄ, with a smooth one, are the interjection (#159).
_ROUGH_RELATIVES = frozenset(("ἅ", "αἵ", "οἵ", "ἄνπερ"))


_NOEO_TWIN_OF = {noeo: neo for neo, noeo in _CONTRACTED_NOEO_TWINS.items()}


def contracted_noeo_reading(form: str, lemma: str) -> bool:
    """Whether *lemma* is one of the -νοέω above and *form* has the
    contracted -ου- of its stem: the reading respelled_lemma() gives in
    place of a row's -νέω (νουσιν, read νέω by its row, reads νοέω), or
    that a row gives itself (ἐννοῦντος ἐννοέω). The compound step builds
    no unlisted compound on such a reading: μαρμαίνουσιν is no μαρμαι- +
    νοέω."""
    twin = _NOEO_TWIN_OF.get(lemma) if isinstance(lemma, str) else None
    return (twin is not None and isinstance(form, str)
            and _letters(form).startswith(_letters(twin)[:-2] + "ου"))


def respelled_lemma(form: str, lemma: str) -> str:
    """The reviewed lemma for ``form`` read as ``lemma``: ``lemma`` itself
    unless one of the records above corrects it."""
    if lemma in REVIEWED_LEMMA_RESPELLINGS:
        return REVIEWED_LEMMA_RESPELLINGS[lemma]
    if (lemma in _CONTRACTED_NOEO_TWINS
            and _letters(form).startswith(_letters(lemma)[:-2] + "ου")):
        return _CONTRACTED_NOEO_TWINS[lemma]
    if "\u0345" in lemma and len(_letters(lemma)) > 2:
        # An iota subscript under ε, which no Greek word has, is the crasis
        # ᾀ of κᾀγώ or κᾀπειτα read back onto the word: ἐͅγώ is ἐγώ (#159).
        # A precomposed ᾳ, ῃ or ῳ has no separate U+0345 in NFC. The bare
        # artefact ἐͅ (κᾀν, ᾐ) is no word either way and stays as it is.
        lemma = _without_epsilon_subscript(lemma)
    if lemma in _STEM_READING_LEMMAS:
        letters = _letters(form)
        for initials, given, corrected in REVIEWED_STEM_READINGS:
            if (lemma == given and _stem_reads(form, letters, initials)
                    and (given not in _ROUGH_RELATIVES
                         or "\u0314" in unicodedata.normalize("NFD", form))):
                return corrected
    elif lemma.endswith(_PLESSO):
        letters = _letters(form)
        if any(stem in letters for stem in _PLASSO_LETTERS):
            return respelled_lemma(form, lemma[:-len(_PLESSO)] + _PLASSO)
    elif lemma in _LEGO_AIREO_COMPOUNDS:
        if _AIREO_PERFECT_LETTERS in _letters(form):
            return _LEGO_AIREO_COMPOUNDS[lemma]
    return lemma
