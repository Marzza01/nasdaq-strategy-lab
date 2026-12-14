# Test suite

The target test layout is organized by shared, Fede, Fabio, Hybrid and smoke-test domains. Existing root tests are not moved until their import paths, fixtures, `__file__` assumptions and current unittest discovery behavior have been measured. Preserve the current test command until a new runner has been proven equivalent.


## Focused reorganization tests

- `tests/shared/test_audit_python_dependencies.py`: four synthetic cases for import/path dependency inventory.
- `tests/shared/test_audit_report_references.py`: thirteen synthetic cases for exact/basename/dynamic references, HTML/Markdown relative links, missing assets, external links and JavaScript/CSS asset paths.

These are test cases added to the repository, not verified passes. Neither suite has been executed on the canonical workstation.
