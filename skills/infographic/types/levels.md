---
name: levels
summary: Ordered points that climb from the lowest to the highest.
groups: 1
points: 3-7
default_layout: pyramid
---

## Use when

The points have a real order: maturity stages, tiers, ranks, steps of growth. Point 1 is the lowest and the last point is the highest. A set of points with no order, such as seven unrelated tips, is not Levels, because a pyramid or a staircase would show an order that is not there.

## Content

`type` is `levels`. Then `title`, and `points` from lowest to highest, three to seven of them. Each point has a `title`, and may have a `text` of one short sentence and an `icon`, a few words that name what to draw, such as "a speech bubble". `subtitle` and `takeaway` are optional.

## Point

- Level {n}: {point}[[ ({icon} of {hint})]][[: {text}]]
