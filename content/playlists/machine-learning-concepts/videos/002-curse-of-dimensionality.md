---
title: Curse of Dimensionality
description: Learn why too many features create sparse data, higher computational cost, and weaker model performance.
video_number: 2
status: completed
duration:
youtube_url:
tags: Features, Sparsity, PCA, LDA, t-SNE, Feature selection
last_updated: 2026-06-25
---

In machine learning, input columns are called **features**. Adding useful features can help, but adding too many irrelevant or redundant features can reduce performance and increase computation.

> **Main idea:** As the number of dimensions grows, the available data becomes sparse and much more data is required to represent the space well.

## What is a dimension?

Each input feature can be treated as one dimension:

- One feature: points lie on an **x-axis**.
- Two features: points lie on an **x–y plane**.
- Three features: points lie in **x–y–z space**.
- Hundreds of features follow the same idea, although humans cannot visualize them directly.

## What is sparsity?

Sparsity means that data points occupy only a tiny part of the available feature space. As dimensions increase, the size of that space grows very quickly while the number of observations may remain unchanged.

```text
More dimensions + same number of samples = lower data density
```

Distance-based algorithms can struggle because points may all appear far apart and the difference between “near” and “far” becomes less informative.

## Main problems

### Model performance may decrease

Irrelevant and noisy features can hide the real signal. The model may fit accidental patterns and generalize poorly.

### Computation increases

More features require additional memory, processing time, and model parameters. Both time complexity and space complexity may increase.

### More training data is required

A higher-dimensional space requires many more examples to achieve a similar density of observations.

### Visualization becomes difficult

Humans can directly inspect one, two, or three dimensions, but not hundreds of dimensions.

## Simple example

Suppose a model predicts a patient's appointment attendance:

- Useful features might include previous attendance and appointment lead time.
- An arbitrary identifier or random column may provide no useful signal.
- Adding many weak features can increase noise and overfitting.

> **Remember:** More features do not automatically mean more information. Feature quality is more important than feature count.

## Solutions

### Feature selection

Keep a subset of the original features and remove irrelevant or redundant ones.

- **Forward selection:** start with no features and add useful features.
- **Backward elimination:** start with all features and remove weak features.
- **Bidirectional selection:** add and remove features during the same process.
- **Filter methods:** use statistical scores before model training.
- **Embedded methods:** let a model select features during training.

### Feature extraction

Create a smaller set of new features from the original features. The correct term is **feature extraction**, not “feature extension.”

| Technique | Main use | Important note |
|---|---|---|
| PCA | Unsupervised linear dimensionality reduction | Preserves directions with high variance |
| LDA | Supervised dimensionality reduction | Uses class labels to improve separation |
| t-SNE | Low-dimensional visualization | Mainly for exploration, not a default production preprocessing step |

## Practical workflow

1. Understand what every feature represents.
2. Remove obvious identifiers, leakage, and duplicate features.
3. Inspect correlation and feature importance carefully.
4. Evaluate feature selection with cross-validation.
5. Use PCA or another extraction method when appropriate.
6. Compare performance, training time, and interpretability.

## Key takeaways

- Input columns are features or dimensions.
- Higher-dimensional spaces become sparse.
- Too many features can increase overfitting and computational cost.
- Feature selection retains original features.
- Feature extraction creates transformed lower-dimensional features.
- PCA, LDA, and t-SNE serve different purposes.

## Quick revision

### Why does data become sparse in higher dimensions?

The available feature space grows faster than the number of observations.

### What is the difference between feature selection and feature extraction?

Selection keeps some original features; extraction creates new lower-dimensional features.

### Is t-SNE normally the first choice for production preprocessing?

No. It is primarily a visualization and exploratory technique.
