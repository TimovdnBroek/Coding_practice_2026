# Data

This folder holds the data used in my projects. **Most of it is not committed to GitHub**, because of licensing, file size, and (for archaeological data) possible location sensitivity. This file explains how to get it back.

## Folder conventions

| Folder | Contents | Committed? |
| `raw/` | Original downloads, exactly as received. Never edited by hand. | No |
| `interim/` | Partly cleaned or converted data. | No |
| `processed/` | Analysis-ready data. | Only if the license allows and files are small |

Raw data is organised as `raw/<archive>/<dataset-name>/`.

## How to obtain the data

Every dataset has a metadata file in `docs/datasets/` with its DOI, license, and citation. To reproduce my work:

1. Open the metadata file for the dataset.
2. Download it from the DOI or URL listed there.
3. Place the original download in `data/raw/<archive>/<dataset-name>/`.
4. Unzip into a subfolder if needed, keeping the original zip.

Some datasets require registration or an access request. This is noted in the metadata file.

## Rules for adding data

- Check the license and access conditions **before** downloading.
- Create the metadata file in `docs/datasets/` at the same time.
- Never commit restricted, embargoed, or location-sensitive data.
- Never edit files in `raw/`. Write cleaned versions to `interim/` or `processed/`.
- Run `git status` before every commit to confirm no data files are included.