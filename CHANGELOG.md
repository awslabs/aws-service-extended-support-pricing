# Changelog

All notable changes to this dataset are recorded here. The format is based on
Keep a Changelog. Releases are dated; consumers should pin to a tagged release
rather than tracking `main`.

## [2.0.5] - 2026-12-14

### Added
- **South America (Chile), `sa-west-1`**: 20 rates read from the AWS Price List API on 2026-12-14. RDS MySQL and PostgreSQL 0.11 (Year 1-2) and 0.22 (Year 3); Aurora PostgreSQL provisioned 0.11 and 0.22; Aurora MySQL provisioned 0.11 (Year 1-2 only; the Price List has no Year 3 rate there); Aurora Serverless v2 MySQL 0.0935 and PostgreSQL 0.0935 and 0.187; OpenSearch and Elasticsearch 0.00715 per NIH (four entries); ElastiCache `cache.t4g.micro`, `cache.t4g.small` and `cache.t4g.medium`. DocumentDB has no rate there. No rate changed in any other Region.
- **A check for the legacy OpenSearch and Elasticsearch surcharge** in `scripts/check_pricing_freshness.py`. From Nov 7, 2026 the surcharge for versions that were already in Extended Support is published per instance type as `<REGION>-EnhancedOSExtendedSupport:<instance>`. The entries model it as the on-demand instance price times `instancePriceMultiplier` (1.0). The check compares every Enhanced rate with the on-demand `ESInstance` rate of the same instance type in the same Region, and flags a Region that has a per-NIH rate but no Enhanced SKUs. It reports only and never changes a rate. On 2026-12-14, 6,235 rates were compared with 0 differences beyond rounding; 16 GovCloud instance types have no on-demand SKU and cannot be compared. New unit tests cover it (`tests/test_probe_opensearch_enhanced.py`).
- **A worked example for the legacy OpenSearch instance-price tier** in `data/pricing.json` and in the README: 24 hours of `m7g.medium.search` in us-east-1 at the $0.068 on-demand rate adds $1.632 per day, for $3.264 per day in total (storage not included).

### Changed
- The legacy OpenSearch and Elasticsearch `notes` now give the 2026-12-14 counts: 6,251 Enhanced SKUs in 37 Regions, 6,087 identical to the on-demand rate, 148 differing only by rounding (less than 0.00001), and 16 GovCloud instance types without an on-demand SKU.
- Aurora MySQL 5.7 Year 3 is published in 36 of 38 Regions (all except `us-west-2-lax-1` and `sa-west-1`).
- `lastUpdated` is 2026-12-14.

## [2.0.4] - 2026-11-26

### Added
- **Aurora MySQL Year 3 rates in 36 of 37 regions** (all except `us-west-2-lax-1`),
  read from the AWS Price List API on 2026-11-26 (usage type
  `ExtendedSupport:Yr3:AuroraMySQL2`, Aurora MySQL 5.7). The published Year 3 rate
  equals the Year 1-2 rate (for example us-east-1 0.10), unlike Aurora PostgreSQL and
  RDS, where Year 3 is double. Only Aurora MySQL 5.7 has a Year 3 tier (it starts
  2026-12-01).
- **Amazon RDS for MySQL 9.7** tier start dates: Year 1-2 2031-08-01, Year 3
  2033-08-01 (matches the end of standard support in `aws-service-eol-data`).
- **Six `db.r4` classes in the DocumentDB `instanceClassMapping`**
  (`db.r4.large` to `db.r4.16xlarge`, 87 classes in total), so the `r4` instance
  rates can be turned into a cost without a separate lookup. Contributed in #17 by
  @hoangchunghien; thank you.

### Fixed
- **Aurora MySQL, mx-central-1 Year 3** is now 0.105 (was 0.21). The Price List also
  lists 0.21 for mx-central-1 under the Aurora MySQL 3 (8.0) Year 3 usage type, but
  Aurora MySQL 8.0 has no Year 3 tier, so the dataset uses the 5.7 value. The earlier
  advice to estimate Aurora MySQL Year 3 as 2x the Year 1-2 rate was wrong for Aurora
  MySQL 5.7 and is removed from the entry's `notes`. If you applied that estimate,
  your Year 3 figure for Aurora MySQL 5.7 is twice the published rate.

### Documentation
- README: a region missing from an entry's `regionalRates` or `instanceRates` means
  AWS publishes no Extended Support rate there; it does not mean the rate is $0.
- The OpenSearch legacy-version `notes` now name the Price List usage type for the
  Nov 7, 2026 surcharge (`<REGION>-EnhancedOSExtendedSupport:<instance>`). Compared on
  2026-11-26 with the on-demand `ESInstance` rate of the same instance type in the same
  Region, 5,997 of the 6,161 SKUs are identical and 148 differ only by rounding (less
  than 0.00001); 16 GovCloud instance types have no on-demand SKU to compare. The
  dataset's `instancePriceMultiplier` of 1.0 still holds.
