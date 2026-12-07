=========
changelog
=========

0.2.2 (2026-12-07)
------------------

- **Fixed**: Lazy-load ``assemble_all`` / ``assemble_edition`` via PEP 562 ``__getattr__`` in ``geometor.cusa.__init__`` so importing ``geometor.cusa`` (e.g. in Sphinx ``docsrc/conf.py`` on GitHub Actions) does not eagerly pull in build-time ``photon_platform.publish.folio_assemble`` helpers.

0.2.1 (2026-12-06)
------------------

- **Publication-Grade Authorial Title Parity & Zero-Table Provenance**: Restored Nicholas of Cusa's exact Latin rubrics from Paolo Rotta's 1913 archival folios (``0049``–``0214``) onto all 21 ``la.rst`` tracks of *De Docta Ignorantia* and all 4 treatises of *De Mathematicis Complementis* (removing English headings and ``— Latin (1440 / 1514–1913)`` suffixes from Latin tracks), paired with faithful direct English translations on ``index.rst`` (moving modern commentary glosses cleanly into ``:excerpt:``, ``summary.rst``, and ``notes.rst``).
- Upgraded ``geometor.cusa.assemble`` to emit compact zero-table ``.. container:: provenance-colophon`` blocks via ``render_provenance_colophon`` and preserve clean ``docsrc/sources/`` without legacy ``_stats.rst.inc`` includes.
- Verified with ``publish assemble --check`` (``diffs=[]``), ``publish audit-book --strict`` (``0`` issues), title-parity audit (``0`` issues), ``pytest`` (25 passed), ``ruff`` (0 issues), and clean Sphinx build (0 warnings).

0.2.0 (2026-12-05)
------------------

