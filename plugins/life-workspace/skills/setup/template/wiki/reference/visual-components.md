---
title: Visual components
description: Every chart, timeline, diagram and picture layout the wiki can draw, live, with the text that makes each one.
lastUpdated: {{TODAY}}
tags: [wiki, meta]
status: current
type: reference
---

Pages can draw charts, timelines, diagrams and pictures from plain text, so they stay editable anywhere and still read on GitHub. Each example below is live; open **Source** under it for the text that draws it. When to use which, and the columns each one reads, are in the style guide's Visuals and Embeds sections ([How this notebook works](./how-this-wiki-works.md)).

:::note[Example data]
The numbers and dates on this page are made up to show the components. They aren't facts about anything.
:::

## Tiles

The few numbers that matter most, at the top of a page.

```chart tiles title="Example · a trip at a glance"
label,value,note
Days,7,May 31 – Jun 7
Cities,3,"Rome, Florence, Venice"
Budget,"$6,400",$900 left
Flights,Booked,
```

<details>
<summary>Source</summary>

````markdown
```chart tiles title="Example · a trip at a glance"
label,value,note
Days,7,May 31 – Jun 7
Cities,3,"Rome, Florence, Venice"
Budget,"$6,400",$900 left
Flights,Booked,
```
````

</details>

## Bars

Progress against a target. `bars large` is one headline bar; plain `bars` is one row each.

```chart bars large title="Example · groceries · December"
label,spent,target,pace
Groceries,412,900,0.42
```

```chart bars title="Example · everyday lines · December"
label,spent,target,pace
Groceries,412,900,0.42
Dining,310,250,0.42
Gas,96,200,0.42
```

<details>
<summary>Source</summary>

````markdown
```chart bars large title="Example · groceries · December"
label,spent,target,pace
Groceries,412,900,0.42
```

```chart bars title="Example · everyday lines · December"
label,spent,target,pace
Groceries,412,900,0.42
Dining,310,250,0.42
Gas,96,200,0.42
```
````

</details>

## Columns

Amounts by month, with targets and a month still in progress.

```chart columns title="Example · dining out by month"
label,value,target,partial
Jul,280,300,
Aug,340,300,
Sep,220,300,
Oct,295,300,
Nov,260,300,
Dec,140,300,1
```

<details>
<summary>Source</summary>

````markdown
```chart columns title="Example · dining out by month"
label,value,target,partial
Jul,280,300,
Aug,340,300,
Sep,220,300,
Oct,295,300,
Nov,260,300,
Dec,140,300,1
```
````

</details>

## Line

Values over time. Series differ by shade and dash; the legend gives each one's latest value.

```chart line title="Example · miles a week"
Week,Running,Walking
Oct 6,8,12
Oct 13,10,11
Oct 20,9,14
Oct 27,12,13
Nov 3,14,10
Nov 10,13,12
Nov 17,16,11
```

<details>
<summary>Source</summary>

````markdown
```chart line title="Example · miles a week"
Week,Running,Walking
Oct 6,8,12
Oct 13,10,11
Oct 20,9,14
Oct 27,12,13
Nov 3,14,10
Nov 10,13,12
Nov 17,16,11
```
````

</details>

## Pairs

Ours against a comparison.

```chart pairs title="Example · ours vs similar households"
label,Ours a month,Similar households
Groceries,880,1050
Dining,310,420
Utilities,260,240
```

<details>
<summary>Source</summary>

````markdown
```chart pairs title="Example · ours vs similar households"
label,Ours a month,Similar households
Groceries,880,1050
Dining,310,420
Utilities,260,240
```
````

</details>

## Donut

Parts of a whole.

```chart donut title="Example · savings by goal"
label,value
Emergency fund,18000
House repairs,6500
Travel,2400
```

<details>
<summary>Source</summary>

````markdown
```chart donut title="Example · savings by goal"
label,value
Emergency fund,18000
House repairs,6500
Travel,2400
```
````

</details>

## Timeline

Steps and deadlines for something in progress. It follows today's date: done steps fold away, the next one is marked, and a missed one turns orange.

```chart timeline title="Example · moving day"
date,label,note,state
2027-01-04,Book movers,Two quotes,
2027-01-12,Pack the basement,,
2027-01-15,Closing,~10 am,
2027-01-20,Moving day,,
```

<details>
<summary>Source</summary>

````markdown
```chart timeline title="Example · moving day"
date,label,note,state
2027-01-04,Book movers,Two quotes,
2027-01-12,Pack the basement,,
2027-01-15,Closing,~10 am,
2027-01-20,Moving day,,
```
````

</details>

## Story timeline

A life, a history, a relationship. Everything stays in order and visible, with era headings, ranges, links to the page that tells the story, and `key` turning points drawn larger. `~` marks a date as approximate.

```chart timeline story title="Example · a house's history"
date,end,label,note,group,state
1952,,Built,"Frame with siding",Before us,
~1975,,Garage added,,Before us,
2026-10-02,,Under contract,,Buying it,key
2027-01,,Closing,,Buying it,
2027-02,2027-06,Kitchen and floors,"Year-one work",Making it ours,
```

<details>
<summary>Source</summary>

````markdown
```chart timeline story title="Example · a house's history"
date,end,label,note,group,state
1952,,Built,"Frame with siding",Before us,
~1975,,Garage added,,Before us,
2026-10-02,,Under contract,,Buying it,key
2027-01,,Closing,,Buying it,
2027-02,2027-06,Kitchen and floors,"Year-one work",Making it ours,
```
````

</details>

## Spans

Periods that overlap, on lanes across the years. What's still going is drawn in ink, what's finished in gray, and a person's own lane can take their color. Approximate edges fade.

