# Batch 1120 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) and
  [Oil Companies](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live. Release commit: `9dd7318d88ce27cc1516ba9eea54936c77ed7d41`.
- The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46352345873)
  completed successfully. The separate [test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46352345840)
  was still running at live verification.
- Independent checks matched **67** canonical manifest assets
  (**158,741,095** bytes), **8** core routes, **56** source register
  pages, and all **46** changed profiles. No other profiles changed
  in the SQLite-to-public comparison.
- **566** Python tests, the **200-profile audit**, the **81**-check
  site suite and **12** additional page 210 browser checks passed.
  Two production builds matched byte for byte; the public scan
  found zero unexpected full protected identifiers. See the
  [link and build checks](link_check.md) for the Hoover direct-fetch
  exception and details.

The [page 210 closure](research_batch_1120_page210_closing.md) records
published coverage. The [page 211 opening](research_batch_1121_page211_hogfoss.md)
is a separate local checkpoint.
