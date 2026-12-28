# How this research paper was made and published (guide, 2026-12-28)

This is the record of what we did, in order, to take d8lang from an idea to a published, citable technical report in
one night, and why each step and each service was needed. Use it as a checklist for the next paper.

## 1. Research question and rules
- Question (Murat, 01:24): prove that d8lang saves enough tokens. Rules: everything open source (MIT), public on
  GitHub, generic (no model-specific logic), honest reporting including negative results.
- Why: a claim that cannot be checked is worth nothing to readers or employers. Open code + data descriptions + a fixed
  protocol let anyone re-run and verify.

## 2. Literature first
- Claude and Grok researched prior work (inter-agent languages, prompt compression, terse reasoning, debate
  efficiency, agent protocols). Result: docs/related-research.md.
- Why: to know what is already known (so we do not claim old ideas as new), to pick the strongest baseline (terse
  English, not plain English) and to cite properly.

## 3. Study protocol (pre-registration)
- docs/PREREGISTRATION.md: hypotheses, arms (English, terse English, D8, ledgers), the primary measure (total tokens per
  debate), everything else we measure, fairness rules (several encoder models, two tokenizer families, atoms checked
  by code, blinded quiz), statistics and exclusion rules, all written BEFORE the confirmatory run.
- Why: deciding the analysis in advance prevents choosing the numbers that look best afterwards. Tonight's numbers are
  labelled PILOT for that reason.

## 4. Theory and proofs
- docs/THEORY.md: a token-cost model with five theorems (reading dominates, codebook break-even, atom ceiling, claim
  ledger, aliases), each with a proof.
- Independent review: Grok checked every theorem and found real corrections (sequential rounds, price vs token units,
  means vs medians, write savings for aliases). They are recorded, not hidden.
- Proof tests: d8lang/theory.py + tests/test_theory.py check every closed form against a brute-force simulation over
  thousands of settings, so an algebra mistake fails a test.
- Why: measurements show what happened on our data; proofs show why, and predict when it will or will not work.

## 5. Measurements (pilot)
- Corpus: 20 real debate turns from 8 debates, picked by a fixed hash order (no cherry-picking), kept private
  (internal content), only statistics published.
- Tools (all in tools/): count_tokens.py (tokenizers), b05_eval.py (per message), b05_alias.py (aliases),
  b05_ledger.py (claim ledger), encode.py (one fixed prompt for every encoder model), multi_eval.py (pooled results),
  figures.py (graphs), build_paper.py (HTML + PDF).
- Test A: where prompt tokens go (105 real calls). Test C: claim ledger vs full history. Multi-encoder run: six
  models from four vendors rewrote every turn with the same prompt.
- Atom guard (d8lang/atoms.py): code that restores any dropped citation, number or tag, with tests.
- Why several models: if only the codebook's author encodes, the result may be that model's style. It was worth it:
  the gain held for Claude models and Grok but not for DeepSeek and a local Qwen model, an important finding.

## 6. Writing the paper
- paper/paper.md: abstract, introduction, related work, model, method, results, discussion, limitations,
  conclusion, credits, references, appendices (proofs, proof tests). Four figures generated from the data.
- Fact check: Grok compared every number in the paper with the raw data and found wrong values (debate count),
  overclaims (what the guard covers) and wrong reference titles. All fixed before release.
- Authors and credits: paper/AUTHORS.md and CITATION.cff list Murat A. Genc, Claude, Grok and Gemini with model
  versions; every model that produced results is credited with how much it did. Only models that actually produced
  results are credited.
- Why a PDF: it is the standard, fixed format reviewers, employers and archives expect; it looks the same everywhere.

## 7. Safety checks before publishing
- All tests pass (python3 -m unittest discover -s tests).
- Secret scan (gitleaks) finds no keys or tokens; no personal data, no private debate text in the repo.
- Why: a public repo is copied and indexed within minutes; a leaked key or private text cannot be taken back.

## 8. Publishing: what each service is for
| service | what it does | why we needed it |
|---|---|---|
| GitHub (github.com/muratagenc/d8lang) | hosts the code, data descriptions, protocol, paper source and PDF; every change is a dated commit | open source and reproducible: anyone can read, run and check everything; history shows who did what and when |
| GitHub release `report-v0.1` | a frozen, named version with the PDF attached | gives one exact version to cite; triggers Zenodo |
| Zenodo (CERN, EU-funded) | permanent archive of the release; issues a DOI | a DOI is the standard permanent, citable ID for research. It stays valid even if GitHub changes, timestamps the work as ours, and is indexed by scholarly search engines |
| .zenodo.json | tells Zenodo the title, authors, license, keywords and that this is a technical report | without it Zenodo files the work as "software" with guessed metadata |
| CITATION.cff | the "Cite this repository" button on GitHub | readers get a ready-made citation |
| PyPI (pypi.org/project/d8lang) | installs the library with `pip install d8lang` | others can use the code directly |
| LinkedIn (draft via PhoneLink) | announces the publication | reach; Murat posts it himself |
Zenodo setup (one time, Murat): log in with GitHub at zenodo.org, open Account -> GitHub, switch the repository ON.
After that every GitHub release gets a DOI automatically.

## 9. What this publication is and is not
- It is a **technical report / preprint**: public, permanent, citable, but **not peer reviewed**.
- Next steps for a peer-reviewed version: run the confirmatory study exactly as in the protocol (more turns, all
  encoders complete, quality quiz, wall time, statistics); then submit to arXiv (needs an account and possibly an
  endorsement; arXiv does not accept AI authors, so AI contributions go into the acknowledgements) and to a workshop
  or conference on LLM agents. Check each venue's AI-authorship policy.
- Each new version: new GitHub release (report-v0.2, ...) -> new Zenodo version with its own DOI, plus a "concept
  DOI" that always points to the newest version.

## 10. Checklist for the next paper
1. Question + rules (open source, honest reporting).
2. Literature search, related-work notes.
3. Protocol written before the real run.
4. Theory with proofs, independent review, proof tests.
5. Fixed, unbiased sample; tools in the repo; several models and tokenizers.
6. Paper with figures from code; independent fact check of every number.
7. Credits for every contributor, with versions.
8. Tests + secret scan.
9. GitHub release with PDF -> Zenodo DOI (check the DOI resolves).
10. Announcement draft; next version plan.
