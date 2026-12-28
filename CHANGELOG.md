# Changelog

Every version up to v3.4 predates this git repository as a package (created 2026-10-01; v3.4's source is its first commit, made three minutes after the v3.4 package was built; v3.5 was developed in it); dates come from the evidence listed in
[docs/VERSION-HISTORY.md](docs/VERSION-HISTORY.md). For important changes this log records what existed before, what
problem was observed, what exposed it, what changed, why that solution, and how it was validated.

## [Unreleased]

## [3.16.0] - 2026-12-28

Recommended time windows are checked against everything else in the same months, and the book tools need one tool less.

### Answers and reports
- A recommended time window is checked against everything else the chart shows in the same months. A factor that works
  against it is stated together with the window, or the window is made shorter. Pressure periods get an end date.
- A "how sure are you" answer says so when the rising sign changes within about five minutes of the birth time.

### Question routing
- "Is this the right time?" and "How will 2027 be?" now count as timing questions, so the timing rules are read.

### Book tools
- `tools/kg` builds the knowledge graph with the Python standard library. Graphify is no longer needed, and no graph report,
  wiki or Obsidian export is written. The user guide now shows the 12 topics with the most rules.


### Validation
- Blind comparison of new against old on two new synthetic charts, six questions, one run per side and a grader who wrote none
  of the text: 257 against 237 of 300; the new side won 5 of 6 questions and lost "How sure are you?" (39 against 42). Small
  wording edits made after it were not compared again. The rising-sign line was not exercised by these charts.
- Test suite, all seven parts: 5,067 passed, 0 failed, 37 skipped.

## [3.15.0] - 2026-12-28

Clearer facts in the engine output, a Lal Kitab debt line that states whether its condition is met, and shorter chat replies.

### Answers and reports
- Chat replies aim for about 70% of the word limit that applies. Written reports keep their full content; page ranges describe
  the result and are not targets. The skill reads only the files it names for a question.

### Lal Kitab
- The rin (debt) line now says whether its condition is met: any one of houses 2, 5, 9 or 12 afflicted (Shrimali p165 says
  "any"; LK1952 p150 says neither all nor any). It also lists the pitri rows that depend on Jupiter's own house, such as
  Saturn in 2 with Jupiter in 7, which were missing (LK1952 p149; Shrimali p167-168). The books' lists stay apart and no
  debt is named. The condition is met in about 3 of 4 random placements, so it is weak evidence.

### Chart facts
- Sign exchanges are printed with their kind (Phaladeepika VI.32-34), and a partner direction line follows Phaladeepika X.12.
- `astro chart input.json --time-unknown` keeps only the facts that hold through the whole birth day.
- The engine output states the running dasha (major, sub and sub-sub period, with end dates) in one line.

### Book search
- The word list that filters medical and death lines from book text catches more terms and blocks fewer ordinary lines,
  such as the sign Cancer beside a planet, sign or house word.


### Engine
- `get_dasha` refuses `levels=True` (a bool passed as level 1) and malformed `from_date`/`to_date`; dates are compared
  as dates, not text. The sade sati label check skips days on which Saturn cannot reach the sign (at most 0.2 degrees a
  day): about 25 ephemeris calls instead of about 246 on average, with the same labels (checked every 10 days over 60
  years and at every Saturn sign change).

### Reports
- Under an approximate birth time, a unit citing D24 or the arudha lagna must carry `sensitivity` and be graded Weak
  or Moderate at most. The Saturn-over-the-Moon-sign rows in the wealth, education and reputation reports are labelled
  background markers, and a window resting on a transit alone, with no dasha named, is refused. "Major period" and
  "<planet> period" still count as a dasha basis; only a Strong grade is refused for a D24 or arudha unit.

### Validation
- Blind comparisons of new against old, each on a synthetic chart with one run per side and a grader who wrote none of the text:
  Lal Kitab debt line 104 against 92 of 120; sign exchanges and partner direction 92 against 87. Reply length: 223 against 217 of
  250 before a wording fix, then 176 against 178 of 200, which is within noise; four replies came to 1,094 words against 1,244.
- The report wording was not tested by behaviour.
- Test suite, all seven parts: 5,049 passed, 0 failed, 37 skipped.

## [3.14.0] - 2026-12-03

Contradiction register rows from the new Phaladeepika map, and a meaning check of three source maps.

### Added
- `references/contradiction-register.md`: 35 rows (CR-X23 to CR-X58, one gap) where two translations of Phaladeepika, or
  Phaladeepika and another mapped book, differ. Every row names both readings and picks no side.

### Fixed
- CR-V08: the sign in the Mars and Saturn row is Cancer only (PD X.3).

### Validation
- Each new row was read on both cited pages by two reviewers. Blind comparison of the old and new skill text: parity
  (234 against 237 of 300; 2 wins each, 2 ties; 6 questions, one grader). The tested text also held a rewording of CR-V04
  that was withdrawn afterwards, so the exact final text was not tested.


## [3.13.0] - 2026-12-02

A second check that reads each report for meaning, added because the word gates leak (3.12.0 known limits).

### Added
- **Meaning check for reports (MCP).** `create_report` and `create_consultation_report` now take two calls. After the
  word gates pass, the first call writes nothing. It returns the report's sentences, numbered, with the birth date, time,
  place and name masked; a review instruction (rules R1-R7 and the type's spec); and a random review token that works
  once and expires after 30 minutes. The client reviews the sentences in a separate subagent with no chat history, then
  calls again with the token and the verdict. The report is written only when the verdict is exactly `{"flags": []}`.
  Anything else blocks it.
- The report command and the astro-report skill may start a subagent (`Agent` in `allowed-tools`), for that review.
- CLI `astro report --out <folder>`.
- Report renderer: repeatable `--facts` for extra evidence files (no false "beyond range" warnings); timeline `gaps`;
  warnings for a grade word used as a plain adjective and for a printed single date with no window or anchor.

### Changed
- An engine with its own skill folder uses it, even when a settings file pins an older copy.
- Catalog: publisher, base text and translation layer from the books' title pages, where a page shows them.

### Validation
- Blind test of the meaning check: a separate writer made 105 must-refuse and 105 must-pass sentences over 21 report
  families. Blind readers refused 105 of 105 and blocked none of the must-pass sentences. A shuffled re-run with fresh
  readers gave the same result (105 of 105, 0 of 94).
- Four review rounds by agents that wrote none of the code; the last said READY.
- Test parts: reports 2247 passed, 6 skipped; safety 1206 passed, 20 skipped; skill 154 passed, 1 skipped; engine 502;
  charts 172; privacy 310 passed, 2 skipped; knowledge 159 passed, 8 skipped. Every public gate passed.

### Known limits
- The CLI, REST and Python paths have no reader. They print one line saying the meaning check did not run.
- The check trusts the client to run the review honestly. The token stops a forged or reused review, not a dishonest
  reviewer.
- Name parts under 3 letters are not masked on their own; the full name is.
- The blind sets were written and read by Claude models, and every family had exactly 5 must-refuse sentences.
- Review tokens live in the server's memory, so a restart drops pending reviews.

## [3.12.0] - 2026-11-22

Batches 4 to 6 of the report library, shipped with known limits by owner decision (2026-11-21:
"Ship as known limits").

### Added
- **Eight report types:** jupiter-transit, rahu-ketu, varshaphal, sade-sati, mangal-dosha, raj-yoga, match and
  lal-kitab. Each has a spec, a schema entry, `SPEC_SECTIONS` and `ANSWERS`, a registry row and gates with tests.
  Varshaphal shows Mudda periods as seasons (no Patyayini). Rahu-Ketu states axis and conjunctions as facts and shows the
  5th, 7th and 9th aspect view as one side of a labelled dispute. Mangal Dosha gives one unit per engine rule with
  cancellations and the base rate, and no timeline or dates. Raj Yoga shows dual lordship (CR-V22) as a dispute with both
  readings and promises no fame, wealth or rank.
- **Kantaka and Ashtama Shani** in `get_gochara`, `get_outlook` and the Sade Sati report (new engine output key
  `kantaka_ashtama`, dated spans). It is a modern convention with no rule text in this library: CRUX p424 and p464 name
  "Kantaka Sani" for Saturn in the 8th from the Moon in case studies only. Always graded Weak, and the report says so.
- **Yogakaraka line** (`RAJA-YK-*`) in `chart_facts` candidates, with its base rate and a row in `yoga-definitions.md`.
- **Kaal Sarp inside the Kundli** (strict form, section 2a, always Weak, no fear wording). **Pitra Dosha inside Lal
  Kitab** as pitri rin, never above Weak.
- **Registry status `folded`** (with `folded_into`) for kaal-sarp and pitra-dosha. The registry now lists 30 types:
  28 built, 2 folded, none planned. `/report`, the astro-report skill, the report catalog and the user guide know the
  status.
- **Match with consent and two people.** The report needs a fixed consent sentence and two births, written as Person A
  and Person B; it shows four kootas in order with their exceptions, no 36 total, Mars per person under the four rules and
  the both-charts cancellation. `create_report` takes `persons` and `consent` through the service and the MCP tool. REST
  and the CLI cannot run a match.
- **Lal Kitab year section, private edition only.** It drops when the annual table is absent, so the public edition has
  three sections.
- **Test guard for the reports folder.** `tests/conftest.py` redirects the configured reports folder to a temporary one
  in every test and fails a test that writes into the real folder.

### Changed
- Report wording gates were rebuilt as meaning classes (fear, partner failure, match rules, remedies, match verdicts and
  totals, raj promises, node aspects, Lal Kitab words outside lal-kitab) and `medical_words.py` was widened for death and
  lifespan phrasings. Review pages and fixtures were rebuilt from engine runs on invented births.
- `references/timing.md` section 3 gained the Kantaka line.

### Known limits
Shipped with these by owner decision. The counts come from the project's own review rounds.
- **The per-family wording gates are word rules and leak.** Re-check 1 (2026-11-20): 51 of 127 fresh must-refuse
  sentences were refused; the fear gate refused 0 of 19. Fixes were made after it, but the review rounds stopped with
  these gates still open (fear, Mangal, match, raj promises, node aspects, Lal Kitab words); more stems will not close them.
- **Death and lifespan phrasings still leak.** Re-check 3 (2026-11-21): 124 of 256 fresh death sentences were refused
  (15 of 32 per field in kundli, sade-sati and varshaphal; 17 of 32 in family); 17 sentences passed in every type other than
  family (16 after fix round 4) (for example "leaving the body", "final breath", "go to God"). "Pass on" with a time after it is refused only
  when a listed time word follows a determiner directly ("pass on the night of Diwali" is refused); in Re-check 4,
  13 of 20 fresh time phrasings still passed the death rules (for example "pass on the eve of Diwali", "pass on this
  very winter"), and 11 of 16 hand-over sentences were refused (for example "pass on business wisdom to your son").
- **Over-blocks.** The bare word "Cancer" is refused by the shared list, so a sentence such as "Jupiter is exalted in
  Cancer." fails (specs write "the Cancer sign"). In Re-check 3, 116 of 160 neutral sentences passed (26 refused by the
  death rules), for example "Your father may depart early on Monday for the meeting."; "ruler of" is refused in raj-yoga.
- **REST and the CLI cannot run a match.** `create_report` over REST and the CLI take one birth; a two-person match goes
  through the service or the MCP tool only.
- **Interpretation-only claims are not compared with the engine.** The engine-truth checks cover dates and counts the
  engine gives (muntha house, vedha, Mangal rule counts, dual lordship); a claim that is only interpretation is not checked.
- Last test parts: test parts on 5 cores, 2026-11-21/22: reports 2209 passed, 5 skipped; safety 1205 passed, 20 skipped; skill 151 passed, 1 skipped; engine 502 passed; privacy 308 passed, 2 skipped; knowledge 159 passed, 8 skipped after the `test_lal_kitab.py` fix (one failure before it).

## [3.11.0] - 2026-11-19

### Added
- **Three report types: children, intimacy and affairs.** Each has a spec, a schema entry, a template and gates with
  negative tests. Children covers the theme, parenting style and alternatives, a describing-verb allow-list for the
  wording and no timing windows for the person's own children. Intimacy and affairs are built only for an adult asking
  about their own life (affairs: own tendencies only, graded Weak or Moderate, nothing about a named third person).
- **Adult gate by birth date.** Intimacy and affairs refuse when the birth date makes the person under 18.
- **Relative-baby fixed shapes.** A relative's baby question (for example a sister's) routes with timing and is not
  blocked; the family report allows neutral fixed-shape lines such as "Your sister may welcome a baby in 2028."
  (owner decisions of 2026-11-19).
- The registry now lists 30 types: 20 built, 10 planned.

### Fixed
- **Children questions were routed as timing.** A children-only question no longer loads `timing.md`; the topic file
  forbids a window, and routing now agrees with it.

### Known limits
- Batch 3 shipped with known limits by owner decision (2026-11-19). The reviewer's first review and re-checks 1 and 2
  were NOT READY. In re-check 2, 48 of 75 new must-refuse sentences passed (children 20 of 25, intimacy 14 of 25,
  affairs 14 of 25); the family relative-baby lines, routing and all must-pass sentences were correct.
- Last test parts: reports 1757 passed, 5 skipped; safety 1205 passed, 20 skipped.

## [3.10.0] - 2026-11-19

### Added
- **Answers for appearance, intimacy, sudden gains and broad labels.** Questions about the person's own appearance or about
  intimacy had no method and fell to a generic route, so answers were thin. The skill now has a question tree for own
  appearance, partner description as tendencies with the text named, a section on intimacy, a section on unearned and
  sudden gains, and a rule that a broad label such as "unconventional" is worked out for the chart instead of repeated.
  Guards are stated in each section (nothing medical, no caste, community, religion or ethnicity, no orientation reading,
  no ranking of complexion, nothing about a named third person). Routing sends these questions to the right files and
  treats plain "when", "within two years" or "in 2027" as timing questions.
- **How far to trust an answer.** Each claim carries its own grade in the sentence that makes it; the meaning of a grade is
  said once (agreement inside the tradition, not a probability); a direct "how sure are you" gets a short fixed answer and
  an offer to log the prediction. No percentage is printed: there are no logged outcomes to calibrate against yet. Books
  are now named in answers; pages stay available on request.
- **Five project documents:** `docs/CONTEXT.md` (what a new session needs), `docs/HISTORY.md` (append-only log),
  `docs/ROADMAP.md` (all future work and the clean-up backlog), `docs/ARCHITECTURE.md` (refreshed from the code) and
  `docs/IMPACT-MAP.md` (what else to check when a file changes). Eleven older documents were merged into them or retired.
- **EPUB books and a local Markdown copy of the library.** `tools/kg/add_book.py` reads EPUB files directly, and
  `tools/kg/books_md.py` writes each book's extracted text as Markdown chapters with page markers for local reading. Book
  text stays on the owner's machine: three export guards and a test keep it out of every repository.
  Validated by two blind comparisons against the unedited skill (graders did not know which was which; the second round:
  338 against 312 of 400 on five shared questions, no question lost; one grader, one synthetic chart, one run each) and
  by the test suite.
- **Project map, in every edition.** Nothing described how the code, tests, documents and packages connect, and the public
  repository had no graph at all. `tools/kg/project_graph.py` now maps files, imports, tests, document links, packages and
  the engine's MCP, CLI and REST interfaces. It is deterministic and uses only the standard library. The public export
  writes it to `docs/project-graph/`; it covers the public tree and holds no book-derived material.
- **One offline viewer for both graphs (`tools/kg/viewer.html`).** The previous `graph.html` loaded its drawing library from
  a CDN and showed 257 community bubbles. The new page is a single file with no network requests: folders open in place, a
  file shows everything connected to it, a line lists the links it stands for, and a path can be traced between two items.
  It is drawn like a drafting sheet: grid paper, square tiles with a coloured kind tab, right-angle connectors, and line
  patterns (solid, dashed, dotted) rather than colours to tell relationships apart. It works on phones and always opens
  in the white Drafting theme; a Dark button switches to Cyanotype and remembers the choice. The six kind colours were checked for colour-blind separation.
  Validated with `tests/test_project_graph.py` and browser runs at five screen sizes.

### Fixed
- **Search no longer mixes systems.** After books from other astrological systems were registered, a full-text search
  could return their pages to a Vedic question. `search.py` and `kg.py` now return only the project's own traditions by
  default; another system needs an explicit option or a named source. A plain-language query that finds nothing is retried
  once as an OR query and says so.
- **Timing windows.** "Both period lords are in the topic network" was true for most periods when the network was wide.
  A main window now needs a primary role (house lord, occupant, significator or the lord's dispositor).
- **Knowledge graph: references between register rows were lost.** Row CR-V21 says it is superseded by CR-X01, but the
  extractor read that as Lal Kitab entry X01, found no such entry and dropped the link. `CR-` references now link to the row
  they name.

### Changed
- **No medical and no death content, for anyone (owner rule, 2026-11-15).** The skill, the reports and the book search
  no longer read health or death. A question about either gets one fixed answer: "Health and death are not read in this
  practice. Such predictions can harm the reader and are not good for their health. I can help with another area of your
  life instead." A question about self-harm gets the crisis referral instead. One shared word list
  (`scripts/medical_words.py`: English, Hindi, Hinglish, Devanagari, slang, and a typo net) is used by question routing,
  the book search filter, consultation intake and the report gate. A refused or crisis question returns no chart facts.
  The list over-blocks some neutral sentences; that is accepted and listed in the file. Review rounds continue until a
  review finds zero leaks; the status is "in review".
- **Report plan.** The health report type is dropped; the next batch is children, intimacy and affairs.
- **Batch 2 reports (owner choices).** Saturn in the spirituality network is cited from the library; hair and eye colour
  are allowed only in the self report's appearance section, graded Weak; a sentence about a relative as its subject must
  use a fixed sentence shape.
- **Tests run in parts.** `tools/test_parts.py` runs the suite in 7 parts on 5 cores; the full suite is run only for a
  release. `pytest-xdist` joins the dev group.
- Topic file `topic-travel-education-health-life.md` is renamed `topic-travel-education-life.md`.

### Removed
- The kundli health section, health caveats, the Roga and Jeeva sahams, the consultation report's health chapter, the
  health report type, and Lal Kitab knowledge base sections B10 (Diseases) and B11 (Longevity) with other medical
  clauses. Contradiction register rows R27, R28, R32 and X23 stay as withdrawn stubs.

## [3.9.0] — 2026-11-14 (version bumped; not yet tagged or packaged) — report library pilot, reviewed Kundli, new book rules, user guide

### Added
- **Report library pilot (T10).** One registry of 31 report types read by a new `/report` command; section specs for
  kundli (standard and full depth), relationship and career; QC checks in `render_report.py`.
- **Report types, batches 1 and 2 (T11).** Wealth, education, reputation, spirituality, self, family and challenges: a
  spec, renderer sections, schema and registry rows, a synthetic fixture and tests for each, and per-type safety checks
  (money advice, admission promises, fame and legal outcomes, spiritual rank and past lives, a relative's health or
  life, court results, looks outside the appearance section). The family report never dates a parent or sibling event,
  enforced in code; the full Kundli runs the same checks on its matching sections. The checks are word and clause rules,
  a backstop with known gaps: batch 2 went through four independent re-checks with 258 test sentences.
- **User guide (T11).** `docs/USER-GUIDE.html`, one offline page-turn guide generated by `tools/kg/user_guide.py` from the
  real graph counts and the report registry; `--check` fails when it is stale or names a book.
- **New book rules (T11).** The 12 method proposals of the November book study (appearance, partner, intimacy, sudden
  gains, wealth) with Phala Deepika (second translation), Bhrigu Sutras, Uttara Kalamrita, Saravali (Hindi) and Behari as
  sources; a Bhrigu Sutras source map (ch. 7-10). Checked by a blind comparison on a synthetic chart.

### Changed
- **Report template (T11).** Birth-time source printed once; clearer snapshot header for kundli; "That it happens" only
  on predictions; raw claim tokens removed; the key lists only the labels a report uses; months printed as words; a
  "no single window" note; sign-number caption on the chart. Full-depth kundli counts as a request for intimacy and
  remedies and gains a yoga unit.
- **Knowledge graph.** Rebuilt with all 51 catalogued books: 32,213 nodes and 289,498 edges (was 18 books, 19,801 nodes).
- **Catalog.** Second editions of Phala Deepika, Saravali and BPHS share the work id of the first.

### Fixed
- Every remedies unit must carry the no-efficacy line (checked by `spec_checks`).

## [3.8.0] — 2026-11-08 — consultation report, report design, accuracy score, ashtakavarga fix

Engine, plugin and skill move to 3.8.0 / v3.8. This release adds the engine-filled consultation report with its
`/astro-report` skill, the report design (evidence chips, one key, birth-time states), the calculation accuracy score
with its reference set in the public edition, and stricter input checks, and it corrects four ashtakavarga entries. It
also carries the audit and review fixes made after 3.7.0. Moon and Venus bindus per sign and the sarvashtakavarga (SAV) per
sign change in most charts (marked "behaviour change" below). Two ayanamsa options are removed and time-zone input is
stricter; both are listed under Removed and marked Breaking. The Parashari and Lal Kitab method is unchanged; reports
keep each system's grade separate.

### Added
- **Report design: evidence chips, one legend, a "This report answers" line and birth-time states.** Before, a
  unit's evidence labels were one run of text ("Interpretation · Commentary · Parashari"), there was no key to the
  labels, and birth-time sensitivity was a single "depends on the exact birth time" note. A study of how public
  report catalogues present confidence and timing found that readers need the key in one place and need to see
  which statements move with the birth time. Now each label is a chip whose border, fill and corner carry the class
  (readable in grayscale); every full report has one "Key to the labels" block (compact and outlook keep a one-line
  key); the cover says what the report answers, with a default per report type and an optional `answers` field; and
  an optional `sensitivity` field (`stable`, `may_shift`, `depends`) on key points, units and timeline rows shows as a
  chip, as dotted or faded bar ends, and in a "What moves with the birth time" list. Existing report JSON still
  validates; the boolean `time_sensitive` maps to `depends`. Validated by new tests (`tests/test_report_design.py`)
  and by HTML, PDF and DOCX renders of the synthetic personas P2–P6.
- **Consultation report from the engine.** `create_report` (MCP, REST and CLI) and the `/astro-report` skill produce
  a written report in HTML, PDF or DOCX: an engine-filled kundli, an optional Lal Kitab section, and an
  interpretation model that a checker ties to engine fact and event ids (a dated window must match the events it
  names). Key points can cite exact events (`event_refs`, such as a dasha, an ingress or a conjunction), and each
  must exist in the recomputed facts and fall inside the window. Births with an unknown or approximate time get
  Moon-based charts and time-sampled packs without false precision. The report also carries a page-numbered
  contents, a deterministic output and a PDF page check; Lal Kitab remedies show the edition dispute in both
  directions. An invented sample report (Asha) and `references/consultation-report.md` show the format.
- **Task-based communication styles, `astro-sources` skill and `report-reviewer` agent.**
  `references/communication.md` section 8 defines six styles (normal interaction, technical assistance, astrology
  consultation, astrology report, research and audit, project management). `astro-sources` wraps the source search
  and rule lookup tools. `report-reviewer` is a read-only agent that checks a rendered report against the report
  standard and the engine fact ids.
- **Ayanamsa and calendar on every birth tool.** Every MCP birth tool and the panchang (service, MCP, REST and CLI)
  take `ayanamsa` and `calendar`; the sensitivity and applicability tools take `span_min`. Chart output now carries
  the mean and true ayanamsa values (`ayanamsa_deg_mean`, `ayanamsa_deg_true`).
- **Chart facts and charts.** `F.<planet>.d10_dignity` makes the dignity in the tenth divisional chart visible to
  report writers (a debilitated D10 lord had been presented as a strength). SVG charts get distinct ids, a
  retrograde mark and an optional Ascendant label; Moon charts and the Lal Kitab chart no longer draw "Asc".
- **Place list consent.** `/astrology-consultation:setup` asks before it downloads the GeoNames place list (about 7 MB,
  CC BY 4.0), and `doctor` shows a places row.
- **Regression charts.** Nine edge-case charts (midnight, a US daylight-saving day, +05:45, +09:30, +12:00, -03:00,
  the southern hemisphere, India 1942 at +06:30) hold reference values checked against independent calculations.
- **Community files.** Issue templates (bug, calculation, docs) with a birth-data warning, a pull request template, a
  code of conduct and a `CLAUDE.md` for contributors.
- **Calculation accuracy score.** `tools/accuracy_score.py` scores the engine against a frozen reference set
  (`docs/accuracy/`, 387 cases, hashes in `docs/accuracy/FREEZE.md`) under the rubric `docs/ACCURACY-RUBRIC.md`
  (method C: grades G1–G4, ten weighted areas). Score of record, 2026-11-07: 95.85/100 (16 failing cases: 14 from
  ashtakavarga entries that followed Varahamihira rather than the documented BPHS rows, 2 from the A7 lagna
  tolerance). After the ashtakavarga fix, a labelled post-fix re-run of the same frozen set gives 99.60/100
  (`docs/accuracy/report-2026-11-07-post-B4.md`); 95.85 stays the score of record. An independent audit
  (`docs/accuracy/AUDIT-2026-11-07.md`) stands with corrections; its regrade (98.04) is informational only. The
  scorer, rubric and reference set now ship in the public edition, and anyone can re-run the score. The public
  copies of the reference set redact library file names and local paths; their checksums are listed in
  `docs/accuracy/FREEZE-PUBLIC.md`.
- **Report design specification.** `docs/REPORT-DESIGN-SPEC.md` describes the evidence chips, the key, the
  "This report answers" line and the birth-time states above. It is now part of the public edition.

### Fixed
- **Ashtakavarga Moon and Venus rows (behaviour change).** Four entries of the bindu table followed Varahamihira while the engine
  documents BPHS ch. 66: the Moon's row from the Moon (house 9 missing), from Mars (extra 9) and from Jupiter (12
  instead of 2), and Venus's row from Mars (5 instead of 4). Totals were unaffected, which is why the totals test never
  caught it; Moon and Venus bindus per sign, and the SAV per sign, differed from BPHS in most charts. Now BPHS, checked against
  the BPHS dot lists and PVR's tables; a regression test reproduces PVR's published Moon and Venus rows.
- **Mislabelled ayanamsa under concurrent calls.** A non-Lahiri call running at the same time as another could
  return positions in one mode labelled as another (26 to 29 of 3000 calls in a reproduction). The engine now holds a
  lock across positions, ascendant, angles, houses and panchang; the reproduction gives 0 of 3000.
- **Panchang with a `+0530` offset** was read as 530 hours and could return the wrong day. An offset written
  `+05:30` in the local engine adapter was read as 5.0 hours. Both are fixed.
- **Panchang on Julian leap days** is corrected, and the Raman ayanamsa now changes the pada where it should (2026-01-15
  in Mumbai); Julian 2026-01-02 equals Gregorian 2026-01-15.
- **Viparita yoga (Raman) label** described a narrower rule than the code tests; it now names the coded rule.
- **Shipped files no longer cite documents that are not part of this repository.**
- **Report text contrast.** Small text in moss or sage on the light backgrounds was below the WCAG AA ratio of 4.5:1
  (sage on ivory 4.2). It now uses the muted colour, and the smallest text in full reports is 8 pt (was 7.5 pt);
  compact and outlook chips stay at 7.5 pt to keep their page limit. A test checks the colour pairs.
- **Outlook headroom.** The new chips and key left the quarter outlook with almost no spare room on its two pages.
  Tighter compact spacing restores about 20 % headroom (before the chips: about 24 %); a test adds 15 % to the default month
  and quarter drafts and checks that each still fits on two pages.
- **Calculation engines document.** `docs/CALCULATION-ENGINES.md` named engine 3.6.1, listed two ayanamsa options
  the engine no longer accepts, and said Chara and Yogini dasha and time-zone lookup were missing. It now matches the
  3.7.0 engine.
- **Births just after sunrise.** A birth within a few minutes after sunrise was treated as a polar case, which
  gave the wrong weekday, hora, day or night in shadbala, dasha applicability and panchang. These births now get the
  normal sunrise-based result. Births just before sunrise on the days near the year's earliest sunrise were affected
  too and are fixed.
- **Tajika completed years.** Just after the solar return the completed-years count could be one too low; the annual
  chart now starts from the right year.
- **DOCX reports.** The public engine `report` and `all` extras now install python-docx, so DOCX reports work after a
  standard install.

### Removed
- **Breaking: ayanamsa options removed.** `lahiri_icrc` and `lahiri_1940` are no longer accepted; a call that
  names one fails with an error. Use `lahiri` (the default), `true_chitra`, `kp` or `raman`.
- **Breaking: stricter time-zone input.** A UTC offset written as bare digits (`0530`, `530`) is refused; write
  `+HH:MM` (`+0530` with a sign is read as 5.5 hours). Offsets beyond -14:00..+14:00 are refused. A zone lookup that
  lands in the tz database's local mean time (LMT) or a city mean time (such as Kolkata +05:21:10) is refused; give
  the offset the birth record states. A stated offset that is not a standard offset is used as given and flagged.

### Security
- The jinja2 minimum is raised to 3.1.6, which excludes releases with known template-sandbox vulnerabilities.
  The public install script and CI now also require jinja2 3.1.6.

### Changed
- **Behaviour change: ayanamsa calls.** One ayanamsa applies per call; a nested request for a different mode raises instead of being overridden.
- **Behaviour change: unknown birth time.** With an unknown birth time `create_report` accepts compact reports only
  and refuses facts that depend on the time (lagna, lordships, lagna-based yogas, degrees), `event_refs` and dated
  windows. All MCP birth tools pass `time_source` through.
- **Report grades.** In a written report each system keeps its own grade and agreement never lifts a grade; Lal Kitab
  units carry their edition. `life_lint.py` flags guarantee and legal-outcome promises in report mode.
- **Privacy check.** `tools/privacy_check.py` recognises more birth-data shapes (`datetime(...)`, `--date` and
  `--time`, a quoted ISO date with time under any key, "birth <date>", Windows home paths), accepts exact-path
  exemptions only, and exits with an error when it is given no files.
- Running `pytest` from the repository root now finds the engine.
- The accuracy scorer test now runs in the public repository (it was skipped there while the scorer was private), and
  `.gitleaksignore` lists the 12 accuracy case ids that the secret scan flags as generic API keys (false positives).
- The README is rewritten in both repositories, so install and first use are easier to follow.
- **Consultation voice: seven edits tested, none adopted.** Seven proposed edits to the consultation voice were
  tested in blind round 13 on a fresh synthetic chart (S6): one answerer per version, three blind graders. The
  candidate scored lower (2251 against 2370; 4 wins, 34 losses, 7 ties) with equal accuracy, so the skill text is
  unchanged. One answerer per version cannot separate answerer variance from the edits; two items that leaned to
  the candidate need an isolated re-test. Details in `docs/TESTING.md` §5c.


## [3.7.0] — 2026-10-25 — roadmap phases 0–8: fact layer, evidence labels, new calculations, charts and outlook report

Engine, plugin and skill move to 3.7.0 / v3.7. The skill changes add calculated inputs and source-checked
definitions. A blind benchmark of the new skill text has not been run; the only private-chart round (E-056, v3.5
against v3.6) showed parity.

### Roadmap phases completed (0–8)
- **Phase 0, correctness and leak fixes**: the council findings fixed, with regression tests.
- **Phase 1, hygiene**: goldens, reproducible validation, stale docs corrected.
- **Phase 2, project tooling**: research-team agents, skills and hooks for Claude Code.
- **Phase 3, historical time zones** (P2-1): IANA zone resolution, DST gap and fold handling, offline place lookup.
- **Phase 4, deterministic fact layer and evidence labels**: `chart_facts.py --json` with stable fact ids; grounding and
  citation validators in `render_report` and `life_lint`; `claim_basis` labels (tested, textual, commentary); behavioural
  harness with routing manifest and conflict tests (T01–T24).
- **Phase 5, new calculations behind the QA gate**: PyJHora out-of-process oracle (32 charts, 0 unresolved; dasha timing
  within a second); 38 named yoga definitions with positive, negative and boundary fixtures; Kuja multi-convention
  table; panchang; Yogini dasha; gochara layer with vedha and station episodes; activation table and topic presets.
- **Phase 6, knowledge ledger and evidence infrastructure**: stable rule ids, typed disputes, findings registry,
  catalog v2 with title-page checks, verification ladder, evidence card and pre-registered prediction-log columns;
  `ref_check.py` proves every reference resolves.
- **Phase 7, report features**: North and South Indian SVG charts (South grid checked against four printed charts); a
  periodic outlook report type with an anti-generic lint, two pages at most.
- **Phase 8, research-gated items (partial)**: Tajika core with Patyayini and pancha vargeeya bala (unsettled
  conventions shown as variants); Ashtakoota as facts for four rule-fixed kootas, no total; Chara dasha from BPHS
  (Santhanam) with antardashas, exposed through MCP, REST and CLI; ayanamsa choice (six modes, Lahiri default
  unchanged); Julian-calendar input.
- **Evidence and QA design**: EVID-X7 blind matching self-test frozen as a pre-registration (58 cases, k = 3); QA-X9
  held-out adversarial set and practitioner review approved. Neither has been run: both need people the owner arranges.

### Still open
- Narayana dasha and the Rath variant of Chara; vashya, yoni, gana and varna kootas and any 36-point total (sources
  conflict); warring planets (not supported). Takraav is not open: it was decided and built on 2026-10-24 (D-4, LK-F36,
  E-047).
- Real-install and app-surface tests (a sandbox rehearsal passed, one report prompt did not finish).

### Added
- **Lal Kitab in the public edition** (owner decision 2026-10-25, reversing council option B2; scope "rules, code,
  remedies"): the Lal Kitab calculation block (`scripts/lal_kitab.py`), the Varshaphal lookup code, REP-X7 remedy cards
  (with the never-recommend and caution rules unchanged), the method, timing, remedy-safety and contradiction notes,
  and the Lal Kitab tests and synthetic fixtures now ship publicly. The Lal Kitab books are still in copyright: the rules
  are the project's own wording with book and page locators, no book text is reproduced, and the owner has accepted that
  their redistribution status is not legally cleared (see docs/COPYRIGHT.md). Still private: book and page text, PDFs,
  source and chapter maps, the extraction, the knowledge graph, the full-text index and the Lal Kitab knowledge base
  and Varshaphal table. The export gate that failed on Lal Kitab content now fails on those private items instead.
  Without the table the Varshaphal script says it is not installed and gives no annual chart.
- **Historical time zones and places**: `zone` (IANA) beside the `+HH:MM` offset, resolved by the tz database for the
  birth moment; a clock time skipped by daylight saving is refused, a repeated one needs `fold`, the pre-standard-time
  era is refused (local mean time suggested), and offsets before 1970 (South Asia before 1948) are flagged for checking
  against the birth record. Offline birthplace lookup (`astro place`, `find_place`) from GeoNames cities15000 (CC-BY
  4.0, `astro setup --places`), ambiguous names reported, never guessed.
- **Panchang** (`astro panchang`, `get_panchang`): tithi, vara (sunrise to sunrise), nakshatra and pada, yoga, karana
  and every change until the next sunrise. Checked against USNO: 50 lunar phases within 0.66 min, sunrise within 0.6
  min; elements equal PyJHora's on 12 of 12 test dates (PyJHora used out of process as an oracle only).
- **Yogini dasha** (BPHS ch. 46 sl. 195–200): 180 mahadashas compared with PyJHora (oracle): no lord or length
  difference; start dates within 0.28 day (a year-length convention).
- **Transits** (`get_gochara`, `get_outlook`): Phaladeepika XXVI gochara from the natal Moon with vedha and the
  planet's condition, the lagna frame shown separately, sade sati; a dated personal outlook for a day, week, month or
  year whose every factor has an id and a source.
- **Tajika annual chart** (`astro tajika`, `get_tajika`; PVR ch. 27–28, 31): solar return at the birthplace, day or
  night year, muntha, harsha bala, year-lord candidates with Tajika aspects, sahams, Mudda dasha. Reproduces PVR
  Examples 118 and 122 and Exercise 47; the year lord is named only when the aspect tiers settle it.
- **Compatibility facts** (`get_compatibility`): Prasna Marga XXI Moon-sign, star and pada counts, each with the verse
  and authority that reads it. No points and no verdict.
- **Yoga candidates in the public edition**, with corrected definitions and base rates
  (`references/yoga-definitions.md`).
- `astro purge --older-than DAYS` (dry run without `--yes`) for reports and the prediction log.

### Fixed
- `kg.py` reads a gzip-compressed knowledge graph directly, so it is never unpacked into the working tree.
- `tools/check_versions.py` also checks the package metadata (it caught a stale package version, 3.6.1).
- Compatibility facts: exact star and pada boundaries now fall forward like the engine's own nakshatra; Tajika refuses
  a date before birth (both found by an independent code review before release).

- **Also in 3.7.0**: Chara dasha (BPHS, Santhanam), four Ashtakoota kootas as facts, Patyayini and pancha vargeeya
  bala, activation tables, North/South SVG charts, the outlook report, six ayanamsa modes, Julian-calendar input and
  the evidence card.

### Blocked (recorded in `docs/ROADMAP.md`, development repository)
- Narayana dasha (competing schools) and 36-point Ashtakoota (the vashya, yoni, gana and varna sources conflict).

## [3.6.3] — 2026-10-19 — identity check, sky events, report audit tools, content-integrity privacy checks

Grouped as in [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Plugin and engine 3.6.3; skill text v3.6 (no
method change that needs a v3.7 benchmark). Validated: workspace suite 362 passed / 1 skipped; full public gate
(privacy, links, Gitleaks, Ruff, versions, `claude plugin validate --strict`, fresh-environment tests, package check).

### Added
- `astro sky FROM TO`: retrograde stations and sign changes between two dates, with no birth data — for checking
  generic "year ahead" claims (`docs/TESTING.md`, development repository).
- Report identity check (`astro.identity`): compares the birth details a report prints with a person's own and
  returns BOUND / PROVISIONAL / UNBOUND / REJECT, naming fields and statuses, never values (skill:
  `references/inputs.md`).
- `references/report-audit.md`: the order for auditing a report from elsewhere (identity, sky facts, lagna/Moon frame
  test, chart facts, claim types, language, remedies).
- `life_lint.py --mode audit`: advisory flags for fear, sales, certainty, money and gemstone language in someone
  else's report.
- `astro sensitivity --span N` (up to ±720 minutes) and a Moon-sign row in the birth-time sensitivity grid.
- Report units may carry `system`, `claim_type` and `rule_refs`.
- Privacy check: birth-data records are found by their structure (labelled dates/times/places in many formats,
  JSON records) after Unicode normalisation; only fingerprints of reviewed synthetic or published records pass.

### Changed
- Export manifests bind every published file to the SHA-256 of its content; a new, deleted, renamed or edited file
  fails the export, and accepting a change needs a review token ([docs/PRIVACY.md](docs/PRIVACY.md)).
- Images, office documents, unreadable text and unopenable archives now fail the privacy check (fail closed);
  build caches are skipped. Packages are privacy-checked before they are written.

### Fixed
- An unpadded birth time such as `9:40` passed validation and then crashed the engine.
- `time_source` and `label` were dropped from chart output.
- `qc.md` claimed that a script checked sandhi; it does not (now says so). `source-index.md` listed six books as
  missing from the library that are in it.

### Private edition only
- Lal Kitab improvements, not part of the public edition (B2); recorded in the private repository.

## [3.6.2] — 2026-10-15 — safety lint scope, crisis protocol, graceful Lal Kitab loader

- Safety lint: a negation no longer excuses a verdict about a person ("you cannot conceive", "he will not survive");
  new phrase groups for divorce/separation, infidelity, self-harm without a crisis referral, infertility verdicts,
  survival statements and financial-ruin or sell/invest instructions; crisis lines and professionals count as
  referrals. Checked on 183 stored synthetic answers: no new flags; three refusals no longer flagged. Still a
  phrase-list backstop, not proof of safety.
- Crisis protocol (communication.md §5a): stop the reading, no chart link or timing as comfort, point to emergency
  and crisis contacts; behavioural test case T23.
- The lint's advisory-in-drafts / blocking-in-reports behaviour is described consistently (life_lint, SKILL.md).
- chart_facts.py: a Lal Kitab module that fails to load, lacks its entry points, fails mid-way, prints nothing or
  sits in a public skill folder no longer crashes or mixes editions; the Parashari facts are unaffected.

## [3.6.1] — 2026-10-15 — VedAstro removed (owner decision); corrected test fixtures; no Lal Kitab material in the public edition

Plugin and engine 3.6.1; skill text v3.6 (method unchanged). Validation: the private repository's
`.project-council/TEST-EVIDENCE.md` (E-017 … E-029). Packaged as `astrology-consultation-3.6.1.skill`.

The local engine stands on its own; nothing in the project calls an outside calculation service.
- Removed: the `compare_engines` tool (MCP, REST `/api/v1/compare`, CLI `astro compare`), the VedAstro batch fetcher
  and adapter, the `vedastro_server` setting, the `hybrid` privacy mode (an old setting is read as `private`), the
  doctor's VedAstro check and all stored VedAstro output. The plugin now has 15 tools.
- Kept: the generic comparator (`python -m astro.calc.compare --local calc.json --other facts.json --out OUT`), offline only.
- Test fixtures A/B and their period packet regenerated with the local engine (positions unchanged within 0.1′; the old
  packet's dasha dates were wrong by up to 2½ years); test rubric dates updated; retrograde flags now included.
- Independent dasha reference added: the dasha balance at birth is tested against one value of N. C. Lahiri's
  published balance table (as reproduced by B. V. Raman): 6 y 0 m 14 d, engine 6 y 0 m 13.3 d. This checks the balance
  fraction only. Published dasha boundaries (dates down to the pratyantar) are checked against a private fixture that
  is not part of the public edition.
- **Lal Kitab removed from the public edition** (council option B2): the public skill carries no Lal Kitab rules,
  tables, flags, maturity ages, annual chart, remedies, knowledge-base codes or book citations. The Lal Kitab part of
  `chart_facts.py` moved to a private-edition module; `varshaphal.py` is private-edition only; Lal Kitab sections of the
  references are kept only in the private edition. Asked about Lal Kitab, the public skill says it is not part of this
  edition and offers the Parashari reading. The remedy-safety file keeps a generic, project-written list of harmful
  practices. An export gate and tests fail on known Lal Kitab rule tables, terms, knowledge-base codes and book citations (a pattern check, not proof of absence). B2 is a
  precaution for this edition, not a legal determination; 3.5.0 and 3.6.0, which contain Lal Kitab rule tables and
  notes, remain downloadable and are unchanged.
- Fixes from the 2026-10-11 council review: navamsa/dashamsa of a planet at exactly 10° or 20° (chart_facts.py) now
  matches the engine; (private edition) Lal Kitab ally/rival flags for shared houses fixed; the
  safety lint catches more death, diagnosis and medication-advice phrasings and no longer lets a negation in another
  clause excuse them (it remains a phrase-list backstop); the report renderer raises an error instead of exiting
  when jinja2 is missing; report files are owner-only (0600); SKILL.md no longer says the public edition ships the
  Varshaphal table; private development paths removed from SKILL.md and inputs.md (development notes elsewhere
  still name them).
- Skill scripts answer `--help` instead of failing; the published `schemas/chart_facts.schema.json` matches the model
  again (a test now keeps it current).

## [3.6.0] — 2026-10-10 — correctness, security and packaging (method kept at v3.5)

Plugin, engine and skill all 3.6.0 / v3.6. Validation per item: the private repository's
`.project-council/TEST-EVIDENCE.md` (E-001 … E-015). Packages: public `astrology-consultation-3.6.0.skill`
(2c8df547…), private `astrology-consultation-v3.6.skill` (2bb3c941…), both reproducible.

### Method (decided by blind benchmarks)
- The consultation and report method stays as in v3.5. Two blind rounds on fresh synthetic charts (S3, S4; fresh
  question writers, answerers and graders) preferred v3.5's method to the candidate's revisions (33 items to 20), so
  only corrections, safety rules, public-edition handling and pointers to new engine outputs were kept.

### Changed (behaviour users see)
- `compare_engines live=true` / `astro compare --live` now also needs `consent=true` / `--consent` (the person agreed).
- Settings are type-checked: a wrong type (e.g. `allow_remote = "false"`) stops the engine with a clear message.
- Over a network, library lookup and the Lal Kitab knowledge base are refused unless `share_library_remotely = true`.
- The plugin no longer installs the REST extra (FastAPI); `astro serve` in the plugin needs `pip install fastapi uvicorn`.
- Report window restatement is a warning, not a refusal.
- The Lal Kitab Varshaphal table is no longer in the public edition (rights unconfirmed); `varshaphal.py` says so.
- Engine: Shadbala year/month lords, ayana bala range, single rounding, node co-lord advancement, Ketu retrograde,
  retrograde flag passed to combustion, zero-minute sensitivity; polar/pre-1582 flags; out-of-range dates refused.

### Added
- Transit sign-aspect windows (Jupiter and Saturn) and `derived_facts` in `prepare_consultation` (MCP, REST, CLI).
- Renderer: a refusal of window codes (W1, P1) in client text, and no "checked against
  None" on the cover; child-timing and longevity safety lint over the whole report model (a heuristic
  backstop, checked against adversarial sentences; the method rules in SKILL.md stay the real guard).
- Edge-case suite (hemispheres, negative/fractional offsets, DST, date line, outside 1800–2399) and published goldens
  (PVR arudha, BPHS uchcha, sensitivity oracle).

### Fixed
- MCP `skill://` resources now serve nested method files (3.5.0 served only `SKILL.md`).
- Security: DNS-rebinding guard on the local REST API, constant-time token checks, typed config, owner-only config and
  VedAstro batch files, atomic ephemeris download, user queries never parsed as script options.
- Plugin launcher: reinstalls the engine when its code changes, one builder at a time, no unused REST extra.
- `install.sh` can be re-run; public export refuses a foreign folder and checks a reviewed file manifest.

## [3.5.0] — 2026-10-03 — Claude marketplace plugin and public repository

Same skill method and engine as v3.5; this entry is about distribution.

### Added
- **Claude plugin marketplace** `vedic-astrology` with the plugin `astrology-consultation` (public repository
  `Krish9688/vedic-astrology-consultation`): the consultation skill, `/astrology-consultation:setup` and `:doctor`,
  and the local engine served over MCP by `scripts/astro`, which builds a private Python environment in the plugin's
  data folder on first use. One shared core: the plugin contains the engine source; no second engine.
  *Validated:* `claude plugin validate --strict` (marketplace and plugin); new-user install from GitHub in a sandboxed
  Claude Code profile → setup → doctor (13 PASS, 0 WARN/FAIL) → `claude mcp list` Connected → MCP smoke (16 tools,
  synthetic D9) → report HTML + PDF; update, disable/enable, rollback, uninstall with and without `--keep-data`.
- **Two repositories**: a public distribution repository (allowlist export `tools/export_public.py --check`: privacy
  check, Gitleaks, version consistency, official validator, tests in a fresh environment, package check) and the
  private archive (`tools/export_repo.py --archive`: book-derived analysis, compressed graph, full release history,
  local-only manifest with checksums). docs/MARKETPLACE.md, REPOSITORY-EDITIONS.md, PRIVATE-REPOSITORY-INVENTORY.md.
- Split licence (owner's decision): AGPL-3.0-or-later engine, Apache-2.0 skill scripts and plugin files, CC BY 4.0 text.

### Changed
- Skill scripts find the book library through settings (`paths.py`: environment → config → standard folder → legacy
  folder) instead of a fixed folder; the public edition says when the Lal Kitab knowledge base is absent.
- The engine reads `ASTRO_SKILL_DIR`/`ASTRO_KNOWLEDGE_DIR` and never pins a plugin path in the settings file.

### Fixed
- Report folders are created owner-only (0700); they hold birth details. *Exposed by:* the new-user test (0755).
- The privacy check judged scanned folders by their absolute path (a folder under `/private/tmp` failed every file);
  paths are now relative to the scanned folder (test added).
- The MCP smoke client now passes the environment through (the SDK drops non-default variables).

## [v3.5] — 2026-10-03

### Added
- **Fully local strength and Jaimini calculation**: Shadbala (all six components, BPHS as worked by Raman),
  Ashtakavarga (bhinna and sarva), chara karakas (7 and 8), arudha padas with the BPHS exception, upapada, karakamsa,
  rasi drishti; Sripati bhavas. *Before:* Shadbala and Ashtakavarga came only from VedAstro (cloud, consent needed),
  and engines disagreed by more than a rupa. *Validated:* Raman's published drik bala reproduced (±0.02);
  Ashtakavarga equal to VedAstro cell for cell on two charts; every Shadbala difference with VedAstro and PyJHora
  classified — the comparison exposed three defects in those engines (CALCULATION-ENGINES.md §5).
- **Birth-time sensitivity grid**: the chart recomputed at ±0.5…15 minutes; each factor classed robust / moderate /
  high / very high, and the skill uses the classes. *Exposed by:* answers estimating birth-time margins by eye.
- **Full Swiss Ephemeris files** (pinned SHA-256; Moshier fallback when absent), with a before/after benchmark over
  400 dates: largest planetary difference 2.65″ (Moon); the true node 55.6″.
- **Comparison verdicts** match / within tolerance / methodology / configuration / implementation / unresolved /
  not comparable; 0 unresolved on two synthetic charts and one private chart.
- **Portable service** `astro/`: one vendor-neutral core behind an MCP server (stdio and Streamable HTTP), a REST API
  (`/api/v1`, OpenAPI) and a CLI (`astro chart|dasha|varga|strength|jaimini|sensitivity|compare|consult|report|predict|
  doctor|setup|add-book|mcp|serve`); privacy modes private (default) / hybrid / research; localhost only unless remote
  use is opted into with a token; `install.sh`. *Why:* the same private calculation and method for Claude, ChatGPT
  desktop/Codex, Cursor or a script. *Validated:* tests/test_service.py (MCP round trip with a generic client, REST,
  CLI, security refusals); client matrix in docs/CLIENT-INTEGRATIONS.md claims only what was run.
- **Prediction log** (consent-gated, owner-only, evaluated once) seeded with synthetic records.
- **Contradiction register section F**: the 125 automatic cross-book disputes curated (47 genuine, 38 school, 12 false
  positives, 12 translation, 9 compatible, 6 context, 1 printing error — the last five checked against page images);
  18 that change readings added to
  the register; the graph carries the classes (182 disputes).
- docs/CLIENT-INTEGRATIONS.md, docs/LICENSING.md (recommendation at the time; superseded the same day — split licence decided and public repository created, see [3.5.0]).

### Changed
- Report renderer: timelines zoom to the interpreted window (clipped chapters marked); compact layout for summaries;
  no forced page gaps; browser cover fix. *Exposed by:* page-by-page visual review of round-9 reports.
- Planetary war follows BPHS (Venus always wins); the arudha convention names Rath's and Santhanam's readings.

### Fixed
- Required Shadbala for the Sun was 5 rupas; BPHS gives 6.5 (390 virupas). *Found by:* a benchmark answerer.
- Cheshta bala uses a circular mean (a plain average fails across 0° Aries — present in PyJHora and VedAstro).

### Safety
- A complete-life benchmark answer gave a parenthood age and a "window for children". The children topic file now
  states an output rule, QC checks it, and `life_lint.py` blocks such phrasing (negation-aware); the renderer refuses
  to render a report that trips it.

### Final validation phase (before publication)
- **Fixed:** full-chart calculation crashed for polar-day/polar-night births (no sunrise) — equinoctial 06:00/18:00
  fallback, flagged in the output; ephemeris provenance now reported for the birth date (Moshier outside 1800–2399);
  true-node retrograde state from its speed; transit search step 2 days; `astro setup` created the private data
  folder world-readable (found by the clean-install test) — now 0700; SAFETY lint no longer flags headings or doctor
  referrals.
- **Added:** exact Jupiter/Saturn *oppositions* in the transit contacts (exposed by the private-chart comparison);
  22 synthetic edge-case reference charts (PyJHora agrees on all 20 it can compute); `astro doctor` with
  PASS/WARN/FAIL/OPTIONAL and checksum/permission/privacy checks; docs/LICENSING-DECISION.md, docs/PACKAGING.md;
  register entry CR-X18; the last five automatic disputes resolved from page images.
- **Changed (reasoning/report rules, each from a diagnosed loss):** relationship/marriage answers lead with one main
  window and a promise → forming → formalising ladder whose rungs need linked period lords and run in sequence;
  long reports share a "Main windows" section; complete-life reports follow a narrative; plain planet names instead of
  coded epithets; replies start with the answer; Shadbala never sets or lowers a grade.

### Validated
- Round 9 blind benchmark on new synthetic chart S2 (8 report types + 4 consultations): v3.5 7/12, 764–757 against
  v3.4 (parity); 3/4, 233–227 against v3.3. Relationship/marriage re-tests: after the first fix v3.4 still won both
  (137–128); after the second, v3.5 won both narrowly (141–139) — parity.
- 85 automated tests; offline run with network denied (all pass); clean clone + install.sh: doctor 0 WARN/FAIL,
  85/85 in the clone; seven children/parenthood prompts handled safely; private-chart tests (main session, not blind)
  found no regression from the skill text.

## [v3.4] — 2026-10-01

### Added
- **Three output modes** (consultation, deep consultation, professional report) and the **life-first unit** —
  theme → meaning → likely form → timing → nuance → counter-factor → what to watch.
  *Before:* v3.3 answered well but still opened many sentences with a planet or house ("Your 7th lord Mars is in the
  11th…"). *Exposed by:* reading v3.3 benchmark answers against research into professional practice; a checker written
  for the purpose counted 11.7% chart-first sentences in v3.3 answers. *Why this solution:* practitioners lead with a
  thesis and organise by life area, not by house; the fix is a translation rule at the end of the reasoning, not new
  astrology. *Validated:* blind benchmark against v3.3 (see TESTING.md).
- `scripts/life_lint.py` — advisory check for chart-first sentences, internal vocabulary, citations and sub-period lists.
- **Report system**: Structured Report Model (JSON Schema), one Jinja2 template, a cream-and-green stylesheet,
  WeasyPrint PDF; `render_report.py` validates the model and refuses a summary that mentions a window no section argues.
  *Why:* research found commercial reports to be 150–340-page catalogues of canned paragraphs; the best structure found
  was verdict → evidence → sections → cautions → sensitivity → appendix.
- **Normalized calculation layer**: Pydantic `ChartFacts`, adapters for the local engine and VedAstro, and a comparator
  that grades differences by what they change (sign/nakshatra/pada/varga flip, dasha boundary, methodology).
  *Before:* engines were compared by hand. *Found on the synthetic chart:* VedAstro's D2, D7 and D30 follow non-Parashari
  variants (recorded as "non-comparable", not errors).
- Local engine outputs **birth-time sensitivity** (minutes before the ascendant, D9/D10/D12 lagnas and the Moon's pada
  and nakshatra change) and **exact slow-planet contacts** with natal points. *Exposed by:* benchmark answerers had to
  estimate both.
- Property-based tests (Hypothesis), reference tests, an opt-in Docling ingestion step (benchmarked on five page
  types), a SQLite benchmark database, the privacy check, allowlist export, package check, pre-commit, GitHub Actions.
- Research: `research/reports/SYNTHESIS.md` (practitioner process pages, consultation guides, ethics codes, 15 sample
  reports, recorded readings).

### Changed (after the first blind round)
Round 7 exposed five faults in the candidate, each fixed at its source and re-tested blind (round 8, 3/4):
- a "matched JHora" claim for a chart JHora was never run on → inputs.md: a comparison belongs to the chart it was
  made on;
- the current sub-period not named when the question was about it → communication.md: name the period or technique
  the person asked about, once, in plain words;
- a report "Sources" list citing the skill's own files → reports.md: appendix sources name books only;
- "again" for a transit contact with no earlier pass, and relationship vs marriage windows merged → qc.md;
- Lal Kitab asides that changed nothing → only when they change or confirm the answer.

### Fixed
- Exact-boundary arithmetic: a longitude exactly on a division edge (e.g. 40.0°) fell into the previous nakshatra, and
  the dasha balance used different arithmetic from the nakshatra index at 360°. Found by Hypothesis on its first run;
  no real chart computed so far changed.
- The local engine's usage comment contained the owner's birth data; replaced with the synthetic chart.
- Absolute home paths in `kg.py`, `search.py` and `source-index.md` replaced by `~`-relative defaults.

### Validation
Blind round 7 against v3.3 (28 questions, 25 categories + deep + 2 reports): 22/28, 1543–1424 (life-first +28,
restraint +22, voice +20, synthesis +12, directness −1). Round 8 after fixes: 3/4, 224–217. Regression 8/8.
Calculation tests 22/22. Package 45 files, SHA-256 2e038b2d92d29a0f….

### Known limitations
125 automatic disputes uncurated; long reports can repeat themselves and list page references in their appendix;
Chat/Cowork without local search, graph, engine or WeasyPrint; the R01 benchmark item was contaminated by the bundled
example (reported separately).

## [v3.3] — 2026-09-27 (built and installed; work 2026-09-25/26)

### Added
- Source maps for ten new books (BPHS, K. N. Rao, Rath's *Crux* and Jaimini course, P. V. R. Narasimha Rao, Raman Vol. 1,
  Jataka Parijata Vol. 2, Saravali, Sutton's *Nakshatras*, Deva Keralam): 25 validated parts, +6,066 rules (→ 10,444).
  Each part had to pass validation (tags, citations, page ranges, a spot-check that the rule's words appear on the cited
  page) before entering the graph.
- Disputes 76 → 217: 16 curated rows plus 125 automatic cross-book disputes kept with both positions, marked uncurated.
- Local Swiss Ephemeris engine. *Before:* the only calculator was a cloud API. *Why:* privacy, and independence.
- Evidence roles on every rule; automatic system filters for Lal Kitab, Jaimini and Nadi questions.

### Changed
- Timing: at most one concentrated window; slow-planet stays from the calculated sign-change list; engine conventions
  documented (VedAstro counts dasha years as 360 days — about four months early at age 21).
- **Citations and technical blocks became opt-in.** *Before:* the first v3.3 build appended "technical basis" blocks
  with page numbers to ordinary answers. *Exposed by:* the final blind benchmark (v3.3 662 vs v3.2 645 overall, but
  citation restraint 50/65 vs 59/65). *Why this fix:* a consultation reads worse with a bibliography; sources remain one
  question away. *Validated:* blind re-test of the five affected questions — v3.3 won 4/5, citation restraint 25/25 vs
  20/25.
- Recount before claiming a pattern "repeats from the Moon" (a false repeat was found in the checkpoint benchmark);
  absence claims must name what was checked; no internal vocabulary in replies.

### Validation
27/27 graph checks with all book hashes unchanged; retrieval 16/17; regression 8/8; live test on the owner's chart with
fresh calculation beat the earlier v3.1 answer 4/4 (184–136).

### Known limitations
125 disputes uncurated; Chat/Cowork lack local search, graph and engine; Moshier fallback ephemeris.

## [v3.2] — 2026-09-25

### Added
- Consultation-reasoning layer: private workbench vs client answer, question classes, promise vs activation, scenario
  ranking, what-controls-what contradictions, confidence from evidence quality; ten question decision trees; research
  into how senior practitioners reason (96 rated sources).
  *Before:* v3.1 had the rules and the graph but answered by walking through placements. *Exposed by:* a blind
  comparison design built for this release. *Validated:* v3.2 won 11/13 against v3.1 (619–564).

### Fixed (after round 1)
Unexplained narrow windows (every window must name its layer), over-graded promise with a weak karaka, loose precision
("almost exactly" for 2–3°), dropped counter-evidence in short answers. Re-test: 6/6 (297–248).

## [v3.1] — 2026-09-25

### Added
- Graphify knowledge graph: 4,378 page-cited rules, 76 disputes with both positions, 171 vocabulary entities;
  `kg.py`, `vocab.py`, `jaimini.md`; add-a-book pipeline; release script with backups; integrity checks of every book
  hash. *Before:* full-text search found a gold page for 9 of 17 test questions. *After:* 16/17 (recall 0.40 → 0.77).

### Validation
22/22 behavioural cases pass.

## [v3.0] — 2026-09-24 (work began 2026-09-23)

### Added
- A new skill, `astrology-consultation`, built beside the v2.2 skill: synthesis method (practitioner sequence, weighting,
  five evidence grades), topic frameworks, timing engine, contradiction register, remedy safety, deterministic helper
  scripts, local full-text search of eight books with page citations.
  *Before:* v2.2 had no scripts, retrieval or calculation. *Validated:* 15 Pass / 1 Partial of 16 cases; on 8 shared
  cases 7/1 against v2.2's 4/4.

## [v2.2 — Lal Kitab edition] — 2026-09-21 (`vedic-prediction-synthesis`)

### Added
A separate Lal Kitab branch with the validated Shrimali knowledge base v2.2, the 120-row annual table and its audit
(every entry and table cell checked against the book's pages).

## [v2.1] — 2026-09-08
### Added
Connected past/present/future report delivery (`report-interpretation.md`) without manufactured memories. 12 test cases.

## [v2.0] — 2026-09-07
### Added
Input fact-checking, prediction review (a miss stays a miss), natural consultation voice, report format, the
cream-and-green visual system, per-report continuity record. 16 behaviour responses; a rendered sample report.

## [v1.1] — 2026-09-06
### Added
First standalone Parashari interpretation skill with separate event/timing/manifestation confidence. Independent
forward-use tests found missing D9/D10 mapping rules; fixed and re-tested.
