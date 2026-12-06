#import "@preview/diatypst:0.9.3": *
#show: slides.with(
  title: "NHL 2010 pre-season forecasting", // Required
  subtitle: "Machine Learning 2026/27 @ FEUP",
  date: "06 Dec 2026",
  authors: ("Casemiro Melo Jorge de Medeiros (202301897, IF: 1.0)", "José Pedro Trocado Ferreira (202108836, IF: 1.0)"),
  theme: "full",
  ratio: 16/9,
  count: "number",
)

#show heading.where(level: 1): it => if repr(it.body).contains("Task") { it }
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
    - *Scope:* Modern NHL (expanded to 30 teams by 2000; older leagues excluded; _32 teams / 4 divisions today_).
    - *Regular Season:* 82 games/team across 2 conferences and 6 divisions (5 teams each).
    - *Scoring & Playoffs:* 2 pts/win, 1 pt/OTL (Overtime Loss) or SOL (Shootout Loss) _(ties existed until 2003)_. Top 8/conference qualify (3 division winners get seeds 1-3 + 5 wildcards).
    - *Historical caveats:* 2004–05 labor lockout (missing season); 7 franchises changed ID (6 relocations + 1 rename, tracked via `franchID`).
    - *Client & Constraint:* An NHL *front office* forecasting *the day before Game 1*. Available data of prior seasons ($<= t-1$) plus opening-day rosters & coaches.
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
== Data Quality & Era Shift
#figure(
  image("../figures/03_data_understanding/pca_team_stats.png", width: 78%),
  caption: [PCA biplot of 5 team stats (1979–2009), coloured by points % (left) and season (right).],
)
#v(0.15em)
#block[
  #set text(size: 0.84em)
  #set par(leading: 0.48em)
  - *Clean, reliable data:* Missing ties, OTL and playoffs are structural (rule changes or teams not playing).
  - *Data Caveats:* Since 2005, team goals include shootout wins (100% cross-table match); Detroit had two coaches at the same time during 1998 (Head Coach was out)
  - *Era matters more than quality:* Most variation in raw stats comes from *when* a team played (*57%* — high-scoring 1980s vs. modern NHL), not *how good* it was (*21%*). The style of hockey changed more than the difference between strong and weak teams. Basketball has a similar situation, there are way more 3pt shooters today than previously. The addition of OTL made teams have higher average points percentage.
  - *Takeaway:* Compare teams *within their own season* and focus Tasks (a) & (c) on modern eras to avoid unfair comparisons.
]

== Team Archetypes, Collinearity & Luck
#figure(
  image("../figures/03_data_understanding/team_archetypes_kmeans.png", width: 80%),
  caption: [Unsupervised team archetypes (within-season K-Means, $k = 3$) and their playoff / coach-change rates.],
)
#v(0.15em)
#block[
  #set text(size: 0.84em)
  #set par(leading: 0.48em)
  - *Two paths to the playoffs:* Teams win via *high-powered offence* (96% playoffs, 10% coach firings) or *disciplined defence* (74% despite low scoring, 14% coach firings); *defensive collapse* drives failure (24% playoffs, 34% coach firings).
  - *Redundant stats:* Goal-based metrics overlap heavily. Special teams performance (PP% and PK%) add little information once goal difference is considered. Need to be careful with similar statistics. Check #link(<annex_b>)[_Annex B_] for more information.
  - *Luck fades:* Teams that outperform their goal expectation regress next year. To reduce the impact of luck, we decided to use three-year averages and goal-based statistics.
]

== Coach-Change Drivers & Honeymoon Effect
#figure(
  image("../figures/03_data_understanding/coach_change_multivariate.png", width: 80%),
  caption: [Multivariate drivers of mid-season coach changes (left) and standings × coach status interaction (right).],
)
#v(0.15em)
#block[
  #set text(size: 0.84em)
  #set par(leading: 0.48em)
  - *Coach context beats standings:* Modelled together, last season's record drops out while *coach history* drives risk. New hires, past Coach-of-the-Year winners, higher career win %, and teams that just fired a coach are far safer.
  - *The "new-coach honeymoon":* On bottom teams, returning coaches are fired *31%* of the time vs. *14%* for new hires. However, new coaches on *top contenders* get *no honeymoon (20%)*.
  - *Takeaway:* Task (b) requires coach-context features, not just team standings.
]

