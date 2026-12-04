# Source for jutte.co

GitHub Pages serves the built files at the repository root. This folder holds what they're built from (Jekyll skips folders that start with an underscore, so nothing here is published).

- `*.body.html`: the content of each page
- `build.py`: wraps each body with the shared head, navigation, footer and security policy, and writes the page to the root
- `test/test_site.py`: Playwright checks for desktop and mobile

To rebuild: copy this folder next to the root `assets/` folder as `src/`, run `python3 src/build.py`, then copy the generated `*.html` files to the root.

Site statistics: `assets/insights.js` sends page views and clicks to Azure Application Insights (appi-jutte-web, resource group rg-jutte-web) without cookies or browser storage. The report is the Azure workbook "jutte.co: visitas y clics".
