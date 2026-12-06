:order: 90
:layout: book
:type: notes
:title: Chapter XIV. How the Infinite Line Is a Triangle — Notes
:breadcrumb_title: Chapter XIV
:canonical_id: DI I.14
:original_id: DI I.14
:excerpt: Demonstrates via flattening triangles on a fixed base that as the apex angle approaches two right angles, area vanishes and the infinite triangle resolves into a single infinite straight line.
:folio: 0078
:folios: 0078, 0079
:page: 30
:tracks: English: index | Latin: la | Summary: summary | Notes: notes

.. _cap_14-notes:

========================================================
Chapter XIV. How the Infinite Line Is a Triangle — Notes
========================================================

.. rubric:: Exact Symbolic Reconstruction, Latin Philology & Canon Reception · DI I.14 (1440)

.. picture:: /_static/figures/cusa_flattening_triangles.svg
   :alt: Chapter XIV. How the Infinite Line Is a Triangle
   :caption: Book I, Chapter 14 — Fixed Base BC with Descending Apices A_n = (0, 1/n) for n = 1, 2, 4, 8: Apex Spread s_A = 4n^2/(n^2 + 1)^2 -> 0 and Triple Quad Residual 16/n^2 -> 0 as the Triangle Resolves into Line BC.

I. Exact Rational Trigonometry of Flattening Triangles (`DI I.14`)
------------------------------------------------------------------

In ``geometor.cusa.coincidentia_triangle_line``, fixed base :math:`B = (-1, 0)`, :math:`C = (1, 0)` (:math:`Q_{\text{base}} = 4`) and descending apices :math:`A_n = (0, 1/n)` satisfy :math:`Q_{\text{leg}} = 1 + 1/n^2`, apex spread :math:`s_A = \frac{4n^2}{(n^2 + 1)^2} \to 0`, and Triple Quad Formula residual :math:`(Q_1 + Q_2 + Q_3)^2 - 2(Q_1^2 + Q_2^2 + Q_3^2) = \frac{16}{n^2} \to 0`.

II. Klibansky's Archival Restoration in Rotta (1913)
----------------------------------------------------

- **`DI I.14 §3` (Rotta p. 31)**: Rotta printed ``ut b d c, et superficies minor``, accidentally dropping ``tanto minus vincunt lineae bd et dc lineam bc`` between ``ut bdc`` and ``et superficies minor``; restored from Klibansky's McGill collation.

IV. Executable Symbolic Verification
------------------------------------

In accordance with GEOMETOR's strict content/code separation for historical editions, executable ``geometor.model`` SymPy constructions, Rational Trigonometry proofs, and series-error audits for **Chapter XIV. How the Infinite Line Is a Triangle** live in ``src/geometor/cusa/`` and the companion walkthrough :doc:`/demos/index`.

.. container:: provenance-colophon

   **Archival Provenance:** Folios ``0078``–``0079`` (pp. 30–31) · `Inspect witness scans & transcriptions on GitHub <https://github.com/geometor/cusa/tree/main/resources/de_docta_ignorantia/folios>`_ · `Edit this unit <https://github.com/geometor/cusa/tree/main/docsrc/de_docta_ignorantia/liber_i/cap_14>`_.
