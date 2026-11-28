# Limitations — GMVB v1.0

## 1. Low image resolution

All images are 150×150. Thin crevasses, small ice bodies, and distant snow patches may be invisible.  
No AI super-resolution was used; display upscaling adds no detail.

## 2. Annotation subjectivity

The task is visual. Snow-covered mountains, glacier lakes, and debris-covered glaciers are inherently ambiguous.

Mitigation:

- written protocol;
- `ice_body` + `quality` fields;
- `uncertain` allowed;
- pilot/adjudication history.

Remaining risk:

- boundary cases may be labeled differently by another expert.

## 3. Single primary annotator

Most training labels were produced by annotator A.  
Only a v2 subset was adjudicated; Test100 v2 is single-annotator by user decision.

Consequence:

- no full inter-annotator agreement;
- single-annotator bias cannot be fully estimated.

Recommendation:

- second annotator for at least 30 test images;
- report single-annotator limitation explicitly.

## 4. Official labels are not ground truth

The Intel `glacier` class is scene-level and includes:

- snowfields;
- glacier lakes;
- people on snow;
- occasional label noise.

The GMVB label is visual.  
Do not report “official accuracy” as the main result without adjudication.

## 5. Class imbalance

Train+val:

```text
glacier 126
mountain 138
ratio 1.10 : 1
```

Use class weights / balanced sampler. Do not claim perfectly balanced data.

## 6. Hard strata are small

Hard train+val: 134; regular: 130.  
Some sub-strata (green/debris) are small; per-stratum conclusions have wide uncertainty.

## 7. Test100 v2 is single-annotator

Current Test100:

```text
A single annotator
31 glacier / 60 mountain / 9 uncertain
27 error/disagreement cases
ghard accuracy 45%
```

It is frozen with 50 hard / 50 easy, but has no second annotator; report this limitation.

## 8. No model results yet

This package contains data and protocol only.  
No claims about model accuracy, SOTA, or generalization should be made until training/evaluation is complete.

## 9. Geographic and domain scope

Intel scenes are web images, not a glaciology survey.  
Results do not establish global glacier monitoring capability.  
For remote-sensing claims, a separate Sentinel-2/glacier-mapping study is required.
