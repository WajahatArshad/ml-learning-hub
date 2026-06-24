---
title: Bias–Variance Trade-off
description: Understand underfitting, overfitting, model complexity, and generalization.
video_number: 1
status: completed
duration:
youtube_url:
tags: Bias, Variance, Overfitting, Underfitting, Generalization
last_updated: 2026-06-25
---

The **bias–variance trade-off** explains why a model can perform well on its training data but poorly on new data—or be too simple to learn the training pattern in the first place.

> **Main idea:** A useful model must be complex enough to learn meaningful patterns, but not so complex that it memorizes noise.

## What is bias?

**Bias** is error caused by assumptions that are too simple. A high-bias model cannot capture the real relationship in the data.

- Training error is usually high.
- Validation or test error is also high.
- The model is too simple for the problem.
- This behavior is called **underfitting**.

## What is variance?

**Variance** describes how much a model changes when trained on a different sample of data. A high-variance model learns details and noise that do not generalize.

- Training error is very low.
- Validation or test error is much higher.
- The model is too sensitive to the training data.
- This behavior is called **overfitting**.

## Underfitting versus overfitting

| Behavior | Bias | Variance | Training error | Test error |
|---|---|---|---|---|
| Underfitting | High | Low | High | High |
| Good generalization | Balanced | Balanced | Reasonably low | Reasonably low |
| Overfitting | Low | High | Very low | High |

## Simple example

Imagine fitting a curve to predict exam scores from study time:

- A straight line may miss an important curved pattern: **high bias**.
- A highly irregular curve may pass through every training point: **high variance**.
- A moderate curve may capture the pattern while ignoring random noise.

## How to diagnose the problem

```text
Underfitting = training error high + validation error high
Overfitting  = training error low  + validation error much higher
```

## How to reduce underfitting

- Use a more expressive model.
- Add useful features.
- Reduce excessive regularization.
- Train longer when optimization has not converged.

## How to reduce overfitting

- Collect more representative training data.
- Remove irrelevant or noisy features.
- Use regularization.
- Reduce model complexity.
- Use cross-validation for model selection.
- Use early stopping for iterative models.

> **Remember:** A low training error does not prove that a model is good. The real goal is strong performance on unseen data.

## Key takeaways

- High bias is associated with underfitting.
- High variance is associated with overfitting.
- Increasing complexity often lowers bias but may increase variance.
- Validation data helps estimate generalization performance.

## Quick revision

### What does high training error and high test error usually indicate?

Underfitting, commonly associated with high bias.

### What does very low training error but high test error indicate?

Overfitting, commonly associated with high variance.

### Does the most complex model always perform best?

No. Excessive complexity can cause the model to memorize noise.
