# Using Dilemma

[README](../README.md)

- [Basic usage](#basic-usage)
- [Language and convention options](#language-and-convention-options)
- [Conventions](#conventions)
- [Adverbs in -ως](#adverbs-in--ως)
- [Citation-form validation](#citation-form-validation)
- [Unknown words and model inference](#unknown-words-and-model-inference)
- [Nonlexical tokens](#nonlexical-tokens)
- [Batch processing](#batch-processing)
- [Verbose mode](#verbose-mode)
- [POS-aware disambiguation](#pos-aware-disambiguation)
- [Spelling correction](#spelling-correction)
- [Paradigm generation](#paradigm-generation)
- [Verb subject evidence](#verb-subject-evidence)
- [Elision expansion](#elision-expansion)
- [Corpus attestation](#corpus-attestation)
- [Attested forms and example passages](#attested-forms-and-example-passages)
- [Repairing corrupt lemma annotations](#repairing-corrupt-lemma-annotations)

## Basic usage

```python
from dilemma import Dilemma

d = Dilemma()                                  # all periods (default, AG-priority)
d.lemmatize("ἀνθρώπους")                      # "ἄνθρωπος"
d.lemmatize("ἔγραψα")                         # "γράφω"
d.lemmatize_batch(["λέγουσι", "θεούς"])       # ["λέγω", "θεός"]

# Elision expansion (AG elided forms resolved via Wiktionary lookup)
d.lemmatize("ἀλλ̓")                            # "ἀλλά"
d.lemmatize("ἔφατ̓")                           # "φημί"
d.lemmatize("δ̓")                              # "δέ"
d.lemmatize("κατ̓")                            # "κατά"

# Single period
d_mg = Dilemma(lang="el")                     # MG only
d_mg.lemmatize("τραγουδάει")                  # "τραγουδάω"
d_mg.lemmatize("έγραψε")                      # "γράφω"
d_grc = Dilemma(lang="grc")                   # AG only

# Treebank evaluation mode: resolve articles and personal/interrogative pronouns
d_eval = Dilemma(resolve_articles=True)
d_eval.lemmatize("τῆς")                       # "ὁ" (not "τῆς")
d_eval.lemmatize("μοι")                       # "ἐγώ" (not "μοι")
d_eval.lemmatize("αὐτοῦ")                     # "αὐτός"
d_eval.lemmatize("τι")                        # "τις" (indefinite)
d_eval.lemmatize("τί")                        # "τίς" (interrogative)

# Byzantine text with orthographic normalization
d_byz = Dilemma(normalize=True, period="byzantine")
d_byz.lemmatize("εκκλησια")                   # "ἐκκλησία" (restores accents and breathing)
```

By default, marked Ancient articles retain their own forms, such as
`τῆς` → `τῆς`. Pronoun forms follow the dictionary evidence, including
independent adverb and particle readings. Set `resolve_articles=True` to map
closed-class forms
to canonical lemmas (`ὁ`, `ἐγώ`, `σύ`, `αὐτός`, `τις`, `τίς`), matching
treebank conventions (AGDT, DiGreC). This mode uses accent placement to
distinguish indefinite `τις` from interrogative `τίς`; a final grave is
normalized to acute. Default lookup can retain independent adverb and
particle readings of forms such as `αὐτοῦ` and `τί`.
Marked Ancient articles are recognized in `grc` and `all` modes even when
their lookup entries are absent or conflicting. They keep their own forms
(`ἡ` stays `ἡ`, distinct from `ἤ`); positional graves become acute
(`τὸ` becomes `τό`). Verbose results identify these readings as `article`
with the `DET` tag. Strict citation-headword checks still apply.
The opt-in mode also recognizes monotonic projections of polytonic articles,
such as `τών` from `τῶν`, without removing accents from unrelated words.
A smooth breathing on `αι` or `οι` is never the article's: `αἴ`, `αἰ`, `αἶ`
and `οἴ` keep their own readings, while `αί`, `αἵ` and `Αἱ` still resolve to
`ὁ`. A combining psili typed after the final vowel's own breathing or accent
is an elision mark, not a breathing, and such a form is no article: `αἶ̓` and
`οἷ̓` give `αἶα` and `οἷος` from `lemmatize()` and `lemmatize_batch()` alike,
as `αἶ’` and `οἷ’` do. `αἴ` and `αἲ` tagged SCONJ give `εἰ`, as they do
tagged CCONJ, through a reviewed cell: the Ancient POS tables hold only a
CCONJ entry for the Doric conjunction, and an SCONJ request reads a CCONJ
entry only for Modern Greek conjunctions (see the polytonic Modern Greek
rule below). Tagged PART or INTJ, and without a tag, they stay `αἴ`. `αἶ`
gives `εἰ` under CCONJ and SCONJ and `αἴ` under PART (the last two through
reviewed cells); without a tag it gives `αἶα`, from its lookup row (#129).
The `triantafyllidis` convention auto-enables
article resolution (articles to `ο`, skipping AG pronoun resolution
for forms like `σε`/`με` that are MG prepositions).

`Dilemma()` checks that its data directory holds the lists lemmatization
reads: for `grc` and `all`, the nine Ancient `*_headwords.json` lists,
`grc_lexical_heads.json` and `grc_adverb_heads.json`; for `el` and `all`,
`triantafyllidis_headwords.json` and `mg_headwords.json`; and for a
convention, `lemma_equivalences.json` and its `convention_{name}.json`.
Without them compound accenting, grave-accent citation checks and convention
mapping fall back, so lemmas differ from a full download. A missing file does
not stop Dilemma from loading; it emits one `DilemmaDataWarning` per data
directory naming the files. `python -m dilemma download --no-tagger` fetches
them, and `dilemma.core.missing_data_files(lang, convention, data_dir)` lists
what a directory lacks:

```python
import warnings
from dilemma import DilemmaDataWarning

warnings.simplefilter("error", DilemmaDataWarning)   # make a partial directory fail
```

## Language and convention options

```python
from dilemma import Dilemma

d = Dilemma()                                  # all periods (default)
d_mg = Dilemma(lang="el")                     # MG only
d_grc = Dilemma(lang="grc")                   # AG only

# LSJ lemma convention
d_lsj = Dilemma(convention="lsj")

# Cunliffe convention
d_cun = Dilemma(convention="cunliffe")

# Triantafyllidis convention (recommended for MG)
d_mg = Dilemma(convention="triantafyllidis")

# Strict AG citation validation for audit/dictionary surfaces
d_audit = Dilemma(lang="grc", citation_policy="strict_ag")

# No lemma for ordinals flattened from a superscript ending (OCR and editions)
d_ocr = Dilemma(skip_numeral_ordinals=True)
d_ocr.lemmatize("Ηον")                         # None (default: "εἶμι", through ηον)
```

`skip_numeral_ordinals=True` covers a capital numeral letter for 1-9 (`Α Β Γ Δ
Ε Ϛ Ϝ Ζ Η Θ`, and `ϛ`) followed by `ον`, as printed, in all five `lemmatize`
methods. When the token carries an overline or a macron, the marks that set a
numeral apart, the letter may also be lowercase (`Η̄ον`, `Ηο̄ν`, `δ̄ο̄ν̄`). A
capital tens letter with a capital units letter, the numerals for 11-99, is
covered too (`ΙΑον`, `ΚΒον`); a tens letter alone is not. It is
off by default because `Βον` is also a surname and these spellings can be
capitalized words. `Τον`, `Σον` and `Ιον` are left out since they spell common
words, and so is a lowercase `ϝον` without a mark, which dialect texts can
write. An overlined abbreviation such as `Ση̄` is not a numeral and is not
covered.

A form with no lookup row of its own is looked up under its monotonic and
then its accent-stripped spelling, where many rows are Modern Greek. With
`lang="all"` or `lang="grc"` (and any convention but `triantafyllidis`), a
lemma found that way may not drop the breathing the form is written with.
The Ancient headword with the same letters is returned instead, with the
form's breathing or the other one and with the accent as written or an acute
turned circumflex (`εὐσεβεστάτῃ` gives `εὐσεβής`, not `ευσεβής`; `ἐδραία`
gives `ἑδραῖος`). A name that only Modern Greek lists keeps its lemma
(`Ῥαχὶλ` gives `Ραχίλ`) when the form is capitalized too: a lowercase form
is not read as a Modern Greek name or abbreviation (`ἀνάβη` does not give
the surname `Ανάβης`, nor the fragment `εἴπ` the abbreviation `ΕΙΠ`). With
`lang="all"`, a Modern Greek lexical head that
has no Ancient twin is kept too, so polytonic vernacular Greek still reads as
Modern (`ἀκόμη` gives `ακόμη`, `ἀξίζει` `αξίζω`, `ἔργο` `έργο`; also
`ἀστοχήσει` `αστοχώ`). With `lang="grc"` there is otherwise no lemma
(`ἀστοχήσει` gives `None` with `guess=False`). `lang="el"` and
`convention="triantafyllidis"` read the Modern rows as before. The Sophocles
lexicon's omicron and rho heads get their breathings back before expansion,
so `ὀφφικίου` gives `ὀφφίκιον` both untagged and with a NOUN tag.

Known gaps: with `lang="grc"` a polytonic Modern Greek word that no Ancient
head spells can still get an Ancient lemma. Its own accent-stripped key
answers (`ἄνοιξη` gives `ἀνοίγω`, the row of `ἀνοίξῃ`), because the same key
reads Ancient words printed with a misplaced accent or breathing (`ἕξης`
gives `ἑξῆς`, `ἐνότητα` `ἑνότης`, `ὅποτε` `ὁπότε`), and nothing in the
spelling tells the two apart: a gate on polytonic words whose monotonic
spelling is a Modern Greek citation form was measured and took the right
lemma of far more attested Ancient forms than it held back from Modern ones.
Failing that, the Byzantine normalizer respells one sound and looks the
respelling up, under its loose keys too (`ἀλλιῶς` gives `ἁλιεύς`, `ἀνάβει`
`ἀναβαίνω`). The same step reads Byzantine and misprinted Ancient forms that
are spelled like Modern ones (`ἐνεργεῖτο` gives `ἐνεργέω`, `ἁδικημένος`
`ἀδικέω`). The optional normalizer reads each respelling's own row before
it tries any respelling's monotonic or accent-stripped key. With
`lang="all"` these words keep their Modern lemma. An Ancient form whose Modern twin is listed
can take it under `lang="all"` (`ὠδικοῦ` gives `ωδικός`, not `ᾠδικός`).

A double rho printed with breathings inside a word, as older editions have it
(`ῤῥ`; also the half-marked `ρῥ` and `ῤρ` and the confused `ῥῥ`, `ῤῤ`, `ῥρ`
and `ῥῤ` of their OCR), is read as plain `ρρ` by every method:
`ἀπεῤῥάγησαν` gives `ἀπορρήγνυμι`, and `Βοῤῥᾶ` reads like `Βορρᾶ` with or
without a tag. `attested_only=True` still matches the spelling as printed.

A capitalized word that no lowercase key answers also tries its monotonic
and accent-stripped keys with the capital: the generated dictionary paradigms
key the unaccented spelling of a capitalized form that way, so `Σαμαρείτις`
gives `Σαμαρεῖτις` and `Αὐγούσταν` `Αὐγοῦστα`. Such a key is never read in
the Modern Greek table, and only for a capitalized Ancient citation form
(accented, with its breathing): a Modern Greek name or a corpus lemma printed
without accents is not taken from it.

## Conventions

Different dictionaries cite the same Greek word differently. LSJ uses
`λέγω` for the εἶπον family; Cunliffe uses `γίγνομαι` rather than
`γίνομαι`; Triantafyllidis uses `είμαι` rather than `εἰμί`. A tool
that outputs `εἰμί` against a gold standard expecting `είμαι` looks
wrong, even though both answers are correct for their respective
conventions.

The `convention` parameter remaps Dilemma's output to whichever
standard you're targeting. The same model can serve an LSJ workflow, a
Cunliffe workflow, and a Triantafyllidis workflow without retraining.

| Convention | Target | Example mappings |
|------------|--------|-----------------|
| `None` (default) | Wiktionary headwords | `εἶπον`→`εἶπον`, `θεούς`→`θεός`, `σπήλαια`→`σπήλαιον`, `καλῶς`→`καλός` |
| `lsj` | [LSJ](https://github.com/ciscoriordan/lsj9) dictionary | `εἶπον`→`λέγω`, `αἰνῶς`→`αἰνός`, `σπηλαίου`→`σπήλαιον` |
| `cunliffe` | [Cunliffe](https://archive.org/details/lexiconofhomeric0000cunn) Homeric Lexicon | `γίνεται`→`γίγνομαι`, `θέλει`→`ἐθέλω`, `νοῦν`→`νόος` |
| `triantafyllidis` | [Triantafyllidis](http://www.greek-language.gr/greekLang/modern_greek/tools/lexica/triantafyllides/) MG dictionary | `ὁ`→`ο`, `εἰμί`→`είμαι`, `σπήλαιον`→`σπήλαιο`, `εἷς`→`ένας` |

The mapping is built automatically from `data/lemma_equivalences.json`
cross-referenced against the convention's headword list, with explicit
overrides in `data/convention_{name}.json`. The Triantafyllidis inventory uses
only the source dictionary's bare citation headwords and unions them with the
existing Modern Greek Wiktionary inventory for words outside the dictionary;
definitions, examples, pronunciation, grammar, etymology, and source-page
content are neither read nor shipped. Lemma equivalences also
group valid alternative lemmatizations (comparative/positive adjective
forms, active/deponent pairs, spelling variants) so that benchmarks
score them as correct rather than penalizing convention disagreements.

Note: `data/lemma_equivalences.json` covers Ancient Greek equivalences.
For Modern Greek, the lookup merge in `build_data.py` prefers EL
(Greek) Wiktionary lemma forms over EN (English) Wiktionary, since
EL uses the modern contracted forms that reflect actual usage
(`τρώω`, `λέω`) while EN tends toward fuller morphological stems
(`τρώγω`, `λέγω`). For the remaining cases where the two sources
use genuinely different lemmas, downstream consumers like
[Lemma](https://github.com/open-greek/lemma) use a separate MG
equivalences file generated by cross-referencing
`mg_lookup_scored.json` against Wiktionary headwords, with corpus
frequency as a tiebreaker for the canonical form.

```python
# LSJ lemma convention: remap output to LSJ dictionary headwords
d_lsj = Dilemma(convention="lsj")
d_lsj.lemmatize("αἰνῶς")                     # "αἰνός" (adverb -> adjective, as in every Ancient convention)
d_lsj.lemmatize("εἶπον")                      # "λέγω" (aorist -> present stem)

# Cunliffe convention: remap to Cunliffe Homeric Lexicon headwords
d_cun = Dilemma(convention="cunliffe")
d_cun.lemmatize("γίνεται")                    # "γίγνομαι" (Homeric form)
d_cun.lemmatize("θέλει")                      # "ἐθέλω" (Homeric form)
d_cun.lemmatize("νοῦν")                       # "νόος" (uncontracted Homeric form)

# Triantafyllidis convention: remap to Modern Greek monotonic forms
d_mg = Dilemma(convention="triantafyllidis")
d_mg.lemmatize("σπήλαια")                     # "σπήλαιο" (not σπήλαιον)
d_mg.lemmatize("Είναι")                       # "είμαι" (not εἰμί)
d_mg.lemmatize("εργαλεία")                    # "εργαλείο" (not ἐργαλεῖον)
d_mg.lemmatize("τα")                          # "ο" (not ὁ)
```

## Adverbs in -ως

In Ancient Greek (`lang="all"` or `lang="grc"`, and every convention except
`triantafyllidis`), a regular adverb in -ως is lemmatized to the adjective it
is formed from, in the untagged calls and under an `ADV` tag alike. This is
how LSJ files these adverbs and how the annotated corpora (Diorisis, the AGDT,
DBBE) and the Ancient and Katharevousa gate fixtures lemmatize them:

```python
d = Dilemma(lang="grc")
d.lemmatize("καλῶς")                          # "καλός"
d.lemmatize_pos("ὀρθῶς", "ADV")               # "ὀρθός"
d.lemmatize_batch(["σαφῶς", "ταχέως"])        # ["σαφής", "ταχύς"]
d.lemmatize("οὕτως")                          # "οὕτως" (pronominal, no adjective)
d.lemmatize("ἴσως")                           # "ἴσως" (lexicalized, reviewed)
```

An adverb keeps its own headword when it has no adjective base: pronominal
adverbs (οὕτως, πῶς, ὅπως), participial ones (ὄντως, εἰκότως, δεόντως) and
πάντως. So do the lexicalized adverbs listed, each with a reason, in
`data/grc_adverb_review.json` (ἴσως, ἰδίως, ἄλλως, πρώτως, ...). Nouns and
adjectives that end in -ως are not adverbs and are unchanged (σῶς, ἅλως,
ἔκπλεως, ἔρως, καταγέλως).

Modern Greek is unchanged: with `lang="el"` or `convention="triantafyllidis"`,
`κυρίως` and `διεθνώς` remain their own headwords. With `lang="all"`, an
adverb spelled the same in both languages (`κυρίως`, `δικαίως`) is read as
Ancient and gives the adjective, so lemmatize Modern Greek text with
`lang="el"`. Monotonic spellings in -ώς are never remapped.

The map is `data/grc_adverb_heads.json`, generated by
`build/build_grc_adverb_heads.py` (see [docs/data.md](data.md)).
`lemmatize_verbose` still lists every candidate, and `citation_status("καλῶς")`
reports the remap as `reason="convention"` with `normalized_from="καλῶς"`.

## Citation-form validation

Ancient Greek grave accents are positional in running text, not dictionary
citation accents. By default, Dilemma rejects grave-accented citation lemmas
unless replacing the grave with an acute produces an independently attested
Ancient/Byzantine headword. It also rejects citation candidates with overline
abbreviation marks, stranded combining marks, final elision/keraia marks, or
structurally impossible accent placement (a tonal mark on a non-vowel or two
tonal marks on one vowel). Multiple accents across a phrase or
enclitic-bearing form are not rejected merely for being multiple. These are
treated as bad lemma evidence, not spelling variants to normalize blindly.

For downstream dictionary/headword audits, use `citation_policy="strict_ag"`.
That policy keeps the default artifact checks and additionally requires AG
outputs to be backed by the independent headword inventory:

```python
d = Dilemma(lang="grc", citation_policy="strict_ag")

d.citation_status("οὐρανοστεγὴς", lang="grc")
# {"normalized": "οὐρανοστεγής", "ok": True, "reason": "grave_to_trusted_headword", ...}

d.citation_status("Παντὸς", lang="grc")
# {"normalized": None, "ok": False, "reason": "untrusted_grave", ...}

d.citation_status("α̅", lang="grc")
# {"normalized": None, "ok": False, "reason": "overline", ...}
```

`strict_ag` can reduce coverage because an unverified candidate becomes
`None` rather than a guessed headword. It is intended for audit pipelines and
dictionary lookup surfaces where no lemma is safer than a false citation form.
`python scripts/audit_citation_hygiene.py` audits the built database. Each
lookup rebuild also writes `data/citation_hygiene_rejections.tsv`, whose
entries retain the source input, table, form, lemma, and rejection reason for
every citation value removed by the build-time gate.

The gate also checks the dictionary-expansion layer (`grc_lexicon_expansion`)
for lemmas with no diacritic at all, which are source-text artefacts rather
than citation forms: Latin words read as Beta Code (`αελιυς`), OCR garble
(`λαβλυμι`, which `λαβηι` used to return) and unaccented doublets
(`συνοχος`). A lemma that
`grc_lexical_heads.json` lists (`τε`, `που`) is kept. Otherwise the reading is
moved to the single Ancient head with the same letters, recorded as
`unaccented_expansion_lemma_repaired_to_<head>` (`σύνοχα` → `σύνοχος`), when
the lookup maps that head to itself; a head the lists carry only as a
cross-reference to another word (`κλεῖδα`, an accusative of `κλείς`) or that
has no row of its own is no citation form, and the reading is dropped as
`unaccented_expansion_lemma_head_not_citation`. Every other such reading is
dropped as `unaccented_expansion_lemma_unlisted`. A GLAUx, Diorisis, NT or
cog pair whose lemma is one of these judged expansion lemmas gets the same
verdict, since `ag_headwords.json` lists some of them and the pair would put
the dropped lemma back (`λαβῃ` → `λαβλυμι` from GLAUx). Other Wiktionary,
corpus and merged readings are not checked this way, so real unaccented LBG
and LSJ10 headwords stay.

No Ancient citation form has a hyphen between two letters, so an AGDT, GLAUx,
Diorisis, NT or cog pair under such a lemma is not taken as it stands. AGDT
writes some compound verbs with the preverbs apart (`ἐπεισεκόμισαν` under
`ἐπί-εἰσκομίζω`, `ἀντικαθεζόμενοι` under `ἀντί,κατά-ἕζομαι`), and GLAUx and
Pedalion carry a few lemmas in the same notation. Such a lemma is joined the
way a lexicon writes the compound (`dilemma/preverb_lemma.py`): the preverb
elides before a vowel (`ἐπεισκομίζω`; `περί` and `πρό` do not), takes an
aspirate before a rough breathing (`καθέζομαι`, `ἐφαμιλλάομαι`), `ἐκ` is `ἐξ`
before a vowel, the nu of `ἐν` and `σύν` assimilates (`ἐμπεριλαμβάνω`,
`συγκαταφεύγω`, `συλλέγω`), an initial rho doubles after a vowel
(`ἀναρριπίζω`), and `ι` or `υ` after `πρό` takes a diaeresis (`προϊστορέω`).
The pair is kept under the compound when `grc_lexical_heads.json` lists it,
and is recorded as `hyphenated_lemma_joined_to_<head>`. Like every corpus
pair it gives the form a reading only where no earlier source has one
(`ἀντικαθεζόμενοι` keeps Wiktionary's `ἀντικαθίζομαι`). Where the list has
the compound only with another accent or with a diaeresis, the list's
spelling is taken (`περί-εἶμι` → `περίειμι`, `ἐν-εἰμί` → `ἔνειμι`); two listed
spellings give no head. A GLAUx, Diorisis, NT or cog pair must also pass that
source's usual headword validation. Every other pair under a hyphenated lemma
is dropped as `hyphenated_lemma`: a compound no list has (`παρά,εἰσ-δυάω`), a
lemma that repeats the preverb the verb already has (`ἀμφί-ἀμφιέννυμι`), and a
line-broken token that GLAUx lemmatizes as it stands (`αὐ-τοῖς` under
`αὐ-τός`). The expansion layer has no such lemma since 1.3.27
(docs/lexicon-expansion.md, "LSJ heads" and "Historical expansion overlay");
Modern Greek compounds keep their hyphen (`Ελλάδα-Βουλγαρία`).

One rejection cannot be made per pair. A corpus tokenizer that splits a
printed word at its elision mark and gives the second half the whole word's
lemma leaves an ending that looks exactly like an elided word - `νοντ᾽` under
βαρύνω, which is the end of `βαρύνοντ᾽`. What gives it away is the rest of the
lemma's paradigm, so `build_lookup_db.py` runs one whole-table pass
(`dilemma/elision_tails.py`) over the merged and per-language tables once
every source has contributed. A form is rejected only when all four hold: it
ends in an elision mark, it is the ending of a longer form of the same lemma,
no corpus in `form_profile.db` wrote it, and it is cut from that longer form
by two or more characters. The last two conditions are what keep real words:
an unaugmented form such as `γράψατ᾽` is its augmented sibling minus one
character, and an unreduplicated form such as `δοῦσ᾽` is its reduplicated
sibling minus two but is written by the corpus. Rejections go into the same
`citation_hygiene_rejections.tsv`, carrying the form each tail was cut from as
the evidence, so the build is reversible from the report.

That pass needs `data/form_profile.db`, which is an opt-in download
(`python -m dilemma download --with-attestation`) and is not a step of the
rebuild order above. Rebuild without it and the filter does nothing: the
word-tails are written to `lookup.db` as though they were words, and the same
code over the same corpora produces a different artifact depending on what is
on disk. The build prints a banner when that happens, and the per-table
"Dropped N corpus word-tails" line is absent.

The audit reports lookup-source-aware `grc` and `el` sections because both
languages share the database's deduplicated lemma table. Ancient Greek strict
headword validation is applied only to AG-sourced lemmas; valid Modern Greek
multiword names are not misclassified as untrusted AG headwords. The broad
multi-accent diagnostic is also split into single-token and
multiword/punctuated classes, but neither class is rejected without an
independent structural or headword-backed reason.


## Unknown words and model inference

Construction does not import ONNX Runtime or PyTorch. Backend checks, native
imports, missing-backend warnings, and model loading wait until inference is
requested. This also applies when model files are installed and when the
instance is created on a worker thread.

By default the lemmatizer always answers: when nothing structured resolves a
word it falls back to the transformer, and when even that fails it returns the
input unchanged. For a dictionary-lookup caller a wrong lemma is worse than no
lemma (a guessed headword puts a false definition in front of the reader), and
an echoed input is indistinguishable from a successful identity lemmatization.
All five lemmatization entry points therefore take `guess=False`, which skips
the transformer and returns `None` (or an empty candidate list) instead of a
guess or an echo. A compound lemma that no dictionary lists is a guess too:
the compound fallback can join a prefix to an unrelated base (`βράβευσον` as
`βραβευ` + `σός`), so `guess=False` returns a reconstructed compound only
when it is a headword:

```python
d.lemmatize("μάκαπ")                         # "μάκα" (a model guess - OCR junk, unresolvable)
d.lemmatize("μάκαπ", guess=False)            # None ("I don't know")
d.lemmatize("ὀλεθροτόκον", guess=False)      # "ὀλεθροτόκος" (an LBG headword)
d.lemmatize("βράβευσον", guess=False)        # None, not "βραβευσός"
d.lemmatize_batch(words, guess=False)        # None at unresolvable positions
d.lemmatize_verbose("μάκαπ", guess=False)    # [] - no identity/model candidates
```

The deterministic fallbacks that run before the transformer are not guesses
in this sense: each must land on an existing lookup key. An oblique case of a
`-μενος` participle with no row of its own is resolved through its masculine
nominative singular, rebuilt with the recessive accent and then with the
perfect's `-μένος`, when that nominative is a verb form (`ἐλευσομένῳ` gives
`ἔρχομαι` through `ἐλευσόμενος`, with `via="participle_nominative"`). The
augment strip that follows never applies to a present, future or aorist
participle (so `ἐλευσομένῳ` is not read as `λευσομένῳ` of `λεύσσω`), and a
temporal augment is accepted only when the lemma begins with the restored
vowel (`εἰκόνισεν` is not `ἐκόνισεν` of `κονίω`). `εἰκόνισεν` currently gives
the Modern Greek `εικονίζω`, because no source lists the Ancient aorist of
`εἰκονίζω`.

An oblique active participle with no row of its own (`-οντ-`, `-ουντ-`,
`-ωντ-`, `-αντ-`, `-εντ-`, `-υντ-`, `-οτ-` and the feminines) is read last,
after the normalizer, the compound and prefix fallbacks, through its masculine
nominative (`-ων`, `-ῶν`, `-ας`, `-είς`, `-ύς`, `-ώς`) with each accent it
can take: `Συμπτύσσοντες` gives `συμπτύσσω` through `συμπτύσσων`, with
`via="active_participle"` (#157). The nominative must be an Ancient lookup
key that reads a verb's citation form a lexicon heads. When two nominatives
read different verbs, or the form may be a misaccent of a nominative that
reads another word, there is no answer (`παροῦντα`, beside `παρῶν` of
`παρόω` and `παρών` of `πάρειμι`).

A word with the second accent a following enclitic adds, whose lookup keys
read nothing or something that is no Ancient headword, reads the rows of its
spelling without that accent when they give an Ancient headword (a head of
LSJ, the other lexica or the word lists): `ἐφαπτόμενοί` gives `ἐφάπτω`
through `ἐφαπτόμενοι`, not the Modern `εφάπτομαι` of its accent-stripped key,
and `Ἡσίοδός` gives `Ἡσίοδος` (#157). A headword its keys do give keeps its
place (`ταῦτόν` stays `ταὐτός`). When the keys give nothing, a row that reads
the spelling without the accent as itself counts only for a nominative in
`-ος` (`πολυστέφανός` gives `πολυστέφανος`): the word lists head some
inflected forms as cross-references, so `ἐκφῦναί` goes on to the later steps
and gives `ἐκφύω`.

Non-Greek and NON-LEXICAL tokens (see `classify_nonlexical`) still pass through
unchanged: those are classifications, not lemma guesses. For a per-candidate
confidence signal, use `lemmatize_verbose()` - each candidate's `score` (1.0
lookup ... 0.5 model ... 0.0 identity echo) and `source` say how much to trust
it.

## Nonlexical tokens

Real corpora - especially OCR'd lexica, scholia, and the Patrologia Graeca -
are full of tokens that are not words: γράφεται variant marks (`γρ`), Greek
numerals (`κζ'`, `,αφ'`), editorial references (`[76]`, `[49-59]`), Latin or
citation abbreviations (`fr.`, `Herod.`), lone punctuation/sigla, and
vowel-less consonant fragments. These have no lemma. Dilemma classifies them
structurally (pure stdlib, no model) so they can be told apart from a real
word that failed to lemmatize, and are never sent to the transformer fallback
(which would only manufacture a spurious lemma):

```python
from dilemma import Dilemma, classify_nonlexical, is_lexical

classify_nonlexical("γρ")     # -> "variant-mark"
classify_nonlexical("κζ'")    # -> "numeral"
classify_nonlexical("[76]")   # -> "bracket-ref"
classify_nonlexical("fr.")    # -> "abbreviation"
classify_nonlexical("πλ")     # -> "consonant-cluster"
classify_nonlexical("λόγος")  # -> None  (a real word)
is_lexical("λόγος")           # -> True
is_lexical("γρ")              # -> False

d = Dilemma()
d.lemmatize("γρ")             # -> "γρ"  (returned unchanged, not sent to the model)
d.lemmatize_verbose("γρ")     # -> [LemmaCandidate(source="nonlexical", via="variant-mark", tag="X")]
```

A census-style consumer filters non-words out of a failure count with
`d.is_lexical(token)` (or the module-level `is_lexical`). The class labels are
`dilemma.nonlexical.NONLEXICAL_CLASSES`. The classifier is conservative: an
elided monosyllable (`δ᾿`), a word that merely resembles a numeral (`τε`), and
any accented real word stay lexical.

## Batch processing

When processing a large corpus (thousands of words), call `preload()` to
enable query-level caching on the SQLite lookup tables. This avoids
repeated SQLite round trips for forms that appear multiple times:

```python
d = Dilemma()
d.preload()  # enable query cache - ~40x faster for repeated lookups

for word in corpus:
    d.lemmatize_verbose(word)  # second lookup of same form is instant
```

`preload()` is safe to call multiple times (idempotent) and does not
change output - it only affects performance. It caches query results
on demand rather than loading the full 14.5M-entry table into memory.

## Verbose mode

For ambiguous forms, `lemmatize_verbose` returns all candidates with
metadata so downstream tools can disambiguate using context:

```python
from dilemma import Dilemma

d = Dilemma()

# Proper noun vs common noun: Ἔρις (goddess) vs ἔρις (strife)
candidates = d.lemmatize_verbose("ἔριδι")
for c in candidates:
    print(f"{c.lemma:10s} lang={c.lang} proper={c.proper} via={c.via}")
# Ἔρις       lang=grc proper=True  via=exact

# Multiple candidates: common noun + proper-noun capitalization variant
candidates = d.lemmatize_verbose("πόλεμο")
# -> [LemmaCandidate(lemma="πόλεμος", lang="grc", via="exact"),
#     LemmaCandidate(lemma="Πόλεμος", lang="grc", via="exact+case_alt")]

# Elision with multiple valid expansions
candidates = d.lemmatize_verbose("δ̓")
# -> [LemmaCandidate(lemma="δέ", source="elision", via="elision:ε"),
#     LemmaCandidate(lemma="δή", source="elision", via="elision:η"), ...]
```

**Article-agreement disambiguation:** When multiple candidates exist, pass
the preceding word to rank by gender/number agreement with a Greek article:

```python
# Prefer candidates matching masculine article τόν
candidates = d.lemmatize_verbose("λόγου", prev_word="τοῦ")
# -> masculine λόγος ranked before proper Λόγος
```

This only re-ranks candidates, never excludes them. If the preceding word is
not a recognized article form, it has no effect.

Each `LemmaCandidate` has:
- `lemma` - the lemma string
- `lang` - `"el"` (MG, including medieval), `"grc"` (AG), `"med"` (medieval provenance label in output)
- `proper` - `True` if lemma is a proper noun (capitalized headword)
- `source` - `"lookup"`, `"elision"`, `"crasis"`, `"particle_strip"`, `"verb_morphology"`, `"compound"`, `"article"`, `"normalize"`, `"byzantine_norm"`, `"prefix_strip"`, `"model"`, `"identity"`, `"nonlexical"`
- `via` - how it matched: `"exact"`, `"lower"`, `"elision:ε"`, `"suffix_strip"`, `"participle_nominative"`, `"augment_strip"`, `"θεο+φθόγγος"`, `"+case_alt"`, etc. For a non-lexical token, the non-lexical class label.
- `score` - `1.0` for lookup, `0.5` for model, `0.0` for identity fallback
- `tag` - `"X"` for a nonlexical token, `"DET"` for a retained article,
  `"VERB"` for a reviewed verbal reading, or `""` when unspecified
- `citation` - citation-form validation note such as `"trusted_headword"`, `"grave_to_trusted_headword"`, `"modern_greek"`, or `"unchanged"`
- `grammar` - optional reviewed grammatical analysis, described below
- `is_lexical` - `False` for a non-lexical token (`source == "nonlexical"`), `True` otherwise

Reviewed imperfects of `εἶμι` and its compounds retain their grammatical
lemma even when an older lookup or POS table groups them under `ἔρχομαι`
or a corresponding compound. Present forms can supply future meanings in
Attic. An imperfect such as `ἀπῇμεν` keeps its imperfect analysis.

```python
candidate, = Dilemma(lang="grc", skip_pos=True).lemmatize_verbose(
    "ἀπῇμεν", guess=False)
candidate.lemma                       # "ἄπειμι"
candidate.grammar["base_lemma"]        # "εἶμι" (go)
analysis, = candidate.grammar["analyses"]
analysis["tense"], analysis["person"], analysis["number"]
# ("imperfect", "1", "pl")
related, = candidate.grammar["related_headwords"]
related["lemma"], related["relation"], related["applies_to_input"]
# ("ἀπέρχομαι", "present_used_as_future", False)
```

`grammar` contains the grammatical `lemma`, its `base_lemma`, an `analyses`
list using the fields of `ParadigmSlot`, `related_headwords`, and `evidence`
links. Both person readings of `ἀπῄειν` are retained. `ἀπῆμεν`, from the
homonym meaning “be absent,” keeps its own reading. Related headwords use
`present_used_as_future` when that Attic usage is documented, or
`shared_paradigm` for a connection without that claim. Neither relationship
changes the input's grammatical tense.

The metadata covers reviewed imperfect spellings of `εἶμι` and thirteen
compounds, pluperfects of `οἶδα`, and selected forms of `εἰμί` and its
homographs. It is `None` outside the reviewed set. These are source-reviewed
analyses, not complete paradigms or a guarantee of attestation for every
listed spelling. The `evidence` links cite LSJ, Bailly, and Wiktionary.

Several forms have independent lexical readings. Verbose mode preserves
each owner and its own analyses:

```python
candidates = Dilemma(lang="grc").lemmatize_verbose("ᾖσαν", guess=False)
{c.grammar["lemma"]: c.grammar["analyses"][0]["tense"] for c in candidates}
# {"ἀείδω": "aorist", "εἶμι": "imperfect", "οἶδα": "pluperfect"}
```

The order follows the existing supported lookup preference. Scalar and
POS-aware calls still return one lemma; they may choose different valid
owners. A POS tag alone cannot distinguish two verbs with different meanings,
and these APIs do not infer the intended sense from the surrounding passage.
`ἴσθι`, `ἔπεσαν`, `ἐπήϊεν`, and `ξύνισαν` likewise retain their separate
verbal readings. The nonverbal reading of `ἦ` stays alongside its verb
readings. An optional `semantic_tense` distinguishes the usual meaning of
`οἶδα` and `σύνοιδα` forms from their morphological tense. Dialect-specific
analyses carry a `dialect` field, such as `"doric"` for third-plural `ἦν`.

A requested dictionary convention can remap `candidate.lemma` while
`grammar["lemma"]` retains the grammatical lemma, even when several owners
map to the same citation. Citation and attestation gates still apply.
The corrections work with older downloaded data in `grc` and `all` modes.
On subsequent builds, `build_lookup_db.py` corrects unambiguous lookup
targets and stores every reviewed analysis in a separate
`grammatical_readings(form, readings)` table, with JSON in `readings`.
Ambiguous forms retain their existing flat lookup preference.

### Reading `lookup.db` directly

A database built by 1.3.20 or later describes itself in
`meta(key, value)`: `schema_version`, `built_from_version` (the `VERSION` of
the checkout that built it, which a release bumps afterwards; earlier files
call it `dilemma_version`), `lemmas`,
`lookup_rows` and `lookup_sha256`. The last is a SHA-256 of the rows in key
order, independent of the file's bytes, so it is the value to pin for a
reproducible build. An older file has no `meta` table.

From schema version 3, every row also names the source of its reading in
`source_id`, which refers to the `sources` table: `code`, `name`,
`share_alike` (1 when any component's license requires derived data to carry
the same license), `attribution`, and `components`, a JSON list of each
component's name, URL, license and use. The table is copied from the reviewed
registry `data/lookup_sources.json`, and the build stops if a reading comes
from an input the registry does not list. `meta` adds `sources_sha256`, and
`lookup_sha256` then covers each row's source code as well. Rows Dilemma adds
itself, by rule or by review, have their own codes, so they can be
audited or left out: `grc_adjective_gaps` (-ικός feminines; from 1.3.27
also second-declension -ος adjectives that no source declines and the
contracted cells of -ής adjectives),
`grc_noun_gaps` (-σις nouns and contracted s-stem neuter cells, from 1.3.25;
second-declension -ος nouns that no source declines, from 1.3.27),
`grc_degree_forms` (attested regular comparatives and superlatives of
Ancient adjectives, which read the positive, from 1.3.29),
`el_rule_paradigms` (Modern Greek present and imperfect forms) and
`el_paradigm_gaps` (reviewed Modern Greek cells).

```sql
SELECT value FROM meta WHERE key = 'lookup_sha256';

-- every form of a lemma, through idx_lookup_lemma
SELECT form, lang FROM lookup
WHERE lemma_id = (SELECT id FROM lemmas WHERE text = 'λύω');
```

```sql
-- the source and licenses behind one reading
SELECT s.code, s.share_alike, s.attribution, s.components
FROM lookup l JOIN sources s ON s.id = l.source_id
WHERE l.form = 'λύει' AND l.lang = 'all';

-- rows per source, and how many come from share-alike sources
SELECT s.code, s.share_alike, COUNT(*) FROM lookup l
JOIN sources s ON s.id = l.source_id GROUP BY s.id;
```

A merged input file is split into one source per layer where byte-pinned
records tell its layers apart:

| Source | Rows | What it holds |
|---|---|---|
| `wiktionary_grc` | 2.29M | a reading the pinned Wiktionary-only base records (`data/ag_lookup_wikt.json`), or a head's own reading given back when another lemma displaced it (docs/data.md, "Displaced Ancient heads") |
| `grc_lexicon_expansion` | 6.01M | a reading of the pinned expansion layer: a paradigm generated by Wiktionary's modules from an LSJ, Sophocles or Cunliffe headword |
| `grc_merged` | 2.35M | any other Ancient reading of the merged file: a newer Wiktionary revision, a regenerated paradigm or a recovered spelling. No pinned record says which |
| `el_rule_paradigms` | 16K | a Modern Greek present or imperfect form generated by rule under a Wiktionary verb (`data/changes/el_present_completion.json`, `el_imperfect_completion.json`) |

The layer files are pinned in `data/ag_expansion_reference.json`; the build
fetches the reference from its pinned Hub revision (or reads the path in
`DILEMMA_AG_EXPANSION_REFERENCE`) and stops if a pin does not match. The
split does not go further than the records do. Within the expansion layer
the dictionary is not recorded per row: by headword membership about 4.2M
rows belong to LSJ lemmas and 1.1M to Sophocles lemmas, but 0.8M belong to
lemmas that Wiktionary also has or that no list holds, so the row names the
layer and its components, not one dictionary. The English and Greek
Wiktionary editions are likewise one component. All four sources are
share-alike, because the expansion's forms come from Wiktionary's modules.
`src` is only `grc` or `el`, the dictionary table the row came from. NOTICE
remains the authoritative statement of the licenses.

Run the passage regression audit from a checkout with downloaded data:

```sh
python eval/audit_verb_lemmas.py --output verb-lemma-audit.json
```

It compares scalar, verbose, batch, and POS-aware calls on 297 examples
from eleven works, keeping accepted dictionary citation alternatives. POS tables
are enabled when available; model guesses are disabled. The fixture preserves
the original Diorisis tokens, annotations, locations, and input hashes
separately from the reviewed expectations. This is a regression audit,
not a held-out accuracy benchmark.

## POS-aware disambiguation

When a POS tagger (e.g. Dilemma's [POS tagger module](tagger.md#pos-tagging-and-dependency-parsing))
provides UPOS tags, `lemmatize_pos` uses POS to disambiguate between
multiple candidates from the regular lookup:

```python
d = Dilemma()
d.lemmatize_pos("αὐτοῦ", "ADV")    # "αὐτοῦ" (adverb: here/there)
d.lemmatize_pos("αὐτοῦ", "PRON")   # "αὐτός" (pronoun: genitive)
d.lemmatize_pos("λευκόν", "NOUN")  # "λευκόν" (noun: white-of-egg)
d.lemmatize_pos("λευκόν", "ADJ")   # "λευκός" (adjective: white)
```

Curated POS entries can select among regular lookup candidates or override
a single candidate when the dictionaries and corpus evidence support a
different lemma for that part of speech.
A single unaccented Greek letter tagged NOUN or ADJ (a numeral, siglum or
list label) lemmatizes to itself, even with `guess=False`, instead of a
one-letter table cell (`α` ADJ gives `α`, not `Λητογενής`; `ι` NOUN gives
`ι`, not `ζευγίτης`). With `lang="grc"` a letter the treebank audit rejects
as a target gives `None` (`α`). Other tags (`η` DET gives `ὁ`, `κ` X gives
`Κ`) and accented or breathed letters (`ἡ` NOUN gives `ὁ`) are unchanged,
as is untagged lookup (`ε` gives `ἔ` with `lang="grc"`).
An explicit verb tag also overrides a single competing reading represented
by lowercase and capitalized candidates, such as `Λάμπε` selecting `λάμπω`
instead of the independent name `Λάμπος`. Untagged name readings remain
available.

An entry found only under the form's accent-stripped key is evidence about
its letters, not about its spelling: `ορους` holds `ὀρός` (the reading of
`ὀροῦς`), not a reading of `ὄρους`. Such an entry does not respell a
reading the lookup holds for the form as written (`ὄρους` NOUN stays
`ὄρος`), does not replace an article or crasis reading (`αὐτή` NOUN stays
`αὐτός`; no POS entry respells or replaces a crasis word of its own, so
`κἂν` INTJ stays `κἄν` and `κἀπὶ` NOUN `ἐπί`), and under NOUN or PROPN does not replace exact
lookup readings that are not verbs (`ὅλων` NOUN stays `ὅλος`, `Ἄργους`
PROPN `Ἄργος`).
It still replaces an exact verb reading under a nominal tag, as Byzantine
misspellings need (`μοχθῶ` NOUN gives `μόχθος`). Under ADJ or PRON it does
not replace exact readings that are not verbs either, when an Ancient
dictionary lists every such lemma (`ταύτην` ADJ gives `οὗτος`, not the
`ταὐτός` of `ταὐτήν`; `ἀθληταί` ADJ gives `ἀθλητής`, not the `ἄθλητος` of
`ἄθληται`; `οὕ` PRON gives `ἕ`). A row whose lemma no dictionary lists is
the corpus reading of a misaccented token and still yields (`μεγά` ADJ
gives `μέγας`), and so does the row of a capitalized word when the row of
its lowercase spelling reads the entry's lemma (`Ἀντίαν` ADJ gives
`ἀντίος`). Under PRON the row must also be a reading the POS tables record
for these letters under PRON or DET. The row of another kind of word
does not stand in a pronoun's place, so a pronoun with a wrong
accent or breathing still reads as the pronoun: `ὁδὲ` PRON gives `ὅδε` (not
the `ὁδός` of its row), `ἐκάτερος` PRON `ἑκάτερος`, and with `lang="all"`
the accented clitic `μάς` PRON gives `μας` (not the month `μής`).
With `lang="el"` or `convention="triantafyllidis"` the entry
keeps its effect under ADJ and PRON, and under the remaining tags it does
with every setting (`τοῖϊν` DET gives `ὁ`, `οῦν` PART `οὖν`, `μᾶλα` ADV
`μάλα`). The verb rule for case twins above likewise needs an entry
under the form's own or monotonic spelling (`πόθῳ` VERB stays `πόθος`).
Entries under the monotonic key keep their authority, since that key keeps
the accent's place (`ἰδῶν` VERB gives `ὁράω`). Under tags other than VERB,
a POS entry does not override a lookup reading together with its
capitalized twin, so tagged results for genuine homographs such as `ἀξίαν`
(`ἄξιος`) and `ἱερὰ` (`ἱερόν`) follow the single lookup reading. The
exception is a lowercase word whose lookup row reads only a capitalized
lemma: the lowercase head that joins it as that lemma's case alternate is no
second reading, so `νῖκος` NOUN gives the treebank's `νῖκος` beside `Νίκη`
and `νίκη`. The other exception is a tag of the small closed classes
(PRON, DET, ADP, CCONJ, SCONJ, PART, INTJ): no noun or name is a pronoun or
a preposition, so an entry under the form's own spelling outranks a reading
and its capitalized twin there (`αἶ` CCONJ gives `εἰ`, not `αἶα`; `ἄνα` ADP
`ἀνά`, not `ἄναξ`; `ἐμέο` PRON `ἐγώ`; `Διά` ADP `διά`; until 1.3.26 these
kept the lookup reading). An entry under the monotonic or the
accent-stripped key leaves the lookup reading, and so does one whose lemma
the lookup reads as a form of that reading, since it names the same word
under another citation form (`πᾶσι` PRON stays `πᾶς` against a cell's
`πᾶν`, `οἷα` CCONJ `οἷος`). A form with no entry for the tag still follows
the lookup (`αἶ` INTJ gives `αἶα`; its SCONJ and PART cells are reviewed
additions in `data/pos_cell_corrections.json`).
Under PROPN a lookup reading answers as its capitalized twin, except for the
ordinal adjectives from `πρῶτος` to `δωδέκατος`, `ἔννατος` and `εἰκοστός`:
capitalized and tagged PROPN, as a heading or the first word of a sentence
often is (`Ἕβδομον`, `Δέκατον`), they keep the ordinal, not the rare name of
their spelling (#157). When the row
reads a verb, that twin is a name that only shares the verb's citation
spelling, and a PROPN entry under the form's own spelling that names a
capitalized lemma outranks it: `φάων` PROPN gives `Φάων` (not the `Φάω` of
the row's `φάω`), `μέλητον` PROPN `Μέλητος` (not `Μέλω`), `κλεῖτον` PROPN
`Κλεῖτος`, as such an entry already did against a verb row without a
capitalized twin. The row counts as a verb's when its lemma has a verb's
ending and a verb entry in the POS tables. A row that reads a noun or an
adjective keeps its twin (`ἵππων` PROPN gives `Ἵππος`, `ἀττικὴν` PROPN
`Ἀττικός`), since the form may be a case of that name. Letting the entry
decide there too was measured on the names of the Perseus, Diorisis and
GLAUx pairs and not adopted: for the names as written it moved 33 answers
to the corpus lemma and 86 away from it (Modern Greek entries such as
`Φοίνικα` PROPN `Φοίνικας` replaced `Φοῖνιξ`), for the same names
lowercased 337 and 240. Against verb rows it moves 28 to the corpus lemma
and none away. A form whose own row reads a capitalized lemma keeps it.

A capitalized word tagged other than PROPN follows a POS entry that names
one of its case twins, in `lemmatize_pos()` as in `lemmatize_batch_pos()`:
`Πῶς` ADV gives `πῶς`, `Δίκαιον` ADJ `δίκαιος`, `Λόγος` NOUN `λόγος`, and
with `lang="grc"` or `"all"` `Χριστὸς` NOUN gives `Χριστός`. Where no POS
entry names one, Ancient and Modern text differ. Ancient editions capitalize
names, so the reading of the word's own lookup row stands against that
reading's case alternate (`Εὐξένου` NOUN gives `Εὔξενος`, `Βαβυλωνίην` ADJ
`Βαβυλώνιος`). Modern Greek text capitalizes every sentence, so there the
lowercase reading is kept: with `lang="el"` or
`convention="triantafyllidis"` for every such word, polytonic or not
(`Χέρι` NOUN gives `χέρι`, `Αν` SCONJ `αν`, `Καρδίᾳ` NOUN `καρδία`), and
with the other settings for a word written without polytonic marks whose
lowercase twin is a Modern Greek citation form (`Κάποιος` DET gives
`κάποιος`). PROPN reads the capitalized twin under every setting (`Χέρι`
PROPN gives `Χέρι`). Where the POS tables hold the common word under the
form's lowercase key, an Ancient name keeps its capital under NOUN or ADJ
only through a cell for its capitalized spelling: `Πρόξενος` NOUN gives
`Πρόξενος`, `πρόξενος` NOUN `πρόξενος`. The treebank builder writes such a
NOUN cell where GLAUx attests the name well (`Θέρμον` NOUN gives `Θέρμος`,
`Εὐριπίδου` NOUN `Εὐριπίδης`; the three token tests are under "Rebuild the
corpus POS table" below), and a few more are reviewed cells (below). A name
that fails a test keeps the common noun: `Τύχη` and `Νίκη` NOUN give `τύχη`
and `νίκη` (the name has 3-15% as many tokens as the noun), and `Ἔρις` NOUN
gives `ἔρις` (the name in 27 of its 38 capitalized tokens). Such a cell is
a POS entry for the capitalized spelling, so it decides wherever the
Ancient tables are loaded: under `lang="all"` also for a name written
without polytonic marks, and with `convention="triantafyllidis"` (`Σελήνη`
NOUN gives `Σελήνη`). `lang="el"` does not load the Ancient tables and
keeps the lowercase reading.

So with `lang="el"` an Ancient name tagged NOUN or ADJ reads as its
lowercase twin (`Εὐξένου` NOUN gives `εὔξενος`, PROPN `Εὔξενος`). This is
intended: read Ancient text with `lang="all"` or `"grc"`, or tag names
PROPN. Letting the word's own row decide under `lang="el"` was measured
for 1.3.27 (#138). On the UD Greek GUD treebank it capitalized the words
that open a sentence (`Αν` SCONJ, `Ο` DET, `Να` AUX: 16 forms and 169
tokens worse, against 8 forms and 21 tokens of demonyms better). Limited to
polytonic words whose lowercase twin is no Modern Greek headword it gave
158 names of the Ancient corpora their capital back and took it from 23
common words there, and it would read 210 common polytonic words as names
at the start of a sentence (`Γῆς`, `Καρδίᾳ`, `Αἴσθησις`, `Πρᾶξις`):
Katharevousa keeps the Ancient citation forms, so no headword list tells
its words from Ancient ones.

Reviewed corrections to individual cells of the treebank, GLAUx,
Wiktionary (Ancient and Modern) and LSJ9 POS tables are kept in
`data/pos_cell_corrections.json`, with a reason and evidence for each row,
and are applied when the tables load (`μάκαρ` ADJ is `μάκαρ`, not the AGDT
typo `μάκαπ`; numerals have no multiplicative-adverb ADV cell). A row
applies only while the table still holds its target, so a rebuilt table that
fixed a cell leaves the row inert. An `add` row supplies a cell only while
the table has none for that form and tag: the Modern table lists only forms
with several Modern readings, so `ας` PART (the Modern particle) needs one
under `lang="all"`, where the Ancient `ὅς` would otherwise answer (#128).
The treebank builder drops most corpus votes that agree with the
bare lookup, and the heads restored in 1.3.26 make many more votes agree, so
reviewed cells whose loss let a lower table answer are added back (`δήτα`
ADV gives `δῆτα`, `ζώδιον` NOUN `ζῴδιον`, `ουδέν` ADJ
`οὐδείς`). Since 1.3.27 the builder itself keeps the vote of a listed head
and of a well-attested capitalized name (`πλοιάριον` NOUN, `Πρόξενος`
NOUN), so the 32 rows that added those cells are retired, and one name
cell it writes with a wrong lemma is dropped (`Κήτεος`, the genitive of the
constellation `Κῆτος`, stays `κῆτος` under NOUN, not the `Κήτευς` of GLAUx
and of the lookup row). New cells that
displaced a 1.3.25 answer are corrected or
dropped (`εισήεσαν` VERB gives `εἴσειμι`, `ήμεν` VERB `εἰμί`), and the
monotonic keys of `ἤν` get an SCONJ cell (`ην` SCONJ gives `ἐάν`; `ἣν`
SCONJ stays `ὅς`), as do `αἴ` and `αἲ` (`εἰ`). A capitalized key is matched by its exact spelling
only, so a name row covers the listed spellings (`Θεσπρωτοί` and
`Θεσπρωτοὶ`).
A single candidate that differs from the untagged answer only in case does
not replace it when its case disagrees with the form and tag (`γ` VERB stays
`γ`, not `Γ`).
Some corpus texts write an initial rho without its breathing, so the Ancient
corpus POS tables hold targets such as `ρῆσις` and `ρέω` under `ρήσεις`. For
Ancient input such a target is skipped and the lookup candidates decide
(`ῥήσεις` NOUN gives `ῥῆσις`, `ῥυήσονται` VERB `ῥέω`); Modern Greek entries
with a bare rho (`ρε`) are unaffected.

Batch POS calls apply the same overrides when all candidates are case or
accent variants of the input. Agreement with a self-map still compares the
available citation spellings. If no POS entry matches, case twins retain
the scalar API's candidate order and capitalization rule, so a capitalized
word gets the same lemma from both calls under every tag; a single accent
variant retains its scalar citation spelling. This fallback checks only
structured readings, so unresolved words keep their batched model inference.

With `convention="triantafyllidis"` or `lang="el"`, POS tags also fix MG
self-map issues for adjective and verb inflections. MG lookup tables
sometimes return self-maps for inflected forms (e.g. `ανθρώπινα` maps to
itself instead of `ανθρώπινος`). When POS is ADJ, the masculine nominative
citation form (-ος, -ής, -ύς) is preferred. When POS is VERB, the
infinitive/1sg form (-ω, -ώ, -μαι) is preferred. Adverbs and nouns keep
their MG self-maps unchanged.

The POS lookup tables (~2.05M AG-only forms, ~2.10M combined) are built
from six sources in priority order: AGDT originals and licensed corpus votes, LSJ9
indeclinables (2.2K adverbs, prepositions, conjunctions, particles,
interjections with unambiguous POS), GLAUx corpus (8.7K entries), MG
Wiktionary, AG Wiktionary, LSJ9 grammar. Monotonic input reads the combined
table. For polytonic input (breathing marks, circumflex), the AG-only POS
entries are read first.

Polytonic spelling does not make a word Ancient: vernacular Byzantine and
pre-1982 Modern Greek are written the same way. A Modern Greek entry is
therefore still used for polytonic input, but only when the Ancient side
offers nothing of the requested kind:

- nothing Ancient reads the form, neither the lookup nor the article,
  elision and crasis resolvers;
- the Ancient reading only echoes the input, which carries no accent and is
  no Ancient headword (the misaccented `ἀλλην` PRON gives `άλλος`);
- the Ancient POS tables record the reading for the form only under a
  conflicting part of speech, and either the requested tag is a closed class
  (PRON, DET, ADP, CCONJ, SCONJ, PART, INTJ: `νὰ` CCONJ gives `να`, not `νή`)
  or the Ancient side does not know the accented spelling (`κυροῦ` NOUN gives
  `κυρός`, not the verb `κυρόω`);
- the Ancient reading is a capitalized name that the Ancient POS tables do
  not record for the form, while the word and the Modern Greek lemma are
  lowercase and the requested tag is neither NOUN nor PROPN (`κακὸ` ADJ gives
  `κακός`, not the name `Κακό`; `πιὰ` ADV gives `πια`);
- the Ancient side records nothing (no POS-table entry for the reading or the
  spelling, and the form is no headword), and either the reading was found
  only by discarding the form's accents while the Modern Greek entry is
  recorded for them (`ὧρες` NOUN gives `ώρα`), or the lookup holds the
  spelling itself but its reading has a verb ending (-ω, -μι, -μαι) and the
  requested tag is a closed class (`σεῖς` PRON gives `εσείς`, not `σέω`).

The Ancient side knows a spelling when the form is itself a headword (its
reading has the same letters and is listed in LSJ or in the merged
`grc_lexical_heads.json` inventory), or when the Ancient POS tables have an
entry under the form's own accents. A Modern Greek entry is recorded for a
form's accents when it is keyed by the form's monotonic spelling. A
monosyllable has no accent there, so the bare key counts for a monosyllable:
a word with one syllable nucleus, or with two adjacent nuclei of which the
first is an unaccented ι, υ, ει or οι that does not open the word, which is
synizesis (`νὰ`, `μιὰ`, `ποιὸς`; `στοὺς` DET gives `ο`). A diphthong needs an
unaccented first vowel and no diaeresis on the second, so hiatus does not
count: `προϊόν`, `πρωΐας` and `Κάιν` are not monosyllables (`προῖὸν` NOUN gives
`πρόειμι`).
The second accent that a following enclitic adds is not part of the
spelling: `Πᾶνά` is judged as `Πᾶνα`. Parts of speech are compatible
when they are equal or share one of the groups NOUN/PROPN/ADJ,
ADJ/PRON/DET/NUM, ADJ/ADV, ADV/PART, CCONJ/SCONJ and VERB/AUX, which cover the
tags one Ancient lemma carries across tagsets.
The Modern Greek entries carry no SCONJ tag, so an SCONJ request reads the
Modern CCONJ entry when the Ancient POS tables record no CCONJ entry for the
form (`νὰ` SCONJ gives `να`, not `νή`; `σὰν` SCONJ gives `σαν`). Ancient
conjunctions keep their Ancient entries (`ἐπειδὴ` SCONJ gives `ἐπειδή`).

In every other case the lookup candidates decide, as they do for all polytonic
input in 1.3.23: the same word in monotonic spelling gives the Ancient
headword (`ἄλλην` PRON gives `ἄλλος`), a compatible part of speech keeps the
Ancient reading (`Ἑλλήνων` PROPN gives `Ἕλλην`), an open-class tag does not
displace a spelling the Ancient side knows (`ὄντων` ADJ gives `εἰμί`), an
accented word that maps to itself keeps its lemma (`Σολομὼν` PROPN gives
`Σολομών`), and an Ancient form written without its accent is not read
through an accent-stripped Modern Greek entry (`ἐφη` VERB gives `φημί`).
Once an Ancient reading exists, a lowercase word does not take a capitalized
Modern Greek name, and a capitalized form tagged PROPN whose Ancient reading
is a lowercase word keeps that reading rather than a Modern Greek name
(`Ὀρᾷς` PROPN gives `ὁράω`, not `Όρας`; `Γένῃ` PROPN gives `γίγνομαι`, not
`Γένη` as in 1.3.24). When a Modern Greek entry stands against an Ancient
reading that is a capitalized name, and the name's lowercase spelling is an
Ancient headword with the Modern lemma's letters, that headword is returned
(`εὐήνεμός` ADJ gives `εὐήνεμος`, `ἐκδηλος` ADJ gives `ἔκδηλος`). The rule weighs the same Ancient evidence under every
`convention` (when nothing in the Ancient lookup reads the form, it follows
the configured resolvers), and the lemma is then mapped as usual (`νὰ` CCONJ
gives `νά` with `convention="triantafyllidis"`, as with `lang="el"`). Under
that convention the Modern and Ancient lookups read the same row, so a Modern
Greek entry the rule lets stand often meets one lemma from both sides; that
counts as one competing reading, and the entry is returned as under the
default convention (`σεῖς` PRON gives `εσείς`, `κυροῦ` NOUN gives `κυρός`;
1.3.24 gave `σέω` and `κυρώ`).

The vernacular contractions of σε with the article (`στο`, `στον`,
`στη(ν)`, `στα`, `στου`, `στης`, `στων`, `στους`, `στις`) give `ο` under DET
and `σε` under ADP with `lang="all"` or `lang="el"`, under every convention,
in monotonic spelling and in polytonic (`στὸ`, `στὴν`, `στοῦ`: accents only,
no breathing, iota subscript or diaeresis). Under other tags their other
readings stand (`στὸν` ADJ gives `ἀστός`, `στὴν` VERB gives `ἵστημι`), and
`lang="grc"` reads Ancient Greek only. Without a tag, `lemmatize()` and
`lemmatize_batch()` give them `σε` with `lang="all"` and `lang="el"` when
they carry an acute, a grave or no accent (`στον`, `στὴν`, `στου`); a
circumflex form (`στοῦ`) keeps its lookup row. The combined table used to
read them with Ancient word fragments or unaccented cells (`στην` gave
`ἵστημι`, `στου` `ἕκαστος`). Until 1.3.26 the monotonic
spellings followed the Modern Greek POS table, which has an article entry
for seven of the ten: `στο` DET gave `σε`, `στον` DET `στον` and `στην` DET
`ἵστημι` with `lang="all"`.

The rule reads the recorded evidence, not the surrounding text, so it has
known gaps in both directions:

- A vernacular form whose spelling is also a plausible Ancient one keeps the
  Ancient reading (`σᾶς` PRON gives `σός`, `Νὰ` CCONJ gives `ἵνα`, `κρασὶ`
  NOUN gives `κάρη`).
- An Ancient form tagged with a part of speech it never has can take a Modern
  Greek headword. So can a form under its own part of speech when the lookup
  lacks its spelling, through an accent slip or a gap in the lookup, and
  Modern Greek records a word with that accent (`συνῃρημένῃ` VERB gives
  `συναιρώ`). The rule cannot tell a correctly
  spelled form the lookup lacks from a misspelling; such forms need lookup
  rows, not a rule (treating an iota subscript as Ancient evidence was
  measured mixed: `συνῃρημένῃ` was fixed, `ἐνιαίᾳ` and `λαλᾷ` broke). One
  slip is read: a smooth breathing written for a rough one. When the
  Ancient lookup lacks the form as written and holds it with a rough
  breathing under the same reading, the Ancient side knows the spelling,
  and the form answers as its correct spelling does (`ἄπαν` NOUN gives
  `ἅπας`, like `ἅπαν`; `ἤμισυ` NOUN gives `ἥμισυς`; until 1.3.26 `ἄπαν`
  NOUN gave the Modern Greek noun `άπαν`). A rough breathing is written on
  purpose and is not read as a slip (`ὧρες` NOUN gives `ώρα`, not the
  `ὄρνυμι` of `ὦρες`). With `lang="el"` `ἄπαν` NOUN gives `άπαν`, as `ἅπαν`
  NOUN does.
- Rows of Modern Greek origin that the SQLite lookup stores for both
  languages count as the Ancient lookup knowing a spelling, so such a
  vernacular form keeps the lookup's answer (`ἄντρες` NOUN gives `ἄνδρας`,
  `γριὰ` NOUN gives `γριά`). Counting only rows of Ancient origin changed
  24 attested pairs with mixed results (`ἀγέρας` NOUN would give `αέρας`, but
  `γριὰ` NOUN `γέρος` and `θηλυκὸ` PRON `κανείς`), so it is not done.

Pass `lang="grc"` for text known to be Ancient and `lang="el"` for text known
to be Modern.

Rebuild the corpus POS table after a source refresh with
`python build/build_treebank_pos_lookup.py --kaikki PATH_TO_KAIKKI`.
Corpus lemma targets must occur in the merged `grc_lexical_heads.json`
inventory; membership in the generated flat lookup alone is insufficient.
The builder requires that inventory before writing outputs and records
rejected targets, source fingerprints and all tied owner votes in
`data/treebank_pos_lookup.audit.json`. Use `--audit-output PATH` to choose
another audit destination. A tied owner does not enter the scalar POS table,
and rejected source claims still protect against conflicting projections.
Explicit Ancient Greek POS calls also reject those documented unsupported
targets if an older POS table or the ordinary lookup offers them as a fallback.
This applies equally to scalar and batch calls; it does not change untyped
`lemmatize()` or Modern Greek behavior. When the rejection leaves a word with
no answer at all, and the rejected untagged answer is the one headword of
an edited dictionary (LSJ, the DGE, Cunliffe, the LBG) written with other
marks (breathing, accent, diaeresis or iota subscript), that headword stands:
`ἴσταται` VERB, whose untagged answer is the rejected `ἴστημι`, gives
`ἵστημι` instead of nothing, and `Θράκῃ` PROPN gives `Θρᾴκη` (#157). A
rejected answer that spells no such headword, or two, stays vetoed, as most
of them are artefacts of corpus rows (`ἔχόντων` untagged gives `ἔχοω`, and
VERB nothing). So does one that spells a headword with no row of its own
(`ὀδόντ` untagged gives `ὁδοντ`), or whose own rows read another word, a
form the dictionary heads as a cross-reference (`ἱστήκει` untagged gives
`ἵτω`, which spells `ἴτω`, a form of `εἶμι`; VERB gives nothing), and one
accented on other letters than the headword, which is another word
(`ταύτῃσιν` untagged gives `ταῦτος`, not `ταὐτός`).
The rejection audit must match the
exact `grc_lexical_heads.json` bytes. Missing or mismatched evidence raises a
data-mismatch error rather than trusting an unbound rejection list. Refresh
both files with `python -m dilemma download --no-tagger` (use `--dir PATH`
for a custom data directory), or rebuild the corpus POS table against the
current merged lexical-head inventory. Validation is cached for each model.
When a POS entry supplies a distinct supported citation spelling for an
inflection, it takes precedence over an accent-stripped lookup collision.
An exact independent lookup entry keeps its own spelling, such as `οὖ`
beside the differently accented adverb `οὐ`. A self-map that differs from a
NOUN or PROPN target only by an added iota subscript is that noun's dative:
`σιγῇ` and `βίᾳ` under NOUN give `σιγή` and `βία`, while under ADV or without
a tag they keep the adverb row.
The audit also retains every source-supported capitalized name and ethnic
adjective owner before the runtime table's ambiguity filter. The dictionary
export combines those owners with exact cased corpus counts and lexical-head
evidence, preserving attested names hidden by a flat lowercase owner.
Capitalization checks recognize both Unicode uppercase and titlecase letters,
including Greek capitals with a written iota such as `ᾍ` in `ᾍδης`, without
changing their spelling or treating lowercase iota-subscript letters as capitals.
A corpus vote that agrees with the bare lookup can still be needed when a
lower-priority POS table, a projected spelling, or a capitalized scalar query
would select another lemma. A case variant already corrected by the effective
POS lookup does not authorize a redundant recovery.
These additional entries require at least two weighted corpus votes, a unique
highest-weight corpus owner, and an independent definition of the exact lemma
and part of speech in the English
or Greek Ancient Greek extracts. Tied corpus owners remain in the source
evidence and cannot authorize an additional scalar override.
A vote is also kept, without a Wiktionary definition, for a lexical head
itself (#141): the form is lower-case and, with a final grave read as an
acute, is the lemma; the lemma is a noun, adjective, adverb or verb head
that `grc_lexical_heads.json` lists from an edited lexicon (not only from
Wiktionary, the Perseus headword list, which also holds inflected
fragments, or the personal-name list); the lookup reads the form as that
head without a tag under `lang="grc"` and `lang="all"`; and a lower table
answers the form itself with another word (`ψηφίς` NOUN gave `ψῆφος`,
`ταμεῖον` NOUN `ταμιεῖον`). A capitalized twin of the head in a lower table
is no such conflict, and neither is a differently cased query. The audit
lists these votes under `listed_head_votes` (about 120 on the 1.3.26 lookup).
A capitalized name keeps its agreeing NOUN vote under its exact spelling
(#138) when GLAUx has at least 10 tokens of the capitalized spelling, reads
at least nine tenths of them as that name, and has at least a quarter as
many name tokens as tokens of the lower-case spelling read as a common noun
or adjective (so that capitals at the start of a sentence cannot pass for
the name; an adjective counts because a NOUN tag also covers its
substantive use, so `Φίλων` NOUN stays `φίλος` beside 2,036 tokens of
`φίλων`). The grave and the acute spelling of a word are counted together
and each gets its own cell, because a capitalized key is matched by its
exact spelling only (`Αἰακὸς` and `Αἰακός`). The lookup must read the
spelling as the name without a tag under both settings, and the tables
must otherwise answer it with something else (`Θέρμον` NOUN gave
`θέρμος`). A single capital letter, a numeral or the label of a figure,
gets none. Such a cell is not projected to lower-case or monotonic keys.
The audit lists each with its three counts under `capital_name_cells`
(about 530 on the 1.3.26 lookup).
Without `--kaikki`, only these two kinds of vote are recovered. Lowercase and
monotonic aliases retain each unambiguous part of speech, and withhold a part
of speech with competing owners. Newly recovered entries also account for
conflicting corpus claims that did not qualify for recovery. Exact spellings
remain available. An exact entry overrides a projected reading only for its
own part of speech; an exact noun does not suppress a projected adjective
with independent adjective evidence. Adding another POS beside an
exact spelling requires independent lexical evidence for that POS, so inherited
corpus-tag errors do not introduce unsupported targets. Fresh Wiktionary definitions
qualify; `--lsj9-headwords PATH` also admits explicit LSJ noun/adjective grammar
when the file matches the fingerprint and head membership in the merged lexical
evidence. Without either source, the existing exact POS scope is retained.

The builder also keeps one agreeing vote for each verb that no POS table
would otherwise name as a verb (`verb_witness_cells` in the audit, about
15,500). The runtime takes its known verb lemmas from the VERB and AUX cells,
and its verb-only fallbacks, such as an oblique participle read through its
nominative, accept a lookup reading only for such a lemma; without the cell a
verb stopped being known when the lookup row that disagreed with its votes
was corrected (`προσκαθημένας` lost `προσκάθημαι`). A kept cell repeats the
bare lookup's reading letter for letter, so it changes no tagged answer.

Explicit `DET` tags retain the established article lemma (`ὁ` or `ο`) when
an auxiliary POS table instead returns a noncanonical form. This uses the
same article inventory and accent-sensitive normalization as the optional
article resolver and applies before candidate selection in both scalar and
batch calls; untagged words, pronouns, and other POS tags are unchanged.

## Spelling correction

For unknown or misspelled words, `suggest_spelling` returns candidate
corrections from the lookup table ranked by edit distance:

```python
d = Dilemma()
d.suggest_spelling("θεός")       # [("θεός", 0), ...]  (exact match)
d.suggest_spelling("θεος")       # [("θεος", 0), ("θεός", 0), ...]  (diacritic error = free)
d.suggest_spelling("θδός")       # [("θεός", 1), ...]  (letter-level ED1)
```

The approach works in two layers. First, diacritics are stripped from both
the input and the dictionary, collapsing the 14.5M-entry lookup into 6.97M
unique base forms. ED0/ED1/ED2 matches are found on these stripped forms,
then expanded back to their original polytonic variants and ranked by true
Levenshtein distance. This means accent and breathing errors (wrong accent,
missing breathing mark) are corrected for free, while letter-level errors
(θ/δ, ρ/ν) use standard edit distance. The spell index is built lazily on
first call.

By default, suggestions include all forms in the lookup table (inflected
forms and lemmata from all sources). Two filtering options reduce false
positives when resolving to a specific dictionary:

```python
# Only return known LSJ headwords (strictest - ~119K entries)
d.suggest_spelling("ἀγωνιστήριον", max_distance=1, headwords_only="lsj")

# Only return lemmata/citation forms (less strict - ~700K entries)
d.suggest_spelling("ἀγωνιστήριον", max_distance=1, lemmata_only=True)
```

You can also check headword membership directly:

```python
d.is_headword("θεός")              # True  (LSJ headword)
d.is_headword("θεοί")              # False (inflected form, not a headword)
d.is_headword("θεός", "cunliffe")  # check against Cunliffe headwords
```

## Paradigm generation

`dilemma.paradigm` resolves Ancient Greek inflection cells by source
precedence (jtauber > Morpheus > dilemma_corpus > template), with a
small template fallback for the simplest regular cases. Useful when
a build pipeline needs full inflection paradigms for every lemma but
the kaikki / corpus extracts only carry the cells that happened to
be attested.

```python
from dilemma.paradigm import generate, generate_paradigm, ParadigmSlot

slot = ParadigmSlot.verb_finite(
    voice="active", tense="aorist", mood="indicative",
    person="1", number="sg",
)
generate("γράφω", slot)
# ParadigmForm(form="ἔγραψα", source="jtauber")

generate_paradigm("γράφω", "verb")
# {"active_aorist_indicative_1sg": ParadigmForm(...), ...}
```

Each form is wrapped in `ParadigmForm(form, source)` so callers can
decide whether to trust a cell. Corpus and paradigm-table sources are
safe to ship as-is; template fallbacks are best-effort. Inflection
keys match the canonical shapes:

| Shape | Example |
|-------|---------|
| Verb finite | `active_aorist_indicative_1sg` |
| Verb infinitive | `active_aorist_infinitive` |
| Verb participle | `active_aorist_participle_nom_m_sg` |
| Noun | `genitive_pl` |
| Adjective | `nominative_m_sg` |

The orchestrator reads paradigm JSONs from `$DILEMMA_PARADIGM_DATA`
(set this to a directory containing `jtauber_ag_paradigms.json`,
`ag_verb_paradigms.json`, `ag_noun_paradigms.json`,
`dilemma_ag_verb_paradigms.json`, and/or
`dilemma_ag_noun_paradigms.json`). Missing files yield empty per-source
dicts; the orchestrator falls through to whichever sources are
available and finally to the template fallback.

Templates handle thematic -ω verbs (present-system active only),
vowel-stem 1st / 2nd-declension nouns, and three-termination -ος /
-η / -ον adjectives. Anything that needs accent re-placement or stem
allomorphy (contract -άω / -έω / -όω, athematic μι-verbs, suppletive
verbs, 3rd-decl consonant stems) returns None so callers can leave
the cell empty rather than ship a bogus form. Pass `allow_template=False`
to skip the template path entirely and only return cells with explicit
source attribution.

A CLI entry point fills missing inflection cells across a build's
canonical hash, mapping `{filepath: entry}`:

```sh
python -m dilemma paradigm fill --in pending.json --out filled.json [--with-templates]
```

Each filled cell is recorded in a sidecar `inflections_source.<dialect>.<key>`
field on the entry so downstream consumers can render generator-filled
cells distinctly from corpus-attested ones.

## Verb subject evidence

Inflection tells you a verb's person, number, and voice. It does not tell you
whether a passive subject is a person or a thing. `verb_subjects()` returns
explicit dictionary labels for documented senses, with their source links,
sense identifiers, and input hashes:

```python
from dilemma import verb_subjects

personal = verb_subjects("αὐλέω", sense_id="en-αὐλέω-grc-verb-2ux0~vtJ")
personal["subject_type"]  # "person": the passive sense of being played to

ambiguous = verb_subjects("ἀπαιτέω")
ambiguous["subject_type"]  # "either": separate person and thing senses
[(r["sense_id"], r["subject_type"]) for r in ambiguous["readings"]]

impersonal = verb_subjects("φαίνω", sense_id="en-φαίνω-grc-verb-d~efoY9B")
impersonal["subject_type"]   # None: no referential subject in this construction
impersonal["constructions"] # ["impersonal"]

verb_subjects("γράφω")["subject_type"]  # None: no explicit subject-type label
```

The `subject_type` values are `person`, `thing`, `either`, and `None` for
unknown. An impersonal construction is recorded separately; an English dummy
“it” does not refer to a thing. Each reading has its own `construction`,
`voice`, `sense_id`, `conditions`, source labels, and provenance. `either`
can summarize different senses or conflicting editions. Every reading is
retained, without voting away disagreement. Use `sense_id=` to select one
source's sense when a consumer has already identified it.

`construction` is `personal`, `impersonal`, or `None` when the source does
not establish either. `constructions` lists only the supported alternatives.

An unclassified passive sense remains in `readings` with a `None` type and
sets `has_unknown_readings=True`. The overall `subject_type` then stays
unknown unless both person and thing are already documented, in which case
it is `either`. `subject_types` lists the alternatives with explicit support.
A single personal sense therefore cannot turn the whole verb into a
person-only restriction.

The default is `lang="grc", voice="passive"`. `lang="el"` selects Modern
Greek evidence. Labels without an explicit voice require
`voice="unspecified"`; they never silently apply to a passive. The current
extraction is deliberately narrow: ordinary English glosses, grammatical
gender, an active verb's object, and the label “personal” do not establish
human subject semantics. `coverage="documented_senses"` means a reading is
documented, not that all other uses are excluded or that its frequency is
known. Choose a pronoun from sentence context, not from this summary alone.

Download `verb_subjects.json` with the normal data download. Missing data or
unsupported senses return `None`. Set `DILEMMA_DATA_DIR` or pass `data_dir=`
to use a pinned table. To attach evidence to generated forms, pass
`with_subjects=True` to `generate()` or `generate_paradigm()` and read the
returned `ParadigmForm.subject_evidence`. Tense restrictions and finite
third-person singular impersonal usage are checked against the requested
cell. The spelling, form source, and default generation behavior are unchanged.

Exports keep their existing fields and add `subject_evidence.<voice>` only
where evidence exists:

```bash
python -m dilemma paradigm fill --in pending.json --out filled.json --with-subjects
python build/build_grc_verb_paradigms.py --with-subjects --out paradigms.json
```

`fill_canonical_dict(..., with_subjects=True)` also annotates verb entries
that need no new inflection cells. Existing caller-owned evidence is preserved.
These options use a small JSON table and require neither neural models nor
form-attestation databases.

Rebuild the table from both English and Greek Wiktionary editions:

```bash
python build/build_verb_subjects.py --kaikki kaikki
# Bounded source check, leaving the full table alone:
python build/build_verb_subjects.py --kaikki kaikki --lang grc \
  --only αὐλέω,ἀπαιτέω,φαίνω,γράφω --out subject-check.json
```

The builder requires both editions for each selected language and writes
deterministic output. It retains sense and voice scope through nested
definitions, so a parent's active-object label does not become the child's
passive-subject label. Publish a rebuilt table using the manifest procedure
in the [development guide](development.md); no lookup rebuild or retraining
is needed.

## Elision expansion

Ancient Greek texts frequently elide final vowels before a following
vowel, marking the elision with an apostrophe (U+0313 in polytonic
encoding, U+1FBD/U+02B9/U+02BC/U+1FBF/U+2019/ASCII `'`/U+0060 in other
encodings). All of these resolve identically: the lemma never depends on
which apostrophe codepoint the source text used.

Some editions and their OCR print the apostrophe as a spacing acute
(U+00B4, or the Greek oxia U+1FFD), chiefly `δι´` and `Δι´` in the
Patrologia Graeca, and less often as the Greek tonos (U+0384) or a prime
(U+2032): `δι΄`, `παρ΄`. A final acute, tonos or prime after an elided Greek
word is read as the elision mark, in every entry point and in the
`attested_only` gate: `δι´` and `δι΄` give `διά` (ADP) and `ἀλλ´` gives
`ἀλλά` (#157). The POS tables key an elided form under ’ or under ᾽, and a
cell under either mark counts as the form's own (`εἶθ´` ADV gives `εἶτα`).
An elided word with a breathing or an accent ends in a consonant, so after
a final vowel or `ς` in such a word the mark is a stray and is dropped
(`ἀλλὰ´` is `ἀλλὰ`, `ἵνα´` `ἵνα`). A word with neither is read as elided
only when it is one of the elided words written so (`δι`, `παρ`, `μετ`,
`μεθ`, `κατ`, `καθ`, `μηδ`, `ποτ`, `ποθ`, `αλλ`); other letters with the
mark are a numeral and keep their spelling: `ιβ´`, `ιστ΄`, `κα΄` and the
numerals that tables print in any order of their letters (`δε´`, `βφ΄`).
One letter keeps its spelling too (`ε´`, `β´`, `δ΄`, `Ὄ΄`), except `δ` or
`τ` with the acute, which are read as elided (`δέ` and `τε` are far commoner
than 4 and 300). Tagged NUM, these and the numerals the OCR gave a breathing
or an accent (`ἰδ´`, `ῖη΄`, and `ἐο´`, 75, in either order of its letters)
stay the numeral: the token, or `None` with `guess=False`.

**Exact elided entries first:** the lookup table stores corpus-derived
lemmas for elided forms under one canonical key (U+1FBD), and these win
before any expansion heuristic: `ὅτ᾽` -> `ὅτε` (not the more frequent
homograph ὅτι, which never elides in Homer), `μ᾽` -> `ἐγώ`, `σ᾽` -> `σύ`,
`κ᾽` -> `ἄν`, `θ᾽` -> `τε`, `ποτ᾽` -> `ποτέ`, `αὖτ᾽` -> `αὖτε`. One
residual static-lookup limit: a few Homeric `ὅθ᾽` tokens are the locative
ὅθι rather than temporal ὅτε, which only syntactic context can settle.

Verbose and POS-aware calls prioritize an exact entry over reconstructed
expansions when its original lemma is supported by the merged lexical
inventory for the requested language. This checks the original citation
before convention remapping, including proper names. Unsupported exact
targets retain their former ordering, and every alternative remains
available. A matching POS reading can still select another candidate.

Forms without an exact entry fall through to the expander, which strips
the elision mark and tries each Greek vowel against the lookup table:

| Elided | Expanded | Lemma |
|--------|----------|-------|
| `ἀλλ̓` | `ἀλλά` | `ἀλλά` |
| `δ̓` | `δέ` | `δέ` |
| `τ̓` | `τε` | `τε` |
| `ἐπ̓` | `ἐπί` | `ἐπί` |
| `ἔφατ̓` | `ἔφατο` | `φημί` |
| `κατ̓` | `κατά` | `κατά` |
| `καθ᾿` | `κατά` | `κατά` |
| `ἀφ᾿` | `ἀπό` | `ἀπό` |
| `βάλλ̓` | `βάλλε` | `βάλλω` |

**Consonant de-assimilation:** Before rough breathing, Greek assimilates
voiceless stops to aspirates (τ->θ, π->φ, κ->χ). The elision expander
reverses this: `καθ᾿` tries both `καθ-` and `κατ-`, `ἀφ᾿` tries both
`ἀφ-` and `ἀπ-`, recovering prepositions like κατά and ἀπό.

**Frequency ranking:** When multiple expansions match the lookup table,
candidates are ranked by lemma-keyed corpus attestation (see
`attestation()` below), so common prepositions like κατά always beat
obscure verbs like κάθω. Function words are further prioritized when the
stem matches a known elision pattern, and proper nouns are deprioritized.

Polytonic input automatically restricts expansion to the AG lookup
table, avoiding false matches from MG monotonic forms.

## Corpus attestation

`Dilemma.attestation(lemma)` returns a per-lemma diachronic profile built from
the GLAUx and Diorisis corpora plus the OGA and Pedalion corpora consumed via the
[Open Greek Corpus](https://github.com/open-greek/open-greek-corpus)
standardized annotation export (34M deduped tokens, 304K lemmas): how often,
when, where, and in what genre a lemma is attested. It is keyed by the corpora's
own NFC polytonic lemma annotation and returns `None` for an unattested lemma.

```python
d.attestation("ἀείδω")
# {
#   "total": 1942,                                          # deduped frequency
#   "source_counts": {"glaux": 1869, "diorisis": 1240},    # independent, NOT summed
#   "by_genre":   {"philosophy": 367, "poetry": 441, "history": 263, ...},
#   "by_century": {"-8": 49, "-7": 20, "-6": 40, ...},      # signed; -8 = 8th century BCE
#   "by_dialect": {"Aeolic": 2, "Attic": 249, "Attic/Koine": 662, ...},  # GLAUx only
#   "dominant_pos": "verb",
# }
```

The artifact is `data/lemma_attestation.json`, built by the standalone
`build/build_lemma_attestation.py` pass. The three sources annotate many of
the same texts, so the frequency (`total` and the `by_*` breakdowns) is
deduplicated at the work level by TLG id (each work counted once, with
priority GLAUx > Diorisis > OGA > Pedalion; GLAUx preferred for its dialect and
richer metadata) - a union, not a sum. OGA is all-automatic annotation (a form of
model output), so it is the lowest-priority source; its ~17M tokens cover
795 works - the Suda, the Iliad scholia, Eusebius, patristic homilies -
that no hand-checked treebank annotates, and works the Gorman treebanks
annotate are excluded from it entirely (Gorman is the held-out gold).
Pedalion (manual-gold AGDT trees, PROIEL already dropped by cog) adds ~39K
deduped tokens from works no other source covers (Sextus Empiricus, Menander,
papyri, poetic fragments); its Gorman-provenance rows are skipped and its
constructed example-sentence collections feed only lookup/POS, not attestation.
`source_counts` separately keeps each lemmatizer's full independent count
(overlapping, never summed): agreement is a confidence signal, and a lemma seen
only in a non-preferred source's reading of a shared work has `total` 0 but a
non-empty `source_counts`. It is distinct from the form-keyed, genre-only
`corpus_freq.json`: this one is lemma-keyed and adds the century and dialect
axes. Because the corpora are not
sense-disambiguated there is one profile per lemma string, so `dominant_pos`
disambiguates a noun-vs-verb homograph but not same-POS senses. The file's
`_meta` block documents the full schema, the signed-century scheme, and the
caveats.

## Attested forms and example passages

The lemma profile above has a surface-FORM sibling: which exact inflected forms
actually occur in the corpus, with their own usage distribution and the passages
that attest them. `Dilemma.form_attestation(form)` returns it, or `None` if the
form is unattested:

```python
rec = d.form_attestation("μῆνιν")
# {
#   "total_count": 349, "n_works": 128,
#   "source_counts": {"diorisis": 104, "first1k": 219, "glaux": 128, "pg": 28, "pta": 4},
#   "by_century": {-8: 14, -6: 5, -5: 12, ...},     # usage-by-year axis
#   "by_genre":   {"poetry": 40, "history": 34, "philosophy": 13, ...},
#   "by_century_genre": {-8: {"poetry": 14}, ...},  # joint, for a usage heatmap
#   "dominant_pos": "other",   # untagged raw-text sources (first1k/pta/pg) -> "other"
#   "citations": [                                 # example passages (work + locus)
#     {"author": "Homerus", "title": "Ilias", "source": "glaux",
#      "century": -8, "locus": "1.1", "locus_scheme": "line", "count": 1}, ...]
# }
```

Both directions of the lemmatizer/generator take an `attested_only` flag (off by
default, so nothing changes unless you ask for it):

```python
# Input: only lemmatize forms that actually occur in the corpus (exact NFC,
# elision resolved); an unattested form returns None instead of a guess.
d.lemmatize("μῆνιν", attested_only=True)          # "μῆνις"
d.lemmatize("υπολογιστές", attested_only=True)    # None (modern, unattested)
d.lemmatize_batch(words, attested_only=True)      # None at unattested positions
# attach the citations to each candidate:
d.lemmatize_verbose("μῆνιν", with_attestation=True)

# Output: only generate paradigm cells whose form is attested (grave/case
# folded, since generated forms are citation-style), with optional citations.
from dilemma.paradigm import generate, generate_paradigm, ParadigmSlot
generate_paradigm("λύω", "verb", attested_only=True, with_attestation=True)
```

The data lives in two SQLite artifacts built by the standalone
`build/build_form_attestation.py` pass. It reads the lemmatized GLAUx + Diorisis
treebanks plus the raw-text First1KGreek, PTA, Patrologia Graeca and
byzantine-vernacular corpora (for late-antique, patristic and Byzantine
coverage), deduping each work once by source priority (so `total_count` is a
deduped union while `citations` keep every source's passages). The Patrologia
Graeca and byzantine-vernacular texts are read from the
[Open Greek Corpus](https://github.com/open-greek/open-greek-corpus).

The Patrologia Graeca comes in three tiers of evidence, best first, and a
Migne volume is counted once under the best tier that covers it:

1. The CC-BY [calfa-co](https://github.com/calfa-co/Patrologia-Graeca) text
   as the corpus serves it, with whole-token OCR corrections applied and each
   volume carved into its works. 22 volumes, loci `PG<volume>.<page>`.
2. The corpus's Qwen3.6-27B re-OCR of the public-domain Migne scans, which
   replaced a retired first-generation OCR pass that misread whole sorts
   (`ϖ` as `σ`). 48 further volumes, loci `pg<volume>_<page>.<line>` -
   Eusebius, Athanasius, Basil, both Gregories, Chrysostom, Cyril of
   Alexandria, Theodoret, John of Damascus.
3. The raw first-generation calfa-co dump, read from
   `<corpus>/sources/cgpg/PG*/PG*_text.txt`. It is the only text for 11
   volumes nothing else covers, and for the 22 carved volumes it is read as
   secondary evidence: it credits `source_counts` and citations for the part
   of a volume the carve plan leaves out, without touching the deduplicated
   totals the better text decides.

The raw-text sources (especially the OCR'd Patrologia Graeca) are noisier than
the treebanks, so a form attested only there is lower-confidence;
`source_counts` tells you which corpora attest each form. Both artifacts are opt-in downloads, kept out of the base
`dilemma download`:

```bash
python -m dilemma download --with-attestation   # form_profile.db: gate + distribution
python -m dilemma download --with-citations      # + form_citations.db: example loci
```

`--with-attestation` is enough for the gate and the usage distribution that
powers the usage-by-year graph and heatmap; `--with-citations` adds the example
loci (and implies the profile). Without them, `attested_only` and
`form_attestation` raise a clear "download it" error.

Example loci require matching schema versions, content hashes and source hashes in the two
databases. If the citation file belongs to another build or lacks this
metadata, `form_attestation` still returns the usage profile, with an empty
`citations` list and a `citations_note` asking you to download both files
together. `max_citations=0` reads only the profile.

## Repairing corrupt lemma annotations

Lemma annotations in treebanks and OCR-derived data break in learnable ways:
OCR letter confusions (μάκαπ for μάκαρ), digamma noise (ϝέκταρ for νέκταρ,
πρόσθεϝ for πρόσθεν), diaeresis/gemination variation (ἐυμελίης for ἐϋμμελίης),
and truncation (ἐπιτροχάδη for ἐπιτροχάδην). `repair_lemma()` validates a lemma
against the canonical AG headword inventory (LSJ + Cunliffe, shipped in
`data/`) and repairs a corrupt one - preferring evidence from the surface form
it was assigned to, which is usually correct even when the annotation is not:

```python
d.repair_lemma("μάκαρ")                      # "μάκαρ"  (already canonical)
d.repair_lemma("μάκαπ")                      # "μάκαρ"  (edit-distance repair)
d.repair_lemma("ϝέκταρ")                     # "νέκταρ" (digamma normalization)
d.repair_lemma("Πειραί", form="Πειραΐδης")   # "Πειραΐδης" (form-guided)
d.repair_lemma("διαπέταμαι", form="διέπτατο") # "διαπέτομαι"
d.repair_lemma("ξζψχβγ")                     # None - never echoes junk back
```

The same digamma handling also works on surface forms in plain lemmatization:
`lemmatize("πρόσθεϝ")` -> `πρόσθεν`, `lemmatize("ϝάναξ")` -> `ἄναξ` (a variant
is accepted only if it itself resolves in the lookup, so this never invents a
lemma).
