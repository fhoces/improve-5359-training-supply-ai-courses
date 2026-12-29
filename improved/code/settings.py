"""Every choice the report leaves open, one switch each, with its place in the report (see log/frozen.txt)."""

# Page 20: "only information about learning opportunities is used"; the registry's CTDL type for it.
POPULATION_TYPE = "ceterms:LearningOpportunityProfile"

# Page 20: "exported by Credential Engine in November 2023"; the day is not printed. End of the month chosen.
CUTOFF = "2023-11-30T23:59:59Z"
CUTOFF_DIAGNOSTIC = "2023-11-01T00:00:00Z"

# Title and description as they stood at CUTOFF ("revision") or as they stand today ("current", diagnostic).
TEXT_AT = "revision"

# Page 20, Table 2.1: course title and course description are the text fields of the US data.
FIELDS = ["ceterms:name", "ceterms:description"]

# Page 20: lowercase and removal of punctuation. Collapsing white space is our choice.
LOWERCASE = True
COLLAPSE_SPACE = True

# Page 21 ("wind" matched "window"): substring search. "word" is the diagnostic.
MATCH = "substring"

# Page 21: "bee colony" removed from the final data after the validation step.
DROP_KEYWORDS = ["Bee Colony"]

# Page 20: duplicates kept. No lifecycle filter (none named).
REGISTRY = "https://credentialengineregistry.org/ce-registry"
PER_PAGE = 500