== Player PIM: Enforcers & Role Interactions
#grid(
  columns: (1.45fr, 1fr),
  gutter: 1.0em,
  align: (center + horizon, top),
  [
    #figure(
      image("../figures/05_pim_modeling/pim_skater_archetypes_4d.png", width: 100%),
      caption: [5D skater map (2005–2009 regulars): scoring, `PIM/GP`, weight, position and season PIM.],
    )
  ],
  [
    #set text(size: 0.86em)
    #set par(leading: 0.5em)
    - *Penalties are highly concentrated:* A small group of enforcers reaches 200–370 PIM, while league-wide penalties fell ~36% from 1995 to 2009. This supports using *MAE*, 1995+ scope and year trend.
    - *Goalies are separate:* Goalies rarely take penalties (median 2 min) → handle with a simple rule.
    - *Role & size matter:* Heavy, low-scoring *wingers* fill the enforcer niche (top-left, e.g. Philadelphia's *Carcillo*), while star scorers generally receive fewer penalties. These relationships favour non-linear tree/boosting models.
  ],
)

= Regular Season Prediction (Task a)
== Problem Definition
#grid(
  columns: (1.45fr, 1fr),
  gutter: 1.2em,
  align: (top, center + horizon),
  [
    #block[
      #set text(size: 0.9em)
      #set par(leading: 0.52em)
      - *What we want to predict:* Before Game 1, forecast where each team will finish in its conference (1st to 15th) and which 8 teams per conference will make the playoffs.
      - *Why predict points percentage instead of rank:* Points percentage (`Pts / 2G`) keeps track of how far apart teams actually are and works across seasons with different game counts. Ranking the predicted values afterwards avoids ties.
      - *Playoff rule:* Following the NHL format, each division winner automatically gets a top-3 seed, and the next 5 best teams in the conference fill seeds 4 to 8.
      - *Why this baseline:* Assume every team finishes where it finished last season (`Spearman 0.530`, error `3.21` spots, `69.2%` playoffs). Because team strength persists across seasons ($r = 0.62$) and this is the natural rule of thumb a GM uses without a model, any ML model must beat it to prove real value.
    ]
  ],
  [
    #rect(
      width: 100%,
      radius: 6pt,
      inset: 10pt,
      fill: luma(247),
      stroke: 0.7pt + luma(210),
    )[
      #set text(size: 0.82em)
      #set par(leading: 0.52em)
      #align(center)[*Task (a) at a Glance*]
      #v(0.4em)
      *Problem type:* Regression → Ranking \
      *Target:* Regular-season points % \
      *Main metric:* *Spearman correlation* (order of teams) \
      *Other metrics:* Rank MAE, Playoff Accuracy \
      *Rule:* Only data from prior seasons + opening roster & coach
    ]
  ],
)

== Data Preparation
#grid(
  columns: (1.3fr, 1.05fr),
  gutter: 1.1em,
  align: (top, center + horizon),
  [
    #block[
      #set text(size: 0.86em)
      #set par(leading: 0.5em)
      - *19 pre-season features* built from three sources:
        - *Team history (9):* last season's points %, a 3-year rolling average, goal difference, Pythagorean %, power play / penalty kill, luck and expansion flag.
        - *Opening roster (7):* players' prior points, goals, top-3 scorers, `+/−`, average age, share of rookies and goalie save %.
        - *Opening coach (3):* career win %, whether the coach is new to the team or a rookie.
      - *Keeping data clean and leak-free:* Relocated teams are linked by franchise ID (`franchID`), the 2004 lockout skips back to 2003, and missing values/scaling are fit *only* on training seasons.
      - *Choosing the right history (`1990–2009`, 522 rows):* Starting in `1990` instead of `1995` gave the model more examples without mixing outdated eras, lifting Spearman from `0.566` to `0.585` ($p = 0.020$).
    ]
  ],
  [
    #figure(
      image("../figures/06_qualification_modeling/data_scope.png", width: 100%),
      caption: [Rolling validation Spearman (2000–2008) for different training start years.],
    )
  ],
)

== Experimental Setup
#grid(
  columns: (1.2fr, 1.15fr),
  gutter: 1.1em,
  align: (top, center + horizon),
  [
    #block[
      #set text(size: 0.86em)
      #set par(leading: 0.5em)
      - *Time-aware testing:* Because we predict future seasons, we never shuffle years randomly. We train on `1990–2005`, tune on `2006–2008`, test once on `2009`, and run a *9-season rolling validation (`2000–2008`)* where each year is predicted only from earlier years.
      - *Models compared:* We tuned 8 model families — Ridge, Lasso, BayesianRidge, k-NN, SVR, Random Forest, ExtraTrees and Gradient Boosting (plus plain linear regression).
      - *Controlling overfitting:* With only ~400 training rows and correlated team stats, unregularised regression (`0.339` val) and complex models overfit badly (e.g., k-NN scored `0.999` on train vs. `0.492` on val). *Strong regularisation (`Ridge`)* kept the train–validation gap small (`0.128`) and was the only model to beat the baseline reliably.
    ]
  ],
  [
    #figure(
      image("../figures/06_qualification_modeling/model_comparison_rolling.png", width: 100%),
      caption: [Average Spearman correlation across 9 rolling seasons (2000–2008) for each tuned model vs. baseline.],
    )
  ],
)

