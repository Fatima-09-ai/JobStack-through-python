# Feature dictionary — salary prediction (Person 1)

Prepared file: `project2/data/prepared/salary_training_data.csv`. Produced by
`python -m project2.src.ml.data_preparation.prepare_salary_data`.

## Target
| Column | Definition |
| --- | --- |
| `salary_target` | Annual midpoint of (min, max) in ONE currency (`preparation_summary.json -> target_currency`). Month x12 and year x1 only. No currency conversion. |

## Model features (what Person 2 may feed the Pipeline)
| Column | Type | Source column | Missing-value strategy |
| --- | --- | --- | --- |
| `role` | categorical | `standardized_title` (fallback `title`) | none missing; high cardinality, group rare values in the Pipeline |
| `category` | categorical | `category` | left NaN; impute with constant "missing" in the Pipeline |
| `city` | categorical | `standardized_city` | left NaN; Pipeline imputer |
| `country` | categorical | `country` | left NaN; Pipeline imputer |
| `work_mode` | categorical | `standardized_work_mode` | `unknown` kept as its own category |
| `employment_type` | categorical | `standardized_employment_type` | left NaN; Pipeline imputer |
| `experience_years` | numeric | `experience` | lower bound in years; `< 1 Year` and fresh graduate/student = 0; unparseable stays NaN; median-impute inside the Pipeline with a missing-indicator |
| `n_skills` | numeric | `extracted_skills` | 0 when none were extracted |
| `skills` | multi-label | `extracted_skills` | pipe-separated canonical skills; use `features.SkillsMultiHot` inside the Pipeline (vocabulary learned on training folds only) |

## Metadata (never features)
`posting_id` (identifier), `group_id` (normalised company; used for group-aware CV),
`split` (`train` / `test` / `unassigned`), `source` (proxy: it decides which fields exist),
`salary_min_n`, `salary_max_n`, `salary_currency`, `salary_period`, `salary_basis` (audit trail).

## Deliberately excluded (leakage)
`salary_min`, `salary_max`, `currency`, `salary_text`, `description`, `cleaned_description`
(prose can state the salary), `tags`, `source_url`.

## Known weaknesses of the current 300 rows
- `work_mode`: 276 of 300 are `unknown`, so it carries almost no signal.
- `skills`: 186 of 300 rows have zero extracted skills; vocabulary is only 20 distinct skills.
- `experience`: missing for all 120 non-Pakistani rows (source-dependent).
- `country`/`experience` missingness follows `source`, so a model can learn the source instead of the job.
