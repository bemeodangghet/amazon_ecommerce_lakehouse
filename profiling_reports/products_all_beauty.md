# Dataset Profiling Report — All Beauty — Products

## 1. Dataset Overview

- Source file: `/home/cvaxp/data/amazon_lakehouse/bronze/products/all_beauty/meta_All_Beauty.jsonl` (212,990,142 bytes).
- Physical lines: **112,590**; valid JSON records: **112,590**; malformed JSON lines: **0**.
- Description: Amazon Reviews 2023 All Beauty — Products JSONL data.
- Record grain: one product metadata entry per JSON object.
- Example record:

```json
{
  "main_category": "All Beauty",
  "title": "Howard LC0008 Leather Conditioner, 8-Ounce (4-Pack)",
  "average_rating": 4.8,
  "rating_number": 10,
  "features": [],
  "description": [],
  "price": null,
  "images": [
    {
      "thumb": "https://m.media-amazon.com/images/I/41qfjSfqNyL._SS40_.jpg",
      "large": "https://m.media-amazon.com/images/I/41qfjSfqNyL.jpg",
      "variant": "MAIN",
      "hi_res": null
    },
    {
      "thumb": "https://m.media-amazon.com/images/I/41w2yznfuZL._SS40_.jpg",
      "large": "https://m.media-amazon.com/images/I/41w2yznfuZL.jpg",
      "variant": "PT01",
      "hi_res": "https://m.media-amazon.com/images/I/71i77AuI9xL._SL1500_.jpg"
    }
  ],
  "videos": [],
  "store": "Howard Products",
  "categories": [],
  "details": {
    "Package Dimensions": "7.1 x 5.5 x 3 inches; 2.38 Pounds",
    "UPC": "617390882781"
  },
  "parent_asin": "B01CUPMQZE",
  "bought_together": null
}
```

## 2. Schema Discovery

- Top level fields: `average_rating`, `bought_together`, `categories`, `description`, `details`, `features`, `images`, `main_category`, `parent_asin`, `price`, `rating_number`, `store`, `title`, `videos`.
- Maximum observed nesting depth: **3** (root object = depth 0).
- Tree shows observed raw JSON types; no Spark type inference was used. `details.*` represents dynamic attribute values.

```text
average_rating : float
bought_together : null
categories : array
description : array
  [] : string
details : object
  * : string
features : array
  [] : string
images : array
  [] : object
    hi_res : null, string
    large : string
    thumb : string
    variant : string
main_category : string
parent_asin : string
price : float, null
rating_number : integer
store : null, string
title : string
videos : array
  [] : object
    title : string
    url : string
    user_id : string
```

## 3. Field Profiles

All meanings below are inferred from field names and observed values; source documentation was not used to verify semantics. An eligible unit is a root record for top level fields, an existing parent object for object children, or an array element for `[]` paths.

