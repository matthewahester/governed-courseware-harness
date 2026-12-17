"""scripts/_gch/: code the kernels share, and the parts of the large kernels that moved out of them.

Nothing outside scripts/_gch/ imports from here except the top-level modules that own the code, and the self-test
of scripts/check_gch_primitives.py, which imports the shared primitives to test them. Each owning module
(scripts/_course_draft.py, for one) imports every moved name back under its old name, so `import _course_draft as
cd; cd.NAME` reaches the very same object as before, and so do a validator's patch and a source scan of that
file's own text (CURR-HARNESS-V1-CODE-CLEANUP-001). scripts/README.md lists the packages.

The rules every module here follows. scripts/check_gch_primitives.py checks the ones a program can check (GCH01 to
GCH08 in that file).
  1. Moved verbatim. Code moved out of a kernel keeps its source text and order; only the import lines are new.
  2. No location state. No module names __file__, ROOT, HERE or a constant made from them; a cache is keyed by
     content only.
  3. Imports. A module never imports the top-level module its code moved out of. It imports what that code
     already used, in the same binding form (`import _authoring_runtime as art` stays exactly that, so a patch on
     that module is still seen), and its own siblings by absolute name (`from _gch.guide.common import _refuse`).
     The imports between modules here have no cycle, and no import goes unused.
  4. Regular packages. Every folder holds an __init__.py, so the validators' in-process module purges, which find
     a module by its file, see every module here.
  5. What stays behind. A name a validator patches on a kernel, and every function that reads such a name, stays
     in the kernel: moved code would read its own module's globals and miss the patch. So does whatever a source
     scan reads in the kernel's own file, the fault points, everything that reads the repository location, the
     names a contract or governed record cites as defined in that file, and the transactions.
  6. Exceptions. A moved exception class keeps its old __module__ (decision D2), so a traceback, repr and pickle
     read exactly as before.
  7. Absence scans. The scans that read a kernel's own file for what it must never contain run again over the
     modules moved out of it (GCH06), so moving code never narrows them.
"""
