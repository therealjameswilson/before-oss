# Batch 1121 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) and
  [Oil Companies](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live at release commit `ad8d466fadade5b14aad00de65e4f1ef814be49b`.
- The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46355457366)
  and the [test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46355457372)
  both succeeded on that commit.
- Independent checks verified **67** manifest assets (**158,905,821**
  bytes), **8** site routes, **56** source-register pages and all **46**
  updated profiles. The SQLite-to-public comparison changed only those
  46 profiles.
- **573** Python tests, **78** release browser checks (including **30**
  accessibility checks) and the **200-profile audit** passed. Two
  production builds matched byte for byte and the public scan found no
  unexpected full protected identifiers. See the [link and build checks](link_check.md)
  for the limits of direct external-link access.

The [page 211 closing report](research_batch_1121_page211_closing.md)
describes the published research. The page 212 opening is a separate,
unpublished checkpoint.
