.. rubric:: Exact Symbolic Reconstruction, Latin Philology & Canon Reception · DI I.20 (1440)

I. Why the Maximum Is Triune and Not Quaternary (`DI I.20`)
-----------------------------------------------------------

`Capitulum XX` supplies a purely topological-combinatorial proof of why polygonal resolution halts at three: in two-dimensional simplicial decomposition, the triangle (:math:`n = 3`) is the unique minimal polygon (*minima figura polygonia, qua minor esse nequit*). Every :math:`k`-gon for :math:`k \ge 4` decomposes into :math:`k - 2` triangles (cf. :person:`Euclid <euclid>` *Elements* I.32 and VI.20) and is therefore composite and strictly greater than the minimal polygon; hence a quadrangle cannot coincide with the simplest :term:`Minimum <minimum>` or serve as the universal measure of triangles. Moreover, Cusa enumerates the exact four-element dimensional basis of spatial measurement:

- **1D Length**: :term:`Maximal Infinite Line <linea-infinita>`
- **2D Rectilinear Breadth**: :term:`Maximal Triangle <triangulus-infinitus>`
- **2D Circular Breadth**: :term:`Maximal Circle <circulus-infinitus>`
- **3D Depth**: :term:`Maximal Sphere <sphaera-infinita>`

IV. Executable Symbolic Verification
------------------------------------

In accordance with GEOMETOR's strict content/code separation for historical editions, executable ``geometor.model`` SymPy constructions, Rational Trigonometry proofs, and series-error audits for **Chapter XX. Further Concerning the Trinity, and That Neither a Quaternity Nor More Is Possible in Divine Matters** live in ``src/geometor/cusa/`` and the companion walkthrough :doc:`/demos/index`.
