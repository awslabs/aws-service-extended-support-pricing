# Roadmap

Planned and under-consideration work. This is directional, not a commitment to dates
or scope. Feedback and requests are welcome via GitHub Issues and Discussions.

The dataset is updated monthly on a best-effort basis, sometimes more often. The AWS
Price List API is the authoritative source for every rate.

## Shipped in v2.0.5

- **A check for the legacy OpenSearch and Elasticsearch surcharge.** The Price List API
  publishes the surcharge that started Nov 7, 2026 per instance type
  (`<REGION>-EnhancedOSExtendedSupport:<instance>`). The entries keep modeling it as the
  on-demand instance price (`instancePriceMultiplier` 1.0), and the freshness check now
  compares every Enhanced rate with that model and flags a difference. A worked
  example for the tier is in the README. Per-instance Enhanced rates are not stored in
  `pricing.json`; see "Under consideration".

## Planned

- **Cost estimate with your pricing** - a script that reads your inventory (service,
  engine, version, region, and quantity in each entry's rate unit) and both
  datasets, and outputs the monthly Extended Support cost per resource and pricing
  tier, with the date each tier starts. It shows list and net cost side by side:
  - **AWS Enterprise Discount Program (EDP) and private pricing** - apply your own
    negotiated discount, per service, to the public list rates. Whether a given
    agreement discounts Extended Support charges depends on that agreement, so you
    set it per service; the tool never assumes.
  - **Rates from your Cost and Usage Report (CUR)** - a ready-made Amazon Athena
    query (for CUR 2.0 and legacy CUR) that returns your effective Extended Support
    rate and discount per service, engine, and region, and feeds them into the
    estimate. It runs in your account and the results stay with you.
  Negotiated rates and billing data are customer-specific and are never shipped in
  the dataset.
- **Price List SKU or CUR usage type for each rate, to find Extended Support in your
  CUR** - a way to go from a resource to the lines that bill it in the Cost and Usage
  Report, so you can read your private rate and discount next to the public rate. The
  SKU (`product_sku`) and the usage type (`line_item_usage_type`) both match the Price
  List in the CUR data checked. The format is still open: the lookup differs per
  service (RDS and Aurora by engine version, DocumentDB and ElastiCache by instance
  type, OpenSearch legacy versions per instance type, EKS in two parts), and a flat
  table, new keys under each entry, and a lookup helper are being compared.
  SKUs and usage types are public Price List identifiers and carry no customer data.

## Ongoing

- **New regions and instance or node types** - the monthly freshness check compares
  the dataset with the Price List API, and a published rate that is missing is added
  in a pull request.
- **Freshness automation** - re-enable the scheduled `pricing-freshness.yml` workflow
  so the monthly check runs on its own again. Until then it runs by hand.
- **New services** - when the lifecycle dataset adds a version that is billed in
  Extended Support and this dataset has no rate for it, the join check fails, and the
  rate is added from the Price List API.

## Under consideration

- **Per-instance legacy OpenSearch rates in `pricing.json`.** Storing the Enhanced rate
  for every instance type and Region (about 6,250 values) would let a consumer price a
  legacy domain without a second lookup, and would cover the 16 GovCloud instance types
  that have no on-demand SKU to derive the rate from. It adds data to keep correct for
  no change in the result today, because every compared Enhanced rate equals the
  on-demand rate. Not planned unless the two stop matching or consumers ask for it.
- A `valkey` or `memcached` entry if and when AWS publishes an ElastiCache Extended
  Support rate for that engine (none exists today; Valkey is currently the upgrade
  target away from Extended Support, not subject to it). The monthly freshness check
  flags the first such rate in the AWS Price List API.

## Companion dataset

- Lifecycle dates are provided by
  [aws-service-eol-data](https://github.com/awslabs/aws-service-eol-data). Each pricing
  entry's `match` block names the lifecycle entries it prices (`serviceCode`, `engine`,
  and optionally `versionNumbers` and `capacityMode`).