== Results
#grid(
  columns: (1.05fr, 1fr),
  gutter: 1.0em,
  align: center + horizon,
  [
    #figure(
      image("../figures/06_qualification_modeling/rolling_spearman.png", width: 95%),
      caption: [Season-by-season Spearman correlation: Ridge vs. baseline (2000–2008).],
    )
  ],
  [
    #figure(
      image("../figures/06_qualification_modeling/ridge_coefficients.png", width: 95%),
      caption: [What `Ridge(alpha=500)` relies on most: multi-year strength, goal difference and roster depth.],
    )
  ],
)
#v(0.15em)
#block[
  #set text(size: 0.84em)
  #set par(leading: 0.48em)
  - *Consistent gain over 9 seasons (`2000–2008`):* `Ridge(alpha=500)` improves Spearman from `0.530` to *`0.585`* ($p = 0.020$), lowers average rank error from `3.21` to *`2.97`* spots, and reaches *`70.0%`* playoff accuracy.
  - *Held-out `2009` test:* Beats the baseline across every metric — Spearman *`0.529` vs. `0.503`*, rank error *`3.33` vs. `3.47`*, and playoff accuracy *`60.0%` vs. `56.7%`*.
  - *2010 projection (#link(<annex_e>)[_Annex E_]):* Predicts *WAS, PIT, BUF* as top East seeds and *SJS, DET, VAN* in the West, with Philadelphia (`PHI`) qualifying 7th in the East.
]

= Coach Change Prediction (Task b)

== Problem Definition

== Data Preparation

== Experimental Setup

== Results

= PIM Prediction (Task c)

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

== Annex A — Historical Scope & Scoring-Environment Trends
#grid(
  columns: (1fr, 1fr),
  gutter: 1.1em,
  align: center + horizon,
  [
    #figure(
      image("../figures/01_league_structure/league_structure.png", width: 100%),
      caption: [NHL expansion (teams) and regular-season game count over time (1979–2009), motivating modern-era scopes.],
    )
  ],
  [
    #figure(
      image("../figures/03_data_understanding/league_trends.png", width: 100%),
      caption: [League averages per season (1979–2009): goals/game, power-play % and penalty minutes/game (grey: low-scoring era; red: 2005 rule changes).],
    )
  ],
)

== Annex B — Collinearity & Pythagorean Luck Diagnostics <annex_b>
#grid(
  columns: (0.95fr, 1.15fr),
  gutter: 1.1em,
  align: center + horizon,
  [
    #figure(
      image("../figures/03_data_understanding/clustermap_team_stats.png", width: 92%),
      caption: [Hierarchical clustering of within-season team statistics (Spearman), separating offence/quality, defence and discipline blocks.],
    )
  ],
  [
    #figure(
      image("../figures/03_data_understanding/pythagorean_luck_regression.png", width: 92%),
      caption: [Joint scatter-KDE of last season's Pythagorean luck vs. next-season standings change, split by prior playoff status (partial $rho = -0.11, p = 0.0024$).],
    )
  ],
)

== Annex C — Player PIM by Position, Era & Body Weight
#figure(
  image("../figures/05_pim_modeling/pim_position_era_violin.png", width: 95%),
  caption: [Split violin of `log(1 + PIM)` by position and pre-/post-lockout era (left) and binned body weight vs. `PIM/GP` by skater position with 95% CIs (right).],
)
#v(0.2em)
#block[
  #set text(size: 0.85em)
  - *Key takeaway:* Goalies sit in a completely separate zero-inflated regime, post-lockout penalty rates shifted downward across skater positions, and heavy body weight amplifies penalties far more steeply on Left Wing ($+0.49$) than at Centre ($+0.18$).
]

