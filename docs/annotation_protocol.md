# Annotation Protocol — GMVB v1.0

## 1. Task

Given a natural image, assign the dominant visible scene:

```text
glacier
mountain
uncertain
```

This is an **image-level visual classification** task, not pixel-level glacier segmentation.

---

## 2. Core principle

> **Look for glacier ice/morphology first; do not label by color alone.**

Snow and white/blue color are not sufficient. The key evidence is visible ice structure.

---

## 3. Decision order

```text
Q1. Is the image too blurry/occluded to see the main subject?
    → uncertain.

Q2. Is there visible glacier ice/morphology?
    → yes: is the ice the main subject?
        → yes: glacier
        → no (only background): mountain / uncertain
    → no: go to Q3.

Q3. Is there a clear rock peak / ridge / mountain slope?
    → yes: mountain
    → no: uncertain.

Q4. Only snow/white, no ice structure?
    → with rock/peak: mountain
    → without rock/peak: uncertain.
```

Priority:

```text
ice structure > main subject > rock/peak > snow amount > color
```

---

## 4. Glacier criteria

At least one visible:

- ice tongue;
- crevasse;
- icefall;
- blue ice;
- ice cliff;
- icebergs / glacier lake ice (if main subject).

The ice body should be a main visual component, not a tiny distant patch.

---

## 5. Mountain criteria

- Rock peak, ridge, slope, soil/vegetation terrain is dominant;
- Snow may be present;
- No visible glacier ice/morphology;
- Ice only in the distant background does not make the image glacier.

---

## 6. Uncertain criteria

Use `uncertain` when:

- no ice structure is visible and the boundary is ambiguous;
- cloud/fog/shadow covers more than ~50% of the subject;
- image quality is too low to see structure;
- the image could reasonably be labeled either way.

Do not force a binary choice.

---

## 7. Special cases

### Snow-covered mountain

```text
snow on peak + rock body + no ice structure → mountain
```

### Glacier with green/rock foreground

```text
ice body is main subject → glacier
foreground vegetation/rock does not change the label
```

### Debris-covered glacier

```text
debris + visible ice cliff/crevasse/blue ice → glacier
only debris slope, no ice → mountain / uncertain
```

### Glacier lake / icebergs

```text
icebergs/ice body are main subject → glacier
lake + distant snow mountain, ice is minor → mountain / uncertain
```

---

## 8. Attribute fields

| Field | Values | Definition |
|---|---|---|
| `ice_body` | 0/1 | visible ice body/glacier structure |
| `snow` | 0/1 | visible snow cover; cloud is not snow |
| `debris` | 0/1 | rock debris covering ice; only if ice is visible |
| `cloud` | 0/1 | cloud/fog obscures the subject |
| `shadow` | 0/1 | large shadow/backlight affects judgment |
| `quality` | 0/1/2 | 0 clear; 1 somewhat blurry but usable; 2 too blurry/occluded |
| `confidence` | 0/1/2 | 0 uncertain; 1 leaning; 2 confident |

Rules:

```text
confidence=0 → label must be uncertain
quality=2    → label must be uncertain
```

---

## 9. Annotation workflow

1. Read this protocol.
2. Inspect the 300×300 display image (native 150×150 upscaled only for display; no AI super-resolution).
3. Check `quality`.
4. Check `ice_body`.
5. Decide `glacier / mountain / uncertain`.
6. Fill attributes and confidence.
7. Write a short evidence note.
8. Do not discuss with other annotators before submitting.

---

## 10. Adjudication

- Historical v2 subset: 15 priority images were adjudicated.
- Test100 v2: frozen, single-annotator; no second annotator by user decision.
- Final paper test is single-annotator; this is a stated limitation.

---

## 11. Known ambiguity

The original Intel `glacier` class is scene-level and includes snowfields, glacier lakes, and people on snow.  
The GMVB label is **visual**: if no visible ice/morphology, the image can be `mountain` even if the original folder was `glacier`.

This is intentional and must be stated in the paper.

---

## 12. Version

```text
v0.1  2026-11-25  initial pilot
v0.2  2026-11-26  ice_body + quality + uncertain rules
v1.0  2026-11-27  packaged protocol for GMVB
```
