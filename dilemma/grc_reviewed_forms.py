"""Reviewed rows for Ancient forms that no lookup table has a row for.

Corrected corpus readings bring in forms that no table reads and that no rule
of the lemmatizer reaches: Homeric and Ionic endings (ἀίξασκε, εὐπατρίδῃσι,
ἀνείησι), Doric ones (καθυπερτάταν, ποτέοικε), and verb forms the generated
paradigms lack (ἀπήχθημεν, Ἐνήργηκε). Each form here was read in its place, on
the printed page (#161) or in the corpus text (#162), and its lemma is a head
of a dictionary or word list that Dilemma reads, or a lemma the lookup gives
other forms of the word (προϋποδηλόω, ἀάβακτος). A name that no list heads
takes the nominative its text prints (Ἀριόχος, Ὑσαεῖς) or its case and gender
require (Στύλλαν, Στύλλα).

The rows answer before the tables, for ``lang="grc"`` and ``lang="all"``.
None of the forms has a row of its own in any table, Ancient or Modern, so no
Modern reading is replaced. A form is listed as the lookup cascade first reads
it: lowercase, with an acute for a final grave, with the elision mark it lost.
"""

from __future__ import annotations

GRC_REVIEWED_FORM_RECORDS: dict[str, dict[str, str]] = {
    "ἀίξασκε": {
        "lemma": "ἀΐσσω",
        "reason": "Homeric iterative aorist of ἀΐσσω.",
        "evidence": "Archestratus fr., Brandt, Corpusculum poesis epicae ludibundae: archive.org corpusculumpoesi01lipsuoft, scan n114 (#161)",
    },
    "ἀπέσμηξε": {
        "lemma": "ἀποσμήχω",
        "reason": "Aorist of ἀποσμήχω, wipe off.",
        "evidence": "Chrysostom, In epistulam ad Galatas: PG 61, archive.org patrologia-volumes/061, scan n757 (#161)",
    },
    "ἀνείησι": {
        "lemma": "ἀνίημι",
        "reason": "Subjunctive of ἀνίημι with the epic ending -ῃσι, printed -ησι.",
        "evidence": "Philodemus, De musica (Kemke): archive.org philodemidemusic00phil, scan n101 (#161)",
    },
    "ἀπήχθημεν": {
        "lemma": "ἀπάγω",
        "reason": "Aorist passive of ἀπάγω, first person plural.",
        "evidence": "Chrysostom, Epistulae: PG 52, archive.org patrologia-volumes/052, scan n335 (#161)",
    },
    "παρήχθητε": {
        "lemma": "παράγω",
        "reason": "Aorist passive of παράγω, second person plural.",
        "evidence": "Georgius Monachus, Chronicon: PG 110, archive.org patrologia-volumes/110, scan n396 (#161)",
    },
    "ἐνήργηκε": {
        "lemma": "ἐνεργέω",
        "reason": "Perfect of ἐνεργέω (printed capitalized, Ἐνήργηκε).",
        "evidence": "Cyril of Alexandria, Contra Nestorium: PG 76, archive.org patrologia-volumes/076, scan n50 (#161)",
    },
    "κατωθήσας": {
        "lemma": "κατωθέω",
        "reason": "Aorist participle of κατωθέω, push down.",
        "evidence": "Cyril of Alexandria, In Isaiam: PG 70, archive.org patrologia-volumes/070, scan n172 (#161)",
    },
    "αὐχεῖθ’": {
        "lemma": "αὐχέω",
        "reason": "αὐχεῖτε elided before a rough breathing.",
        "evidence": "Isidorus Scholasticus (Cougny, Appendix nova): archive.org epigrammatumant00couggoog, scan n78 (#161)",
    },
    "αὐχεῖθ": {
        "lemma": "αὐχέω",
        "reason": "αὐχεῖθ’ with the elision mark lost.",
        "evidence": "Isidorus Scholasticus (Cougny, Appendix nova): archive.org epigrammatumant00couggoog, scan n78 (#161)",
    },
    "εὐπατρίδῃσι": {
        "lemma": "εὐπατρίδης",
        "reason": "Ionic dative plural of εὐπατρίδης.",
        "evidence": "Isidorus Scholasticus (Cougny, Appendix nova): archive.org epigrammatumant00couggoog, scan n537 (#161)",
    },
    "χοροιτυπίην": {
        "lemma": "χοροιτυπία",
        "reason": "Ionic accusative of χοροιτυπία.",
        "evidence": "Isidorus Scholasticus (Cougny, Appendix nova): archive.org epigrammatumant00couggoog, scan n41 (#161)",
    },
    "καθυπερτάταν": {
        "lemma": "καθυπέρτατος",
        "reason": "Doric accusative feminine of καθυπέρτατος.",
        "evidence": "Stobaeus, Anthologium I (Wachsmuth): archive.org adw8682.0001.001.umich.edu, scan n318 (#161)",
    },
    "ποτέοικε": {
        "lemma": "ποτέοικα",
        "reason": "Doric ποτέοικε (προσέοικε), headed as ποτέοικα.",
        "evidence": "Theages fr. (Mullach, FPG II): archive.org fragmentaphiloso02mulluoft, scan n128 (#161)",
    },
    "χριστέμποροι": {
        "lemma": "χριστέμπορος",
        "reason": "Plural of χριστέμπορος (printed capitalized, Χριστέμποροι).",
        "evidence": "Gregory of Nazianzus, Oratio 40: PG 36, archive.org patrologia-volumes/036, scan n209 (#161)",
    },
    "ἐϋκμήτῳ": {
        "lemma": "εὔκμητος",
        "reason": "Homeric ἐΰκμητος, the head εὔκμητος (as ἐϋτρήτοισι εὔτρητος).",
        "evidence": "Didymus (Schmidt): archive.org didymichalcente00schmgoog, scan n149 (#161)",
    },
    "νεικεογεννήτοισιν": {
        "lemma": "νεικεογέννητος",
        "reason": "Epic dative plural of νεικεογέννητος (Empedocles).",
        "evidence": "Hierocles, In Aureum carmen (Mullach, FPG I): archive.org fragmentaphilo01mull, scan n97 (#161)",
    },
    "ταυτοποιόν": {
        "lemma": "ταὐτοποιός",
        "reason": "ταὐτοποιόν printed without the coronis.",
        "evidence": "Proclus, In Timaeum II (Diehl): archive.org diehl-procli-diadochi-in-platonis-timaevm-commentaria-gr-lat-t.-2-1904, scan n23 (#161)",
    },
    "παρέπλαττεν": {
        "lemma": "παραπλάσσω",
        "reason": "Imperfect of παραπλάττω, the Attic spelling of παραπλάσσω.",
        "evidence": "Excerpta de virtutibus et vitiis II.1: archive.org constporphexcerptahistoricavol2.1devirtutibus, scan n195 (#161)",
    },
    "τηυγέτη": {
        "lemma": "Τηϋγέτη",
        "reason": "Τηϋγέτη, the Ionic name, printed without the diaeresis.",
        "evidence": "Hesiod fr. (Rzach): archive.org bub_gb_y3g7AQAAMAAJ, scan n425 (#161)",
    },
    "προὐταξάμην": {
        "lemma": "προτάσσω",
        "reason": "προεταξάμην with the crasis of προ and the augment.",
        "evidence": "Themistius, Oratio 1 (Dindorf): archive.org themistiioratio01dindgoog, scan n53 (#161)",
    },
    "προϋπεῖναι": {
        "lemma": "προΰπειμι",
        "reason": "Infinitive of προΰπειμι, be there before.",
        "evidence": "Eustathius, In Iliadem III: archive.org commentariiadhom03eust, scan n54 (#161)",
    },
    "προϋποτεθεῖσαν": {
        "lemma": "προϋποτίθημι",
        "reason": "Aorist passive participle of προϋποτίθημι.",
        "evidence": "Proclus, In Timaeum III (Diehl): archive.org diehl-procli-diadochi-in-platonis-timaevm-commentaria-gr-lat-t.-3-1906, scan n188 (#161)",
    },
    "προϋφεστήκασιν": {
        "lemma": "προϋφίστημι",
        "reason": "Perfect of προϋφίστημι, third person plural.",
        "evidence": "Gregory of Nyssa, De anima et resurrectione: PG 46, archive.org patrologia-volumes/046, scan n69 (#161)",
    },
    "μεσσούριον": {
        "lemma": "μεσούριον",
        "reason": "μεσούριον with the epic double σ.",
        "evidence": "Aristarchus (Ludwich): archive.org aristarchshomer00gramgoog, scan n568 (#161)",
    },
    # Read in the corpus text (corpus-2026-11-28), where the steps gave
    # another word (#161, #162).
    "κἀνιδρύουσα": {
        "lemma": "ἐνιδρύω",
        "reason": "καὶ ἐνιδρύουσα: Diehl prints ἀνιοῦσα καὶ ἐνιδρύουσα at I 29, 19; his apparatus, καὶ ἀνιδρύουσα P: fuit fort. κἀνιδρύουσα, gives the reading of P and the crasis its source perhaps had, which his index of crasis lists. Was ἀνιδρύω in 1.3.33, which took P's reading for the text.",
        "evidence": "Proclus, In Timaeum I (Diehl), apparatus to p. 29, 19 (corpus proclus.in-platonis-timaeum-commentaria proclus_timaeus_v1_0082.5) and III, index (proclus_timaeus_v3_0526.2) (#161)",
    },
    "φαρῶσαι": {
        "lemma": "φαρόω",
        "reason": "Aorist infinitive of φαρόω, plough: φαρῶσαι· ἀρύσαι, νεῶσαι (Hsch.), τὸ φαρῶσαι γεννῆσαι (Heraclit. All.); not παρωθέω.",
        "evidence": "Hesychius φ (corpus hesychius-lexicography.lexicon-p-w hesychius_masked_0819.74); Heraclitus, Allegoriae 66 (#161)",
    },
    "ἐννοῦντος": {
        "lemma": "ἐννοέω",
        "reason": "ἐννοοῦντος printed without one ο: ὧν δι’ ἡμᾶς ὑπέμεινεν ἐννοῦντος τὸ μέγεθος, μὴ ἐννοῦντος ὅτι; not ἐννέω, swim in, whose participle is ἐννέοντος.",
        "evidence": "Cyril of Alexandria, Epistulae paschales (corpus pg077_0287.2); Simplicius, In De caelo 1.37 (#162)",
    },
    "περιειλημένος": {
        "lemma": "περιειλέω",
        "reason": "Perfect passive participle of περιειλέω, wrap round, with the single μ of εἴλημαι (περιλαμβάνω has περιειλημμένος): τὴν λεοντὴν περιειλημένος, ὀθονίᾳ περιειλημένη, σῶμα θνητὸν περιειλημένος; the model guessed περιλαμβάνω and περιαιρέω.",
        "evidence": "Scholia in Aratum, index (corpus scholia-in-aratum.scholia-in-aratum-scholia-vetera, under περιειλεῖν); Oribasius, Collectiones medicae; Chrysostom, De laudibus Pauli; Cyril, Contra Nestorium; Proclus, In Timaeum (#161)",
    },
    "περιειλημένη": {
        "lemma": "περιειλέω",
        "reason": "As περιειλημένος (above).",
        "evidence": "As περιειλημένος (#161)",
    },
    "περιειλημένων": {
        "lemma": "περιειλέω",
        "reason": "As περιειλημένος (above).",
        "evidence": "As περιειλημένος (#161)",
    },
    "περιειλημενος": {
        "lemma": "περιειλέω",
        "reason": "As περιειλημένος (above).",
        "evidence": "As περιειλημένος (#161)",
    },
    "περιειλημενον": {
        "lemma": "περιειλέω",
        "reason": "As περιειλημένος (above).",
        "evidence": "As περιειλημένος (#161)",
    },
    # The held corrections of #161 that 1.3.33 left without an answer, read
    # in their places in the corpus (corpus-2026-11-30).
    "αὔελλαι": {
        "lemma": "ἄελλα",
        "reason": "Aeolic αὔελλαι, ἄελλαι, as the lookup reads αὔελλα (LSJ αὔελλα, Aeol. for ἄελλα): the Hesychius gloss Αὔελλαι· ἄελλαι, quoted for Alcaeus (printed capitalized).",
        "evidence": "Lyrica adespota, Bergk, Poetae lyrici Graeci, fr. 125 and 126: archive.org poetaelyricigra11berggoog, scan n196 (#161)",
    },
    "αὐέρα": {
        "lemma": "ἀήρ",
        "reason": "Accusative of the Aeolic αὐήρ, as the lookup reads αὐήρ (LSJ αὐήρ, Aeol. for ἀήρ): the reading the editor reports in the scholion on Aristophanes, Pax 831, οὐ γὰρ λέγουσιν ἀνέρα (id. αὐέρα).",
        "evidence": "Didymus (Schmidt): archive.org didymichalcente00schmgoog, scan n276 (#161)",
    },
    "προαναφωνήσῃ": {
        "lemma": "προαναφωνέω",
        "reason": "Aorist subjunctive of προαναφωνέω, which προαναφωνῆσαι reads: ἵνα ... ἅπαντα προαναφωνήσῃ τὰ μέλλοντα (divided προ-|αναφωνήσῃ).",
        "evidence": "Chrysostom, In Matthaeum hom.: PG 58, archive.org patrologia-volumes/058, scan n230 (#161)",
    },
    "προϋπεδηλώθη": {
        "lemma": "προϋποδηλόω",
        "reason": "Aorist passive of προϋποδηλόω, indicate beforehand (προ- and ὑποδηλόω, LSJ), which the lookup gives προϋπεδήλωσε, προϋποδηλοῖ and προϋποδηλώσας: ὅτι δὲ τινες ὑπόπτευσαν ... προϋπεδηλώθη καὶ αὐτό.",
        "evidence": "Eustathius, In Odysseam 1533: archive.org commentariiadhom01eust, scan n221 (#161)",
    },
    "στύλλαν": {
        "lemma": "Στύλλα",
        "reason": "Accusative of the feminine name Στύλλα (an accusative in -αν has its nominative in -α): ἔγημε δὲ οὗτος Στύλλαν (printed capitalized).",
        "evidence": "Scholia in Lycophronem (Scheer II): archive.org lycophronisalexa02lycouoft, scan n374 (#161)",
    },
    "ἀριόχον": {
        "lemma": "Ἀριόχος",
        "reason": "Accusative of Ἀριόχος, as the same text prints the nominative (ὁ δὲ Ἀριόχος ταῦτ’ ἀπήγγειλε) and the dative (πρόσεισιν Ἀριόχῳ) (printed capitalized). Josephus, whom the excerpt copies, has Ἀριόχης (AJ 10.198-202), a head of the word lists that the treebank POS audit rejects as a target no lexicon heads, so that a tagged call would give the excerpt's forms nothing.",
        "evidence": "Excerpta de virtutibus et vitiis II.1, from Josephus, AJ 10.197-202: archive.org constporphexcerptahistoricavol2.1devirtutibus, scans n122 and n123 (#161)",
    },
    "ἀριόχος": {
        "lemma": "Ἀριόχος",
        "reason": "As ἀριόχον (above).",
        "evidence": "As ἀριόχον (#161)",
    },
    "ἀριόχῳ": {
        "lemma": "Ἀριόχος",
        "reason": "As ἀριόχον (above).",
        "evidence": "As ἀριόχον (#161)",
    },
    "ὑσαεῖς": {
        "lemma": "Ὑσαεῖς",
        "reason": "The head of an entry of Stephanus, a nominative: Ὑσαεῖς, νῆσος μικρὰ καὶ μεγάλη Αἰθιόπων ... οἱ νησιῶται Ὑσαῖται (printed capitalized).",
        "evidence": "Stephanus of Byzantium, Ethnica (Meineke 1849): archive.org bub_gb_0NIPAAAAQAAJ, scan n664 (#161)",
    },
    "ἀραβαιγύπτιοι": {
        "lemma": "Ἀραβαιγύπτιος",
        "reason": "Plural of the ethnic Ἀραβαιγύπτιος, which the DGE heads in the plural, Ἀραβαιγύπτιοι; read in the singular as the lookup reads Αἰγύπτιοι and the DGE's plural head Αἰγεσταῖοι (Αἰγύπτιος, Αἰγεσταῖος): τούτῳ δὲ παροικοῦσιν Ἀραβαιγύπτιοι Ἰχθυοφάγοι (printed capitalized).",
        "evidence": "Geographi Graeci minores I (Müller): archive.org geographigraeci00mueluoft, scan n679 (#161)",
    },
    "ἐΰτρεφον": {
        "lemma": "τρέφω",
        "reason": "Homer's ἐῢ τρέφον (Il. 14.202, ἐῢ τρέφον ἠδ’ ἀτίταλλον), the adverb and the imperfect of τρέφω, quoted as one word; Eustathius' θέμα εὐτρέφω is no head of a dictionary.",
        "evidence": "Eustathius, In Iliadem III (on Il. 14.202): archive.org commentariiadhom03eust, scan n222 (#161)",
    },
    "ἀάβυκτον": {
        "lemma": "ἀάβακτος",
        "reason": "Cyril's spelling of the gloss ἀάβηκτον· μέλαν, ἀβλαβές, which LSJ gives under ἀάβακτοι (ἀβλαβεῖς, Hsch.; cf. ἀάβηκτον ... Et.Gud. (ἀάβυκτον Cyr.)) and the DGE under ἀάβακτος; the lookup reads ἀάβακτοι ἀάβακτος. Listed among the words in ἀα- (ἀάβυκτον, ἀαγής, ἀάλιον, ἀάσχετος, ἄατος) and glossed ἀάβυκτον μέλαν in Ps.-Zonaras.",
        "evidence": "Scholia in Dionysii Thracis artem grammaticam (Hilgard, Grammatici Graeci I.3), index of words (corpus schol_dionysius_thrax_hilgard_0649.4, printed ἄἄβυκτον); Ps.-Zonaras, Lexicon (corpus zonaras_lexicon_v1_0037.4) (#161)",
    },
    "συνιστῶντας": {
        "lemma": "συνίστημι",
        "reason": "Accusative plural of the participle συνιστῶν, as συνιστῶντος, συνιστῶντα and συνιστῶντες read (τοὺς συνιστῶντας κανόνας); its monotonic key found the Modern συνιστώ of συνιστώντας.",
        "evidence": "Prolegomena in artem rhetoricam 41.2; Chrysostom, In II Cor. (corpus pg061_0555.1, δεῖ αὐτοὺς ὡς ἑαυτοὺς συνιστῶντας); Planudes, Scholia in Hermogenem 233.4 (#161)",
    },
    "ἐπινούντες": {
        "lemma": "ἐπινοέω",
        "reason": "ἐπινοοῦντες, contracted and printed with the accent on -ού-, as ἐννοῦντος is printed: παραμυθίαν τινὰ ... διὰ τῆς τῶν παιδίων προσηγορίας ἐπινούντες; not ἐπινέω, whose participle is ἐπινέοντες.",
        "evidence": "Chrysostom, In principium Actorum hom. (corpus pg051_0148.3); in Expositiones in Psalmos (pg055_0473.1) the printed word stands for ἐπιγνόντες of Rom. 1.32, which this row does not mend (#162)",
    },
    # Wrong answers and words without one that #162 lists, read at their
    # places in the corpus text (corpus-2026-11-30).
    "καταλειβόμενοι": {
        "lemma": "καταλείβω",
        "reason": "Present participle passive of καταλείβω, as καταλειβόμενος and καταλείβεται read: οἱ σταλαγμοὶ καταλειβόμενοι ἀπὸ τῆς ... σπιλάδος (Alciphron); Τὸ δὲ καταλειβόμενοι, on μέλιτος καταλειβομένοιο, Il. 18.109 (Eustathius). 1.3.30 read it through its nominative καταλειβόμενος; since 1.3.31 the participle step takes a nominative's verb only if the POS tables tag it a verb, and they have no row of καταλείβω.",
        "evidence": "Alciphron, Epistulae 4.13 (corpus alciphron.epistulae); Eustathius, In Iliadem (corpus commentariiadhom04eust_0061.1) (#162)",
    },
    "καταλειβομένου": {
        "lemma": "καταλείβω",
        "reason": "As καταλειβόμενοι (above): γλυκίων μέλιτος καταλειβομένου (Eustathius on Il. 18.109).",
        "evidence": "Eustathius, In Iliadem (corpus commentariiadho02eust_0366.1) (#162)",
    },
    "κεκάδοντος": {
        "lemma": "χάζω",
        "reason": "Genitive of κεκαδών, the reduplicated aorist participle that LSJ gives under χάζω, as the lowercase κεκάδοντος reads; printed capitalized in a list of words of the Etymologicum Gudianum (Ἐμμορα Κεκάδοντος Τήδεα), where the accent check of a capitalized participle left it no answer.",
        "evidence": "Etymologicum Gudianum (Sturz) (corpus etym_gudianum_sturz_0010.21) (#162)",
    },
    "οἷόπερ": {
        "lemma": "οἷος",
        "reason": "A -περ form of οἷος printed as one word with the enclitic's accent, read as the lookup reads οἷόσπερ, οἷάπερ and οἷοίπερ: Μέγεθος δὲ ἦν οὐχ οἷόπερ οἱ γραφόμενοι (Diocles in FHG). Was itself.",
        "evidence": "Diocles of Rhodes, FHG III (Müller) (corpus fhg_vol3_mueller_diocles_rhodius_0634.1); Scholia in Apollonium Rhodium (Schaefer), index (corpus scholia_apollonius_schaefer_0743.34) (#162)",
    },
    "ἐπίταδέ": {
        "lemma": "ἐπίταδε",
        "reason": "The adverb ἐπίταδε, on this side, with the accent of the enclitic that follows (ἐπίταδέ ἐστιν), as the lookup reads ἐπίταδε: καὶ ταύτῃ ἐπίταδε, ᾗ ἔσχατον, ... ἐπίταδέ ἐστιν (Damascius). 1.3.31 to 1.3.33 gave it no answer.",
        "evidence": "Damascius, In Parmenidem 986 and 987 (corpus damascius.in-parmenidem) (#162)",
    },
    "λείψαντά": {
        "lemma": "λείπω",
        "reason": "Aorist participle of λείπω, be without (with the genitive), as λείψας reads: ἄγονον αὐτὸν καὶ λείψαντά ποτε τῆς ἰδίας σοφίας (Athanasius, Contra Arianos 1.19); not λείβω, pour, which the table gives λείψαντα.",
        "evidence": "Athanasius, Orationes contra Arianos I 19 (corpus pg026_0033.2 and athanasius-theology.oratio-i-contra-arianos 19) (#162)",
    },
    # Forms of corrected corpus readings that had no answer after 1.3.34
    # (#161), and misread words whose letters spell no word, read at their
    # places in the corpus text (corpus-2026-12-03).
    "νεουάντων": {
        "lemma": "Νοουάνται",
        "reason": "The people of the peninsula and cape at the end of the breadth of Britain: εἰς τὴν τῶν Νεουάντων χερσόνησον καὶ τὸ ὁμώνυμον ἀκρωτήριον (Marcian, printed capitalized). Marcian's account of Britain follows Ptolemy's Geography, which names the same peninsula Νοουαντῶν χερσόνησος and the people Νοουάνται (Geog. 2.3.5, 2.3.7), the only nominative the Greek texts have; the Barrington Atlas heads them Novantae. Marcian's -ε- and his accent (-άντων, where Ptolemy's genitive is -αντῶν) leave the nominative of his own spelling uncertain, so the row gives the people's name as his source prints it.",
        "evidence": "Marcian, Periplus maris exteri 2.14.45 (corpus marcianus.periplus-maris-exteri and timosthenes_ggm1_0719.4, Geographi Graeci minores I); Ptolemy, Geographia 2.3.5 and 2.3.7 (#161)",
    },
    "ἀρχίαλον": {
        "lemma": "Ἀγχίαλος",
        "reason": "Ἀγχίαλον with its γ read as ρ, in the OCR of Hercher's text of Xenophon of Ephesus: τὸν Ἀρχίαλον (4.5.5 and 4.6.1), where the Perseus text of the same edition prints τὸν Ἀγχίαλον, as it prints Ἀγχίαλος throughout the episode. The letters spell no word. The other place is Euphorion's ἀγχίαλον Βραυρῶνα in the scholia on Lysistrata 645, printed capitalized, where the word read right would have the same answer (Ἀγχίαλον reads Ἀγχίαλος).",
        "evidence": "Xenophon of Ephesus 4.5.5 and 4.6.1 (corpus antonius_diogenes_hercher_0511.2 and 0511.4; xenophon-scr-erot.ephesiaca 4.5.5, 4.6.1); Scholia in Lysistratam 645 (Dübner) (#161)",
    },
    "ἀρχίαλος": {
        "lemma": "Ἀγχίαλος",
        "reason": "As ἀρχίαλον (above): Καὶ Ἀρχίαλος μὲν δίκην (Xenophon of Ephesus 4.5.6) and οὐκ Ἀρχίαλος ἐν Αἰθιοπίᾳ (5.14.2), Ἀγχίαλος in the Perseus text. A lowercase ἀρχίαλος in the GGM scholia on Dionysius is the adjective ἀγχίαλος (ἀγχίαλος καὶ αὐτή).",
        "evidence": "As ἀρχίαλον (corpus antonius_diogenes_hercher_0511.3, 0541.3; timotheus_defluviis_ggm2_0432.2) (#161)",
    },
    "ἀρχίαλῳ": {
        "lemma": "Ἀγχίαλος",
        "reason": "As ἀρχίαλον (above): ἐπὶ τῷ Ἀρχίαλῳ (Xenophon of Ephesus 4.6.3).",
        "evidence": "As ἀρχίαλον (corpus antonius_diogenes_hercher_0511.4) (#161)",
    },
    "ἐπαναστάτας": {
        "lemma": "ἐπαναστάτης",
        "reason": "Accusative plural of ἐπαναστάτης, rebel (LSJ): καὶ πολλοὺς ἔχῃς τοὺς ἐπαναστάτας κατὰ σοῦ.",
        "evidence": "Athanasius, Epistula ad Marcellinum (corpus pg027_0019.23) (#161)",
    },
    "ὑφεστώτας": {
        "lemma": "ὑφίστημι",
        "reason": "ὑφεστῶτας, the perfect participle of ὑφίστημι, printed with an acute: τοὺς θεοὺς ... οὓς μὲν κατ’ ἀριθμὸν ὑφεστώτας; the lookup reads ὑφεστῶτας ὑφίστημι.",
        "evidence": "Epicurus fr. 355 (Usener, Epicurea, scholion on Diogenes Laertius 10.139) (corpus HermannUsenerEpicurea1887_0150.5) (#161)",
    },
    "τάλφιτα": {
        "lemma": "ἄλφιτον",
        "reason": "τἄλφιτα, τὰ ἄλφιτα, printed without its coronis: Μητίοχος δὲ τἄλφιτα; the lookup reads τἄλφιτα ἄλφιτον.",
        "evidence": "Comica adespota (Kock III) (corpus comica_adespota_caf3_0649.7) (#161)",
    },
    "δορῆν": {
        "lemma": "δορά",
        "reason": "Accusative of δορή, Ionic for δορά, hide (LSJ), with a circumflex for the acute: τῷ δὲ καρηβαρόντι δορήν, τρύχα, κισσόν, ὀπώρην (a dedication to Dionysus); the lookup reads δορήν δορά.",
        "evidence": "Epigonus (Cougny, Anthologia Palatina, Appendix I) (corpus epigonus_ap_cougny_v1_0202.4) (#161)",
    },
    "ἀβεσσα": {
        "lemma": "Ἀβεσσά",
        "reason": "The name Ἀβεσσά, printed without its accent (printed capitalized), as Ἀβεσσά and Ἀβεσσὰ read: Τί δήποτε τῷ Ἀβεσσα τὴν στρατηγίαν ἐπηγγείλατο.",
        "evidence": "Theodoret, Quaestiones in Reges et Paralipomena (corpus pg080_0339.5) (#161)",
    },
    "ὕφιστον": {
        "lemma": "ὕψιστος",
        "reason": "ὕψιστον misread (φ for ψ) in all three places, Celsus' list of the names of god: εἴτε ὕψιστον εἴτ’ Ἀδωναῖον, Δία ὕψιστον καλεῖν. The letters spell no form of ὑφίστημι, which the heavy Byzantine respelling gave.",
        "evidence": "Origen, Philocalia 2.17.1, 2.17.3, 2.17.4 (corpus origenes.philocalia-sive-ecloga-de-operibus-origenis-basilio-et) (#161)",
    },
    "ὕφιστος": {
        "lemma": "ὕψιστος",
        "reason": "ὕψιστος misread (φ for ψ), as ὕφιστον (above), in both places: ἐκεῖνος ὁ ὕφιστος καὶ μέγιστος Ζεύς (the rescript of Maximinus in Eusebius) and ὕφιστος πάντων πανεπίσκοπος αἰθέρι ναίων (the Sibylline Oracles).",
        "evidence": "Eusebius, Historia ecclesiastica 9.7; Oracula Sibyllina 2.35 (#161)",
    },
    "ἀπιστάων": {
        "lemma": "ἀσπιστής",
        "reason": "ἀσπιστάων, the epic genitive plural of ἀσπιστής, misread in both places, Eustathius quoting Il. 4.90 (ἀμφὶ δέ μιν κρατεραὶ στίχες ἀσπιστάων λαῶν); the letters spell no form of ἀφίστημι, which the heavy Byzantine respelling gave, or of ἀπιστέω.",
        "evidence": "Eustathius, In Iliadem (corpus commentariiadho01eust_0367.2) (#161)",
    },
    "περιίσται": {
        "lemma": "περίειμι",
        "reason": "περιέσται, the future of περίειμι, misread at every place but one (πλείω γὰρ ἐκ τούτων ἀγαθὰ περιίσται τῇ πόλει, Demosthenes quoted in the scholia on Hermogenes; ὁ Ναβουχοδονόσορ ῥαδίως περιίσται τούτων τῶν βασιλέων, Theophylact; εἰ τοῦ ἐχθροῦ περιίσται, Croesus' question to the oracle in the Excerpta de virtutibus; Cyril three times; John of Sicily); the other is one of three OCR readings of a word in Photius. The letters spell no form of περιίστημι, which the heavy Byzantine respelling gave.",
        "evidence": "Scholia on Hermogenes, Theophylact on Habakkuk, the Excerpta de virtutibus, Cyril of Alexandria, John of Sicily (#161)",
    },
    "ἀπισταὼν": {
        "lemma": "ἀπιστέω",
        "reason": "ἀπιστῶν misread: Οὐκοῦν ὁ ἀπισταὼν, τοῖς θείοις λόγοις διαπιστεῖ καὶ ὁ πιστεύων θεία δεχόμενος ῥήματα (Theodoret on Romans 10.17), the unbeliever against the believer. The letters spell no form of ἀφίστημι, which the heavy Byzantine respelling gave.",
        "evidence": "Theodoret, Interpretatio in Pauli epistulas (corpus pg082_0101.3) (#161)",
    },
    "ἀπιστῶντων": {
        "lemma": "ἀπιστέω",
        "reason": "ἀπιστούντων misread: ἡ τῶν ἀπιστῶντων ... πλῆθος (Cyril on Isaiah), the multitude of the unbelievers beside τὴν πίστιν. The letters spell no form of ἀφίστημι, which the heavy Byzantine respelling gave.",
        "evidence": "Cyril of Alexandria, Commentarius in Isaiam (corpus pg070_0690.2) (#161)",
    },
    "ἐπίνουν": {
        "lemma": "ἐπαινέω",
        "reason": "ἐπῄνουν misread at both places, two witnesses of one text: λυρικοὶ δὲ ... ἢ ἀθλητὰς ἀγῶσι νικῶντας ἐπίνουν ἢ τὸν Διόνυσον ὕμνουν. The letters spell no form of ἐπινοέω, which the lookup reached through the stripped accents.",
        "evidence": "Kaibel, Comicorum Graecorum fragmenta, witnesses R and S (#161)",
    },
    "ὑπὸνουν": {
        "lemma": "ὑπόνοια",
        "reason": "ὑπόνοιαν misread: πρὸς τὴν ὑπὸνουν τῶν ἀτελεστέρων φθέγγεται (Chrysostom on John), with the article of the feminine noun. The letters spell no word; the lookup reached ὑπονοέω through the stripped accents.",
        "evidence": "John Chrysostom, In Joannem homiliae (#161)",
    },
    "χεδρῶν": {
        "lemma": "Χεδρῶν",
        "reason": "A name in the nominative at both places, which the lookup read as κεδρῶν through the heavy Byzantine respelling (κεδρόω, and κέδρος since 1.3.35): a king in Manetho's list (Καὶ μετὰ τούτων Χεδρῶν ἔτη ιγ’, the king called Chebron in the other witnesses of the list) and an entry of the index of Boissonade's Choricius (Χεδρῶν, 37). The row gives the name as printed.",
        "evidence": "Manetho, fragmenta (corpus clearchus_soli_fhg2_0626.20); Choricius, ed. Boissonade, index (corpus choricius_boissonade_0379.64) (#161)",
    },
    "πρόνουν": {
        "lemma": "πρόνοια",
        "reason": "πρόνοιαν misread at all six places (οὐκ ἂν τοσαύτην ἐποιήσατο πρόνουν, μηδεμίαν τῆς κατὰ τὸν βίον ἀρετῆς πρόνουν ποιουμένου, Chrysostom; Hierocles). The letters are also the accusative of the rare adjective πρόνους, which no place of the corpus has; the lookup reached προνοέω, whose form they are not, through the stripped accents.",
        "evidence": "John Chrysostom (four places); Hierocles, Elementa ethica (#161)",
    },
    "πρὸνουν": {
        "lemma": "πρόνοια",
        "reason": "πρόνοιαν misread, as πρόνουν (above): πρὸνουν τοῦτον τιθεμένου τοῦ κατὰ καιρὸν ὁσιωτάτου ἀρχιεπισκόπου (Justinian's Novels) and Elias of Crete.",
        "evidence": "Justinian, Novellae; Elias of Crete, Commentarii in Gregorium Nazianzenum (#161)",
    },
    "ταλοῖς": {
        "lemma": "Θεσσαλός",
        "reason": "The end of Θετταλοῖς in both places, which its letters reach only through the heavy Byzantine respelling (θαλέω): divided at a line end (πολυπραγμόνει τοὺς ἐν Θετ- ταλοῖς δυστυχοῦντας, Libanius) and the surviving end of the word in a damaged manuscript (καὶ Φίλιππος ταλοῖς δεκαδάρχην κατέστησεν, ὡς Δημοσθένης, the Lexicon Sabbaiticum, of Philip and the Thessalians). Θετταλοῖς reads Θεσσαλός.",
        "evidence": "Libanius, Declamatio 18.12; Lexicon Sabbaiticum (corpus lexicon_sabbaiticum_papadopulos_0016.6) (#161)",
    },
    # ἄξιος printed with its accent on the wrong syllable, or with none,
    # which the accent-blind steps read as the river Ἀξιός (corpus-2026-12-04).
    "ἀξίος": {
        "lemma": "ἄξιος",
        "reason": "ἄξιος printed with the accent on -ί- at every place read: ὅταν μεγάλων ἀξίος ὦν, ὁ γὰρ μικρῶν ἀξίος ὤν (Andronicus), καίτοι ἀξίος ἦν αὐτοῖς ὁ Πλάτων. The river Ἀξιός is a name, which its own rows read capitalized (Ἀξιοῦ, Ἀξιῷ); the steps that drop the accents reached it.",
        "evidence": "Andronicus Rhodius, De passionibus (Mullach, FPG III), and the rest of the 310 places of corpus-2026-12-04 (#162)",
    },
    "ἀξιος": {
        "lemma": "ἄξιος",
        "reason": "ἄξιος printed without its accent: Ὁ μὲν γὰρ μικρόψυχος, ἀξιος ὢν ἀγαθῶν; σιωπῶν μὲν οὗτος οὐδενὸς ἀξιος; δίκης ἀξιος εἶ. The monotonic step read it as the river Ἀξιός.",
        "evidence": "Andronicus Rhodius, De passionibus (Mullach, FPG III); Anonymi in artem rhetoricam (Walz); the 160 places of corpus-2026-12-04 (#162)",
    },
    "ἀξίός": {
        "lemma": "ἄξιος",
        "reason": "ἄξιός before an enclitic (ἄξιός ἐστι) printed with its first accent on -ί-: θεραπείας ἀξίός ἐστι, τί παθεῖν ἀξίός ἐστιν ὁ πλησίον; οὐδὲ ζῆν ἔτ’ ἀξίός εἰμι, where the other witness of the text prints ἄξιός.",
        "evidence": "Chrysostom, De Christi divinitate (corpus pg048_0285.5); Excerpta de virtutibus; Cassius Dio (#162)",
    },
}

GRC_REVIEWED_FORMS: dict[str, str] = {
    form: record["lemma"] for form, record in GRC_REVIEWED_FORM_RECORDS.items()
}
