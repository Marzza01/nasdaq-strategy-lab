# Integrated local Fede journal
Launch from the repository with the existing virtual environment:
```powershell
.\.venv\Scripts\python.exe fede_integrated_journal_ui.py --journal PATH_TO_JOURNAL --opportunities PATH_TO_OPPORTUNITIES --assets PATH_TO_ASSETS --partial PATH_TO_PARTIAL_DB
```
The seventh tab imports a partial-fill JSON record in the existing companion schema, previews it, saves an explicit revision, and displays the full history. The JSON must identify an existing parent revision and its hash. Existing main and opportunity stores are required; the companion is created only on save.
The joint ZIP includes both journal databases and all referenced local journal charts, including earlier revisions. Verify before restore; restore only to a new folder. Opportunity records and their charts keep the separate existing bundle tool. Archives are private but not encrypted; no combined P&L, no broker connection, no live order. Existing old clients can create conflicts after save; inventory detects them.
Validation: four new tests pass, native Tk 9.0 smoke passes. Expanded journal/management suite: 119/120 passed; the historical report fingerprint test differs solely because fede_2026_model_review_contract.py was already changed before this checkpoint (8cc77ba). Historical report retained, not regenerated. No user records accessed; temporary fixtures only. No source methodology promotion.
