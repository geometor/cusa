:type: source_record
:author: Nicholas of Cusa
:year: 1440
:card_image: _static/figures/cusa_circle_line_pencil.svg
:description: Nicholas of Cusa's landmark 1440 treatise compiled deterministically from visually vetted archival scans of Paolo Rotta's 1913 Laterza edition (Klibansky's annotated McGill copy).

.. _sources-de-docta-ignorantia:

==================================================================
On Learned Ignorance (De Docta Ignorantia, 1440) — Sources & Build
==================================================================

.. rubric:: Source Provenance & Semantic Assembly — :doc:`Read On Learned Ignorance (1440) </de_docta_ignorantia/index>`

The Journey
-----------

*On Learned Ignorance* (*De Docta Ignorantia*, completed at Kues on February 12, 1440) is compiled deterministically from visually vetted archival scans of :person:`Paolo Rotta's <klibansky>` 1913 Laterza critical edition—specifically :person:`Raymond Klibansky's <klibansky>` pencil-annotated copy at McGill University Library—collated alongside the 1514 Paris (*Faber Stapulensis*), 1565 Basel (*Henricpetri*), and 1932 Heidelberg witnesses.

Semantic Assembly & Graphics
----------------------------

* **Source-First Folio Assembly**: ``publish assemble`` (``geometor.cusa.assemble``) slices and de-paginates vetted per-folio transcriptions under ``resources/de_docta_ignorantia/folios/`` into synchronized folder-per-unit tracks (EN · LA · Summary · Notes), emitting footer-only 4-digit folio badges and per-folio GitHub and Internet Archive provenance tables in ``notes.rst``.
* **Archival Plates & Interactive Symbolic Vectors**: Cusa's five printed 1913 geometric diagrams in *Liber I, Caps. XIII–XV* are deterministically inverted into dark-mode ``archival-plate`` figures inside their chapter directories alongside nine interactive ``.euclid-graphic`` SVG constructions built with exact ``geometor.model`` symbolic geometry.
* **Transparent Transcription Audit**: All folios compiled into the bilingual codex chapters are completely transcribed; four non-codex folios (``0011``, ``0032``, ``0139``, ``0140``) are transparently recorded as ``status: blocked`` in ``structure_map.json`` and their archival ``.notes.rst`` decision logs.

.. include:: _stats.rst.inc

Specimen Pages
--------------

* :doc:`Properties of the Maximal Infinite Line (DI I.13) </de_docta_ignorantia/liber_i/cap_13/index>` — Coaxial tangent circles resolving into the infinite straight line, pairing three inverted 1913 diagrams with interactive symbolic SVG geometry.
* :doc:`On the Conditions of the Earth (DI II.12) </de_docta_ignorantia/liber_ii/cap_12/index>` — Centerless cosmology, kinematic relativity, and the moving Earth as a noble star.

Primary Witnesses & Critical Editions
-------------------------------------

.. source-directory::
   :sort: year
