# Dataset Profiling Report — Video Games — Reviews

## 1. Dataset Overview

- Source file: `/home/cvaxp/data/amazon_lakehouse/bronze/reviews/video_games/Video_Games.jsonl` (2,682,948,518 bytes).
- Physical lines: **4,624,615**; valid JSON records: **4,624,615**; malformed JSON lines: **0**.
- Description: Amazon Reviews 2023 Video Games — Reviews JSONL data.
- Record grain: one review event per JSON object.
- Example record (review body and reviewer identifier suppressed):

```json
{
  "rating": 4.0,
  "title": "It’s pretty sexual. Not my fav",
  "text": "[omitted for privacy]",
  "images": [],
  "asin": "B07DJWBYKP",
  "parent_asin": "B07DK1H3H5",
  "user_id": "[redacted]",
  "timestamp": 1608186804795,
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
| `asin` | string | Inferred: Reviewed item identifier | "B07DJWBYKP" | — |
| `helpful_vote` | integer | Inferred: Helpful vote count | 0 | — |
| `images` | array | Inferred: Associated image entries | [] | — |
| `images[]` | object | Inferred: Associated image entries | {"small_image_url": "https://images-na.ssl-images-amazon.com/images/I/41bzyynuwTL._SL256_.jpg",… | — |
| `images[].attachment_type` | string | Inferred from field name; precise semantics unverified | "IMAGE" | — |
| `images[].large_image_url` | string | Inferred from field name; precise semantics unverified | "https://images-na.ssl-images-amazon.com/images/I/41bzyynuwTL._SL1600_.jpg" | — |
| `images[].medium_image_url` | string | Inferred from field name; precise semantics unverified | "https://images-na.ssl-images-amazon.com/images/I/41bzyynuwTL._SL800_.jpg" | — |
| `images[].small_image_url` | string | Inferred from field name; precise semantics unverified | "https://images-na.ssl-images-amazon.com/images/I/41bzyynuwTL._SL256_.jpg" | — |
| `parent_asin` | string | Inferred: Parent product identifier | "B07DK1H3H5" | — |
| `rating` | float | Inferred: Star rating given by reviewer | 4.0 | — |
| `text` | string | Inferred: Review body | [redacted or omitted] | — |
| `timestamp` | integer | Inferred: Review event time in Unix milliseconds | 1608186804795 | — |
| `title` | string | Inferred: Review or product title | "It’s pretty sexual. Not my fav" | — |
| `user_id` | string | Inferred: Reviewer identifier | [redacted or omitted] | — |
| `verified_purchase` | boolean | Inferred: Purchase verification flag | true | — |

## 4. Nested Structures

| Path | Structure | Eligible units | Empty arrays/objects | Notes |
|---|---|---:|---:|---|
| `images` | array of object | 4,624,615 | 4,419,914 | — |
| `images[]` | object | 390,781 | 0 | — |

Representative nested structures (arrays limited to one element):

```json
{
  "images": [
    {
      "small_image_url": "https://images-na.ssl-images-amazon.com/images/I/41bzyynuwTL._SL256_.jpg",
      "medium_image_url": "https://images-na.ssl-images-amazon.com/images/I/41bzyynuwTL._SL800_.jpg",
      "large_image_url": "https://images-na.ssl-images-amazon.com/images/I/41bzyynuwTL._SL1600_.jpg",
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
| `asin` | 4,624,615 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `helpful_vote` | 4,624,615 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images` | 4,624,615 | 0 | 0 | 0 | 0 | 4,419,914 | 0 | 0 |
| `images[]` | 390,781 | N/A | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].attachment_type` | 390,781 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].large_image_url` | 390,781 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].medium_image_url` | 390,781 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].small_image_url` | 390,781 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `parent_asin` | 4,624,615 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `rating` | 4,624,615 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `text` | 4,624,615 | 0 | 0 | 323 | 3,295 | 0 | 0 | 1,316 |
| `timestamp` | 4,624,615 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `title` | 4,624,615 | 0 | 0 | 0 | 1 | 0 | 0 | 1,447 |
| `user_id` | 4,624,615 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `verified_purchase` | 4,624,615 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Completely empty fields: none observed.

### 5.2. Invalid and Inconsistent Values

| Field path | Issue | Affected count | Example | Classification |
|---|---|---:|---|---|
| `helpful_vote` | negative | 1 | -1 | CONFIRMED ISSUE |

Observed `verified_purchase` values (top 10): `True` 3,982,807, `False` 641,808.

The range checks are exploratory: ratings were checked against 0–5, counts against zero, and timestamps for positive Unix milliseconds no later than the profiling date. No category semantics or timestamp date-format parsing were imposed. String format anomalies beyond numeric strings were inspected through samples and are not an exhaustive check.

### 5.3. Duplicate Records

| Check | Candidate/key | Duplicate groups | Records in groups | Redundant records/elements | Example |
|---|---|---:|---:|---:|---|
| raw | Exact line bytes, excluding line ending | 45,195 | 98,841 | 53,646 | hash 0000ed1663dd61429edd48a86f6c5e12 |
| logical | Canonical JSON content, sorted keys | 45,195 | 98,841 | 53,646 | hash 00006b8fdf638e23ef96f08dadcb2a87 |
| key | `user_id`, `asin`, `timestamp` | 45,196 | 98,844 | 53,648 | ["[redacted]", "B08NVV4FTM", 1631106564139] |

Candidate key groups with conflicting full JSON content: **2**. Repeated identifiers may reflect legitimate record grain or source repetition; they require investigation.

| Array path | Affected parent arrays | Redundant elements | Example |
|---|---:|---:|---|
| `images` | 1,593 | 2,552 | [{"small_image_url": "https://m.media-amazon.com/images/I/711fayelfyL._SL256_.jpg", "medium_image_ur |

Array element duplicates are by canonical JSON value and include repeated primitive values and objects.

## 6. Profiling Execution Notes

- Tools: Python 3 standard library streaming parser and external `sort` with a 128 MB memory limit. Each source had one sequential full scan plus short reads for examples; input was never loaded fully into memory.
- Full scans: physical/valid/malformed counts, recursive observed types, missing and empty counts, selected deterministic validity checks, exact raw and logical duplicate hashes, candidate-key duplicates, and duplicate array elements.
- Sampling: first record for representative record; up to two values per field and two examples per issue during the full scan; nested example from an early populated record. Examples are illustrative, not random.
- Limits: source field meanings are inferred; numeric ranges are exploratory. Hash based duplicate counts use 128 bit BLAKE2b fingerprints, with negligible but nonzero collision risk. Dynamic `details` keys are summarized as a map; counts by individual key are shown only for common examples. No Spark inference or cross-dataset comparisons were performed.

