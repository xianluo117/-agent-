# Dependency evidence and decision

Base: 6e6b05177d015e36fae94f190c48230ad7b04917.

The only existing requirements file is requirements-read-web.txt. It declares SQLAlchemy, psycopg[binary], alembic, fastapi and Jinja2, but not pypinyin or Pillow.

Direct evidence:
- selection_pipeline/product_number.py:15-24 dynamically imports pypinyin.Style and lazy_pinyin to implement category_initials.
- selection_pipeline/image_executor.py:79-100 imports PIL.Image, verifies images, and explicitly identifies Pillow as the missing distribution in its ImportError handler.
- selection_pipeline/image_smoke.py:157 imports PIL.Image.
- test_image_executor.py:13 imports PIL.Image at module load, so the module cannot be collected without Pillow.

Read-only historical evidence: D:/Code/xuanping/reports/legacy-local-integration-20261117/recovery-v2-tests/relevant.stderr.txt records 122 tests, 6 errors (all pypinyin). full.stderr.txt records 495 tests, 11 errors: 9 pypinyin errors (6 PG product-number tests and 3 legacy product-number tests), plus 2 PIL errors (image_executor import and continuous_delivery runtime). This corrects the imprecise breakdown in historical FINAL-REPORT-v2.md without changing that report.

Decision: append exactly two unbounded distribution names, pypinyin and Pillow, to the existing requirements file. Version minima or upper bounds are not proved by these import sites; do not invent them. No application change, additional requirements file, ASGI server, or production dependency rollout is required. These are pre-existing declaration gaps, not a demonstrated regression introduced by the merged commit.

Offline boundary: no external service is contacted. Original declared dependencies are recovered from the existing local pip HTTP cache into report-local wheelhouse. pypinyin/Pillow are unavailable in that cache; local wheels are reconstructed from read-only protected-worktree installed packages after RECORD SHA256/size checks. They are local reconstructed artifacts, not original PyPI wheels and not independently authenticated upstream artifacts. No protected interpreter is run or package imported from its path. No install targets any existing environment. Fresh task .venv has include-system-site-packages=false. Final report must distinguish version-specific offline evidence from a fresh public-index resolve and from security provenance certification.