- ROADMAP: added the Price List SKU or CUR usage type for each rate (to find Extended
  Support in your Cost and Usage Report) as planned work.

## [2.0.3] - 2026-10-26

### Fixed
- **Two worked examples in `data/pricing.json`** no longer matched the dataset's own
  rates (no rate changes, so `lastUpdated` is unchanged). Reported and fixed in #12 by
  @TonyTech404; thank you.
  - DocumentDB: the example used `db.r6g.xlarge`, which has no Extended Support rate (the
    families are r4, r5 and t3). It now uses `db.r5.xlarge`:
    0.1108 x 4 x 730 = $323.54/month (us-east-1, Year 1-2).
  - ElastiCache: the example estimated Extended Support as 80% of the on-demand price.
    It now uses the entry's own per-node-type rate for `cache.r6g.large` in us-east-1:
    0.165 x 6 x 730 = $722.70/month (Year 1-2). `onDemandRate` is 0.206, the Redis OSS
    on-demand price. Both checked against the AWS Price List on 2026-10-26.

## [2.0.2] - 2026-10-26

### Fixed
- **Aurora Serverless v2 rates are now per engine.** The AWS Price List API prices
  Serverless v2 Extended Support separately for Aurora MySQL and Aurora PostgreSQL
  (the engine is in the usagetype), but the freshness check read one engine-agnostic
  result and wrote it into both entries, so it never saw these errors. Reported in #13
  and fixed in #14 by @TonyTech404; thank you. Rates re-checked against the Price List
  on 2026-10-26:
  - `postgresql/serverless-v2`: ap-southeast-6 Year 1-2 0.107 -> 0.102 (0.107 was the
    MySQL rate); Year 3 added for ap-east-2 (0.184), ap-southeast-5 (0.184),
    ap-southeast-6 (0.204) and ap-southeast-7 (0.184); ap-southeast-7 Year 1-2 added
    (0.092).
  - `mysql/serverless-v2`: ap-southeast-7 Year 1-2 added (0.092; the Price List labels
    this SKU vCPU-hour).
  - `mysql/serverless-v2`: removed 33 rates the Price List does not publish: Year 3 in
    32 regions (they were PostgreSQL's Year 3 rates; the only Aurora MySQL Serverless v2
    Year 3 rate is in mx-central-1, and the Aurora MySQL release calendar lists no Year 3
    pricing for Aurora MySQL 3), and ca-west-1 Year 1-2 and Year 3 (no Aurora MySQL
    Serverless v2 SKU there). The entry's `notes` explain this.
- The freshness check now reports conflicting Price List rates for one region and tier
  for review, instead of keeping whichever came last.