```chart spans title="Example · school and work"
lane,label,start,end,color
School,High school,2010,2014,
School,College,2014,2017,
Work,Part-time job,2016-06,2018-05,
Work,First job,2018-06,2022-03,
Work,Second job,2022-04,now,
Side,Band,~2012,~2016,
Side,Woodworking,2022,now,
```

<details>
<summary>Source</summary>

````markdown
```chart spans title="Example · school and work"
lane,label,start,end,color
School,High school,2010,2014,
School,College,2014,2017,
Work,Part-time job,2016-06,2018-05,
Work,First job,2018-06,2022-03,
Work,Second job,2022-04,now,
Side,Band,~2012,~2016,
Side,Woodworking,2022,now,
```
````

</details>

## Flowchart

A process, a decision, or how parts connect. Top to bottom fits a phone.

```mermaid title="How a note finds its home"
flowchart TD
  A[Something to keep] --> B{Will you read it?}
  B -- Yes --> C{Is it a file or record?}
  B -- No, only agents --> D[Workspace repo]
  C -- Yes --> E[Records folder]
  C -- No --> F[The wiki]
  F --> G{Something to do?}
  G -- Yes --> H[Tasks]
  G -- No --> I[Its section page]
```

<details>
<summary>Source</summary>

````markdown
```mermaid title="How a note finds its home"
flowchart TD
  A[Something to keep] --> B{Will you read it?}
  B -- Yes --> C{Is it a file or record?}
  B -- No, only agents --> D[Workspace repo]
  C -- Yes --> E[Records folder]
  C -- No --> F[The wiki]
  F --> G{Something to do?}
  G -- Yes --> H[Tasks]
  G -- No --> I[Its section page]
```
````

</details>

## Mind map

Ideas around one topic.

```mermaid title="Example · first-year house ideas"
mindmap
  root((The new house))
    Kitchen
      Paint cabinets
      New lighting
    Outside
      Garden beds
      Fire pit
    Rooms
      Office
      Guest room
```

<details>
<summary>Source</summary>

````markdown
```mermaid title="Example · first-year house ideas"
mindmap
  root((The new house))
    Kitchen
      Paint cabinets
      New lighting
    Outside
      Garden beds
      Fire pit
    Rooms
      Office
      Guest room
```
````

</details>

## Sankey

Where money or time flows. Widths are proportional.

```mermaid title="Example · a month of take-home pay"
sankey-beta
Take-home,Housing,2600
Take-home,Everyday,1900
Take-home,Savings,1500
Take-home,Bills,700
Everyday,Groceries,900
Everyday,Dining,450
Everyday,Other,550
```

<details>
<summary>Source</summary>

````markdown
```mermaid title="Example · a month of take-home pay"
sankey-beta
Take-home,Housing,2600
Take-home,Everyday,1900
Take-home,Savings,1500
Take-home,Bills,700
Everyday,Groceries,900
Everyday,Dining,450
Everyday,Other,550
```
````

</details>

## Gantt

A plan where steps depend on each other.

```mermaid title="Example · kitchen refresh"
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %d
  tickInterval 1week
  section Prep
    Pick colors        :a1, 2027-02-01, 7d
    Order hardware     :a2, after a1, 5d
  section Work
    Paint cabinets     :b1, after a1, 10d
    Install hardware   :b2, after b1, 2d
    New lighting       :b3, after a2, 3d
```

<details>
<summary>Source</summary>

````markdown
```mermaid title="Example · kitchen refresh"
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %d
  tickInterval 1week
  section Prep
    Pick colors        :a1, 2027-02-01, 7d
    Order hardware     :a2, after a1, 5d
  section Work
    Paint cabinets     :b1, after a1, 10d
    Install hardware   :b2, after b1, 2d
    New lighting       :b3, after a2, 3d
```
````

</details>

## Quadrant chart

Options on two axes, like effort and value.

```mermaid title="Example · house projects by effort and value"
quadrantChart
  x-axis Low effort --> High effort
  y-axis Low value --> High value
  quadrant-1 Plan for these
  quadrant-2 Do first
  quadrant-3 Fill-ins
  quadrant-4 Skip for now
  Paint office: [0.25, 0.7]
  Garden beds: [0.45, 0.55]
  New windows: [0.85, 0.8]
  Shed: [0.7, 0.2]
  Smart switches: [0.15, 0.3]
```

<details>
<summary>Source</summary>

````markdown
```mermaid title="Example · house projects by effort and value"
quadrantChart
  x-axis Low effort --> High effort
  y-axis Low value --> High value
  quadrant-1 Plan for these
  quadrant-2 Do first
  quadrant-3 Fill-ins
  quadrant-4 Skip for now
  Paint office: [0.25, 0.7]
  Garden beds: [0.45, 0.55]
  New windows: [0.85, 0.8]
  Shed: [0.7, 0.2]
  Smart switches: [0.15, 0.3]
```
````

</details>

## Pictures

A picture with a title becomes a figure with a caption. Several pictures alone in one paragraph, one per line, become a gallery: up to three across, two on a phone. Pictures go in an `images/` folder beside the page.

```markdown
![The front of the house from the street](./images/front.jpg "First look, Nov 2026")

![Kitchen](./images/kitchen.jpg "Kitchen")
![Living room](./images/living-room.jpg "Living room")
![Back yard](./images/yard.jpg "Back yard")
```

## Also available

- Tables, sortable CSV tables, PDFs, live HTML views and other pages shown inline: [How this notebook works](./how-this-wiki-works.md).
- Callouts (`:::note`, `:::tip`, `:::caution`, `:::danger`), collapsed blocks for history, and checklists: the style guide.
