# Project guide and design notes

## Student-facing requirement summary
The supplied course handout (IT Workshop, PCC CS(AIML)393, 2026–2027) calls for an individually developed, runnable Python/Scilab/MATLAB/R project; source and dependency/run instructions; SRS; algorithm/pseudocode; flowchart; module diagram; data and storage design; sample data; a minimum 10-case test plan based on real execution; report PDF; 15-slide presentation PDF; output evidence; and a ZIP named with the student's full 11-digit roll number. It says to submit by 11 Dec 2026 at 11:59 PM and demonstrate individually on the assigned group date. Verify details with the instructor. Those are handout requirements, not extra user requests.

## Problem and scope
Messy CSV files can contain padded text, blank cells, repeated rows and values that do not follow expected formats or ranges. This local tool applies transparent, repeatable cleanup and reports rule violations for human review. It does not change the original file, fill blanks, repair values, or remove rows solely because they fail a validation rule.

## SRS starter
**Objective:** give a user a repeatable way to clean a CSV and identify data-quality issues.

**Functional requirements:** FR1 read UTF-8 CSV with header (implemented); FR2 detect common delimiters or accept an explicit delimiter (implemented); FR3 trim cell whitespace (implemented); FR4 count blanks by column and overall (implemented); FR5 remove exact duplicate rows unless asked to keep them (implemented); FR6 optionally normalize selected label/email capitalization (implemented); FR7 apply editable required/type/range/allowed/unique rules (implemented); FR8 write cleaned CSV and issue report (implemented); FR9 provide useful error messages for malformed input/rules (implemented); FR10 show a run summary (implemented).

**Non-functional requirements:** deterministic for the same input and rules; local processing with no network; standard-library-only; preserve source file; understandable messages; UTF-8 output.

**Hardware/software:** ordinary computer; Python 3.10+; no third-party libraries.

**Assumptions/limits:** CSV has a single header row; header names identify fields; rule values are exact and case-sensitive apart from email validation; date format is ISO; duplicate means all cleaned row values match. Very large files are loaded into memory. The project is an educational prototype and validation rules require domain review.

## Pseudocode
1. Read command options and input path.
2. Open CSV as UTF-8, detect or use delimiter, validate header.
3. For each row, trim spaces and optionally normalize selected values.
4. Count and discard repeated complete rows unless keep option is set.
5. Load JSON rules and check column references.
6. For every row, check required values, types, numeric ranges and allowed values; then check uniqueness.
7. Save cleaned rows and validation issue table; print summary.
8. If input, rules, or output cannot be handled, print a useful error and return a nonzero status.

## Flowchart text to redraw as a diagram
Start → Read options → Can CSV be read? [No: show error → End; Yes: continue] → Trim / optional normalize → Remove exact duplicate rows? [option] → Load rules → Validate each row and field → Write cleaned CSV and issue CSV → Print counts → End.

## Module diagram text to redraw
CSV file + command options + JSON rules → Input reader (`read_csv`) → Cleaning (`clean_rows`) → Validation (`validate`) → Output writer (`write_csv`) → cleaned CSV + issue CSV + terminal summary. Errors return to the user as readable messages.

## Data dictionary
- CSV header: text field name; required; unique after trimming.
- Each record field: text on input/output; blanks represented by empty string.
- `required`: list of header names.
- `types`: mapping to integer, number, email, or ISO date.
- `ranges`: mapping to optional numeric min/max.
- `allowed_values`: mapping to exact permitted strings.
- `unique`: list of columns with unique nonblank values.
- Issue output fields: row (source line number), column, issue, value, details.
- Summary variables: rows_before, rows_after, duplicate_rows_removed, blank cell counts.

## Storage design
No database. Input is read from a local `.csv`; rules are read from local `.json`; outputs are a cleaned `.csv` and a separate `<output-name>_validation_issues.csv`. The input is never overwritten unless the user deliberately chooses the same output path.

## Demonstration checklist
Run the sample command in README, open both output files, explain why blank Age and invalid Email/Score values are flagged, change one rule (for example Score max from 100 to 110), run again, and explain the changed issue count. Capture your own screen after the run.

## Student work still needed
Use these notes to make your own SRS/design PDFs, redraw the flowchart and module diagram, take real screenshots, execute and record every test, and write the required report and presentation. Add required personal details only yourself. Never claim planned tests passed before running them.
