# Staff CSV — Data Quality Report

Source: `staff.csv` (296 data rows; file line numbers include the header as line 1). Counts below are distinct violating rows per rule. Validation and consistency rules do not re-count missing/placeholder cells already assigned to Completeness.

## Uniqueness

| Rule | Violations | Example line | Where to fix | Rationale |
|---|---:|---|---|---|
| U1 — exact-row duplicate (lower copy) | 6 | 104 (`S10023`), 165 (`S10079`) | Эх систем | Remove or reconcile duplicate staff records in the authoritative roster so later exports inherit the correction. |
| U2 — staff_id reused for a different name | 4 | 117 (`S10023`), 144 (`S10024`) | Эх систем | Confirm the correct identity and assign one stable ID per person at the HR source. |

## Completeness

| Rule | Violations | Example line | Where to fix | Rationale |
|---|---:|---|---|---|
| C1 — required field empty | 8 | 29 (`email`) | Эх систем | Collect or verify the missing required contact value at its authoritative source. |
| C2 — non-empty placeholder (`-`, `0`, “мэдээлэл байхгүй”) | 9 | 53 (`room`) | Экспорт | Convert known sentinel strings to a consistent null/empty representation; do not fabricate optional phone/room values. |

## Validity

| Rule | Violations | Example line | Where to fix | Rationale |
|---|---:|---|---|---|
| V1 — staff_id format `S` + 5 digits | 0 | — | — | No invalid ID shape found. |
| V2 — one email in `local@domain.tld` form | 9 | 20 (multiple addresses) | Эх систем | Verify and store one valid address per required email field. |
| V3 — present ext_phone is exactly 4 digits | 0 | — | — | No malformed non-placeholder phone found. |
| V4 — present room is 3 digits plus optional Cyrillic lowercase letter | 0 | — | — | No malformed non-placeholder room found. |
| V5 — hire_date is a valid date no later than 2026-09-01 | 5 | 46 (`2030-09-01`) | Эх систем | Confirm the true hire date and correct future or malformed source values. |
| V6 — updated_at is a valid YYYY-MM-DD date | 0 | — | — | No malformed updated_at date found. |

## Consistency

| Rule | Violations | Example line | Where to fix | Rationale |
|---|---:|---|---|---|
| K1 — names use Cyrillic letters and allowed hyphen | 6 | 14 (`T` is Latin U+0054) | Эх систем | Verify the person’s canonical spelling and prevent Latin/Cyrillic homoglyphs in name entry. |
| K2 — no extra leading, trailing, or repeated internal spaces in names | 7 | 38 (`firstname`) | Эх систем | Trim and validate names when they are entered or edited. |
| K3 — job_title exactly matches the dictionary list | 0 | — | — | All observed job titles match the allowed list. |
| K4 — education exactly matches one of the three allowed spellings | 6 | 76 (`магистр`) | Эх систем | Map variants to the controlled values at the source rather than normalizing them differently in each export. |

## Accuracy

| Rule | Violations | Example line | Where to fix | Rationale |
|---|---:|---|---|---|
| A1 — unit_id exists in units.csv | 0 | — | — | All observed unit IDs exist in the reference. |
| A2 — unit_name equals the reference name for unit_id | 5 | 36 (`U02` has the name for `U09`) | Портал | Select unit_id from the reference and fill unit_name from that same lookup; repair existing source rows using the mapping. |

## Timeliness

| Rule | Violations | Example line | Where to fix | Rationale |
|---|---:|---|---|---|
| T1 — updated_at earlier than 2024-09-01 | 8 | 16 (`2023-03-16`) | Эх систем | Review and refresh stale staff records at the system of record; downstream copies then receive the new timestamp and values. |
