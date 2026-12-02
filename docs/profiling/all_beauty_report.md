# Data Profiling Report — All Beauty

## 1. Overview

### Objective

The objective of this report is to assess the structure, completeness, uniqueness, validity, and relational integrity of the Amazon Reviews 2023 All Beauty dataset before designing the Bronze-to-Silver transformation pipeline.

The profiling results provide a foundation for schema design, data contracts, transformation rules, and automated data quality checks.

### Data Source

- **Dataset:** Amazon Reviews 2023
- **Category:** All Beauty
- **Source:** https://amazon-reviews-2023.github.io/
- **File format:** JSON Lines (JSONL)
- **Processing engine:** Apache Spark (PySpark)
- **Execution environment:** Local Spark on WSL Ubuntu
- **Profiling script:** `notebooks/exploration/profile_all_beauty.py`

## 2. Dataset Summary

| Metric | Reviews | Products |
|---|---:|---:|
| Source records | 701,528 | 112,590 |
| Top-level columns | 10 | 14 |
| Input partitions | 4 | 4 |
| Exact duplicate records | 7,275 | 0 |
| Distinct records | 694,253 | 112,590 |

The datasets contain semi-structured data, including primitive values, arrays, nested structures, and dynamic product attributes.

## 3. Profiling Methodology

The profiling process consists of ten checks:

| ID | Profiling Check | Execution Status |
|---|---|---|
| 01 | Schema Inspection | Completed |
| 02 | Record Count | Completed |
| 03 | Partition Inspection | Completed |
| 04 | Null Value Profiling | Completed |
| 05 | Empty Value Profiling | Completed |
| 06 | Duplicate Detection | Completed |
| 07 | Cardinality Analysis | Completed |
| 08 | Value Range Validation | Completed |
| 09 | Nested Data Profiling | Completed |
| 10 | Referential Integrity | Completed |

All profiling checks were executed successfully. Completion indicates successful execution, not necessarily compliance with future data quality requirements.

No source records were modified during profiling.

## 4. Schema Inspection

### 4.1 Reviews Schema

| Column | Inferred Data Type |
|---|---|
| asin | String |
| parent_asin | String |
| user_id | String |
| rating | Double |
| title | String |
| text | String |
| timestamp | Long |
| helpful_vote | Long |
| verified_purchase | Boolean |
| images | Array of Struct |

### 4.2 Products Schema

| Column | Inferred Data Type |
|---|---|
| parent_asin | String |
| main_category | String |
| title | String |
| average_rating | Double |
| rating_number | Long |
| price | Double |
| store | String |
| features | Array of String |
| description | Array of String |
| categories | Array of String |
| images | Array of Struct |
| videos | Array of Struct |
| details | Struct |
| bought_together | String |

The inferred type of `bought_together` is provisional because all observed values are NULL.

### 4.3 Schema Challenges

The `details` structure contains 464 nested fields, including inconsistent field naming conventions.

Examples:

- `Assembly Required` and `Assembly required`
- `Number Of Doors` and `Number of Doors`
- `Special Features` and `Special features`

Case-sensitive column resolution was enabled during exploration to prevent schema conflicts.

A more flexible representation should be evaluated during Silver Layer design.

## 5. Completeness Analysis

### 5.1 Null Values

No top-level NULL values were detected in the reviews dataset.

The following product columns contain NULL values:

| Column | Null Count | Null Rate |
|---|---:|---:|
| bought_together | 112,590 | 100.00% |
| price | 94,886 | 84.28% |
| store | 11,331 | 10.06% |

Missing prices must not be interpreted as zero-priced products.

### 5.2 Empty Values

| Dataset | Column | Empty Records |
|---|---|---:|
| Reviews | images | 641,844 |
| Reviews | text | 720 |
| Products | categories | 112,590 |
| Products | description | 93,428 |
| Products | features | 95,213 |
| Products | title | 12 |
| Products | videos | 96,708 |

Empty arrays and missing optional attributes do not necessarily indicate invalid records.

Columns with no populated values in All Beauty should be evaluated across additional categories before removal.

## 6. Duplicate Detection

### 6.1 Exact Duplicates

| Metric | Count |
|---|---:|
| Original reviews | 701,528 |
| Exact duplicate reviews | 7,275 |
| Distinct reviews | 694,253 |
| Duplicate rate | 1.04% |

No exact duplicate product records were detected.

### 6.2 Composite Key Conflict

The following combination was evaluated as a candidate review identifier:

`(user_id, asin, timestamp)`

After exact duplicate removal, one conflicting key remained.

The two conflicting records were identical except for `helpful_vote`, which contained values of 0 and 1.

This may represent different observations of the same review. However, the dataset does not provide sufficient collection-time metadata to confirm the update sequence.

A proposed resolution is to retain the highest `helpful_vote` when all other review attributes are identical.

This policy requires validation across additional categories.

## 7. Cardinality Analysis

### 7.1 Reviews

| Column or Column Group | Distinct Count |
|---|---:|
| user_id | 631,986 |
| asin | 115,709 |
| parent_asin | 112,565 |
| user_id, asin | 694,252 |
| user_id, asin, timestamp | 694,252 |

### 7.2 Products

| Column | Distinct Count |
|---|---:|
| parent_asin | 112,590 |
| store | 30,765 |
| main_category | 2 |

The `parent_asin` column is a valid candidate product key within the All Beauty dataset.

Cross-category uniqueness has not yet been verified.

### 7.3 Category Distribution

| Main Category | Product Count |
|---|---:|
| All Beauty | 112,135 |
| Premium Beauty | 455 |

The source file category does not always match the product's `main_category`.

