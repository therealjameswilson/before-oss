# Export and browser QA: Box 847

Two independent public exports matched byte for byte. The manifest verifies **67**
assets (**220,399,741** bytes), with SHA-256
`fd9892a6b06f22a638b6f65907ecf0117815c92d051192a9fabfe0eb90d2d71a`.
The GitHub Pages base-path build generated **26,513** HTML pages without type
errors. All internal links resolved; **23,930** profiles across **26** shards and
**11** former-profile routes matched the public data. The protected-field check
on the reviewed evidence and the rendered site found no unexpected unmasked
service numbers. The SQLite audit compared **10** stable tables, found no
out-of-box changes, and confirmed replay idempotence. All seven checks passed in
the [200-profile integrity audit](profile_audit.md).

**75** targeted Python tests passed: research evidence, extraction, normalization,
identity refresh, public export and redaction, and checkpoint auditing.
The full Python discovery run had not reported a result at this checkpoint.

The browser regression cases cover the vessel-versus-employer distinction, the
specific naval censorship posting and earlier law-firm job, and the separation
of occupations, student status and named employers. Across desktop, phone and
tablet, all **78** bounded release checks passed: **9** current-batch, **33** core,
**6** analysis and **30** accessibility checks. Axe found no serious or critical
violations on the tested routes.

The local candidate is not a deployment. A fresh public HTTPS check matched
the [Box 840 release](release_batch_1578_live.md); the home and Oil Companies pages
both returned HTTP 200. The exhaustive external link scan and the
[unfiltered historical browser assertions](browser_qa_batch_1584.md#historical-suite-diagnostic)
were not rerun.