== Annex D — Data Quality Audit & CRISP-DM Knowledge Matrix
#figure(
  block[
    #set text(size: 0.65em)
    #set par(leading: 0.42em)
    #table(
      columns: (0.85fr, 1.7fr, 1.2fr, 1.55fr),
      align: left + horizon,
      inset: (x: 4.5pt, y: 3pt),
      stroke: 0.5pt + luma(200),
      fill: (_, y) => if y == 0 { rgb("#003b71").lighten(88%) } else if calc.odd(y) { luma(248) },
      [*Theme*], [*Non-Trivial Discovery*], [*Evidence*], [*DP & Modelling Decision*],
      [*Quality* (a, b)], [Missing `T`/`OTL`/`playoff` are structural; DET 1998 co-coaches; `GF − ∑G = SoW` (100% post-2005)], [6-dim audit & cross-table check (`03` Sec. 2)], [Fill `T`/`OTL` with 0; dedup opening coach; note DET 1998 & SoW],
      [*Era Shift* (a, b)], [PC1 (57%) = scoring era vs. PC2 (21%) = quality; `pts_pct` mean rose `0.50 → 0.56`], [Kruskal $p < 10^(-3)$; PCA biplot (`03` Sec. 3.1, 4.1)], [Normalise within season; restrict Task (a) to `1990+`],
      [*Collinearity & Luck* (a)], [`VIF` $= infinity / 36.2 → <= 2.19$; `PP%`/`PK%` partial $rho approx 0$; lucky teams regress], [VIF, partial Spearman ($p = 0.0024$), clustermap, KDE], [Prune collinear ratios, add `rolling3_pts_pct`, use `Ridge(500)`],
      [*Archetypes* (a, b)], [Two playoff paths (Offence 96%, Defence 74%) vs. Strugglers (24% PO, 34% firing)], [Within-season K-Means ($k = 3$), Kruskal $p = 8.5 times 10^(-85)$], [Continuous regression (`pts_pct`); retain defensive features],
      [*Honeymoon* (b)], [Coach context dominates standings; returning vs. new coaches split `31%` vs. `14%` on bottom teams], [7-var Logistic Reg (`LR` $p = 1.8 times 10^(-5)$), int. $p = 0.012$], [Engineer `is_new_coach`, career win %, Jack Adams, prior change],
      [*PIM Drift* (c)], [Weight drives LW (`+0.49`) >> C (`+0.18`); `Pts/GP` negative on wings/D, positive on C; rate fell `1.04 → 0.66`], [Kruskal $H = 1959$, 4D violin, 5D skater map (`05`)], [Separate goalies, keep `1995+` + `year`, non-linear GBM & *MAE*],
    )
  ],
  caption: [Summary of non-trivial Data Understanding discoveries mapped to Data Preparation and Modelling decisions.],
)

== Annex E — Task (a): 2010 Playoff Projections & Feature Importance <annex_e>
#grid(
  columns: (1.05fr, 1.1fr),
  gutter: 1.0em,
  align: (center + horizon, center + horizon),
  [
    #figure(
      block[
        #set text(size: 0.66em)
        #set par(leading: 0.42em)
        #table(
          columns: (0.45fr, 0.9fr, 0.7fr, 0.9fr, 0.7fr),
          align: center + horizon,
          inset: (x: 4pt, y: 3pt),
          stroke: 0.5pt + luma(200),
          fill: (_, y) => if y == 0 { rgb("#003b71").lighten(88%) } else if y <= 3 { rgb("#ebf4ff") } else if calc.odd(y) { luma(248) },
          [*Seed*], [*East*], [*Pts%*], [*West*], [*Pts%*],
          [1], [*WAS* (SE)], [0.635], [*SJS* (PC)], [0.606],
          [2], [*PIT* (AT)], [0.584], [*DET* (CE)], [0.598],
          [3], [*BUF* (NE)], [0.579], [*VAN* (NW)], [0.585],
          [4], [NJD (AT)], [0.564], [CHI (CE)], [0.584],
          [5], [BOS (NE)], [0.552], [PHO (PC)], [0.565],
          [6], [MTL (NE)], [0.551], [CAL (NW)], [0.557],
          [7], [PHI (AT)], [0.538], [LAK (PC)], [0.549],
          [8], [OTT (NE)], [0.535], [AND (PC)], [0.547],
        )
      ],
      caption: [Predicted 2010 NHL playoff qualifiers by conference (seeds 1–3 highlighted: division winners).],
    )
  ],
  [
    #figure(
      image("../figures/06_qualification_modeling/feature_importance.png", width: 100%),
      caption: [Permutation importance on validation seasons (2006–2008) for Task (a) `Ridge(alpha=500)`.],
    )
  ],
)
