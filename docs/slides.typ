#import "@preview/diatypst:0.9.3": *
#show: slides.with(
  title: "NHL 2010 pre-season forecasting", // Required
  subtitle: "Machine Learning 2026/27 @ FEUP",
  date: "06 Dec 2026",
  authors: ("Casemiro Melo Jorge de Medeiros (202301897, IF: 1.0)", "José Pedro Trocado Ferreira (202108836, IF: 1.0)"),
  theme: "full",
  ratio: 16/9,
)

#show heading.where(level: 1): none
#set figure(gap: 0.4em)
#show figure.caption: set text(size: 0.7em, fill: luma(90))

= Domain Description
== Modern NHL & Our Client
#grid(
  columns: (1.45fr, 1.05fr),
  gutter: 1.2em,
  align: (top, center + horizon),
  [
    #set text(size: 1em)
    #set par(leading: 0.55em)
    - *Scope:* Modern *NHL* (expanded to 30 teams by 2000; older leagues excluded; _32 teams / 4 divisions today_).
    - *Regular Season:* 82 games/team across 2 conferences and 6 divisions (5 teams each).
    - *Scoring & Playoffs:* 2 pts/win, 1 pt/OTL (Overtime Loss) or SOL (Shootout Loss) _(ties existed until 2003)_. Top 8/conference qualify (3 division winners get seeds 1-3 + 5 wildcards).
    - *Historical caveats:* 2004–05 labor lockout (missing season); 7 franchises changed ID (6 relocations + 1 rename, tracked via `franchID`).
    - *Client & Constraint:* An NHL *front office* forecasting *the day before Game 1* — only prior seasons ($<= t-1$) plus opening-day rosters & coaches are known.
  ],
  [
    #figure(
      image("assets/nhl.webp", width: 34%),
      caption: [NHL official logo],
    )
    #v(0.35em)
    #rect(
      width: 100%,
      radius: 6pt,
      inset: 8pt,
      fill: luma(247),
      stroke: 0.7pt + luma(210),
    )[
      #set text(size: 0.75em)
      #align(center)[*2000–2010 NHL Structure (30 Teams)*]
      #v(0.35em)
      #grid(
        columns: (1fr, 1fr),
        gutter: 0.6em,
        align: left + top,
        [
          *Eastern Conf.* \
          • Atlantic (5) \
          • Northeast (5) \
          • Southeast (5)
        ],
        [
          *Western Conf.* \
          • Central (5) \
          • Northwest (5) \
          • Pacific (5)
        ],
      )
      #v(0.35em)
      #align(center)[#text(size: 0.9em, fill: luma(90))[Top 8 / conf. → Playoffs (Seeds 1–3: Div. Winners)]]
    ]
  ],
)

= Exploratory Data Analysis

= About The Predictive Data Mining Problem

= Regular Season Prediction

== Problem Definition

== Data Preparation

== Experimental Setup

== Results

= Coach Change Prediction

== Problem Definition

== Data Preparation

== Experimental Setup

== Results

= PIM Prediction

== Problem Definition

== Data Preparation

== Experimental Setup

== Results

= Conclusions, Limitations & Future Work

== Conclusions

== Limitations

== Future Work

- Have a better UI for the client

= Annexes
