---
name: steps
summary: Actions done in order, from the first to the last.
groups: 1
points: 3-8
default_layout: flow
---

## Use when

The points are actions done one after another: a how-to, a recipe, a workflow. Point 1 is done first and the last point is done last. The order is an order in time and says nothing about rank. Points ranked from lowest to highest are Levels. Tips that can be read in any order are a List.

## Content

`type` is `steps`. Then `title`, and `points` in the order they are done, three to eight of them. Each point has a `title` that starts with a verb, and may have a `text` of one short sentence. A point may also have an `icon`, a few words that name what to draw, such as "a checklist". `subtitle` and `takeaway` are optional.

## Point

- Step {n}: {point}[[ ({icon} of {hint})]][[: {text}]]
