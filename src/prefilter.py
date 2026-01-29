import pandas as pd
import yaml
import re
from langdetect import detect, DetectorFactory, LangDetectException

DetectorFactory.seed = 0

# YAML loading
CONFIG = yaml.safe_load(open("config/prefilter.yaml"))

def contains_any(text_series, patterns):
    regex_pattern = "|".join(patterns)
    return text_series.str.contains(regex_pattern, case=False, regex=True, na=False)

def is_english(text):
    if not CONFIG["lang_check"]:
        return True
    try:
        return detect(text) == "en"
    except LangDetectException:
        return False

def prefilter(df):

    print("Column names:", df.columns.tolist())

    title = df["Title"].fillna("")
    type_of_work = df["Type of work"].fillna("")
    Abstract = df["Abstract"].fillna("")

    # 1) Publication/Study design exclusion 
    mask_pub = contains_any(type_of_work, CONFIG["pub_design_exclude"])

    # 2) Population exclusion 
    mask_pop = contains_any(title, CONFIG["population_exclude"])

    # 3) Language check: Just Title
    mask_eng = title.apply(is_english) | Abstract.apply(is_english)

    # 4) Exclude if abstract is empty or just spaces
    mask_not_empty_abstract = Abstract.str.strip() != ""

    # ONLY USE THESE FILTERS (THERE IS NO mask_region)
    keep = (~mask_pub) & (~mask_pop) & mask_eng & mask_not_empty_abstract

    reasons = []
    for idx, row in df.iterrows():
        row_reason = []
        # Publication/Study design
        for p in CONFIG["pub_design_exclude"]:
            if re.search(p, str(row["Type of work"]), re.IGNORECASE):
                row_reason.append(f"pub_design_exclude: {p}")
        # Population
        for p in CONFIG["population_exclude"]:
            if re.search(p, str(row["Title"]), re.IGNORECASE):
                row_reason.append(f"population_exclude: {p}")
        # Language
        if not is_english(row["Title"]):
            row_reason.append("not English")
        reasons.append("; ".join(row_reason))

        # Abstract empty
        if not row["Abstract"].strip(): 
            row_reason.append("empty abstract")
            reasons[-1] = "; ".join(row_reason)
            
    df["reason_for_exclusion"] = reasons

    df_keep = df[keep].copy()
    df_drop = df[~keep].copy()

    return df_keep, df_drop