- **Source-First Archival Scan Pipeline (*De Docta Ignorantia*, Rotta 1913 — McGill Klibansky Copy)**:

  - Added complete ``resources/de_docta_ignorantia/`` source tree backed by 244 visually vetted archival scans (``0001``–``0244``) from Internet Archive ``McGillLibrary-rbsc_klibansky_nicolai-cusani-de-docta_B765N53D61913-20860``, complete with ``folio_map.json``, ``structure_map.json`` (all 244 folios classified, 3 declarative ``.. collection::`` containers, and 21 canonical bilingual units), extracted original GEOMETOR English translations (``en/``), analytical summaries (``summaries/``), editorial commentary (``notes/``), and Latin title page (``apparatus/title-la.rst``).
  - Implemented deterministic ``src/geometor/cusa/assemble.py`` (discovered automatically by ``publish assemble``) compiling 100% of ``docsrc/de_docta_ignorantia/`` directly from ``resources/de_docta_ignorantia/`` with mid-page chapter slicing, cross-folio de-pagination, multi-page footnote merging (``#f0153_1`` across folios ``0153``–``0154``), footer-only 4-digit ``:folios:`` provenance badges (zero inline ``.. folio::`` directives), and per-unit **Archival Folio Provenance** tables in ``notes.rst``.
  - Deterministically inverted Cusa's 5 cropped 1913 geometric diagrams (``0076.g1.png``, ``0077.g1.png``, ``0077.g2.png``, ``0079.g1.png``, ``0079.g2.png``) into dark-mode ``archival-plate`` PNGs inside ``liber_i/cap_{13,14,15}/`` alongside the 9 exact symbolic ``.euclid-graphic`` SVGs in ``docsrc/_static/figures/``.
  - Transparently recorded 4 non-codex folios (``0011``, ``0032`` in Rotta's Italian *Prefazione*; ``0139``, ``0140`` in *Liber II, Caps. VII–VIII*) as ``status: blocked`` (``transcription_blocked: true``) while verifying 100% transcription completeness across all 55 folios of the 21 assembled codex chapters.
  - Added universal container ``summary.rst`` tracks across both books (``de_docta_ignorantia/{,liber_i/,liber_ii/}summary.rst`` and ``de_mathematicis_complementis/summary.rst``), curated ``:excerpt:`` metadata on all 25 codex units, canonical ``:ref:`Euclid VI.13 <euclid:VI.13>``` InterSphinx linkage in the glossary, live ``docsrc/sources/**/_stats.rst.inc`` assembly metrics, and cold-rebuild byte-for-byte parity tests in ``tests/test_assemble.py``.

0.1.5 (2026-11-15)
------------------

- Rebuilt codex documentation with ``photon-platform/publish`` ``v0.4.6`` so every inline ``.euclid-graphic`` SVG carries explicit ``viewBox`` pixel dimensions, per-diagram scoped ``<style>`` rules, and Nocturnal Codex dark/light theme parity.

0.1.4
-----
*2026-11-15*

- Ensure canonical GEOMETOR ``logo.png`` and ``favicon.ico`` brand assets are provisioned in ``docsrc/_static/`` and rendered in site headers and browser tabs.

0.1.3
-----
*2026-11-14*

- Standardized top-level ``About`` page (``docsrc/about/index.rst`` promoted to top header ``:order: 10``) with the three-pillar GEOMETOR semantic-extraction mission and archival provenance; retired ``docsrc/mission/`` stubs cleanly into Home and ``About``.

0.1.2
-----
*2026-11-14*

- Standardized Book Title Page, top-level Header Navigation (``Book``, ``People``, ``Bibliography``, ``Usage``), Reader's Guide (``docsrc/usage/``), featured Author/Translator profiles in ``People``, and English structural terminology.

0.1.1 (2026-11-13)
------------------

- **added**: Added track-aware primary-source folio map (``resources/cusa/folio_map.json``) resolving 248/248 folio directives and 20/20 header badges to verified Latin and English text loci across *De Docta Ignorantia* and *Scripta Mathematica*.

0.1.0 (2026-11-12)
------------------

Initial scholarly edition and exact symbolic modeling release of ``geometor-cusa`` (*De Docta Ignorantia* [1440] & *Scripta Mathematica* [1445–1459]):

* **4-Track Synchronized Book Codex** (``docsrc/de_docta_ignorantia/``, ``:layout: book``):

  - **Unit I — Maximum & Learned Ignorance** (``Dedicatio``, ``I.1–4``, ``Epistola auctoris``): Comparative proportion, the Absolute Maximum, polygon-in-circle exhaustion (``I.3``), and the *coincidentia oppositorum*.
  - **Unit II — Mathematical Signs & Transsumption** (``I.11–12``): Epistemic privilege of mathematical symbols and Cusa's three-step method of transsumption (*positio finita → transsumptio in infinitum → transitus in simplex maximum*).
  - **Unit III — Coincidence of Infinite Figures** (``I.13–15``): Coincidence of the infinite circle and tangent arc with the straight line, collapse of the flattening triangle onto the base line, and unity of the infinite line, triangle, circle, and sphere (restoring two Rotta 1913 homeoteleuton omissions via Paris 1514 / Basel 1565 and Klibansky's collation).
  - **Unit IV — The Infinite Line & Infinite Sphere** (``I.16–23``): The infinite line as *essentia* and *mensura* of all figures, participation of rectitude, Trinitarian *complicatio*/*explicatio*, and the infinite sphere (*centrum cum circumferentia coincidit*).
  - **Unit V — Perspectival Cosmology & Mathematical Complementa** (``II.11–12`` + *De Geometricis Transmutationibus* 1445, *De Mathematicis Complementis* 1453, *De Mathematica Perfectione* 1458, & *Aurea Propositio in Mathematicis* 1459): Decentered universe, relativity of motion, moving Earth, *sesquiquarta* rectification, and the fifth-order Snellius–Cusa law.

* **Exact Symbolic Geometry Engine & Interactive ``.euclid-graphic`` SVGs** (``src/geometor/cusa/``):

  - Exact SymPy ``geometor.model`` constructions (``auto_intersect=False``, zero ``sp.Float``) for coaxial tangent circle pencils and Möbius circle inversion (``coincidentia_circle_line.py``), Rational Trigonometry flattening triangles and Triple Quad Formula vanishing (``coincidentia_triangle_line.py``), regular polygon exhaustion, 1445 *sesquiquarta* rectification (:math:`\pi_{\text{Cusa}} = \frac{24\sqrt{21}}{35}`), and 1458–1459 *Aurea Propositio* fifth-order Maclaurin series residual (:math:`\theta^5 / 180`) (``polygon_exhaustion_and_complementa.py``).
  - Nine dark/light theme-adaptive ``.euclid-graphic`` SVGs in ``docsrc/_static/figures/`` and three runnable symbolic demonstration scripts in ``demos/``.

* **Cross-Corpus Concordance & Scholarly Apparatus**:

  - Comprehensive concordance linking Cusa's chapters and theorems to ``plato``, ``aristotle``, ``proclus``, ``aquinas``, ``hoenen``, ``pacioli``, ``durer``, ``kepler``, ``archimedes``, ``casey``, ``wildberger``, and ``klein``, paired with SHA-256 ``sources_manifest.json``, ``glossary.json``, ``persons.json``, and ``citations.json``.
