# Improvement report: share of US training opportunities with AI content, rebuilt from the public course registry

| | |
|---|---|
| Study | Training Supply for the Green and AI Transitions: Equipping Workers with the Right Skills (Getting Skills Right) |
| Authors | OECD, 2024 |
| Version used | The report as published, https://doi.org/10.1787/7600d16d-en |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 4 of 6: the chain runs from public files and the main number misses; mark "registry of a later date, rebuilt to November 2023 from its public record history" |
| Date | 28 and 29 December 2026 |
| Done by | Claude Opus, under the census project's improvement protocol |
| Cost | 5.79 dollars at API list prices: 3.14 for the searches, the code and its checks and 2.65 for the second check and this repository |

## 1. Summary
The report finds that 0.6 percent of US training opportunities (189 of 32 307) mention AI in their title or description, but it publishes no code, no data and no match rule. The US data come from Credential Engine's Credential Registry, which is public, and the AI keyword list is printed in Annex B; this improvement rebuilds the registry as it stood in November 2023 from its public record history and runs the report's keyword method on it. The rebuilt share is 1.47 percent (162 of 10 984 records), a miss. The rebuilt registry holds only about a third of the records the report counted for November 2023. The keyword "BERT" alone matches 78 records (inside "Albert"), where the report prints none for the US, and the report does not say how such matches inside other words were kept out.

## 2. What the authors published
The report (text, tables and annexes). Annex B, Table A B.2 prints the AI keywords (283 rows) with the number of matched courses by keyword and country. No code, no course data, no match rule beyond the description on pages 20 and 21.
Searched on 28 December 2026: GitHub repositories by title and by subject (nothing); DataCite by title, authors and DOI, which covers Harvard Dataverse, openICPSR, Zenodo, Dryad, Mendeley Data and figshare (nothing). At the census score (22 December 2026): Zenodo, Hugging Face and a web search (nothing). The OECD publication page and its "Support materials" page refuse automated requests and were not read; they can be opened in a browser.

## 3. What was improved
A download step (`code/fetch_registry.py`) that takes from Credential Engine's public registry API, with no key and no sign-in, every learning opportunity record now in force, every record deleted since, and for each record of November 2023 that changed later, the version of the record that was in force at the end of November 2023.
A counting step (`code/run_all.py`) that rebuilds the November 2023 population (records created by the cutoff and not deleted by then), reads the AI keywords from the report's Annex B at run time, cleans text as page 20 describes (lowercase, punctuation removed), and counts the records whose title or description contains a keyword. It writes the share, the count, the population, the keyword hits against the printed US column, and diagnostics.
Every open choice is a named switch in `code/settings.py`, with its page in the report.

## 4. How it was checked
- Main number (the share, page 67): ours 1.47 percent against 0.6. Rule: within 4 percent and rounds to 0.6. Failed.
- Count of AI-related records: ours 162 against 189. Failed.
- Population (page 21): ours 10 984 against 32 307. Failed.
- Keyword hits by keyword against the US column of Table A B.2 (diagnostic, `out/keywords-us.tsv`): 190 hits against 240. "BERT" alone gives 78 records against 0 printed: found inside place and person names such as Albert Lea. Robotics and remote sensing come close (for example 11 against 12); "artificial intelligence", "machine learning" and "data mining" fall well short (10 against 41, 17 against 37, 10 against 39).
- Diagnostics, one switch each (`out/diagnostics.txt`): whole-word match 0.73 percent (80 records); today's text 1.47 percent; cutoff 1 November 2023 1.51 percent; every record in force today 1.25 percent. None of them gives 0.6.
- Record types created by the end of November 2023 and still in the registry: 59 percent learning opportunities, 41 percent courses, 0.4 percent programmes, against 65, 35 and under 1 percent printed for the export (page 20). The rebuilt registry differs from the export in its mix as well as in its size.
- Unit tests on small hand-made records (cleaning, matching, the date rule, the choice of version): 15 of 15 pass.
- Four planted errors (no date rule, wrong record type, title only, case-sensitive match) each change the result. The test of the wrong record type is weak: only deleted courses were downloaded, so it compares with 145 records.
- An independent recount of the population from the downloaded pages (`test/test_population.py`) must give the same set of records as the chain: 10 984, of which 52 were deleted after the cutoff. It was added in the second check, after an error planted there (the deleted records dropped in silence) passed every other test.
- The whole chain was run again from a clean copy and gave the same outputs.
- Second check, by a separate agent: its own code, written from the frozen choices and the report before it opened this code, gave the same 162 of 10 984 (1.47 percent). Every one of the 5 514 old versions used carries the time of its own event, so each is the state after that event. The 52 deleted records hold no AI match, so the rule for them does not move the number.

