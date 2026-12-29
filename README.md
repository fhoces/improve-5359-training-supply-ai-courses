# Improvement of "Training Supply for the Green and AI Transitions: Equipping Workers with the Right Skills" (OECD)

OECD (2024), Getting Skills Right series, OECD Publishing, Paris, https://doi.org/10.1787/7600d16d-en.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the report
by the census project, that rebuilds the US course registry the report used as it stood in November 2023, from the registry's public record
history, and counts the records with AI content with the report's keyword method. The rebuilt share is 1.47 percent against the printed 0.6
percent: a miss. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The report**: https://doi.org/10.1787/7600d16d-en. The authors published no code and no course data. Section 2 of the report in this
  repository lists the places searched. The AI keywords are in Annex B, Table A B.2 of the report: save the report as plain text and give its
  path to the scripts.
- **US course records** (public, no key or sign-in): Credential Engine's Credential Registry, https://credentialengineregistry.org/ce-registry/.
  The report used an export that Credential Engine made for the OECD in November 2023; that export is not public.
- **Australia, Germany and Singapore**: the report's data for these countries come from their data holders (NCVER, DIPF, SkillsFuture
  Singapore) and are not rebuilt here.

## Running

Python 3.11 or later, standard library only. From `improved/`:

    python3 code/fetch_registry.py inputs pages        # records now in force and deleted records, about 470 MB
    python3 code/fetch_registry.py inputs revisions    # old versions of records in force in November 2023
    python3 code/run_all.py inputs <report text file>  # the count; writes out/
    python3 test/test_units.py
    python3 test/test_population.py inputs
    python3 test/planted.py inputs <report text file>

The registry changes every day, so a new download will differ from the files listed in `improved/inputs/SOURCES.tsv` (downloaded 28 December 2026).
