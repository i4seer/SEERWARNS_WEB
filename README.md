
## Domain links prepared October 31, 2026

This local project targets `https://warns.i4seer.com/`. Website links, metadata and page generators use the i4seer.com collection subdomains. The publisher bar links to i4Seer Home and all six collections, with a compact Collections menu on smaller screens. Family links open in the same tab; Amazon links remain unchanged. Local CNAME files are prepared for the target addresses. Deployment, GitHub Pages settings, DNS, redirects and validation are handled by the site owner. No deployment or validation is performed by this update. Historical verification records in docs retain their original addresses and dates.

## Common collection header

The Warns header uses the same brand, menu button and navigation structure as the other collection sites, with Warns colors and fonts. The i4Seer publisher bar sits above the site header. Home and map pages share this layout; neither overlays or darkens the publisher bar. The map begins below both navigation rows.

Run `python scripts/update_header.py` after changing the header template, navigation styles or menu behavior. It updates the shared navigation and active pages across all local headers, and refreshes stylesheet and script versions. It does not deploy, access GitHub, or run validation. Deployment and validation remain with the site owner.

Harmon, People and Places share `/people-and-places/`, with jump links to each section. The old town and directory addresses forward to the corresponding section; individual person, place and district pages retain their addresses. The header links to the combined directory. The Harmon section includes the town overview, geography and map access, with named places linked to their map markers. Existing content and footer links also provide access to the map.
## Jacket artwork and publication records

The website uses the painted jackets for Books 1–5 and the existing covers for the rest of the series. The published shelf follows the saved Kindle and paperback listings in `publication-sources.json`. Each of the first five book pages uses its own print painting and jacket text. The home page features the diner from *The Good Father*.

Run `python scripts/sync_warns_artwork.py` with Pillow and beautifulsoup4 installed. The source defaults to `C:/SeerPress/SEERWARNS`. For each available `bookNN/kdp-export/<slug>-cover-front.jpg`, the script copies the full-size JPEG, makes a WebP cover, and imports `images-print/background.png` and `images-print/cover-copy.txt`. Books awaiting new art retain their existing files. Use `--pages-only` to rebuild from the saved records. Edition verification is maintained separately from artwork.


## Current cover refresh — December 29, 2026

Books now live under `C:/SeerPress`; this website is in `C:/SeerPress_Web/SEERWARNS_WEB`. Run `python scripts/refresh_covers.py` (Pillow required) to import the current KDP front JPEGs and `images-print/background.png` paintings. This artwork-only command keeps reader copy, publication status, Amazon links, navigation and the existing theme. It records exact source paths, hashes and retained editions in `data/cover-refresh.json`; books without new exports retain their earlier artwork. The new command supersedes the older source-refresh paths below. A normal page build still uses saved local artwork. No Git or deployment actions.

## Shared author section

The About author section matches https://i4seer.com/about/#author, including its scarecrow image, caption, four-paragraph note, typography and responsive layout. Local artwork, font and stylesheet copies are in `assets/author-note/`; the content snapshot is `data/author-note.json`. `scripts/author_section.py` refreshes only this section. The available page builders call the renderer and refresh helper automatically.
