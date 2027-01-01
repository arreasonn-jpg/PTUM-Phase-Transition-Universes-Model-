# Q75 — PDF / Source Provenance Audit (B1)

Evidence: `Q75_RAW_EVIDENCE/Q75_B1_PROVENANCE.json`
Code: `code/ptum_q75_b_audit.py::b1`
Method: **read-only** GitHub REST queries (`gh api` GET) + local `git` and
`sha256sum`. No write, no push, no merge, no PDF regeneration.

## 1. The discrepancy, resolved by hash — not by page count

**Result: the previously reported SHA256
`3b61e538bad4ecfbb320fbd56522fb3ed266c0764d82fd4d34d8e1b474cded8f` IS the
`main.pdf` of PR #36's branch.**

| field | value |
|---|---|
| sha256 (downloaded and recomputed) | `3b61e538bad4ecfbb320fbd56522fb3ed266c0764d82fd4d34d8e1b474cded8f` |
| git blob sha | `912df3d00b09386de8879945ef20eb03c4c3c5e9` |
| size | 3 302 539 bytes |
| pages | **53** (0 direct + 53 in compressed object streams) |
| producer | `pdfTeX-1.40.28` / `LaTeX with hyperref` |
| ModDate | `D:20261221213041Z` |
| located at | `main.pdf` @ PR #36 head `2ee8bcc10726df1ca7d98490ab3c70c626f434b1` |
| matches the reported SHA256? | **YES — bit-for-bit** |

The repository's own `main.pdf` is a **different file**: 3 701 418 bytes,
**43 pages**, git blob `839d66bf6a685125b8df5ffef347f19ca10d9473`, sha256
`dff3bfb0141518e782514b71f53c2675851762e546c1fc82bab0d2bb64dd5ff3`.

**The two are not the same file and neither page count was used to decide
anything.** Identity was fixed by SHA256 against the reported value and by the
git blob SHA against the two commits that hold them.

## 2. Where each file lives

| file | default branch (`main`, `55668f07`) | PR #37 head (`a88fe986`) | PR #36 head (`2ee8bcc1`) |
|---|---|---|---|
| `main.tex` | `f95d8678f1b4a729068dfa49fffb3e884f3cd81c`, 288 597 B | **same** | `5f4d037c1fc4d082277952c7225e4098c831f830`, 288 794 B |
| `main.pdf` | `839d66bf6a685125b8df5ffef347f19ca10d9473`, 3 701 418 B (43 pp) | **same** | `912df3d00b09386de8879945ef20eb03c4c3c5e9`, 3 302 539 B (**53 pp**) |

