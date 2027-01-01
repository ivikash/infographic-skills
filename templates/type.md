---
name: your-type-name
summary: One line that says what shape of content this type holds.
groups: 1
points: 3-7
default_layout: your-layout-name
---

<!--
How to fill this file. Text inside a comment like this one never reaches a prompt.

A type is the shape of the content. Add one only when no existing type can hold
the content without saying something false about it.

1. Copy the file to skills/infographic/types/<name>.md and set `name:` to the file name.
2. `groups:` is how many named sets of points the content has. `points:` is the
   smallest and largest number of points in one group.
3. Add at least one layout in skills/infographic/layouts/<name>/ and name it in
   `default_layout:`.
4. Add skills/infographic/examples/<name>.json, a small real example. The check
   builds it with every layout and every style.
5. "Use when" and "Content" are read by the agent. "Point" and "Group" are the
   lines that list the content in the prompt:
   - Point line: {n} {point} {text} {hint}, and {icon} from the style
   - Group line: {n} {position} {name} {visual} {labels} {points}
   A type with one group needs a Point line. A type with more needs a Group line.
   A [[block]] is left out when a value inside it is empty.
-->

## Use when

Say which content fits this type, and name one kind of content that looks close and does not fit.

## Content

Name each field of the content JSON and say which are optional.

## Point

- {n}. {point}[[ ({icon} of {hint})]][[: {text}]]
