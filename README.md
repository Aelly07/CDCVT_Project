# CSV Data Cleaning and Validation Tool

## What the project does
This Python command-line application reads a CSV, trims spaces around cell values, counts blank cells, optionally standardizes common labels, removes exact duplicate rows by default, checks values against editable JSON rules, and saves a cleaned CSV plus a separate issue report. It does not guess missing values or silently delete rows with validation problems.

## Requirements
- Python 3.10 or newer
- No external Python packages (standard library only)
- Windows, macOS, or Linux terminal

## Run it
1. Keep `csv_tool.py`, `sample_data.csv`, and `validation_rules.json` together.
2. Open a terminal in this folder.
3. Run: `python csv_tool.py sample_data.csv --out cleaned_output.csv --rules validation_rules.json --normalize-case`
4. Open `cleaned_output.csv` and `cleaned_output_validation_issues.csv` to review the results.

On some Windows computers use `py` instead of `python`.

## Options
- `--out PATH`: choose where cleaned data is written.
- `--rules PATH`: choose a JSON rules file. If it is absent, the tool cleans data without column-level validation.
- `--delimiter ';'`: specify a delimiter if automatic detection is unsuitable.
- `--keep-duplicates`: retain exact duplicate rows.
- `--normalize-case`: lowercase Email values and title-case City/Country/Category values.

Example: `python csv_tool.py my_data.csv --out results/my_data_clean.csv --rules validation_rules.json`

## Rules file
`required` lists columns that cannot be blank. `types` supports `integer`, `number`, `email`, and ISO `date` (YYYY-MM-DD). `ranges` has optional `min` and `max`. `allowed_values` lists permitted exact values. `unique` lists columns whose nonblank values must not repeat. Column names must match the CSV header exactly (after trimming header spaces).

## Output and interpretation
The terminal summary reports row counts, exact duplicate rows removed, blank cells in the cleaned file, and validation issue count. The issue CSV includes source row number (header is row 1), column, issue category, original value and explanation. A validation issue is a flag for human review; the program preserves that row in the cleaned output.

## Project structure
- `csv_tool.py`: main program and reusable functions
- `sample_data.csv`: small synthetic demonstration dataset; no personal information
- `validation_rules.json`: sample editable validation settings
- `PROJECT_GUIDE.md`: requirements summary, design, algorithm, data dictionary, and demonstration plan
- `TEST_PLAN.csv`: 10 planned scenarios; record actual results after running each one

## Limits and safe use
Exact duplicate detection compares all cell values in a row. It does not identify near-duplicates, infer missing values, prove an email address exists, or understand domain-specific meaning. Review the original and output before using cleaned data. Work on copies of important files.

## Before submission
Read the assignment handout and follow your teacher's rules. Add your own name, roll number, screenshots from your own execution, and observations. You must be able to explain and change the code yourself. Create the required personal report and presentation in your own words; do not submit this README as your report. The handout says AI-generated PDF text must score below 10%; no tool can guarantee that score. Save your actual test outputs and mark test results from real runs only.
