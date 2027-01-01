---
name: levels
summary: Points ranked from the lowest to the highest.
groups: 1
points: 3-7
default_layout: pyramid
---

## Use when

The points are ranked: maturity stages, tiers, grades of ability. Point 1 is the lowest and the last point is the highest, and each one builds on the one below. Actions done one after another are Steps, because a pyramid would rank the last action above the first. Points with no order are a List.

## Content

`type` is `levels`. Then `title`, and `points` from lowest to highest, three to seven of them. Each point has a `title`, and may have a `text` of one short sentence and an `icon`, a few words that name what to draw, such as "a speech bubble". `subtitle` and `takeaway` are optional.

## Point

- Level {n}: {point}[[ ({icon} of {hint})]][[: {text}]]
