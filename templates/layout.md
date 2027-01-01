---
name: your-layout-name
type: levels
summary: One line that says what is drawn. It is shown in the catalog.
order: low-first
---

<!--
How to fill this file. Text inside a comment like this one never reaches a prompt.

1. Copy the file to skills/infographic/layouts/<type>/<name>.md. Set `name:` to the
   file name and `type:` to the folder name.
2. `order:` is for types with one group. `high-first` lists the last point first,
   which suits a drawing that is read from the top down, such as a pyramid.
   Leave the line out for `low-first`.
3. A layout of a type with two groups needs one more line in the block above,
   which says where each group sits:
       positions: Left side | Right side
4. Write the drawing under "Composition". Say where the first and the last point
   go. Use the placeholders so the layout works with every style:
   - {count} and {count_word}   the number of points, as 5 and as five
   - {fill} {icon} {line}       phrases that the style supplies
   - {name1} {name2}            the names of the groups, for types with groups
   - [[ and is labeled "{bridge}"]]   a [[block]] is left out when its value is empty
5. Name no colors, fonts or materials here. Those belong to the style.
-->

## Composition

Design a row of {count_word} columns that grow taller from left to right. Level 1 is the shortest column and Level {count} is the tallest. Each column is {fill} with {icon} on top, and its title and description sit under it, connected by {line}.
