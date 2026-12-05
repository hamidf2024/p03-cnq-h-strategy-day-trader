# Free routes to scientific papers, for any field (2026-12-05)

**Owner's request (2026-12-05):** "regarding free data sources for scientific papers, check project 9, to add whatever in
you list, so in future in any field we can access more scientific papers".

**What Project 9 used** (its Stage BBB machine-learning review, 5 Dec 2026, 220 sources including 23 theses):
- OpenAlex searches, within OpenAlex's free allowance;
- arXiv through alphaXiv, which is also how its four full-text reads were done;
- general web search.

It kept a source list (`research/stage_bbb/ML2_REVIEW_SOURCES_2026-12-05.tsv`: strand, authors, year, title, venue,
URL) and tagged every source as "read in full" or "seen, not read". Its links came from these sites: doi.org 140,
arxiv.org 43, openalex.org 25, PMLR and OpenReview 4 each, plus theses on Zenodo, Lancaster ePrints, MIT DSpace and LUT.

**What Project 3 used until now:** web search and page fetches. Most of the 216 verified papers of docs/73 were
checked on arXiv abstract pages, publisher pages, PubMed Central, MDPI, RePEc/IDEAS and Crossref records. The arXiv
API, Semantic Scholar, Crossref and OpenAlex APIs were blocked for direct calls, and Google Scholar could not be
searched.

**From now on, both projects use the combined list below.** Every route marked "tested" was checked on 2026-12-05 with
one small query.

## 1. Connectors (the reliable routes in a Claude session; all tested 2026-12-05)

