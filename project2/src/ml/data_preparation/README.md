# Person 1 — ML data preparation

    python -m project2.src.ml.data_preparation.audit_dataset --input data/transformed/jobs_final.csv
    python -m project2.src.ml.data_preparation.prepare_salary_data --input data/transformed/jobs_final.csv
    python -m pytest project2/tests/ml/data_preparation -q

Outputs: `project2/reports/data_preparation/data_audit.md`, `project2/data/prepared/*`, `project2/data/splits/salary_split.csv`.
Reliability rule, target definition and exclusion reasons are in the module docstring of `prepare_salary_data.py`.
Split: `GroupShuffleSplit` by company, seed 42, 20% test, only when >= 30 usable rows.
When the dataset grows, rerun both commands; nothing else needs editing unless a new source uses different column names.
