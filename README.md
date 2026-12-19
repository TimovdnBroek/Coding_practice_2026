# Archaeology Stats Practice

Practicing statistical analysis in Python using open archaeological datasets.

This is a learning repo, so expect work in progress.

## Setup

1. Clone the repo.
2. Create and activate a virtual environment:
   
   python -m venv .venv
   .venv\Scripts\activate
   
3. Install the packages:

   pip install -r requirements.txt
   

## Data

Raw data is **not** committed, because of licensing, file size, and possible location sensitivity. Each dataset's source, license, and citation are documented in `docs/datasets/`, and `data/README.md` explains how to download it.


## Repo structure

- `data/`: local data folders (mostly not committed)
- `docs/datasets/`: metadata for each dataset
- `projects/`: one folder per analysis
- `src/`: shared helper code

## License

CC0-1.0 Universal