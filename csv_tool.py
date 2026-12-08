"""CSV Data Cleaning and Validation Tool (standard-library Python project)."""
from __future__ import annotations
import argparse, csv, json, re, sys
from collections import Counter
from pathlib import Path
from typing import Any

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

def read_csv(path: Path, delimiter: str | None = None) -> tuple[list[str], list[dict[str, str]]]:
    """Read a CSV file with UTF-8 BOM support and report useful input errors."""
    try:
        with path.open("r", newline="", encoding="utf-8-sig") as f:
            sample = f.read(4096); f.seek(0)
            if delimiter is None:
                try: delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
                except csv.Error: delimiter = ","
            reader = csv.DictReader(f, delimiter=delimiter)
            if not reader.fieldnames: raise ValueError("The CSV needs a header row with column names.")
            headers = [h.strip() if h else "" for h in reader.fieldnames]
            if any(not h for h in headers): raise ValueError("Every column needs a non-empty header.")
            if len(set(headers)) != len(headers): raise ValueError("Column names must be unique after trimming spaces.")
            rows=[]
            for line, row in enumerate(reader, start=2):
                if None in row: raise ValueError(f"Row {line} has more values than the header.")
                rows.append({h: (row.get(original) or "") for h, original in zip(headers, reader.fieldnames)})
            return headers, rows
    except FileNotFoundError: raise ValueError(f"File not found: {path}")
    except UnicodeDecodeError: raise ValueError("Could not read this file as UTF-8. Save it as UTF-8 CSV and try again.")

def clean_rows(headers: list[str], rows: list[dict[str,str]], normalize_case: bool=False, drop_duplicates: bool=True) -> tuple[list[dict[str,str]],dict[str,int]]:
    cleaned=[]; seen=set(); removed=0
    for row in rows:
        item={h: (row[h].strip() if row[h] is not None else "") for h in headers}
        if normalize_case:
            for h, value in item.items():
                if value and (h.lower() in {"email", "city", "country", "category"}): item[h]=value.lower() if h.lower()=="email" else value.title()
        key=tuple(item[h] for h in headers)
        if drop_duplicates and key in seen: removed+=1; continue
        seen.add(key); cleaned.append(item)
    blanks={h:sum(1 for r in cleaned if not r[h]) for h in headers}
    return cleaned,{"rows_before":len(rows),"rows_after":len(cleaned),"duplicate_rows_removed":removed,"blank_cells":sum(blanks.values()),**{f"blank_{h}":v for h,v in blanks.items()}}

def validate(headers: list[str], rows: list[dict[str,str]], rules: dict[str,Any]) -> list[dict[str,str]]:
    issues=[]
    def add(i:int,col:str,code:str,value:str,message:str): issues.append({"row":str(i+2),"column":col,"issue":code,"value":value,"details":message})
    for col in rules.get("required",[]):
        if col not in headers: raise ValueError(f"Rule refers to missing column '{col}' (required).")
    for group in ("types","ranges","allowed_values"):
        for col in rules.get(group,{}):
            if col not in headers: raise ValueError(f"Rule refers to missing column '{col}' ({group}).")
    for col in rules.get("unique",[]):
        if col not in headers: raise ValueError(f"Rule refers to missing column '{col}' (unique).")
    for i,row in enumerate(rows):
        for col in rules.get("required",[]):
            if not row[col].strip(): add(i,col,"required",row[col],"Required value is blank.")
        for col,kind in rules.get("types",{}).items():
            value=row[col].strip()
            if not value: continue
            try:
                if kind=="integer": int(value)
                elif kind=="number": float(value)
                elif kind=="email":
                    if not EMAIL_RE.fullmatch(value): raise ValueError()
                elif kind=="date":
                    from datetime import date
                    date.fromisoformat(value)
                else: raise ValueError(f"Unknown type '{kind}' in rules for {col}.")
            except ValueError:
                if kind not in {"integer","number","email","date"}: raise
                add(i,col,"type",value,f"Expected a valid {kind}.")
        for col,bounds in rules.get("ranges",{}).items():
            value=row[col].strip()
            if not value: continue
            try: number=float(value)
            except ValueError: continue # Type issue is reported separately when a type rule exists.
            if "min" in bounds and number < bounds["min"]: add(i,col,"range",value,f"Must be at least {bounds['min']}.")
            if "max" in bounds and number > bounds["max"]: add(i,col,"range",value,f"Must be at most {bounds['max']}.")
        for col,allowed in rules.get("allowed_values",{}).items():
            if row[col].strip() and row[col].strip() not in allowed: add(i,col,"allowed_value",row[col],"Value is not in the allowed list.")
    for col in rules.get("unique",[]):
        counts=Counter(row[col].strip() for row in rows if row[col].strip())
        for i,row in enumerate(rows):
            value=row[col].strip()
            if value and counts[value]>1: add(i,col,"duplicate_value",value,"Value must be unique.")
    return issues

def write_csv(path:Path, headers:list[str], rows:list[dict[str,str]]) -> None:
    with path.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=headers,extrasaction="ignore");writer.writeheader();writer.writerows(rows)

def main()->int:
    parser=argparse.ArgumentParser(description="Clean a CSV, check it against rules, and save review files.")
    parser.add_argument("input",type=Path,help="Input .csv file")
    parser.add_argument("--out",type=Path,default=Path("cleaned_output.csv"),help="Cleaned CSV output path")
    parser.add_argument("--rules",type=Path,default=Path("validation_rules.json"),help="JSON validation rules")
    parser.add_argument("--delimiter",help="Optional delimiter, for example ';' or a tab")
    parser.add_argument("--keep-duplicates",action="store_true",help="Keep exact duplicate rows")
    parser.add_argument("--normalize-case",action="store_true",help="Title-case common labels and lowercase emails")
    args=parser.parse_args()
    try:
        headers,rows=read_csv(args.input,args.delimiter)
        cleaned,summary=clean_rows(headers,rows,args.normalize_case,not args.keep_duplicates)
        rules=json.loads(args.rules.read_text(encoding="utf-8-sig")) if args.rules.exists() else {}
        issues=validate(headers,cleaned,rules)
        args.out.parent.mkdir(parents=True,exist_ok=True);write_csv(args.out,headers,cleaned)
        report=args.out.with_name(args.out.stem+"_validation_issues.csv")
        write_csv(report,["row","column","issue","value","details"],issues)
        print("CSV CLEANING SUMMARY")
        for k,v in summary.items(): print(f"{k.replace('_',' ').title()}: {v}")
        print(f"Validation issues: {len(issues)}")
        print(f"Cleaned data: {args.out.resolve()}")
        print(f"Issue report: {report.resolve()}")
        return 0
    except (ValueError,json.JSONDecodeError,OSError,csv.Error) as e:
        print(f"Error: {e}",file=sys.stderr); return 2

if __name__=="__main__": raise SystemExit(main())
