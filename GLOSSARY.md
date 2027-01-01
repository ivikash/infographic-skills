# Infographic Skills

The words this repository uses for the parts of an infographic prompt. One word per part, so a contributor knows which file a change belongs in.

## Language

**Type**:
The shape of the content, such as ordered points or two things compared. The type decides which fields the content has.
_Avoid_: Kind, category, template

**Layout**:
The drawing that holds the content of one type, such as a pyramid or two halves. A layout names no colors and no fonts.
_Avoid_: Metaphor, diagram, structure

**Style**:
The look of the picture: the medium, the lettering, the shapes and the colors. A style works with every layout.
_Avoid_: Theme, skin, aesthetic

**Style phrase**:
One of the five short phrases a style supplies (medium, lettering, fill, icon, line) that a layout drops into its sentences.
_Avoid_: Token, variable

**Theme**:
The light or the dark palette of one style.
_Avoid_: Mode, variant

**Ratio**:
The width to height of the picture, such as 4:5.
_Avoid_: Size, format, dimensions

**Content**:
What the picture says: the title, the points and the optional lines, written as one JSON object.
_Avoid_: Data, input, copy

**Point**:
One entry of the content, with a title and an optional one-sentence text.
_Avoid_: Item, bullet, tier, step

**Group**:
A named set of points. Levels has one group and Versus has two.
_Avoid_: Side, column, section

**Prompt**:
The text handed to an image model. The prompt is the one output the skill always gives.
_Avoid_: Instruction, spec

**Levels**:
The type for points ranked from lowest to highest, each building on the one below.
_Avoid_: Hierarchy, tiers, ladder

**Steps**:
The type for actions done one after another. The order is an order in time, with no rank.
_Avoid_: Process, how-to, sequence

**List**:
The type for points of equal weight in no order.
_Avoid_: Tips, bullets, multiple points

**Versus**:
The type for exactly two groups shown side by side, opposed or paired.
_Avoid_: Comparison, side-by-side (that is a layout)
