# Dataset Profiling Report — Video Games — Products

## 1. Dataset Overview

- Source file: `/home/cvaxp/data/amazon_lakehouse/bronze/products/video_games/meta_Video_Games.jsonl` (437,375,785 bytes).
- Physical lines: **137,269**; valid JSON records: **137,269**; malformed JSON lines: **0**.
- Description: Amazon Reviews 2023 Video Games — Products JSONL data.
- Record grain: one product metadata entry per JSON object.
- Example record:

```json
{
  "main_category": "Video Games",
  "title": "Dash 8-300 Professional Add-On",
  "average_rating": 5.0,
  "rating_number": 1,
  "features": [
    "Features Dash 8-300 and 8-Q300 ('Q' rollout livery)",
    "Airlines - US Airways, South African Express, Bahamasair, Augsburg Airways, Lufthansa Cityline, British Airways (Union Jack), British European, FlyBe, Intersky, Wideroe, Iberia, Tyrolean, QantasLink, BWIA",
    "Airports include - London City, Frankfurt, Milan and Amsterdam Schipol",
    "Includes PSS PanelConfig and LoadEdit tools"
  ],
  "description": [
    "[text omitted]"
  ],
  "price": null,
  "images": [
    {
      "thumb": "https://m.media-amazon.com/images/I/21DVWE41A0L._SX38_SY50_CR,0,0,38,50_.jpg",
      "large": "https://m.media-amazon.com/images/I/21DVWE41A0L.jpg",
      "variant": "MAIN",
      "hi_res": null
    }
  ],
  "videos": [],
  "store": "Aerosoft",
  "categories": [
    "Video Games",
    "PC",
    "Games"
  ],
  "details": {
    "Pricing": "The strikethrough price is the List Price. Savings represents a discount off the List Price.",
    "Package Dimensions": "7.5 x 5.5 x 0.6 inches; 4.8 Ounces",
    "Type of item": "CD-ROM",
    "Rated": "Everyone",
    "Item Weight": "4.8 ounces",
    "Manufacturer": "Aerosoft N.A. LTD",
    "Date First Available": "October 2, 2001"
  },
  "parent_asin": "B000FH0MHO",
  "bought_together": null
}
```

## 2. Schema Discovery

- Top level fields: `author`, `average_rating`, `bought_together`, `categories`, `description`, `details`, `features`, `images`, `main_category`, `parent_asin`, `price`, `rating_number`, `store`, `subtitle`, `title`, `videos`.
- Maximum observed nesting depth: **3** (root object = depth 0).
- Tree shows observed raw JSON types; no Spark type inference was used. `details.*` represents dynamic attribute values.