## 5. What it does not do
It does not reproduce the November 2023 export that Credential Engine made for the authors. Records removed from the registry without a trace since then cannot be recovered: the list of deleted records ends in March 2025, and the rebuilt population is about a third of the printed one. The registry does not serve old versions of deleted records; for those 52 records the last stored text is used. It does not rebuild the other three countries (their data are not public, or were matched by the data holder) or the green keyword counts.

## 6. Choices the paper does not state
- Day of the export: the report says "November 2023"; the end of the month is used (diagnostic: 1 November).
- Record type: the registry's "learning opportunity profile", for the report's "learning opportunities" (page 20).
- Text: title and description, as they stood at the cutoff (diagnostic: today's text).
- Punctuation is deleted, not replaced by a space; runs of white space are collapsed (our choice).
- Match: a keyword found anywhere in the text, as the "wind"/"window" passage on page 21 implies (diagnostic: whole words only).
- "Bee Colony" dropped (page 21). Duplicates kept (page 20). No filter on the status of a record.
- Records deleted after the cutoff, whose old versions the registry does not serve: their last stored text is used (52 records, none of them an AI match).
Details: `log/frozen.txt` and `out/choices.tsv`.

## 7. How to get the data
Credential Engine's Credential Registry, public API at https://credentialengineregistry.org/ce-registry/, no key and no sign-in. `code/fetch_registry.py` downloads about 470 MB of pages and about 5 600 old versions of records. `inputs/SOURCES.tsv` lists each file used, with its address, date of download (28 December 2026) and checksum. The registry changes every day, so a later download will differ. The AI keywords are read from the text of the report (Annex B, Table A B.2): the reader saves the report as plain text from https://doi.org/10.1787/7600d16d-en and gives its path. The repository holds no data.

## 8. How to run it
Python 3.11 or later, standard library only. From the folder `improved/`:
- `python3 code/fetch_registry.py inputs pages`, then `python3 code/fetch_registry.py inputs revisions` (downloads).
- `python3 code/run_all.py inputs <report text file>` (the count; writes `out/`).
- Tests: `python3 test/test_units.py`; `python3 test/test_population.py inputs`; `python3 test/planted.py inputs <report text file>`.
- Optional diagnostic of record types by creation date: `python3 code/diag_population.py inputs`.

## 9. Files
- `improved/code/`: `settings.py` (every open choice), `fetch.py` (plain download helper), `fetch_registry.py` (download), `population.py` (the November 2023 population and the text of each record at that date), `keywords.py` (reads Table A B.2), `count.py` (cleaning, matching, counting), `run_all.py` (the whole count), `sources.py` (writes `inputs/SOURCES.tsv`), `diag_population.py` (diagnostic).
- `improved/test/`: unit tests, the independent recount of the population, planted errors.
- `improved/out/`: `main.txt`, `checks.txt`, `choices.tsv`, `diagnostics.txt`. `keywords-us.tsv` is written when the count runs; it repeats the printed counts by keyword, so it is not included.
- `improved/log/`: `frozen.txt` (the choices written before any count) and `diag-population.txt`.
- `improved/inputs/SOURCES.tsv`: the list of downloaded files with addresses and checksums (the files themselves are not included).

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
