# GitHub upload guide — GMVB

This guide assumes you are already logged in to GitHub.

## 1. Create the repository

1. Open https://github.com
2. Click **+** (top-right) → **New repository**
3. Fill:
   - **Repository name:** `GMVB`
   - **Description:** `A hard-negative benchmark for glacier–mountain image classification`
   - **Visibility:** `Public`
   - **Initialize this repository with:** leave all boxes **unchecked** (no README, no .gitignore, no license)
4. Click **Create repository**

You will see a page titled “Quick setup”.

## 2. Upload the prepared folder

On the new repository page:

1. Click **uploading an existing file** (or **Add file → Upload files**).
2. Open:

```text
C:\Users\Jshj7\Desktop\GMVB_GitHub_Upload
```

3. Select **all contents inside** that folder (not the folder itself), and drag them into the browser upload area.  
   Keep the folder structure: `code/`, `metadata/`, `results/`, `figures/`, `tables/`, `docs/`, `scripts/`.
4. Wait until all files finish uploading.
5. Commit message:

```text
Initial commit: GMVB benchmark, metadata, code, and results
```

6. Click **Commit changes**.

> If the browser cannot handle the full drag, upload in batches:
> 1. `README.md`, `LICENSE`, `DATA_LICENSE.md`, `CITATION.cff`, `.gitignore`, `requirements.txt`
> 2. `code/`
> 3. `metadata/`
> 4. `results/`
> 5. `figures/`, `tables/`, `docs/`, `scripts/`

## 3. Check the repository

After the commit, the file tree should look like:

```text
README.md
CITATION.cff
LICENSE
DATA_LICENSE.md
requirements.txt
.gitignore
code/
metadata/
results/
figures/
tables/
docs/
scripts/
```

The README should render on the repository home page.

## 4. Add repository details

On the repository page:

1. Click the gear icon next to **About**.
2. Description:

```text
A hard-negative benchmark for glacier–mountain image classification
```

3. Topics:

```text
glacier
mountain
image-classification
benchmark
reproducibility
hard-negative
```

4. Save changes.

## 5. Edit placeholders

Open `README.md` → pencil icon → replace the placeholder repository URL if needed.  
Open `CITATION.cff` → pencil icon → replace:

```text
REPLACE_WITH_USERNAME
REPLACE_WITH_AFFILIATION
Author 1 / Author 2
```

Commit each edit with a short message.

## 6. Create a release

1. On the repository page, click **Releases** → **Create a new release**.
2. Tag:

```text
v1.0.0
```

3. Title:

```text
GMVB v1.0.0
```

4. Description:

```text
Frozen metadata, code, five-seed results, and figures for the GMVB benchmark.
```

5. Click **Publish release**.

## 7. Zenodo DOI (optional but recommended)

1. Sign in at https://zenodo.org with GitHub.
2. Go to **Settings → GitHub**.
3. Enable the `GMVB` repository.
4. Back in GitHub, create a new release (for example `v1.0.1`).
5. Zenodo will archive it and issue a DOI.
6. Put the DOI in `CITATION.cff` and in the manuscript’s Data/Code availability section.

If Zenodo is slow/inaccessible, use **ScienceDB** (https://www.scidb.cn) or **OSF** (https://osf.io) and put that DOI in the paper.

## 8. What not to upload

- `data/` (raw Intel images; not redistributed)
- `outputs/` and `best.pt` checkpoints
- Any private manuscript files or reviewer notes
- Personal phone number, ID, or private email

## 9. If upload fails

Common causes:

- too many files at once → upload in batches;
- browser session expired → sign in again;
- unstable network → retry later or use a mobile hotspot;
- file name with unusual characters → rename to ASCII.

If GitHub remains inaccessible, mirror the same folder to **Gitee** and archive to **ScienceDB**. The paper can cite the DOI without GitHub.

## 10. Final check

- [ ] README renders
- [ ] `code/`, `metadata/`, `results/` are present
- [ ] no `data/` folder
- [ ] no `.pt` checkpoint
- [ ] repository is public
- [ ] release `v1.0.0` exists
- [ ] DOI added to paper (if available)