```text
author : null, object
  about : array
    [] : string
  avatar : string
  name : string
average_rating : float
bought_together : null
categories : array
  [] : string
description : array
  [] : string
details : object
  * : object, string
    {key} : integer
features : array
  [] : string
images : array
  [] : object
    hi_res : null, string
    large : string
    thumb : string
    variant : string
main_category : null, string
parent_asin : string
price : float, null, string
rating_number : integer
store : null, string
subtitle : null, string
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
| `author` | null, object | Inferred from field name; precise semantics unverified | [redacted or omitted] | Mixed types; 136,853 missing; 154 null |
| `author.about` | array | Inferred from field name; precise semantics unverified | [redacted or omitted] | — |
| `author.about[]` | string | Inferred from field name; precise semantics unverified | [redacted or omitted] | — |
| `author.avatar` | string | Inferred from field name; precise semantics unverified | [redacted or omitted] | — |
| `author.name` | string | Inferred from field name; precise semantics unverified | [redacted or omitted] | — |
| `average_rating` | float | Inferred: Product average star rating | 5.0 | — |
| `bought_together` | null | Inferred: Co-purchase field | — | 137,269 null |
| `categories` | array | Inferred: Category hierarchy entries | ["Video Games", "PC", "Games"] | — |
| `categories[]` | string | Inferred: Category hierarchy entries | "Video Games" | — |
| `description` | array | Inferred: Description text entries | ["The Dash 8-300 Professional Add-On lets you pilot a real commuter special. Fly two versions o… | — |
| `description[]` | string | Inferred: Description text entries | "The Dash 8-300 Professional Add-On lets you pilot a real commuter special. Fly two versions of… | — |
| `details` | object | Inferred: Variable product attribute map | {"Pricing": "The strikethrough price is the List Price. Savings represents a discount off the L… | — |
| `details.*` | object, string | Inferred: value of a variable product attribute | "The strikethrough price is the List Price. Savings represents a discount off the List Price." | Mixed types |
| `details.*.{key}` | integer | Inferred: nested value inside a variable attribute | 137612 | — |
| `features` | array | Inferred: Feature text entries | ["Features Dash 8-300 and 8-Q300 ('Q' rollout livery)", "Airlines - US Airways, South African E… | — |
| `features[]` | string | Inferred: Feature text entries | "Features Dash 8-300 and 8-Q300 ('Q' rollout livery)" | — |
| `images` | array | Inferred: Associated image entries | [{"thumb": "https://m.media-amazon.com/images/I/21DVWE41A0L._SX38_SY50_CR,0,0,38,50_.jpg", "lar… | — |
| `images[]` | object | Inferred: Associated image entries | {"thumb": "https://m.media-amazon.com/images/I/21DVWE41A0L._SX38_SY50_CR,0,0,38,50_.jpg", "larg… | — |
| `images[].hi_res` | null, string | Inferred: High resolution image URL | "https://m.media-amazon.com/images/I/71hD-k6kaxL._SL1101_.jpg" | Mixed types; 279 missing; 151,588 null |
| `images[].large` | string | Inferred: Large image URL | "https://m.media-amazon.com/images/I/21DVWE41A0L.jpg" | — |
| `images[].thumb` | string | Inferred: Thumbnail image URL | "https://m.media-amazon.com/images/I/21DVWE41A0L._SX38_SY50_CR,0,0,38,50_.jpg" | 279 missing |
| `images[].variant` | string | Inferred: Image variant code | "MAIN" | — |
| `main_category` | null, string | Inferred: Source category label | "Video Games" | Mixed types; 11,035 null |
| `parent_asin` | string | Inferred: Parent product identifier | "B000FH0MHO" | — |
| `price` | float, null, string | Inferred: Product price as provided | 58.0 | Mixed types; 75,261 null |
| `rating_number` | integer | Inferred: Count of ratings | 1 | — |
| `store` | null, string | Inferred: Store or brand label | "Aerosoft" | Mixed types; 4,361 null |
| `subtitle` | null, string | Inferred from field name; precise semantics unverified | "Paperback – January 1, 1656" | Mixed types; 136,853 missing; 66 null |
| `title` | string | Inferred: Review or product title | "Dash 8-300 Professional Add-On" | — |
| `videos` | array | Inferred: Associated video entries | [] | — |
| `videos[]` | object | Inferred: Associated video entries | {"title": "NBA 2K17 - Kobe: Haters vs Players", "url": "https://www.amazon.com/vdp/386e44f88d0f… | — |
| `videos[].title` | string | Inferred: Review or product title | "NBA 2K17 - Kobe: Haters vs Players" | — |
| `videos[].url` | string | Inferred: Video URL | "https://www.amazon.com/vdp/386e44f88d0f41d99714076c93459753?ref=dp_vse_rvc_0" | — |
| `videos[].user_id` | string | Inferred: Reviewer identifier | [redacted or omitted] | — |

## 4. Nested Structures

| Path | Structure | Eligible units | Empty arrays/objects | Notes |
|---|---|---:|---:|---|
| `author` | object | 137,269 | 0 | Mixed parent types |
| `author.about` | array of string | 262 | 0 | — |
| `categories` | array of string | 137,269 | 12,637 | — |
| `description` | array of string | 137,269 | 51,730 | — |
| `details` | dynamic object (Map) | 137,269 | 3,422 | — |
| `details.*` | object | 1,227,483 | 8 | Mixed parent types |
| `features` | array of string | 137,269 | 39,498 | — |
| `images` | array of object | 137,269 | 142 | — |
| `images[]` | object | 692,576 | 0 | — |
| `videos` | array of object | 137,269 | 108,356 | — |
| `videos[]` | object | 145,608 | 0 | — |

`details` has 837 observed dynamic keys; 243 occur once. Most common: `Date First Available` (128,499), `Manufacturer` (115,433), `Item Weight` (110,232), `Pricing` (83,932), `Best Sellers Rank` (75,847), `Type of item` (75,437), `Is Discontinued By Manufacturer` (65,753), `Item model number` (59,269), `Product Dimensions` (59,175), `Package Dimensions` (52,439), `Rated` (41,405), `Brand` (37,751).

Nested `details.*` objects have 660 observed keys; 138 occur once. Most common: `Video Games` (74,321), `PC-compatible Games` (7,693), `PC Gaming Keyboards` (3,414), `PlayStation 4 Games` (2,430), `PC Gaming Mice` (2,345), `Nintendo Switch Cases & Storage` (2,270), `PC Game Headsets` (2,118), `PlayStation 2 Games` (1,969), `Nintendo Switch Games` (1,917), `Nintendo DS Games` (1,642), `PC Virtual Reality Headsets` (1,541), `Xbox 360 Games` (1,503).

Representative nested structures (arrays limited to one element):

```json
{
  "images": [
    {
      "thumb": "https://m.media-amazon.com/images/I/21DVWE41A0L._SX38_SY50_CR,0,0,38,50_.jpg",
      "large": "https://m.media-amazon.com/images/I/21DVWE41A0L.jpg",
      "variant": "MAIN",
      "hi_res": null
    }
  ],
  "features": [
    "Features Dash 8-300 and 8-Q300 ('Q' rollout livery)"
  ],
  "description": [
    "[text omitted]"
  ],
  "categories": [
    "Video Games"
  ],
  "details": {
    "Pricing": "The strikethrough price is the List Price. Savings represents a discount off the List Pric…",
    "Package Dimensions": "7.5 x 5.5 x 0.6 inches; 4.8 Ounces",
    "Type of item": "CD-ROM",
    "Rated": "Everyone",
    "Item Weight": "4.8 ounces"
  },
  "videos": [
    {
      "title": "NBA 2K17 - Kobe: Haters vs Players",
      "url": "https://www.amazon.com/vdp/386e44f88d0f41d99714076c93459753?ref=dp_vse_rvc_0",
      "user_id": "[redacted]"
    }
  ],
  "author": {
    "avatar": "[URL omitted]",
    "name": "[redacted]",
    "about": [
      "[text omitted]"
    ]
  }
}
```

Representative nested dynamic object:

```json
{
  "details": {
    "Best Sellers Rank": {
      "Video Games": 137612,
      "PC-compatible Games": 6707
    }
  }
}
```

Array paths with mixed nonnull element types: none observed in the full scan.

## 5. Data Quality

### 5.1. Missing and Empty Values

Counts are exact. For object children, missing means the key is absent from an existing parent object; a missing parent never creates missing child counts. For `[]` paths, eligible units are observed elements, so missing is N/A. `details.*` counts observed dynamic values; missing is N/A. Empty string and whitespace are separate. A completely empty field has no nonempty observed value.

| Field path | Eligible count | Missing | Null | Empty string | Whitespace | Empty array | Empty object | Placeholder |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `author` | 137,269 | 136,853 | 154 | 0 | 0 | 0 | 0 | 0 |
| `author.about` | 262 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `author.about[]` | 786 | N/A | 0 | 0 | 0 | 0 | 0 | 0 |
| `author.avatar` | 262 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `author.name` | 262 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `average_rating` | 137,269 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `bought_together` | 137,269 | 0 | 137,269 | 0 | 0 | 0 | 0 | 0 |
| `categories` | 137,269 | 0 | 0 | 0 | 0 | 12,637 | 0 | 0 |
| `categories[]` | 534,304 | N/A | 0 | 0 | 0 | 0 | 0 | 0 |
| `description` | 137,269 | 0 | 0 | 0 | 0 | 51,730 | 0 | 0 |
| `description[]` | 512,901 | N/A | 0 | 0 | 0 | 0 | 0 | 24 |
| `details` | 137,269 | 0 | 0 | 0 | 0 | 0 | 3,422 | 0 |
| `details.*` | 1,227,483 | N/A | 0 | 10,051 | 0 | 0 | 8 | 356 |
| `details.*.{key}` | 168,035 | N/A | 0 | 0 | 0 | 0 | 0 | 0 |
| `features` | 137,269 | 0 | 0 | 0 | 0 | 39,498 | 0 | 0 |
| `features[]` | 417,215 | N/A | 0 | 65 | 0 | 0 | 0 | 99 |
| `images` | 137,269 | 0 | 0 | 0 | 0 | 142 | 0 | 0 |
| `images[]` | 692,576 | N/A | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].hi_res` | 692,576 | 279 | 151,588 | 0 | 0 | 0 | 0 | 0 |
| `images[].large` | 692,576 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].thumb` | 692,576 | 279 | 0 | 0 | 0 | 0 | 0 | 0 |
| `images[].variant` | 692,576 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `main_category` | 137,269 | 0 | 11,035 | 1 | 0 | 0 | 0 | 0 |
| `parent_asin` | 137,269 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `price` | 137,269 | 0 | 75,261 | 0 | 0 | 0 | 0 | 0 |
| `rating_number` | 137,269 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `store` | 137,269 | 0 | 4,361 | 0 | 0 | 0 | 0 | 274 |
| `subtitle` | 137,269 | 136,853 | 66 | 0 | 0 | 0 | 0 | 0 |
| `title` | 137,269 | 0 | 0 | 9 | 0 | 0 | 0 | 0 |
| `videos` | 137,269 | 0 | 0 | 0 | 0 | 108,356 | 0 | 0 |
| `videos[]` | 145,608 | N/A | 0 | 0 | 0 | 0 | 0 | 0 |
| `videos[].title` | 145,608 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| `videos[].url` | 145,608 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `videos[].user_id` | 145,608 | 0 | 0 | 74,686 | 0 | 0 | 0 | 0 |

Completely empty fields: `bought_together`.

### 5.2. Invalid and Inconsistent Values

| Field path | Issue | Affected count | Example | Classification |
|---|---|---:|---|---|
| `price` | Mixed nonnull raw types: float, string | 36 minority-type values | `from 14.99` or `—` | POTENTIAL ISSUE |

Observed `images[].variant` values (top 10): `MAIN` 136,989, `PT01` 96,498, `PT02` 87,219, `PT03` 79,698, `PT04` 71,531, `PT05` 62,097, `PT06` 48,647, `PT07` 26,513, `GLMR` 21,333, `PT08` 17,651.

Observed `main_category` values (top 10): `Video Games` 81,255, `Computers` 17,235, `All Electronics` 14,816, `Cell Phones & Accessories` 3,884, `Toys & Games` 2,733, `Software` 1,511, `Industrial & Scientific` 1,079, `Amazon Home` 737, `Home Audio & Theater` 443, `Tools & Home Improvement` 369.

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
| `description` | 12,027 | 91,379 | ["Product Description", "Turbo: Super Stunt Squad is a high-velocity action racing game featuring th |
| `features` | 1,142 | 2,821 | ["well", "well", "well", "well", "well"] |

Array element duplicates are by canonical JSON value and include repeated primitive values and objects.

## 6. Profiling Execution Notes

- Tools: Python 3 standard library streaming parser and external `sort` with a 128 MB memory limit. Each source had one sequential full scan plus short reads for examples; input was never loaded fully into memory.
- Full scans: physical/valid/malformed counts, recursive observed types, missing and empty counts, selected deterministic validity checks, exact raw and logical duplicate hashes, candidate-key duplicates, and duplicate array elements.
- Sampling: first record for representative record; up to two values per field and two examples per issue during the full scan; nested example from an early populated record. Examples are illustrative, not random.
- Limits: source field meanings are inferred; numeric ranges are exploratory. Hash based duplicate counts use 128 bit BLAKE2b fingerprints, with negligible but nonzero collision risk. Dynamic `details` keys are summarized as a map; counts by individual key are shown only for common examples. No Spark inference or cross-dataset comparisons were performed.