| Route | Coverage | What it gives | Notes |
|---|---|---|---|
| **OpenAlex** (connector, also the `paper-search` skill) | 250M+ works, every field; papers, preprints, books, datasets, **theses** (type `dissertation`) | Keyword, semantic and Boolean (OQL) search; full records with abstract, open-access link and citations; citing/cited/related works; **reference checking** (`resolve_references` verifies a bibliography); full-text search over about 100M works (`search_in: fulltext`); counts by year, journal, institution | Free allowance. `preview: true` gives counts cheaply. Best first stop for any field and for novelty searches |
| **alphaXiv** (connector) | about 2.5M arXiv papers: computer science, mathematics, physics, statistics, quantitative finance and biology, electrical engineering | Ranked discovery; **full text** of a paper (`get_paper_content`); questions answered from the PDF; researcher lookup | Not for biomedical or clinical journals |
| **SciSpace** (connector) | 280M+ papers, every discipline | Natural-language search with filters (`year:`, `citations:`, `oa:true`, `pdf:true`, `top:true`); full record (`fetch`); data extraction across papers (methods, sample size, results) | Cite with the SciSpace page link |
| **PubMed** (connector) | Biomedical and life sciences | Search with field tags; metadata; **full text of open-access PMC articles**; related articles; lookup by citation; ID conversion (PMID, PMCID, DOI) | Biomedicine only |
| **bioRxiv / medRxiv** (connector) | Biology and medicine preprints | Preprints by date range and category, details by DOI, published versions, funder search | No keyword search |
| **Firecrawl research** (connector) | PubMed, bioRxiv, medRxiv, arXiv and other scientific sources | Natural-language paper search; citation-graph expansion from anchor papers; **full-text passages** where licensed | Billed per request |
| **Firecrawl scrape and search** (connector) | Any public page | Reads one known page or PDF (a DOI landing page, an SSRN abstract, a thesis PDF in a repository); web search restricted to research sites or PDFs | Billed per page or request. Free and open-access pages only |
| **Clinical Trials, ChEMBL** (connectors) | Trial registry; bioactive molecules | Structured domain data that papers cite | For medical and chemistry work |
| **Web search and fetch** (built in) | The open web | Finds papers by title; reads arXiv, PMC, MDPI, RePEc/IDEAS, university repository and publisher open-access pages | Worked for most of docs/73's ledger |
| **Owner's Chrome** (Claude in Chrome) | Pages the owner can open | Reads public pages and the owner's own private GitHub repositories (used to read Project 9's files) | Only for reading. Never to get round a paywall, and never to scrape market data |

## 2. Direct APIs from the session's shells: blocked (tested 2026-12-05)

From both the cloud workspace and the Mac's sandboxed shell, these returned no connection, or 403 for arXiv on the Mac:
- OpenAlex API, Europe PMC, Crossref, Semantic Scholar, arXiv export API, Unpaywall;
- DOAJ, DBLP, CORE, Zenodo, HAL, OSF, NCBI E-utilities, bioRxiv API.

**Do not route around this.** Use the connectors in section 1.

If the owner wants scripts to call these APIs directly (for bulk downloads of records, never of copyrighted full texts
beyond their licence), the owner can allow these hosts under Settings > Capabilities:
- api.openalex.org, api.crossref.org, api.semanticscholar.org, export.arxiv.org;
- www.ebi.ac.uk (Europe PMC), api.unpaywall.org, api.core.ac.uk, eutils.ncbi.nlm.nih.gov, zenodo.org.

Each has a free tier. Some (CORE, and Semantic Scholar for higher limits) need a free key, which the owner would enter
himself.

## 3. Free sites to reach through web search, Firecrawl scrape or the owner's browser

**General:**
- Semantic Scholar (site), Internet Archive Scholar (scholar.archive.org), BASE (base-search.net);
- CORE (core.ac.uk), DOAJ (open-access journals), Europe PMC (site);
- the Unpaywall browser extension, for the owner, to find legal free copies;
- Google Scholar, by the owner in the browser only (no automated searching).

**By field:**

| Field | Places to look |
|---|---|
| Finance, economics | SSRN, RePEc / IDEAS / EconPapers, NBER working papers (many free), central-bank and BIS working papers, arXiv q-fin |
| Computer science, machine learning | arXiv/alphaXiv, OpenReview, PMLR (ICML, AISTATS, COLT), NeurIPS proceedings, JMLR, ACL Anthology, CVF Open Access, DBLP (to find versions) |
| Mathematics, physics, statistics | arXiv/alphaXiv, Project Euclid open-access titles, HAL |
| Biomedicine, life sciences | PubMed/PMC, Europe PMC, bioRxiv/medRxiv, ClinicalTrials.gov |
| Chemistry, materials | ChemRxiv, ChEMBL, OpenAlex with `open_access_only` |
| Engineering, energy | OpenAlex, SciSpace, arXiv eess, TU Delft / MIT / ETH repositories |
| Social sciences, psychology | OSF Preprints, SocArXiv, PsyArXiv, SSRN |
| **Theses** | OpenAlex (`types: dissertation`), OATD (oatd.org), NDLTD, DART-Europe, university repositories (DSpace, ePrints), Zenodo |
| Code and data behind papers | GitHub, Zenodo, Papers with Code archives, Hugging Face |

## 4. How to use them in a review (project rule from now on)

1. **Start broad:**
   - OpenAlex keyword or semantic search (`preview: true` first to size the query);
   - SciSpace for a natural-language question;
   - alphaXiv `discover_papers` for arXiv fields;
   - PubMed or Firecrawl research for biomedicine.
2. **Expand:**
   - OpenAlex `list_citations` (citing, references, related) and Firecrawl research "related papers";
   - theses through OpenAlex `types: ["dissertation"]` and the repositories above.
3. **Read in full when the result matters:**
   - alphaXiv `get_paper_content` (arXiv), PubMed full text (PMC open access), Firecrawl research passages;
   - otherwise the open-access link that OpenAlex returns (`oa_url`), fetched or scraped.
4. **Verify the bibliography:**
   - run OpenAlex `resolve_references` on the final reference list;
   - keep the ledger tags: [V] seen this session, "read in full", [K] from memory and not counted.
5. **Keep a source list in the repository**, as Project 9 does: a TSV with field or strand, authors, year, title,
   venue, URL, route, and seen or read. Then count verified sources from it.
6. **Novelty searches:** record each query, date and route.
   - "Not found" means not found with these routes on that date.
   - OpenAlex full-text search plus alphaXiv plus SciSpace now cover most of what was blocked on 2026-12-03.
7. **Legal limits:**
   - free and open-access copies only (publisher open access, author copies, preprints, repositories);
   - no shadow libraries;
   - no getting round paywalls or terms of use;
   - quotations kept short.

Tested on 2026-12-05 with one small query each:
- **OpenAlex:** query sized with a preview.
- **alphaXiv:** 17 papers on path signatures and regime detection.
- **SciSpace:** 3 papers on Hawkes contagion, including Aït-Sahalia et al.
- **PubMed:** 111 hits on critical slowing down.
- **Firecrawl research:** the signature-MMD test papers, with licensed full text.
