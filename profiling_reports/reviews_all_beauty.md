# Dataset Profiling Report — All Beauty — Reviews

## 1. Dataset Overview

- Source file: `/home/cvaxp/data/amazon_lakehouse/bronze/reviews/all_beauty/All_Beauty.jsonl` (326,611,506 bytes).
- Physical lines: **701,528**; valid JSON records: **701,528**; malformed JSON lines: **0**.
- Description: Amazon Reviews 2023 All Beauty — Reviews JSONL data.
- Record grain: one review event per JSON object.
- Example record (review body and reviewer identifier suppressed):

```json
{
  "rating": 5.0,
  "title": "Such a lovely scent but not overpowering.",
  "text": "[omitted for privacy]",
  "images": [],
  "asin": "B00YQ6X8EO",
  "parent_asin": "B00YQ6X8EO",
  "user_id": "[redacted]",
  "timestamp": 1588687728923,
  "helpful_vote": 0,
  "verified_purchase": true
}
```

## 2. Schema Discovery

- Top level fields: `asin`, `helpful_vote`, `images`, `parent_asin`, `rating`, `text`, `timestamp`, `title`, `user_id`, `verified_purchase`.
- Maximum observed nesting depth: **3** (root object = depth 0).
- Tree shows observed raw JSON types; no Spark type inference was used. `details.*` represents dynamic attribute values.

```text
asin : string
helpful_vote : integer
images : array
  [] : object
    attachment_type : string
    large_image_url : string
    medium_image_url : string
    small_image_url : string
parent_asin : string
rating : float
text : string
timestamp : integer
title : string
user_id : string
verified_purchase : boolean
```

## 3. Field Profiles

All meanings below are inferred from field names and observed values; source documentation was not used to verify semantics. An eligible unit is a root record for top level fields, an existing parent object for object children, or an array element for `[]` paths.

