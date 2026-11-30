# Batch 1132 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) and the
  [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live at `e2aa6655f3723ef4227611c2ec947139ba44811e`.
- The [Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46384486294)
  succeeded. The [separate test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46384486280)
  checks the same commit.
- Independent live verification checked **67** public assets
  (**160,861,194** bytes), **8** core routes, **57** source-register pages,
  and all **45** changed profiles, including
  [Nolen L. Hussey](https://therealjameswilson.github.io/before-oss/people/6b3019fb-f45c-53d7-bec8-9333e2af04ba/)
  and [Wils Huus](https://therealjameswilson.github.io/before-oss/people/5f46776e-f4d4-59b4-8f4a-095d8b663018/).
  The Oil Companies directory and its personnel link returned HTTP
  200; the directory still lists **16** people at **16** companies.
- **589** Python tests, **81** browser checks including **30**
  accessibility checks, and the **200-profile** audit passed locally.
  Two production builds matched byte for byte. See [link and privacy checks](link_check.md).

See [published research coverage](research_batch_1132_page222_closing.md)
and the [next local checkpoint](research_batch_1133_page223_opening.md).