### Changed
- The freshness check now checks the EKS Extended Support rate in every region, not only
  us-east-1 (thanks to @hoangchunghien, who confirmed the same rate in all 36 regions in
  #7). A different price in another region is reported for review, because the EKS entry
  has one global rate.
- Unit tests for the freshness probes (`tests/`, stdlib `unittest`, no AWS access) run in
  `validate.yml`.

## [2.0.1] - 2026-10-21

### Changed
- Documentation only, no data or schema change. README, CONTRIBUTING and ROADMAP
  now say the maintainers run the monthly Price List freshness check by hand,
  because the scheduled `pricing-freshness.yml` workflow is disabled for now.
  ROADMAP lists re-enabling it. SECURITY now points consumers to the Price List API
  as the reference for verifying rates, matching CONTRIBUTING.

## [2.0.0] - 2026-10-21

### Changed
- **BREAKING: every entry now has a `match` block** that names exactly which
  aws-service-eol-data entries it prices: `serviceCode` and `engine` (copied
  exactly from the lifecycle dataset), plus optional `versionNumbers` and, for
  Aurora, `capacityMode`. The top-level `serviceCode` and `engine` fields are
  removed. Read `s["match"]["serviceCode"]` instead of `s["serviceCode"]`.
- **BREAKING:** Aurora `serviceCode` renamed from `aurora` to `rds-aurora`, to
  match the aws-service-eol-data v2.0 RDS/Aurora split.
- **BREAKING:** DocumentDB `engine` changed from `"docdb"` to `null`, to match
  the lifecycle dataset (which has no DocumentDB engine). In v1 the two datasets
  never joined for DocumentDB.
- **BREAKING:** Aurora Serverless v2 moved from its own `aurora-serverless-v2`
  serviceCode to `rds-aurora` with `capacityMode: "serverless-v2"`, one entry per
  engine. No lifecycle entry carried `aurora-serverless-v2`, so these rates could
  never be found by a join.
- **BREAKING:** OpenSearch split into rate groups by `versionNumbers`. Legacy
  versions (Elasticsearch 1.5 to 7.8 except 5.6, OpenSearch 1.0 to 1.2 and 2.3
  to 2.9) gain an `extended_instance` tier: from Nov 7, 2026 the surcharge equals
  the on-demand instance price (`instancePriceMultiplier: 1.0`). Current versions
  (Elasticsearch 5.6, 6.8, 7.9, 7.10, OpenSearch 1.3 and 2.11 to 2.19) stay at
  the per-NIH rate. Source: the AWS Big Data Blog post on extended version
  lifecycle timelines (Aug 2026).
- Every tier has a stable `id` (`year1_2`, `year3`, `extended`,
  `extended_instance`) matching the keys in `regionalRates` / `instanceRates`.
- `schemaVersion` is now `2.0`.

### Added
- `tierStartDates`: exact per-version tier start dates from the AWS release
  calendars (RDS MySQL, RDS PostgreSQL, Aurora MySQL, Aurora PostgreSQL,
  DocumentDB, ElastiCache, OpenSearch legacy). `null` means the tier does not
  apply: Aurora MySQL 8.0 has no Year 3 tier. Versions not listed fall back to
  `monthsFromEndOfStandardSupport`, which is approximate (Aurora MySQL 5.7 Year
  3 starts 25 months after end of standard support, not 24). Includes Aurora
  PostgreSQL 18 (Year 1-2 from 2031-03-01, Year 3 from 2033-03-01), which the
  lifecycle dataset carries from the Aurora release calendar because the AWS Health
  Version Catalog does not return it yet.
- `scripts/check_eol_join.py` and a CI step (on change and monthly) that fails if
  a `match` prices nothing, a billed lifecycle entry has no price, an entry
  matches more than one price, or a tier date falls outside the version's
  Extended Support window.
- `joinKey`: plain-language description of the join rule.

### Fixed
- The pricing freshness check silently skipped Aurora after the
  `aurora` -> `rds-aurora` rename. A probe that cannot find its entry is now
  reported as an error, which opens a review Issue.
- The freshness check could report "0 drift" when a query returned nothing
  (for example after AWS renames a Price List attribute or value). Each probe
  now records how many Price List rates it found per entry and tier, the report
  lists the counts, and zero found where the dataset has rates is an error.
- The freshness check only compared rates the Price List API returns, so a
  dataset rate with no API counterpart passed silently. Those rates are now
  listed by region for manual review (never removed automatically). The first
  run found 28 Aurora MySQL Year 3 regions and 2 OpenSearch regions in this
  state.
- Removed 28 Aurora MySQL (provisioned) Year 3 rates that were calculated by
  hand as 2x Year 1-2 rather than taken from the AWS Price List: the API
  publishes Aurora MySQL Year 3 only for mx-central-1 so far, and AWS's own
  rounding differs from 2x in 6 regions (for example eu-west-2 0.235, not
  0.236). The entry's `notes` explain how to estimate Year 3 meanwhile; the
  freshness check adds each region's rate when AWS publishes it.
- Removed OpenSearch rates for `ca-west-2` and `me-west-1` from all four
  OpenSearch entries. These are not AWS Region codes (present since 1.0.0).

### Notes
- Rates are unchanged from 1.0.0 (verified field by field during the
  restructure). The OpenSearch legacy instance-price tier is new data, not a
  rate change to existing tiers.
- ElastiCache Extended Support remains **Redis OSS only**: no Valkey or Memcached
  Extended Support rates are published (as of 2026-10-20). Valkey is the engine
  that deprecated Redis caches are upgraded *to*, and no Valkey version has an
  announced end of standard support; no `valkey` engine entry is added. A
  `valkey` lifecycle version is current (not in Extended Support), so finding no
  price for it is the correct result, not a gap. The ElastiCache entry's `notes`
  now state this scope (GitHub issue #6).
- The freshness check now queries ElastiCache Extended Support prices without a
  `cacheEngine` filter and flags any non-Redis engine for manual review (opens an
  Issue), so a first Valkey or Memcached rate cannot be missed.
- RDS Extended Support is available for MySQL and PostgreSQL only, so there is
  no MariaDB entry.

## [1.0.0] - 2026-09-16

### Added
- Initial public release of the AWS Extended Support pricing dataset.
- Pricing models for Amazon EKS, RDS (MySQL, PostgreSQL), Aurora (MySQL,
  PostgreSQL), Aurora Serverless v2, ElastiCache (Redis), OpenSearch Service
  (OpenSearch and Elasticsearch), and DocumentDB.
- Per-instance `instanceRates` model (`region -> instanceKey -> {year1_2,
  year3}`) for services whose Extended Support rate varies by instance:
  DocumentDB by instance family and ElastiCache by node type.
- JSON schema (`data/schema.json`), worked examples in the README, and an
  official `sourceUrl` on every entry.
