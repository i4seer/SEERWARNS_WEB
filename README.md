
## Domain links prepared October 31, 2026

This local project targets `https://warns.i4seer.com/`. Website links, metadata and page generators use the i4seer.com collection subdomains. The publisher bar links to i4Seer Home and all six collections, with a compact Collections menu on smaller screens. Family links open in the same tab; Amazon links remain unchanged. Local CNAME files are prepared for the target addresses. Deployment, GitHub Pages settings, DNS, redirects and validation are handled by the site owner. No deployment or validation is performed by this update. Historical verification records in docs retain their original addresses and dates.

## Common collection header

The Warns header uses the same brand, menu button and navigation structure as the other collection sites, with Warns colors and fonts. The i4Seer publisher bar sits above the site header. Home and map pages share this layout; neither overlays or darkens the publisher bar. The map begins below both navigation rows.

Run `python scripts/update_header.py` after changing the header template, navigation styles or menu behavior. It updates the shared navigation and active pages across all local headers, and refreshes stylesheet and script versions. It does not deploy, access GitHub, or run validation. Deployment and validation remain with the site owner.

Harmon, People and Places share `/people-and-places/`, with jump links to each section. The old town and directory addresses forward to the corresponding section; individual person, place and district pages retain their addresses. The header links to the combined directory. The Harmon section includes the town overview, geography and map access, with named places linked to their map markers. Existing content and footer links also provide access to the map.
## Cover and publication refresh — November 30, 2026

All 20 covers are refreshed from `C:/SEERWARNS/bookNN/images-print/cover-front.png`, with updated WebP and JPEG exports and cache versions. The Warns theme is preserved.

Both supplied Amazon series views were checked on November 30, 2026: six Kindle editions and six paperbacks, from *The Good Father* through *The Lawyer Daughter*. All twelve saved edition links still match Amazon. The Books page shows these six published titles and a placeholder for the remaining 14 planned novels. Existing forthcoming detail pages remain available at their addresses and are labeled Coming soon. Home and News reflect the verified availability.

`publication-sources.json` stores the verified editions and source details; `data/warns-catalog.json` retains the catalog descriptions for all 20 titles. `scripts/warns_publication.py` renders availability from those records. Run `python scripts/sync_warns_artwork.py --source C:/SEERWARNS` to refresh artwork and pages, or append `--pages-only` to update pages from the saved records. This does not check Amazon again automatically. Deployment, GitHub changes and validation remain with the site owner.