| Field path | Raw JSON types | Purpose | Representative value | Observation |
|---|---|---|---|---|
| `average_rating` | float | Inferred: Product average star rating | 4.8 | — |
| `bought_together` | null | Inferred: Co-purchase field | — | 112,590 null |
| `categories` | array | Inferred: Category hierarchy entries | [] | — |
| `description` | array | Inferred: Description text entries | [] | — |
| `description[]` | string | Inferred: Description text entries | "The Precision Plunger Bars are designed to work seamlessly with the Precision Disposable 1. 25… | — |
| `details` | object | Inferred: Variable product attribute map | {"Package Dimensions": "7.1 x 5.5 x 3 inches; 2.38 Pounds", "UPC": "617390882781"} | — |
| `details.*` | string | Inferred: value of a variable product attribute | "7.1 x 5.5 x 3 inches; 2.38 Pounds" | — |
| `features` | array | Inferred: Feature text entries | [] | — |
| `features[]` | string | Inferred: Feature text entries | "Material: 304 Stainless Steel; Brass tip" | — |
| `images` | array | Inferred: Associated image entries | [{"thumb": "https://m.media-amazon.com/images/I/41qfjSfqNyL._SS40_.jpg", "large": "https://m.me… | — |
| `images[]` | object | Inferred: Associated image entries | {"thumb": "https://m.media-amazon.com/images/I/41qfjSfqNyL._SS40_.jpg", "large": "https://m.med… | — |
| `images[].hi_res` | null, string | Inferred: High resolution image URL | "https://m.media-amazon.com/images/I/71i77AuI9xL._SL1500_.jpg" | Mixed types; 67,863 null |
| `images[].large` | string | Inferred: Large image URL | "https://m.media-amazon.com/images/I/41qfjSfqNyL.jpg" | — |
| `images[].thumb` | string | Inferred: Thumbnail image URL | "https://m.media-amazon.com/images/I/41qfjSfqNyL._SS40_.jpg" | — |
| `images[].variant` | string | Inferred: Image variant code | "MAIN" | — |
| `main_category` | string | Inferred: Source category label | "All Beauty" | — |
| `parent_asin` | string | Inferred: Parent product identifier | "B01CUPMQZE" | — |
| `price` | float, null | Inferred: Product price as provided | 6.99 | Mixed types; 94,886 null |
| `rating_number` | integer | Inferred: Count of ratings | 10 | — |
| `store` | null, string | Inferred: Store or brand label | "Howard Products" | Mixed types; 11,331 null |
| `title` | string | Inferred: Review or product title | "Howard LC0008 Leather Conditioner, 8-Ounce (4-Pack)" | — |
| `videos` | array | Inferred: Associated video entries | [] | — |
| `videos[]` | object | Inferred: Associated video entries | {"title": "2PC rainbow cloud bath bombs,Float on Water&Release Vivid Rainbow Color", "url": "ht… | — |
| `videos[].title` | string | Inferred: Review or product title | "2PC rainbow cloud bath bombs,Float on Water&Release Vivid Rainbow Color" | — |
| `videos[].url` | string | Inferred: Video URL | "https://www.amazon.com/vdp/518d95dae7fa43e8a78cbc009290c421?ref=dp_vse_rvc_0" | — |
| `videos[].user_id` | string | Inferred: Reviewer identifier | [redacted or omitted] | — |

## 4. Nested Structures

| Path | Structure | Eligible units | Empty arrays/objects | Notes |
|---|---|---:|---:|---|
| `categories` | array of unobserved element type | 112,590 | 112,590 | — |
| `description` | array of string | 112,590 | 93,428 | — |
| `details` | dynamic object (Map) | 112,590 | 4,512 | — |
| `features` | array of string | 112,590 | 95,213 | — |
| `images` | array of object | 112,590 | 0 | — |
| `images[]` | object | 549,209 | 0 | — |
| `videos` | array of object | 112,590 | 96,708 | — |
| `videos[]` | object | 40,679 | 0 | — |

`details` has 465 observed dynamic keys; 158 occur once. Most common: `Brand` (72,113), `Package Dimensions` (67,825), `UPC` (60,252), `Is Discontinued By Manufacturer` (39,527), `Item Form` (32,439), `Material` (30,942), `Hair Type` (26,719), `Unit Count` (23,855), `Product Dimensions` (23,277), `Age Range (Description)` (22,929), `Manufacturer` (19,802), `Item model number` (17,951).

Representative nested structures (arrays limited to one element):

```json
{
  "images": [
    {
      "thumb": "https://m.media-amazon.com/images/I/41qfjSfqNyL._SS40_.jpg",
      "large": "https://m.media-amazon.com/images/I/41qfjSfqNyL.jpg",
      "variant": "MAIN",
      "hi_res": null
    }
  ],
  "details": {
    "Package Dimensions": "7.1 x 5.5 x 3 inches; 2.38 Pounds",
    "UPC": "617390882781"
  },
  "features": [
    "Material: 304 Stainless Steel; Brass tip"
  ],
  "description": [
    "[text omitted]"
  ],
  "videos": [
    {
      "title": "2PC rainbow cloud bath bombs,Float on Water&Release Vivid Rainbow Color",
      "url": "https://www.amazon.com/vdp/518d95dae7fa43e8a78cbc009290c421?ref=dp_vse_rvc_0",
      "user_id": "[redacted]"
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
| `average_rating` | 112,590 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `bought_together` | 112,590 | 0 | 112,590 | 0 | 0 | 0 | 0 | 0 |
| `categories` | 112,590 | 0 | 0 | 0 | 0 | 112,590 | 0 | 0 |
| `description` | 112,590 | 0 | 0 | 0 | 0 | 93,428 | 0 | 0 |
| `description[]` | 48,557 | N/A | 0 | 0 | 0 | 0 | 0 | 1 |
| `details` | 112,590 | 0 | 0 | 0 | 0 | 0 | 4,512 | 0 |
| `details.*` | 615,813 | N/A | 0 | 485 | 0 | 0 | 0 | 98 |
| `features` | 112,590 | 0 | 0 | 0 | 0 | 95,213 | 0 | 0 |
| `features[]` | 72,554 | N/A | 0 | 0 | 0 | 0 | 0 | 0 |
| `images` | 112,590 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[]` | 549,209 | N/A | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].hi_res` | 549,209 | 0 | 67,863 | 0 | 0 | 0 | 0 | 0 |
| `images[].large` | 549,209 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].thumb` | 549,209 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].variant` | 549,209 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `main_category` | 112,590 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `parent_asin` | 112,590 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `price` | 112,590 | 0 | 94,886 | 0 | 0 | 0 | 0 | 0 |
| `rating_number` | 112,590 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `store` | 112,590 | 0 | 11,331 | 0 | 0 | 0 | 0 | 154 |
| `title` | 112,590 | 0 | 0 | 12 | 0 | 0 | 0 | 1 |
| `videos` | 112,590 | 0 | 0 | 0 | 0 | 96,708 | 0 | 0 |
| `videos[]` | 40,679 | N/A | 0 | 0 | 0 | 0 | 0 | 0 |
| `videos[].title` | 40,679 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `videos[].url` | 40,679 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `videos[].user_id` | 40,679 | 0 | 0 | 20,419 | 0 | 0 | 0 | 0 |

Completely empty fields: `bought_together`, `categories`.

### 5.2. Invalid and Inconsistent Values

| Field path | Issue | Affected count | Example | Classification |
|---|---|---:|---|---|
| — | No issue found by executed checks | 0 | — | — |

Observed `images[].variant` values (top 10): `MAIN` 112,353, `PT01` 86,144, `PT02` 77,605, `PT03` 70,835, `PT04` 64,545, `PT05` 57,098, `PT06` 44,701, `PT07` 20,545, `PT08` 12,129, `PT12` 932.

Observed `main_category` values (top 10): `All Beauty` 112,135, `Premium Beauty` 455.

The range checks are exploratory: ratings were checked against 0–5, counts against zero, and timestamps for positive Unix milliseconds no later than the profiling date. No category semantics or timestamp date-format parsing were imposed. String format anomalies beyond numeric strings were inspected through samples and are not an exhaustive check.

### 5.3. Duplicate Records

| Check | Candidate/key | Duplicate groups | Records in groups | Redundant records/elements | Example |
|---|---|---:|---:|---:|---|
| raw | Exact line bytes, excluding line ending | 0 | 0 | 0 | — |
| logical | Canonical JSON content, sorted keys | 0 | 0 | 0 | — |
| key | `parent_asin` | 0 | 0 | 0 | — |

Candidate key groups with conflicting full JSON content: **0**. Repeated identifiers may reflect legitimate record grain or source repetition; they require investigation.

| Array path | Affected parent arrays | Redundant elements | Example |
|---|---:|---:|---|
| `description` | 477 | 3,341 | ["Product Description", "Norelco's AccuVac Beard and Moustache Trimmer offers the best of both world |
| `features` | 184 | 293 | ["Eyelash growth serum", "Eyelash growth serum", "Eyelash growth serum", "Eyelash growth serum", "Ey |

Array element duplicates are by canonical JSON value and include repeated primitive values and objects.

## 6. Profiling Execution Notes

- Tools: Python 3 standard library streaming parser and external `sort` with a 128 MB memory limit. Each source had one sequential full scan plus short reads for examples; input was never loaded fully into memory.
- Full scans: physical/valid/malformed counts, recursive observed types, missing and empty counts, selected deterministic validity checks, exact raw and logical duplicate hashes, candidate-key duplicates, and duplicate array elements.
- Sampling: first record for representative record; up to two values per field and two examples per issue during the full scan; nested example from an early populated record. Examples are illustrative, not random.
- Limits: source field meanings are inferred; numeric ranges are exploratory. Hash based duplicate counts use 128 bit BLAKE2b fingerprints, with negligible but nonzero collision risk. Dynamic `details` keys are summarized as a map; counts by individual key are shown only for common examples. No Spark inference or cross-dataset comparisons were performed.

