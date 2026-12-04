# Handoff note — Person 1 to Persons 2 and 3

**Status (read first):** the current 300-row dataset has **0 reliable salary rows**
(see `data_audit.md`). Real training is blocked until the expanded dataset arrives.

## What you can use today
| File | Use |
| --- | --- |
| `project2/data/mock/salary_mock_SYNTHETIC.csv` | Build and test Pipelines, CV code, metric functions. Salary is RANDOM. Never report metrics from it. |
| `project2/reports/data_preparation/feature_dictionary.md` | Columns, types, missing-value strategy. |
| `project2/data/splits/salary_split.csv` | Split format (`posting_id, group_id, split`) your code should read. |
| `project2/src/ml/data_preparation/features.py` | `SkillsMultiHot` (put inside your Pipeline), column lists `CATEGORICAL_FEATURES`, `NUMERIC_FEATURES`, `SKILLS_FEATURE`, `TARGET`, `GROUP_COLUMN`. |

## Contract
- Target: `salary_target` = annual midpoint, one currency (see `preparation_summary.json`).
- Features: `role, category, city, country, work_mode, employment_type, experience_years, n_skills, skills`.
- Never use as features: `posting_id, group_id, split, source, salary_*`.
- Person 3: use `group_id` with GroupKFold; only `split == "train"` rows for CV and tuning.
- Imputers and encoders belong inside your Pipeline, fitted on training folds only.

## When real data arrives
`python -m project2.src.ml.data_preparation.audit_dataset --input <new.csv>` then
`python -m project2.src.ml.data_preparation.prepare_salary_data --input <new.csv>`.
Same columns; swap the file path in your scripts to `project2/data/prepared/salary_training_data.csv`.
