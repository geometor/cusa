:order: 40
:layout: book
:type: notes
:title: Chapter III. That Precise Truth Is Incomprehensible — Notes
:breadcrumb_title: Chapter III
:canonical_id: DI I.3
:original_id: DI I.3
:excerpt: Because finite intellect stands to indivisible truth as an inscribed polygon stands to a circle, multiplying polygon angles endlessly never attains exact equality with the circle.
:folio: 0055
:folios: 0055, 0056
:page: 7
:tracks: English: index | Latin: la | Summary: summary | Notes: notes

.. _cap_03-notes:

===========================================================
Chapter III. That Precise Truth Is Incomprehensible — Notes
===========================================================

.. rubric:: Exact Symbolic Reconstruction, Latin Philology & Canon Reception · DI I.3 (1440)

.. picture:: /_static/figures/cusa_polygon_exhaustion.svg
   :alt: Chapter III. That Precise Truth Is Incomprehensible
   :caption: Book I, Chapter 3 — Inscribed Regular Polygons P_3, P_4, P_6, P_8, P_12 in Unit Circle C: Monotonically Increasing Apothem r_n = cos(pi/n) -> 1 Without Finite Identity Between Polygon and Circle.

I. Exact Symbolic Analysis of Polygon Exhaustion (`DI I.3`)
-----------------------------------------------------------

In `DI I.3 §2`, :person:`Nicholas of Cusa <cusanus>` elevates :person:`Archimedes' <archimedes>` method of exhaustion (:cite:`archimedes:dimensio`) into the foundational epistemological theorem of :term:`learned ignorance <docta-ignorantia>`. For a regular :math:`n`-gon inscribed in the unit circle :math:`x^2 + y^2 = 1`:

.. math::

   r_n = \cos\!\left(\frac{\pi}{n}\right), \qquad
   s_n = 1 - r_n = 2\sin^2\!\left(\frac{\pi}{2n}\right), \qquad
   P_n = 2n\sin\!\left(\frac{\pi}{n}\right).

Across the constructible tower :math:`n \in \{3, 4, 6, 8, 12\}` modeled in ``geometor.cusa.polygon_exhaustion_and_complementa``, every vertex, apothem, and sagitta lies in an exact nested quadratic radical field over :math:`\mathbb{Q}`:

- :math:`n = 3`: :math:`r_3 = \frac{1}{2}`, :math:`s_3 = \frac{1}{2}`, :math:`Q_{\text{side}} = 3`.
- :math:`n = 4`: :math:`r_4 = \frac{\sqrt{2}}{2}`, :math:`s_4 = 1 - \frac{\sqrt{2}}{2}`, :math:`Q_{\text{side}} = 2`.
- :math:`n = 6`: :math:`r_6 = \frac{\sqrt{3}}{2}`, :math:`s_6 = 1 - \frac{\sqrt{3}}{2}`, :math:`Q_{\text{side}} = 1`.
- :math:`n = 8`: :math:`r_8 = \frac{\sqrt{2+\sqrt{2}}}{2}`, :math:`s_8 = 1 - \frac{\sqrt{2+\sqrt{2}}}{2}`, :math:`Q_{\text{side}} = 2 - \sqrt{2}`.
- :math:`n = 12`: :math:`r_{12} = \frac{\sqrt{6}+\sqrt{2}}{4}`, :math:`s_{12} = 1 - \frac{\sqrt{6}+\sqrt{2}}{4}`, :math:`Q_{\text{side}} = 2 - \sqrt{3}`.

Because :math:`r_n < 1` strictly for every finite :math:`n`, the gap between polygon and circle never closes in the finite domain: discursive reason can multiply angles indefinitely without ever reaching identity with the curved continuum.

IV. Executable Symbolic Verification
------------------------------------

In accordance with GEOMETOR's strict content/code separation for historical editions, executable ``geometor.model`` SymPy constructions, Rational Trigonometry proofs, and series-error audits for **Chapter III. That Precise Truth Is Incomprehensible** live in ``src/geometor/cusa/`` and the companion walkthrough :doc:`/demos/index`.

.. container:: provenance-colophon

   **Archival Provenance:** Folios ``0055``–``0056`` (pp. 7–8) · `Inspect witness scans & transcriptions on GitHub <https://github.com/geometor/cusa/tree/main/resources/de_docta_ignorantia/folios>`_ · `Edit this unit <https://github.com/geometor/cusa/tree/main/docsrc/de_docta_ignorantia/liber_i/cap_03>`_.
