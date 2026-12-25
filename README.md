# The Mathew Family — 2027 in Review

Live site (once GitHub Pages is enabled): https://docmats.github.io/mathew-family-2027/  
Previous year archive: https://docmats.github.io/mathew-family-2026/

## Adding a new memory
1. Add a new chapter object to `CHAPTERS` in `index.html`.
2. Add photos to `raw_images/<Folder Name>/` (or upload them straight into an Antigravity Remote Agents chat from your phone).
3. Run `python compress_photos.py` to resize photos into `images/<slug>/` and update `photos.json`.
   - Supports `.jpg`, `.jpeg`, `.png`, and `.webp` out of the box.
   - Install `pillow-heif` (`pip install pillow-heif`) for automatic iPhone `.heic` / `.heif` conversion.
4. Commit and push to `main`.

## Guestbook & Visit Tracking (Google Sheets)
1. Create a new Google Sheet named **Mathew Family 2027**.
2. Open **Extensions → Apps Script**, paste the `doPost` + `doGet` snippet from the top of the `<script>` tag in `index.html`, and deploy as a Web App (**Execute as: Me**, **Who has access: Anyone**).
3. Paste the new Web App URL into `GOOGLE_SHEETS_WEB_APP_URL` in `index.html`.
