:layout: book
:type: summary
:canonical_id: DMC (Summary)
:breadcrumb_title: Summary
:tracks: English: index | Latin: title-la | Summary: summary

.. _de-mathematicis-complementis-summary:

======================================
De Mathematicis Complementis — Summary
======================================

.. rubric:: Constructive Circle Rectification, Isoperimetry & Fifth-Order Arc Laws

.. picture:: /_static/figures/cusa_aurea_propositio_1459.svg
   :alt: Aurea Propositio in Mathematicis (1459) Three-Ray Sector Construction
   :caption: Aurea Propositio (1459) — Balanced rectifying segment I–K–L with :math:`|AI| + |AK| + |AL| = 3R` and fifth-order Maclaurin residual theta^5/180.

I. Four Constructive Treatises (1445–1459)
------------------------------------------

Across four compact treatises composed between 1445 and 1459, :person:`Nicholas of Cusa <cusanus>` translates the speculative coincidence of straight and curved from *De Docta Ignorantia* into explicit compass-and-straightedge rectifications:

1. **:doc:`On Geometric Transmutations (1445) </de_mathematicis_complementis/transmutatio_1445/index>`** (*De Geometricis Transmutationibus*): Applies :term:`isoperimetric <isoperimetra>` extrema and the :term:`sesquiquarta <proportio-sesquiquarta>` (5:4) radial extension to construct a circle nearly equal in perimeter to an inscribed equilateral triangle (:math:`\pi_{\text{Cusa},1445} = \frac{24\sqrt{21}}{35}`).
2. **:doc:`On Mathematical Complements (1453) </de_mathematicis_complementis/complementa_1453/index>`** (*De Mathematicis Complementis*): Dedicated to :person:`Pope Nicholas V <nicholas-v>` upon receiving Latin :person:`Archimedes <archimedes>`, introduces the :term:`first and second lines <prima-et-secunda-linea>` (inradius and circumradius) of regular polygons and critiques the kinematic postulate of Archimedes' spiral.
3. **:doc:`On Mathematical Perfection (1458) </de_mathematicis_complementis/perfectio_1458/index>`** (*De Mathematica Perfectione*): Invokes :term:`intellectual vision <ratio-et-intellectus>` at the vanishing :term:`sagitta <sagitta>` to relate chord and arc by the harmonic ratio :math:`3\sin\theta / (2 + \cos\theta)`.
4. **:doc:`The Golden Proposition in Mathematics (1459) </de_mathematicis_complementis/aurea_propositio_1459/index>`** (*Aurea Propositio in Mathematicis*): Completes the three-ray radial invariance proof later rediscovered by :person:`Snellius and Huygens <snellius>`, achieving fifth-order accuracy with residual :math:`\theta^5 / 180`.

II. Symbolic Verification
-------------------------

Exact ``geometor.model`` SymPy constructions and Maclaurin error proofs for these treatises live in ``src/geometor/cusa/polygon_exhaustion_and_complementa.py`` and :doc:`/demos/index`.