| Field path | Raw JSON types | Purpose | Representative value | Observation |
|---|---|---|---|---|
| `asin` | string | Inferred: Reviewed item identifier | "B00YQ6X8EO" | — |
| `helpful_vote` | integer | Inferred: Helpful vote count | 0 | — |
| `images` | array | Inferred: Associated image entries | [] | — |
| `images[]` | object | Inferred: Associated image entries | {"small_image_url": "https://images-na.ssl-images-amazon.com/images/I/71e9Noi7dJL._SL256_.jpg",… | — |
| `images[].attachment_type` | string | Inferred from field name; precise semantics unverified | "IMAGE" | — |
| `images[].large_image_url` | string | Inferred from field name; precise semantics unverified | "https://images-na.ssl-images-amazon.com/images/I/71e9Noi7dJL._SL1600_.jpg" | — |
| `images[].medium_image_url` | string | Inferred from field name; precise semantics unverified | "https://images-na.ssl-images-amazon.com/images/I/71e9Noi7dJL._SL800_.jpg" | — |
| `images[].small_image_url` | string | Inferred from field name; precise semantics unverified | "https://images-na.ssl-images-amazon.com/images/I/71e9Noi7dJL._SL256_.jpg" | — |
| `parent_asin` | string | Inferred: Parent product identifier | "B00YQ6X8EO" | — |
| `rating` | float | Inferred: Star rating given by reviewer | 5.0 | — |
| `text` | string | Inferred: Review body | [redacted or omitted] | — |
| `timestamp` | integer | Inferred: Review event time in Unix milliseconds | 1588687728923 | — |
| `title` | string | Inferred: Review or product title | "Such a lovely scent but not overpowering." | — |
| `user_id` | string | Inferred: Reviewer identifier | [redacted or omitted] | — |
| `verified_purchase` | boolean | Inferred: Purchase verification flag | true | — |

## 4. Nested Structures

| Path | Structure | Eligible units | Empty arrays/objects | Notes |
|---|---|---:|---:|---|
| `images` | array of object | 701,528 | 641,844 | — |
| `images[]` | object | 107,122 | 0 | — |

Representative nested structures (arrays limited to one element):

```json
{
  "images": [
    {
      "small_image_url": "https://images-na.ssl-images-amazon.com/images/I/71e9Noi7dJL._SL256_.jpg",
      "medium_image_url": "https://images-na.ssl-images-amazon.com/images/I/71e9Noi7dJL._SL800_.jpg",
      "large_image_url": "https://images-na.ssl-images-amazon.com/images/I/71e9Noi7dJL._SL1600_.jpg",
      "attachment_type": "IMAGE"
    }
  ]
}
```

Array paths with mixed nonnull element types: none observed in the full scan.

## 5. Data Quality

### 5.1. Missing and Empty Values

Counts are exact. For object children, missing means the key is absent from an existing parent object; a missing parent never creates missing child counts. For `[]` paths, eligible units are observed elements, so missing is N/A. `details.*` counts observed dynamic values; missing is N/A. Empty string and whitespace are separate. A completely empty field has no nonempty observed value.

| Field path | Eligible count | Missing | Null | Empty string | Whitespace | Empty array | Empty object | Placeholder |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `asin` | 701,528 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `helpful_vote` | 701,528 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images` | 701,528 | 0 | 0 | 0 | 0 | 641,844 | 0 | 0 |
| `images[]` | 107,122 | N/A | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].attachment_type` | 107,122 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].large_image_url` | 107,122 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].medium_image_url` | 107,122 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].small_image_url` | 107,122 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `parent_asin` | 701,528 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `rating` | 701,528 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `text` | 701,528 | 0 | 0 | 107 | 613 | 0 | 0 | 184 |
| `timestamp` | 701,528 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `title` | 701,528 | 0 | 0 | 0 | 0 | 0 | 0 | 278 |
| `user_id` | 701,528 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `verified_purchase` | 701,528 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Completely empty fields: none observed.

### 5.2. Invalid and Inconsistent Values

| Field path | Issue | Affected count | Example | Classification |
|---|---|---:|---|---|
| — | No issue found by executed checks | 0 | — | — |

Observed `verified_purchase` values (top 10): `True` 634,969, `False` 66,559.

The range checks are exploratory: ratings were checked against 0–5, counts against zero, and timestamps for positive Unix milliseconds no later than the profiling date. No category semantics or timestamp date-format parsing were imposed. String format anomalies beyond numeric strings were inspected through samples and are not an exhaustive check.

### 5.3. Duplicate Records

| Check | Candidate/key | Duplicate groups | Records in groups | Redundant records/elements | Example |
|---|---|---:|---:|---:|---|
| raw | Exact line bytes, excluding line ending | 6,138 | 13,413 | 7,275 | hash 000d5e8ffdb87ef04bf4f642580b3cbc |
| logical | Canonical JSON content, sorted keys | 6,138 | 13,413 | 7,275 | hash 0009d8778b4e101f23f60f7decfab7dd |
| key | `user_id`, `asin`, `timestamp` | 6,139 | 13,415 | 7,276 | ["[redacted]", "B07RJ36BZQ", 1587589979719] |

Candidate key groups with conflicting full JSON content: **1**. Repeated identifiers may reflect legitimate record grain or source repetition; they require investigation.

| Array path | Affected parent arrays | Redundant elements | Example |
|---|---:|---:|---|
| `images` | 493 | 692 | [{"small_image_url": "https://images-na.ssl-images-amazon.com/images/I/816IJvTg71L._SL256_.jpg", "me |

Array element duplicates are by canonical JSON value and include repeated primitive values and objects.

## 6. Profiling Execution Notes

- Tools: Python 3 standard library streaming parser and external `sort` with a 128 MB memory limit. Each source had one sequential full scan plus short reads for examples; input was never loaded fully into memory.
- Full scans: physical/valid/malformed counts, recursive observed types, missing and empty counts, selected deterministic validity checks, exact raw and logical duplicate hashes, candidate-key duplicates, and duplicate array elements.
- Sampling: first record for representative record; up to two values per field and two examples per issue during the full scan; nested example from an early populated record. Examples are illustrative, not random.
- Limits: source field meanings are inferred; numeric ranges are exploratory. Hash based duplicate counts use 128 bit BLAKE2b fingerprints, with negligible but nonzero collision risk. Dynamic `details` keys are summarized as a map; counts by individual key are shown only for common examples. No Spark inference or cross-dataset comparisons were performed.

