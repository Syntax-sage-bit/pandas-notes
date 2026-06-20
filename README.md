# Pandas Quick-Reference Notes

A comprehensive quick-reference and learning resource for pandas. All examples use pandas >= 1.5 / 2.x.

```python
import pandas as pd
import numpy as np
```

---

## Table of Contents

1. [Indexing and Selection](#1-indexing-and-selection)
2. [MultiIndex](#2-multiindex)
3. [GroupBy and Aggregation](#3-groupby-and-aggregation)
4. [Merging and Joining](#4-merging-and-joining)
5. [Reshaping](#5-reshaping)
6. [Time Series](#6-time-series)
7. [Missing Data and Imputation](#7-missing-data-and-imputation)
8. [Dtypes and Memory](#8-dtypes-and-memory)
9. [Performance](#9-performance)
10. [IO Examples](#10-io-examples)
11. [Advanced Indexing](#11-advanced-indexing)
12. [Common Methods and Shortcuts](#12-common-methods-and-shortcuts)

---

## 1. Indexing and Selection

### Quick-Reference Table

| Method | Selects by | Returns scalar? | Use case |
|--------|-----------|-----------------|----------|
| `.loc[row, col]` | **label** | Yes (single label) | Label-based — safe for assignment |
| `.iloc[row, col]` | **integer position** | Yes (single int) | Position-based |
| `.at[row, col]` | **label** | Always scalar | Fast single-cell read/write by label |
| `.iat[row, col]` | **integer position** | Always scalar | Fast single-cell read/write by position |

```python
df = pd.DataFrame(
    {"A": [10, 20, 30], "B": [40, 50, 60]},
    index=["x", "y", "z"]
)

# --- .loc: label-based ---
df.loc["x"]          # row with label "x" → Series
df.loc["x", "A"]     # scalar 10
df.loc["x":"y", "A"] # rows x through y, column A (inclusive on both ends!)
df.loc[["x", "z"]]   # fancy label indexing → two rows

# --- .iloc: position-based ---
df.iloc[0]           # first row → Series
df.iloc[0, 0]        # scalar 10
df.iloc[0:2]         # first two rows (exclusive end, like Python slices)
df.iloc[:, 1]        # all rows, second column

# --- .at / .iat: fast scalar access ---
df.at["x", "A"]      # 10  (faster than .loc for a single cell)
df.iat[0, 0]         # 10  (faster than .iloc for a single cell)
```

### Boolean Indexing

```python
# Filter rows where A > 10
mask = df["A"] > 10
df[mask]               # or df[df["A"] > 10]

# Combine conditions — always use & | ~ with parentheses
df[(df["A"] > 10) & (df["B"] < 60)]
df[(df["A"] == 10) | (df["A"] == 30)]
df[~(df["A"] == 20)]   # NOT

# .isin() for membership tests
df[df["A"].isin([10, 30])]
```

### Avoiding Assignment Pitfalls (CoW-aware)

Behavior differs by pandas version — know which you're on:

| Version | Behavior |
|---------|----------|
| < 2.0 | `SettingWithCopyWarning` — chained assignment *sometimes* works, sometimes silently fails |
| 2.0–2.2 | CoW opt-in via `pd.options.mode.copy_on_write = True`; warning still present |
| ≥ 3.0 | CoW is **always on**; chained assignment raises `ChainedAssignmentError` and **never** modifies the original |

```python
# ❌ WRONG in all versions — chained indexing never reliably modifies df
# pandas 3.x raises ChainedAssignmentError; older versions may silently do nothing
df[df["A"] > 10]["B"] = 99
print(df)  # df is unchanged!

# ✅ CORRECT in all versions — single .loc call
df.loc[df["A"] > 10, "B"] = 99

# Subsetting behaviour under CoW (pandas >= 3.0):
subset = df[df["A"] > 10]   # always a copy — no warning, no ambiguity
subset["B"] = 99             # modifies subset only, df is untouched ✅

# Same in older pandas — be explicit to avoid the warning:
subset = df[df["A"] > 10].copy()
subset["B"] = 99             # safe on all versions
```

> **Rule of thumb (works on all versions):** to modify the original DataFrame, always use a single `.loc[row_mask, col_name] = value` call. If you want an independent copy to work with, call `.copy()` explicitly — this is unambiguous on every pandas version.

---

## 2. MultiIndex

### Creating a MultiIndex

```python
# From tuples
arrays = [["cat", "cat", "dog", "dog"], ["A", "B", "A", "B"]]
idx = pd.MultiIndex.from_tuples(list(zip(*arrays)), names=["animal", "group"])
s = pd.Series([1, 2, 3, 4], index=idx)

# From a DataFrame with set_index
df = pd.DataFrame({
    "animal": ["cat", "cat", "dog", "dog"],
    "group":  ["A", "B", "A", "B"],
    "value":  [1, 2, 3, 4],
})
df_mi = df.set_index(["animal", "group"])
```

### Slicing a MultiIndex

```python
# Cross-section: select one level
df_mi.xs("cat", level="animal")         # all rows where animal == cat
df_mi.xs("A",   level="group")          # all rows where group == A

# .loc with tuples
df_mi.loc[("cat", "A")]                 # exact match
df_mi.loc["cat"]                        # all rows under cat (outer level)

# pd.IndexSlice for clean multi-level slicing
idx_s = pd.IndexSlice
df_mi.loc[idx_s["cat", :], :]           # cat, any group
df_mi.loc[idx_s[:, "A"], :]             # any animal, group A
```

### Manipulating Levels

```python
# Swap level order
df_mi.swaplevel("animal", "group")

# Sort index (required before partial slicing)
df_mi.sort_index()

# Reset index → flat DataFrame
df_mi.reset_index()                     # all levels become columns
df_mi.reset_index(level="group")        # only "group" level becomes column

# Set index from flat columns
flat = df_mi.reset_index()
flat.set_index(["animal", "group"])

# Add a level to an existing index
df_mi.index = pd.MultiIndex.from_arrays(
    [df_mi.index.get_level_values("animal"),
     df_mi.index.get_level_values("group"),
     ["x", "x", "y", "y"]],
    names=["animal", "group", "extra"]
)
```

---

## 3. GroupBy and Aggregation

### Basics

```python
df = pd.DataFrame({
    "dept":   ["eng", "eng", "sales", "sales", "eng"],
    "level":  ["senior", "junior", "senior", "junior", "senior"],
    "salary": [120, 80, 90, 60, 130],
    "bonus":  [15, 8, 10, 5, 20],
})

g = df.groupby("dept")          # GroupBy object (lazy — nothing computed yet)
g["salary"].mean()              # mean salary per dept
g[["salary", "bonus"]].sum()    # sum of multiple columns
g.size()                        # number of rows per group
```

### `.agg()` — Multiple Aggregations

```python
# Old-style dict (still works but suppresses column name inference)
g["salary"].agg(["mean", "std", "max"])

# Named aggregations (pandas >= 0.25) — cleaner column names
result = df.groupby("dept").agg(
    avg_salary=("salary", "mean"),
    max_salary=("salary", "max"),
    total_bonus=("bonus",  "sum"),
    headcount=  ("salary", "count"),
)
# result columns: avg_salary, max_salary, total_bonus, headcount
```

### `.transform()` — Broadcast Back to Original Shape

Unlike `.agg()`, `.transform()` returns a Series/DataFrame with the **same index as the input** — great for feature engineering.

```python
# Add group mean as a new column (same length as df)
df["dept_avg_salary"] = df.groupby("dept")["salary"].transform("mean")

# Normalise salary within each department
df["salary_norm"] = (
    df["salary"] - df.groupby("dept")["salary"].transform("mean")
) / df.groupby("dept")["salary"].transform("std")
```

### `.apply()` — Arbitrary Functions

Use when `.agg` / `.transform` aren't enough. Note: slower than vectorised alternatives.

```python
def top_earner(group):
    return group.nlargest(1, "salary")

df.groupby("dept").apply(top_earner)

# Preserve the group index instead of re-using the original index
df.groupby("dept", group_keys=False).apply(top_earner)
```

### Common Pitfalls

```python
# Pitfall 1: agg flattens the index — reset if you need flat columns
result = df.groupby(["dept", "level"])["salary"].mean().reset_index()

# Pitfall 2: as_index=False keeps group keys as columns (no MultiIndex)
df.groupby("dept", as_index=False)["salary"].mean()

# Pitfall 3: NaN groups are dropped by default
df.groupby("dept", dropna=False)["salary"].mean()  # include NaN groups

# Pitfall 4: observed=True prevents explosion with Categorical groupby keys
df["dept"] = df["dept"].astype("category")
df.groupby("dept", observed=True)["salary"].mean()
```

---

## 4. Merging and Joining

### `pd.merge()` — the Core Tool

```python
left  = pd.DataFrame({"id": [1, 2, 3], "name": ["Alice", "Bob", "Carol"]})
right = pd.DataFrame({"id": [1, 2, 4], "score": [88, 95, 70]})

# Inner join — only matching ids
pd.merge(left, right, on="id", how="inner")   # ids 1, 2

# Left join — all rows from left, NaN where no match
pd.merge(left, right, on="id", how="left")    # ids 1, 2, 3

# Right join — all rows from right
pd.merge(left, right, on="id", how="right")   # ids 1, 2, 4

# Outer join — all rows from both
pd.merge(left, right, on="id", how="outer")   # ids 1, 2, 3, 4
```

### One-to-Many and Many-to-Many

```python
orders = pd.DataFrame({"customer_id": [1, 1, 2], "order": ["A", "B", "C"]})
customers = pd.DataFrame({"customer_id": [1, 2], "city": ["NYC", "LA"]})

# One-to-many: each customer can have multiple orders
pd.merge(customers, orders, on="customer_id")
# Result has 3 rows — city is repeated for customer 1

# Many-to-many (use carefully — can cause row explosion)
tags = pd.DataFrame({"prod": ["X", "X", "Y"], "tag": ["red", "sale", "red"]})
products = pd.DataFrame({"prod": ["X", "Y"], "price": [10, 20]})
pd.merge(products, tags, on="prod")
```

### Useful Parameters

```python
# Different key names on left and right
pd.merge(left, right, left_on="id", right_on="user_id")

# Merge on index
pd.merge(left.set_index("id"), right.set_index("id"),
         left_index=True, right_index=True)

# Diagnose mismatches with indicator column
merged = pd.merge(left, right, on="id", how="outer", indicator=True)
merged["_merge"].value_counts()
# both / left_only / right_only

# Resolve duplicate column names
pd.merge(left, right, on="id", suffixes=("_left", "_right"))
```

### `pd.concat()` vs `pd.merge()`

```python
# concat: stack DataFrames along an axis (no key matching)
df1 = pd.DataFrame({"A": [1, 2]})
df2 = pd.DataFrame({"A": [3, 4]})
pd.concat([df1, df2], ignore_index=True)        # stack rows
pd.concat([df1, df2], axis=1)                   # stack columns (side by side)

# join: convenience wrapper for index-based merge on the calling DataFrame
left.join(right.set_index("id"), on="id")       # equivalent to left merge on index
```

---

## 5. Reshaping

### `pivot` and `pivot_table`

```python
df = pd.DataFrame({
    "date":   ["2024-01", "2024-01", "2024-02", "2024-02"],
    "region": ["North", "South", "North", "South"],
    "sales":  [100, 150, 120, 130],
})

# pivot — requires unique (index, columns) combos
df.pivot(index="date", columns="region", values="sales")

# pivot_table — handles duplicates via aggregation
df.pivot_table(index="date", columns="region", values="sales",
               aggfunc="sum", fill_value=0, margins=True)
```

### `melt` — Wide to Long

```python
wide = pd.DataFrame({
    "name":    ["Alice", "Bob"],
    "math":    [90, 80],
    "science": [85, 92],
})

long = wide.melt(id_vars="name", var_name="subject", value_name="score")
#    name  subject  score
# 0  Alice     math     90
# 1    Bob     math     80
# 2  Alice  science     85
# 3    Bob  science     92
```

### `stack` / `unstack`

```python
# unstack: move an index level to columns (long → wide)
df_mi = df.set_index(["date", "region"])["sales"]
df_mi.unstack("region")   # region labels become column headers

# stack: move columns to an index level (wide → long)
wide_df = df_mi.unstack("region")
wide_df.stack()           # back to original long form
```

### `explode` — Lists in Cells

```python
df = pd.DataFrame({
    "user":  ["Alice", "Bob"],
    "tags":  [["python", "ml"], ["sql"]],
})

df.explode("tags", ignore_index=True)
#    user    tags
# 0  Alice  python
# 1  Alice      ml
# 2    Bob     sql
```

---

## 6. Time Series

### Parsing Dates

```python
# parse_dates during read_csv
df = pd.read_csv("sales.csv", parse_dates=["date"])

# Manual conversion
df["date"] = pd.to_datetime(df["date"])
df["date"] = pd.to_datetime(df["date"], format="%Y/%m/%d")  # explicit format (faster)
df["date"] = pd.to_datetime(df["date"], errors="coerce")    # NaT for unparseable
```

### Setting and Using a DatetimeIndex

```python
df = df.set_index("date")
df.index.freq                     # infer frequency (None if irregular)
df = df.asfreq("D", fill_value=0) # force daily frequency, fill gaps

# Slice by string — very convenient
df["2024"]                        # all of 2024
df["2024-06"]                     # June 2024
df["2024-06-01":"2024-06-15"]     # date range
```

### Resampling

```python
# Aggregate irregular data to a regular frequency
daily = df.resample("D")["value"].sum()    # daily totals
weekly = df.resample("W")["value"].mean()  # weekly average
monthly = df.resample("ME")["value"].agg(  # multiple aggs, month-end
    open="first", close="last", high="max", low="min"
)

# Upsample (lower → higher frequency) and forward-fill
df.resample("h").ffill()          # hourly, forward-fill from daily
```

### Rolling / Window Functions

```python
df["rolling_7d_mean"] = df["value"].rolling(7).mean()      # 7-period window
df["rolling_7d_std"]  = df["value"].rolling(7).std()

# Time-based window (last 7 days, not 7 rows)
df["rolling_7d"] = df["value"].rolling("7D").mean()

# Expanding window (cumulative)
df["cumulative_mean"] = df["value"].expanding().mean()

# Exponentially weighted moving average
df["ewm_7"] = df["value"].ewm(span=7).mean()
```

### Shifting and Lagging

```python
df["prev_value"]  = df["value"].shift(1)    # lag by 1 period
df["next_value"]  = df["value"].shift(-1)   # lead by 1 period
df["pct_change"]  = df["value"].pct_change()
df["diff"]        = df["value"].diff()      # first difference
```

### Timezone-Aware Datetimes

```python
# Localize a naive DatetimeIndex
df.index = df.index.tz_localize("UTC")

# Convert to another timezone
df.index = df.index.tz_convert("Asia/Kolkata")

# Create tz-aware timestamps directly
pd.Timestamp("2024-01-01", tz="US/Eastern")
```

---

## 7. Missing Data and Imputation

### Detection

```python
df.isna()          # boolean DataFrame of NaN locations
df.isna().sum()    # count of NaN per column
df.isna().mean()   # fraction missing per column

df.notna()         # inverse of isna()
```

### Dropping

```python
df.dropna()                        # drop rows with any NaN
df.dropna(axis=1)                  # drop columns with any NaN
df.dropna(how="all")               # only drop rows where ALL values are NaN
df.dropna(subset=["A", "B"])       # only consider columns A and B
df.dropna(thresh=3)                # keep rows with at least 3 non-NaN values
```

### Filling

```python
df.fillna(0)                       # fill all NaN with a constant
df["A"].fillna(df["A"].mean())     # fill with column mean

# Forward-fill and back-fill
df.fillna(method="ffill")          # deprecated in 2.x — use:
df.ffill()                         # forward-fill (propagate last valid value)
df.bfill()                         # back-fill (propagate next valid value)
df.ffill(limit=2)                  # fill at most 2 consecutive NaNs

# Fill with interpolation
df["A"].interpolate(method="linear")     # linear between neighbours
df["A"].interpolate(method="time")       # requires DatetimeIndex
df["A"].interpolate(method="polynomial", order=2)
```

### Missing Data in GroupBy

```python
# By default, NaN groups are excluded AND NaN values are excluded from aggregations
# NaN groups: include with dropna=False
df.groupby("dept", dropna=False)["salary"].mean()

# Fill missing before groupby
df["salary"] = df.groupby("dept")["salary"].transform(lambda x: x.fillna(x.mean()))
```

---

## 8. Dtypes and Memory

### Checking and Casting

```python
df.dtypes                          # dtype of each column
df.memory_usage(deep=True)         # memory in bytes per column
df.info(memory_usage="deep")       # combined summary

# Cast explicitly
df["A"] = df["A"].astype("int32")
df["date"] = df["date"].astype("datetime64[ns]")
df["label"] = df["label"].astype("category")
```

### Nullable Integer / Float Dtypes

Pandas 1.0+ introduced nullable extension types that can hold integers alongside NaN (regular `int64` becomes `float64` as soon as one NaN appears).

```python
# Nullable integer (capital I)
df["count"] = df["count"].astype("Int64")   # NaN-safe integer
df["flag"]  = df["flag"].astype("boolean")  # NaN-safe bool

# Nullable float
df["score"] = df["score"].astype("Float64")
```

### Categorical Dtype

Use when a column has low cardinality (few unique values relative to row count).

```python
df["dept"] = df["dept"].astype("category")
df["dept"].cat.categories          # Index of unique categories
df["dept"].cat.codes               # integer codes underlying the categories

# Add / rename categories
df["dept"] = df["dept"].cat.add_categories(["hr"])
df["dept"] = df["dept"].cat.rename_categories({"eng": "engineering"})
```

### Downcasting to Save Memory

```python
def downcast_df(df):
    for col in df.select_dtypes("integer"):
        df[col] = pd.to_numeric(df[col], downcast="integer")
    for col in df.select_dtypes("float"):
        df[col] = pd.to_numeric(df[col], downcast="float")
    for col in df.select_dtypes("object"):
        if df[col].nunique() / len(df) < 0.5:   # low cardinality heuristic
            df[col] = df[col].astype("category")
    return df

df = downcast_df(df)
# Typical savings: 50–70 % for mixed-type DataFrames
```

---

## 9. Performance

### Prefer Vectorised Operations

```python
# ❌ Python loop — very slow for large DataFrames
for i, row in df.iterrows():
    df.at[i, "tax"] = row["salary"] * 0.3

# ✅ Vectorised — runs in C under the hood
df["tax"] = df["salary"] * 0.3

# ✅ np.where for conditional logic
df["bracket"] = np.where(df["salary"] > 100, "high", "low")

# ✅ np.select for multiple conditions
conditions = [df["salary"] > 120, df["salary"] > 80]
choices    = ["senior", "mid"]
df["bracket"] = np.select(conditions, choices, default="junior")
```

### `eval()` and `query()`

Faster than pure Python for large DataFrames because they avoid creating intermediate copies.

```python
# query() — filter rows with a string expression
df.query("salary > 100 and dept == 'eng'")
df.query("dept in @dept_list")          # reference Python variables with @

# eval() — compute new columns or expressions
df.eval("net = salary - bonus")         # inplace=False by default
df.eval("net = salary - bonus", inplace=True)

# eval() with a multi-line expression
df.eval("""
    gross = salary + bonus
    tax   = gross * 0.3
    net   = gross - tax
""", inplace=True)
```

### Chunked Reading for Large Files

```python
chunk_size = 100_000
chunks = []
for chunk in pd.read_csv("big.csv", chunksize=chunk_size):
    chunk = chunk[chunk["value"] > 0]    # filter early
    chunks.append(chunk.groupby("dept")["value"].sum())

result = pd.concat(chunks).groupby(level=0).sum()
```

### Other Tips

```python
# Avoid growing a DataFrame in a loop — collect then concat
rows = []
for item in data:
    rows.append(process(item))
df = pd.DataFrame(rows)        # one concat at the end

# Use .values or .to_numpy() for tight numerical loops
arr = df["salary"].to_numpy()  # pure NumPy array, no pandas overhead

# copy=False avoids copying when you only need to read
df.to_numpy(copy=False)
```

---

## 10. IO Examples

### `read_csv`

```python
df = pd.read_csv(
    "data.csv",
    dtype={"id": "int32", "score": "float32"},   # set dtypes up front (faster, less memory)
    parse_dates=["created_at", "updated_at"],
    date_format="%Y-%m-%d %H:%M:%S",             # explicit format, faster than inference
    usecols=["id", "score", "created_at"],        # read only needed columns
    nrows=10_000,                                 # read first N rows only
    skiprows=range(1, 101),                       # skip rows 1–100 (keep header)
    na_values=["N/A", "missing", "-"],            # custom NA strings
    compression="gzip",                           # auto-detected for .gz / .bz2 / .zip
)
```

### Parquet and Feather

```python
# Parquet — column-oriented, excellent compression, preserves dtypes
df.to_parquet("data.parquet", index=False)
df = pd.read_parquet("data.parquet", columns=["id", "score"])  # column pruning

# Feather — very fast read/write, good for inter-process exchange
df.to_feather("data.feather")
df = pd.read_feather("data.feather")
```

### Other Formats

```python
df.to_csv("out.csv", index=False, compression="gzip")
df.to_json("out.json", orient="records", lines=True)  # newline-delimited JSON
df.to_excel("out.xlsx", sheet_name="Sheet1", index=False)
df.to_sql("table", con=engine, if_exists="replace", index=False)

# Read from URL directly
df = pd.read_csv("https://example.com/data.csv")
```

---

## 11. Advanced Indexing

### Boolean Masks

```python
mask_high   = df["salary"] > 100
mask_eng    = df["dept"] == "eng"

# Combine with bitwise operators (not `and` / `or`)
df[mask_high & mask_eng]
df[mask_high | mask_eng]
df[~mask_high]

# Use .any() / .all() for summary checks
mask_high.any()    # True if at least one row matches
mask_high.all()    # True only if every row matches
```

### `.query()` and `.eval()`

```python
# .query() supports index name directly
df.query("index > 2")
df.query("salary > @threshold")     # reference outer variable

# .eval() is useful for computed filters
df[df.eval("salary / bonus > 8")]
```

### Chained Indexing — What Goes Wrong

```python
# ❌ chained indexing — pandas may operate on a copy, silently
df[df["dept"] == "eng"]["salary"] = 999   # may not modify df!

# ✅ single .loc call — always modifies df in-place
df.loc[df["dept"] == "eng", "salary"] = 999

# ❌ chained read is harmless but fragile (may generate warning)
val = df[df["dept"] == "eng"]["salary"].max()

# ✅ cleaner and explicit
val = df.loc[df["dept"] == "eng", "salary"].max()
```

---

## 12. Common Methods and Shortcuts

### `assign()` — Add/Transform Columns Chainably

```python
result = (
    df
    .assign(tax=lambda x: x["salary"] * 0.3)
    .assign(net=lambda x: x["salary"] - x["tax"])
    .assign(dept=lambda x: x["dept"].str.upper())
)
# Original df is not modified
```

### `pipe()` — Chain Custom Functions

```python
def add_tax(df, rate=0.3):
    return df.assign(tax=df["salary"] * rate)

def flag_senior(df):
    return df.assign(is_senior=df["salary"] > 100)

result = df.pipe(add_tax, rate=0.25).pipe(flag_senior)
```

### `rename()`

```python
df.rename(columns={"dept": "department", "A": "alpha"})
df.rename(index={0: "first", 1: "second"})
df.rename(str.upper, axis="columns")     # apply a function to all column names
```

### `map()` vs `apply()`

```python
# Series.map() — element-wise, works with dicts/functions/Series
df["dept"].map({"eng": "Engineering", "sales": "Sales"})   # dict lookup
df["salary"].map(lambda x: x * 1.1)

# Series.apply() — element-wise too, but more flexible (can return complex types)
df["salary"].apply(lambda x: "high" if x > 100 else "low")

# DataFrame.apply() — apply along an axis
df[["salary", "bonus"]].apply("mean", axis=0)   # column means
df[["salary", "bonus"]].apply("sum",  axis=1)   # row sums
```

### Frequency and Counts

```python
df["dept"].value_counts()                 # counts descending
df["dept"].value_counts(normalize=True)   # proportions
df["dept"].value_counts(dropna=False)     # include NaN count

df["dept"].nunique()                      # number of unique non-NaN values
df["dept"].unique()                       # array of unique values

df[["dept", "level"]].value_counts()      # combo frequencies
```

### `isin()` and `sample()`

```python
df[df["dept"].isin(["eng", "sales"])]     # filter to a list of values
df[~df["dept"].isin(["hr"])]             # exclude values

df.sample(n=100)                          # random 100 rows
df.sample(frac=0.1, random_state=42)      # 10 % of rows, reproducible
df.sample(n=5, weights=df["salary"])      # weighted sampling
```

### Useful One-Liners

```python
df.describe()                             # summary statistics for numeric columns
df.describe(include="all")                # include object/category columns
df.head(10)                               # first 10 rows
df.tail(10)                               # last 10 rows
df.nlargest(5, "salary")                  # top 5 by salary
df.nsmallest(5, "salary")                 # bottom 5 by salary

df.duplicated().sum()                     # count duplicate rows
df.drop_duplicates(subset=["id"])         # drop on specific columns
df.drop_duplicates(keep="last")           # keep last occurrence

df.sort_values("salary", ascending=False) # sort descending
df.sort_values(["dept", "salary"])        # multi-column sort
df.sort_index()                           # sort by index

df.clip(lower=0, upper=200)              # clip outliers in numeric columns
df["salary"].round(2)                     # round to 2 decimal places
```

---

*Generated as a companion to the pandas-notes repository. Contributions welcome.*