The Silver Layer should distinguish between source category and product category.

## 8. Value Range Validation

### 8.1 Numerical Statistics

| Column | Minimum | Maximum | Average |
|---|---:|---:|---:|
| rating | 1.00 | 5.00 | 3.96 |
| helpful_vote | 0 | 646 | 0.92 |
| price | 0.01 | 2,548.98 | 27.26 |
| average_rating | 1.00 | 5.00 | 3.88 |
| rating_number | 1 | 30,206 | 50.54 |

Price statistics exclude NULL values.

### 8.2 Validation Results

| Validation Rule | Violations |
|---|---:|
| Invalid review rating | 0 |
| Negative helpful votes | 0 |
| Nonpositive timestamp | 0 |
| Invalid product price | 0 |
| Invalid average rating | 0 |
| Negative rating count | 0 |

No violations were detected under the implemented validation rules.

### 8.3 Temporal Coverage

- **Earliest review:** 2000-11-01 04:24:18 UTC
- **Latest review:** 2023-09-09 00:39:36.666 UTC
- **Source timestamp unit:** Unix milliseconds

The Silver Layer should convert source timestamps into a consistent UTC timestamp representation.

## 9. Nested Data Profiling

### 9.1 Array Statistics

| Dataset | Column | Min Size | Max Size | Avg Size | Total Elements |
|---|---|---:|---:|---:|---:|
| Reviews | images | 0 | 29 | 0.153 | 107,122 |
| Products | categories | 0 | 0 | 0.000 | 0 |
| Products | description | 0 | 152 | 0.431 | 48,557 |
| Products | features | 0 | 13 | 0.644 | 72,554 |
| Products | images | 1 | 22 | 4.878 | 549,209 |
| Products | videos | 0 | 10 | 0.361 | 40,679 |

No arrays containing direct NULL elements were detected.

This check does not establish the completeness or validity of individual fields inside nested structs.

### 9.2 Product Details Structure

| Metric | Value |
|---|---:|
| Total nested fields | 464 |
| Minimum populated fields | 0 |
| Maximum populated fields | 23 |
| Average populated fields | 5.47 |
| Products without populated details | 4,512 |
| Field population density | 1.18% |
| Field sparsity | 98.82% |

The current representation produces a highly sparse schema.

A key-value representation using Spark MapType should be evaluated to support dynamic product attributes and reduce schema complexity.

The final representation must preserve source information and account for possible heterogeneous value types.

## 10. Referential Integrity

The relationship between reviews and products was evaluated using `parent_asin`.

| Metric | Count |
|---|---:|
| Unique product keys | 112,590 |
| Unique product keys referenced by reviews | 112,565 |
| Orphan review records | 0 |
| Missing product keys | 0 |
| Products without reviews | 25 |

All reviews have matching product metadata within the All Beauty dataset.

Products without reviews are valid records and should not be removed solely because they have no corresponding review.

## 11. Data Quality Findings

| ID | Finding | Proposed Severity |
|---|---|---|
| DQ-01 | Exact duplicate reviews | High |
| DQ-02 | Conflicting candidate review key | High |
| DQ-03 | High product price missingness | Medium |
| DQ-04 | Inconsistent nested field names | High |
| DQ-05 | Highly sparse product details schema | Medium |
| DQ-06 | Entirely NULL bought_together column | Low |
| DQ-07 | Entirely empty categories array | Low |
| DQ-08 | Empty review text | Medium |
| DQ-09 | Empty product titles | Medium |
| DQ-10 | HTML markup in review text | Medium |
| DQ-11 | Source and product category differences | Medium |

Severity classifications are preliminary engineering assessments and should be aligned with downstream consumer requirements.

## 12. Proposed Silver Layer Transformations

| ID | Transformation | Status |
|---|---|---|
| TR-01 | Remove exact duplicate reviews | Proposed |
| TR-02 | Resolve conflicting review records | Proposed |
| TR-03 | Generate deterministic review identifiers | Proposed |
| TR-04 | Convert Unix milliseconds to UTC timestamps | Proposed |
| TR-05 | Preserve missing prices and stores as NULL | Proposed |
| TR-06 | Preserve reviews with empty text or images | Proposed |
| TR-07 | Evaluate MapType for dynamic product details | Proposed |
| TR-08 | Add source category metadata | Proposed |
| TR-09 | Preserve products without reviews | Proposed |
| TR-10 | Normalize HTML markup while preserving source text | Proposed |
| TR-11 | Standardize missing and empty product titles | Proposed |

### Expected Record Counts

If exact duplicate removal and the proposed conflict resolution policy are applied:

| Dataset | Source Records | Expected Silver Records |
|---|---:|---:|
| Reviews | 701,528 | 694,252 |
| Products | 112,590 | 112,590 |

These counts are projections, not actual Silver Layer execution results.

## 13. Limitations

- Profiling covers only the All Beauty category.
- Schema inference may not represent all source categories.
- Cross-category identifier uniqueness has not been verified.
- Nested struct fields have not been individually validated.
- Source review version history is unavailable.
- Numerical outliers have not been independently verified.
- The profiling script is exploratory and does not enforce production data contracts.
- Performance and cloud processing costs have not yet been benchmarked.

## 14. Conclusion

The All Beauty dataset provides a suitable initial workload for developing and validating the Amazon E-commerce Lakehouse pipeline.

The main engineering challenges are review deduplication, missing product attributes, dynamic nested schemas, and consistent identifier generation.

The profiling findings will guide the implementation of explicit schemas, reusable transformations, data contracts, and automated quality checks.

Further profiling of Video Games and Electronics is required before establishing category-independent production rules.