So: the **43-page** PDF is the default-branch artifact (and therefore also what
PR #37's branch carries). The **53-page** PDF exists **only** on PR #36's branch.

## 3. Branch topology (the two manuscripts are on diverged branches)

```
main (55668f07, 2026-12-17)
 ├── PR #36 head  2ee8bcc1 (arena/1663d800…)   50 ahead of main,  0 behind
 └── PR #37 head  a88fe986 (arena/df1d29e2…)   … 
merge-base(PR #36, PR #37) = 55668f07 = main HEAD
PR #37 vs PR #36:  ahead_by 50, behind_by 69, status = diverged
```

Both PRs are **OPEN**. PR #37 is a **draft**, PR #36 is **not**. Neither is
merged. Both branched from the same commit, so the two `main.tex` files differ
only by what each branch changed afterwards — they are **not** two versions of
the same lineage, they are **two diverged lineages**.

## 4. Is `main.pdf` synchronized with `main.tex`? — **NO**

Git history of each file on the default-branch lineage:

| file | last change on the default-branch lineage |
|---|---|
| `main.pdf` | **2026-11-12T21:22:58Z**, commit `6c2d1533`, message **"ilk commit"** — the very first commit of the repository |
| `main.tex` | **2026-12-10T10:09:32Z**, commit `980792fe`, "Merge ptum/c-table3-covariant-2026-12-02 (a8041be)" |

`main.pdf` has been touched by **exactly one commit ever** on this lineage, and
that commit is the initial import. `main.tex` has changed since (most recently
four weeks later). Cross-checked against the file's own metadata: the 43-page
PDF's `ModDate` is `D:20261112003708+03'00'` = 2026-11-11 21:37 UTC, consistent
with the initial commit of 2026-11-12 and inconsistent with any later source.

**Conclusion: the committed 43-page `main.pdf` was built from an OLDER
`main.tex` than the one in the repository. It is not synchronized with its
source.** This is a category-4 finding (PDF built from older source) in the
synchronization matrix.

CI confirms the mechanism: the workflow
`.github/workflows/ptum-scientific-tests.yml` runs

```
latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error main.tex
```

and uploads `path: main.pdf` as the artifact **`ptum-manuscript-pdf`** (artifact
found: id `17708158751`, 3 211 711 bytes, created 2026-12-23T21:35:00Z, from run
`51443257900` on PR #36's head `2ee8bcc1`). So CI *does* rebuild the PDF from the
source — the stale file in git is a committed artifact, not a build output.

On PR #36's branch the two **are** synchronized: `main.tex` last changed
2026-12-21T21:15:30Z and `main.pdf` was then committed at 2026-12-21T22:32:48Z
with the message "Update main.pdf from verified CI artifact", and the 53-page
PDF's `ModDate` is 2026-12-21T21:30:41Z, between the two.

## 5. Canonicality — **NOT DECLARED**

**No branch is declared canonical.** The reason is not laziness, it is
structure:

* two different manuscripts exist, on two diverged branches, both OPEN, neither
  merged;
* the default branch's HEAD (`55668f07`) is an ancestor of *both*, so `main`
  itself carries the 43-page artifact and the older source;
* the 53-page PDF is **not** the default-branch artifact, so it cannot be
  called "the" canonical PDF;
* choosing between the two lineages is an authorial decision, not an inference
  an audit can make.

What **is** established, by SHA256 and by blob SHA, is exactly which commit holds
which file. That is what §1–§3 record. **Page count alone was never used as
evidence of identity.**

## 6. CI artifacts and their source commits

| artifact | source commit | created | notes |
|---|---|---|---|
| `ptum-manuscript-pdf` | `525268b7` (run 51441022814) | 2026-12-23T21:23:16Z | 3 211 711 B |
| `ptum-manuscript-pdf` | `2ee8bcc1` (run 51443257900, PR #36 head) | 2026-12-23T21:35:00Z | 3 211 711 B |
| `ptum-twofield-classical-lattice-convergence` | `2ee8bcc1` | 2026-12-23T21:40:30Z | 10 193 B |
| `ptum-lattice-bare-wkb-uv-cutoff-audit` | `2ee8bcc1` | 2026-12-23T21:34:10Z | 4 306 B |
| `ptum-two-scale-ci-smoke` | `2ee8bcc1` | 2026-12-23T21:37:29Z | 2 174 B |

Note the CI artifact is 3 211 711 B while the committed 53-page PDF is
3 302 539 B: they are **not byte-identical**, so the committed PDF is not
byte-reproducible from the artifact listed here. That is recorded as an open
item, not resolved by assumption.

The blob endpoint for artifact downloads
(`productionresultssa0.blob.core.windows.net`) is **not reachable from this
sandbox** (outbound host allowlist), so the artifact bytes could not be hashed
here. This limitation is reported rather than worked around.

## 7. Verdicts

| statement | status |
|---|---|
| the reported SHA256 is PR #36's `main.pdf`, identified bit-for-bit | **VERIFIED** |
| that file is 53 pages and the default-branch `main.pdf` is 43 pages | **VERIFIED** |
| the default-branch `main.pdf` was built from an older `main.tex` | **VERIFIED** (one commit ever, "ilk commit" 2026-11-12, vs source of 2026-12-10; `ModDate` consistent) |
| PR #36's `main.pdf` is synchronized with PR #36's `main.tex` | **VERIFIED** (`ModDate` between the two commits) |
| PR #36 and PR #37 are OPEN (and PR #37 is a draft), both unmerged | **VERIFIED** |
| either branch is canonical | **UNKNOWN** — deliberately not declared |
| the CI artifact is byte-identical to the committed 53-page PDF | **NOT MET** (3 211 711 B vs 3 302 539 B) |
| the CI artifact bytes could be hashed from this sandbox | **NOT MET** (host not reachable) |
