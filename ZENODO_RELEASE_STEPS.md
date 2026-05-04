# Zenodo archival — manual steps

These steps assume the repository is published as **`cfst-source-aware-validation`** under GitHub user
**`Johnsonlijian`**: https://github.com/Johnsonlijian/cfst-source-aware-validation

1. **Sign in to Zenodo** using your institutional account or ORCID as appropriate.
2. **Connect GitHub**: approve Zenodo’s GitHub integration from your Zenodo account settings.
3. **Enable the repository switch** for `cfst-source-aware-validation` on Zenodo’s GitHub tab.
4. **Create a GitHub Release** tagged **`v1.0.0`** with release notes summarizing the reproducibility
   package (processed data, splits, scripts, tables, figures, bootstrap).
5. **Wait for Zenodo** to ingest the GitHub release archive (usually minutes; queue delays possible).
6. **Copy the issued DOI** (for example `10.5281/zenodo.XXXXXXX`).
7. **Back-fill metadata**:
   - `CITATION.cff` → add `doi: "10.5281/zenodo.XXXXXXX"` under the top-level fields.
   - `README.md` — add a “Cite as” line with the DOI badge if you want.
   - Manuscript **Data and code availability** section → use the “after DOI” snippet in
     `PAPER_DATA_AVAILABILITY.md`.
8. (Optional) Mint **`v1.0.1`** after DOI back-fill so the default GitHub release snapshot includes
   the updated citation metadata.

Notes:

- Zenodo prioritizes `.zenodo.json` for metadata when present. Keep `CITATION.cff` anyway for GitHub’s
  citation UI per GitHub’s documentation.

## Post-DOI file touch list

- `CITATION.cff`
- Optional: `README.md` badge block
- Manuscript source files (Word/LaTeX) — data availability paragraph only
