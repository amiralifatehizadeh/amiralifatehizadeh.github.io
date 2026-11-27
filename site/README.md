# Amirali Fatehizadeh — Academic Website & Mathematical Library

Public site: https://amiralifatehizadeh.github.io/ (after successful deployment).

Hugo 0.170.1; English and Persian; native MathML. The `site/` directory in the repository contains the editable Hugo source. Content is in `site/content/`. See `site/docs/METADATA.md` and `site/docs/WORK_TEMPLATE.txt` for adding a work. Edit only approved public content. A draft in a public repository is still publicly readable. Keep private drafts and unpublished confidential material outside this repository.

For local builds from the `site/` directory, install pinned Hugo and Python dependencies, run `python scripts/acquire-fonts.py` (requires fonttools[woff]), then `hugo --environment production`. For full checks install Playwright Chromium, Firefox and WebKit and run `W02_BROWSER=1 bash scripts/verify.sh`. The Pages workflow builds and verifies before publishing. It runs manually, and on changes to `site/` on main. No MathJax runtime is distributed. Unsupported LaTeX syntax stops the build; PDF remains suitable for full TeX. The official text fonts and their license files are fetched with pinned hashes during CI. Academic works and branding are not granted a blanket redistribution license by this README; respect the rights of their authors and publishers.
