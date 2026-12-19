"""
courseware -- the grader shared by the practice pages (Pyodide, in the browser) and the
Gradescope autograders (3_support/docs/PLAN.md decisions 4-7).

Modules:
  compare  -- compare a student's outputs with the expected ones (tolerances per output);
  grader   -- run the cases of an assignment on a student's module and build the result
              (Gradescope results.json format), in-process or in an isolated child process;
  runner   -- the child-process entry point (reads calls as JSON on stdin, writes outputs).
Standard library + numpy only.
"""
