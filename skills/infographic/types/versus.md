---
name: versus
summary: Two things side by side, each with its own short labels.
groups: 2
points: 2-5
default_layout: side-by-side
---

## Use when

Two things are shown side by side, each as a group with a name and a few labels. They can be two tools, two approaches, before and after, or two sets a reader should see together. When the two are a pair and not opposed, keep the `side-by-side` layout, because every other Versus layout says how the two relate. Three or more things side by side are not Versus.

## Content

`type` is `versus`. Then `title`, and `groups` with exactly two entries. The order of the groups matters: the first group takes the first position of the layout, such as the left half or the tip of the iceberg. Each group has a `name` and two to five `points`, each a short label of one to four words. A group may have a `visual`, one phrase that says what to draw for that group, such as "a simple toolbox and a straight arrow from A to B". `takeaway` is an optional one-line summary. `bridge` is an optional label for the arrow between the two groups. Only a layout that draws such an arrow uses it, such as `before-after`.

## Group

- {position} (labeled "{name}"):[[ Draw {visual}.]] Labels: {labels}.
