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

#show heading.where(level: 1): it => if repr(it.body).contains("Task") or repr(it.body).contains("Annexes") { it }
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
      - *Time-aware testing (no leakage):* Because we forecast future seasons, we never shuffle years randomly. We tune models on a fixed split (`1990–2005` train, `2006–2008` val, untouched `2009` test) and verify stability with *8-season walk-forward rolling validation (`2000–2008`, excluding the 2004 lockout)* — for each season $t$, a fresh model is trained *from scratch* using only earlier years ($< t$).
      - *Models compared:* We tuned 8 model families — Ridge, Lasso, BayesianRidge, k-NN, SVR, Random Forest, ExtraTrees and Gradient Boosting (plus plain linear regression).
      - *Controlling overfitting:* With only ~400 training rows and correlated team stats, unregularised regression (`0.339` val) and complex models overfit badly (e.g., k-NN scored `0.999` on train vs. `0.492` on val). *Strong regularisation (`Ridge`)* kept the train–validation gap small (`0.128`) and was the only model to beat the baseline reliably.
    ]
  ],
  [
    #figure(
      image("../figures/06_qualification_modeling/model_comparison_rolling.png", width: 100%),
      caption: [Average Spearman correlation across 8 rolling seasons (2000–2008) for each tuned model vs. baseline.],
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
  - *Consistent gain over 8 seasons (`2000–2008`):* `Ridge(alpha=500)` improves Spearman from `0.530` to *`0.585`* ($p = 0.020$), lowers average rank error from `3.21` to *`2.97`* spots, and reaches *`70.0%`* playoff accuracy.
  - *Held-out `2009` test:* Beats the baseline across every metric — Spearman *`0.529` vs. `0.503`*, rank error *`3.33` vs. `3.47`*, and playoff accuracy *`60.0%` vs. `56.7%`*.
  - *2010 projection (#link(<annex_e>)[_Annex E_]):* Predicts *WAS, PIT, BUF* as top East seeds and *SJS, DET, VAN* in the West, with Philadelphia (`PHI`) qualifying 7th in the East.
]

= Coach Change Prediction (Task b)

== Problem Definition
#grid(
  columns: (1.45fr, 1fr),
  gutter: 1.2em,
  align: (top, center + horizon),
  [
    #block[
      #set text(size: 0.88em)
      #set par(leading: 0.5em)
      - *What we want to predict:* Before the season begins, flag which teams are most likely to replace their head coach *during* the regular season (`max(stint) > 1`).
      - *Imbalanced problem:* Only about *19.5%* of team-seasons involve a mid-season firing (~5–6 teams per year), so accuracy is misleading (always predicting "no change" already scores 81%).
      - *Asymmetric cost:* Missing an upcoming firing hurts a front office more than preparing for a false alarm, so we prioritise *F2* (weighs recall higher than precision) and *PR-AUC* (overall ranking quality).
      - *Why this baseline:* Flag the *bottom 3 teams per conference* from last season (6 teams/year). It reflects the natural assumption that the worst teams fire their coach, while keeping a realistic shortlist — unlike "flag everyone", which scores high F2 (`0.52`) but is useless in practice.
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
      #align(center)[*Task (b) at a Glance*]
      #v(0.4em)
      *Problem type:* Imbalanced binary classification \
      *Target:* `max(stint) > 1` (~19.5% positive) \
      *Main metrics:* *F2* & *PR-AUC* \
      *Decision rule:* Flag the *top 6* highest-risk teams \
      *Data scope:* NHL `1979–2009` (753 rows, 147 changes)
    ]
  ],
)

== Data Preparation
#grid(
  columns: (1.35fr, 1fr),
  gutter: 1.1em,
  align: (top, center + horizon),
  [
    #block[
      #set text(size: 0.86em)
      #set par(leading: 0.5em)
      - *Why use `1979–2009` (753 rows, 147 changes):* Unlike standings, the reasons to fire a coach did not shift across eras (chi-square $p = 0.69$). Starting in 1979 nearly doubles positive examples compared to `1995+` (76 changes), and rolling tests confirmed identical performance (`PR-AUC 0.398 vs. 0.394`).
      - *17 pre-season features* combining team results with *coach context* (guided by EDA): opening coach's career win %, tenure, whether he is newly hired or a rookie, past Jack Adams award, and whether the team changed coach last year.
      - *Cleaning & ablations (`04_data_preparation`):* Relocations linked by `franchID`; Detroit's 1998 co-coaches deduplicated; median imputation and keeping all features matched or beat iterative imputation and 9 feature-selection variants.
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
      #set text(size: 0.8em)
      #set par(leading: 0.5em)
      #align(center)[*Handling Class Imbalance & Leakage*]
      #v(0.4em)
      • *Class weighting:* `class_weight="balanced"` during training so rare firings are not ignored. \
      • *Fair shortlist:* Instead of tuning a fragile probability cutoff, both model and baseline flag the *top 6* teams per season. \
      • *Zero leakage:* Only prior seasons ($<= t-1$) and the opening-day coach (`stint = 1`) are used; scaling and imputation are fit inside each training fold.
    ]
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
      - *Time-aware evaluation (no leakage):* We tune on a fixed temporal split (`1979–2005` train, `2006–2008` val, untouched `2009` test). Because 1–3 seasons have very few firings, we also run *19-season walk-forward rolling validation (`1990–2009`, 91 changes)* — for each year $t$, a fresh model is trained *from scratch* using only earlier seasons ($< t$).
      - *Models compared:* Logistic Regression, Decision Tree, k-NN and Random Forest — tuned on validation PR-AUC (`LogReg C = 0.01`, shallow trees `max_depth = 3, min_samples_leaf = 20`).
      - *Overfitting analysis:* As shown on the right, deeper trees memorise the training seasons while validation PR-AUC falls. With only ~128 positive cases, heavily regularised *Logistic Regression (`C = 0.01`)* generalises best and stays fully interpretable.
    ]
  ],
  [
    #figure(
      image("../figures/02_coach_change_modeling/coach_overfitting_tree_depth.png", width: 100%),
      caption: [Train vs. validation PR-AUC by decision tree depth — deeper trees quickly overfit the small positive class.],
    )
  ],
)

== Results
#grid(
  columns: (1.1fr, 1fr),
  gutter: 1.0em,
  align: center + horizon,
  [
    #figure(
      image("../figures/02_coach_change_modeling/coach_hits_per_season.png", width: 96%),
      caption: [Season-by-season coach changes caught (top-6 shortlist): Logistic Regression vs. baseline (1990–2009).],
    )
  ],
  [
    #figure(
      image("../figures/02_coach_change_modeling/coach_coefficients.png", width: 96%),
      caption: [White-box `LogisticRegression(C=0.01)` coefficients — matching our EDA honeymoon and reputation findings.],
    )
  ],
)
#v(0.15em)
#block[
  #set text(size: 0.83em)
  #set par(leading: 0.46em)
  - *19-season rolling CV (`1990–2009`):* Catches *`32/91`* changes vs. `26/91` for the baseline, raises *F2* from `0.270` to *`0.323`*, and lifts *PR-AUC* from `0.294` to *`0.408`* — winning *16 of 19 seasons* (Wilcoxon $p = 0.005$).
  - *Honest look at `2009` (outlier):* Only 3 teams fired their coach (`PHI`, `STL`, `CBS`) and all 3 were playoff teams the year before; neither model nor baseline hit them in the top 6 (`PR-AUC 0.148 vs. 0.097`), highlighting why multi-season testing is essential.
  - *2010 top-6 highest-risk teams:* *NYI (63%), TOR (61%), AND (59%), NAS (58%), FLO (57%) and CAR (57%)*.
]

= PIM Prediction (Task c)

== Problem Definition
#grid(
  columns: (1.45fr, 1fr),
  gutter: 1.2em,
  align: (top, center + horizon),
  [
    #block[
      #set text(size: 0.88em)
      #set par(leading: 0.5em)
      - *What we want to predict:* Before Game 1, estimate each player's total regular-season *penalty minutes (PIM)* across all stints — including rookies and goalies. For 2010, our demo highlights all *28 players* starting with the *Philadelphia Flyers (`PHI`)*.
      - *Why MAE is the main metric:* PIM is heavily right-skewed (most skaters have 20–50 minutes while a few enforcers exceed 200–370). *MAE* measures average error in minutes without letting a handful of extreme enforcers dominate the score.
      - *Why this baseline:* Predict that each player *repeats last season's PIM* (and rookies receive the training median). Because individual discipline is strongly persistent from year to year, repeating last season (`MAE 20.01` in 2009) is much stronger than a simple league median (`24.85`) and sets a realistic bar to beat.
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
      #align(center)[*Task (c) at a Glance*]
      #v(0.4em)
      *Problem type:* Skewed regression \
      *Target:* Regular-season total `PIM` \
      *Main metric:* *MAE* (minutes) \
      *Other metrics:* RMSE, Spearman $rho$ \
      *Data scope:* NHL `1995–2009` (13,092 player-seasons)
    ]
  ],
)

== Data Preparation
#grid(
  columns: (1.35fr, 1fr),
  gutter: 1.1em,
  align: (top, center + horizon),
  [
    #block[
      #set text(size: 0.86em)
      #set par(leading: 0.5em)
      - *Player-season table:* Traded players appear in multiple stints in `Scoring`, so we sum stats per `(player, season)` while keeping their opening-day team and cleaned primary position (`L, R, D, C, G`).
      - *Separating goalies from skaters:* Goalies rarely take penalties (median `2` min, 1,198 goalie-seasons). Using a simple dedicated goalie rule (`MAE 2.36` in 2009) keeps the skater model focused without adding noise.
      - *Pre-season features (skaters):* Prior 2 seasons' PIM, games played, `PIM/GP`, scoring rate and `+/−`; career games and `PIM/GP`; physical profile (`age`, `weight`, `height`, `position`); team's prior penalty rate; `year` (to capture the downward league trend); plus rookie and missed-season flags.
      - *Post-processing:* Predictions are clipped at `>= 0` so no player ever gets negative penalty minutes.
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
      #set text(size: 0.8em)
      #set par(leading: 0.5em)
      #align(center)[*Handling Rookies & Era Drift*]
      #v(0.4em)
      • *Rookies (~15% of each roster):* Have no NHL history — their missing lag stats are structural, not errors. The model predicts them from position, age, weight and height. \
      • *Modern scope (`1995+`):* Older high-penalty eras overestimate modern PIM; `1995+` matches recent play and achieves the best 2009 test MAE (`15.09`). \
      • *Zero leakage:* Features use only seasons $<= t-1$ plus the opening-day roster.
    ]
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
      - *Time-aware evaluation (no leakage):* Tune on a fixed split (`1995–2005` train: 8,411 skaters; `2006–2008` val: 2,603; untouched `2009` test: 880) and verify consistency with *10-season walk-forward rolling validation (`1999–2009`)* — retraining a fresh model from scratch on seasons $< t$ for each year $t$.
      - *Models & target transforms:* Compared 5 families — Ridge, k-NN, Decision Tree, Random Forest and Histogram Gradient Boosting — on both raw `PIM` and `log(1 + PIM)`.
      - *Key modelling win & overfitting control:* Training *HistGradientBoosting* directly with *absolute-error (`MAE`) loss* aligned training with our evaluation metric and dropped validation MAE from `17.50` to `16.80`. As shown on the right, limiting leaf complexity (`max_leaf_nodes = 15`) and iterations prevents memorising training seasons.
    ]
  ],
  [
    #figure(
      image("../figures/05_pim_modeling/pim_overfitting_iterations.png", width: 100%),
      caption: [Train vs. validation MAE across boosting iterations — too many trees overfit while validation error flattens.],
    )
  ],
)

== Results
#grid(
  columns: (1.15fr, 1fr),
  gutter: 1.0em,
  align: center + horizon,
  [
    #figure(
      image("../figures/05_pim_modeling/pim_rolling_mae.png", width: 96%),
      caption: [Season-by-season skater MAE (1999–2009): Gradient Boosting beats the baseline in all 10 seasons.],
    )
  ],
  [
    #figure(
      image("../figures/05_pim_modeling/pim_permutation_importance.png", width: 92%),
      caption: [Top permutation importances — prior PIM, career penalty rate, games played, age, scoring rate and weight.],
    )
  ],
)
#v(0.15em)
#block[
  #set text(size: 0.83em)
  #set par(leading: 0.46em)
  - *10-season rolling CV (`1999–2009`):* Beats the baseline in *10 of 10 seasons* — mean skater MAE *`17.82` vs. `21.95`* ($p = 0.0020$; closer on 60% of 8,765 skater-seasons, $p = 3.9 times 10^(-132)$).
  - *Held-out `2009` test:* Cuts skater MAE by *25%* (*`15.09` vs. `20.01`*, Spearman `0.744 vs. 0.573`) and whole-roster MAE from `18.48` to *`13.99`* (biggest gains on rookies `24.6 → 9.1` and heavy enforcers `43.1 → 33.1`).
  - *2010 Philadelphia Flyers (`PHI`, #link(<annex_f>)[_Annex F_]):* 28 players (5 rookies, 3 goalies), led by *Daniel Carcillo (178)*, *Scott Hartnell (125)* and *Jody Shelley (93)* (`1,093` total team PIM).
]

= Conclusions, Limitations & Future Work

== Conclusions
#figure(
  block[
    #set text(size: 0.72em)
    #set par(leading: 0.44em)
    #table(
      columns: (1.05fr, 1.2fr, 1.45fr, 1.0fr),
      align: left + horizon,
      inset: (x: 5pt, y: 4pt),
      stroke: 0.5pt + luma(200),
      fill: (_, y) => if y == 0 { rgb("#003b71").lighten(88%) } else if calc.odd(y) { luma(248) },
      [*Task*], [*Deployed Model*], [*Rolling CV vs. Baseline*], [*2009 Held-Out*],
      [*(a) Standings*], [`Ridge(alpha=500)` + NHL div. seeding], [Spearman *0.585 vs. 0.530* ($p = 0.020$); MAE 2.97 vs. 3.21; 70% PO], [Spearman *0.529 vs. 0.503*; 60% PO],
      [*(b) Coach Change*], [`LogisticRegression(C=0.01, balanced)` (top-6)], [PR-AUC *0.408 vs. 0.294* (16/19 seasons, $p = 0.005$); F2 0.323 vs. 0.270], [PR-AUC *0.148 vs. 0.097* (3-firing outlier)],
      [*(c) Player PIM*], [`HistGradientBoosting(MAE)` + goalie rule], [Skater MAE *17.82 vs. 21.95* (10/10 seasons, $p = 0.002$)], [Skater MAE *15.09 vs. 20.01* (−25%); roster 13.99],
    )
  ],
  caption: [Cross-task performance summary across walk-forward rolling validation and the untouched 2009 test season.],
)
#v(0.2em)
#block[
  #set text(size: 0.85em)
  #set par(leading: 0.5em)
  - *All three tasks significantly beat their domain baselines* while strictly respecting the day-before-Game-1 zero-leakage constraint.
  - *Domain understanding drove the real gains:* Matching each model's complexity to the data — heavy linear regularisation on small team tables (Tasks a & b), non-linear MAE boosting + a separate goalie rule on larger skewed player tables (Task c) — mattered far more than throwing complex algorithms at raw features.
]

== Limitations
#block[
  #set text(size: 0.92em)
  #set par(leading: 0.56em)
  - *Unobservable in-season shocks:* Forecasting before Game 1 cannot anticipate mid-season injuries, unexpected trades, or sudden hot/cold streaks by a goaltender — all of which heavily influence final standings, games played (and therefore total PIM), and mid-season firings.
  - *Small sample size in Task (b):* With only ~5–6 coaching changes per season (147 positives across 30 years), complex models easily overfit — limiting us to simple regularised models — and single-season scores are noisy (e.g., in `2009`, all 3 fired coaches had reached the playoffs the year before).
  - *Imperfect target label in Task (b):* `Coaches.csv` records stint order but not *why* a coach changed, so defining the target as `max(stint) > 1` mixes actual firings with rare non-firing transitions such as resignations or temporary medical absences (e.g. Detroit's 1998 co-coaches while the head coach was away).
  - *Limited rookie history:* Roughly 15% of each opening roster consists of NHL rookies, whose predictions rely purely on physical profile and position without junior/minor-league statistics.
]

== Future Work
#block[
  #set text(size: 0.92em)
  #set par(leading: 0.56em)
  - *Have a better UI for the client:* Replace the current CLI (`uv run main.py`) with an interactive dashboard where a front office can inspect team projections, risk alerts, and custom roster scenarios ("what-if" trades or signings).
  - *Richer pre-season features:* Incorporate minor-league/junior stats for rookies, injury histories, salary-cap data, and advanced shot-quality metrics (e.g. Corsi/Fenwick, hockey specific metrics) to separate true team strength from shooting luck even further.
  - *Expanded coaching scope:* Extend Task (b) to also predict *between-season* coaching changes and calibrate raw firing probabilities with confidence intervals rather than only top-6 risk rankings.
  - *In-season updating:* Turn the static pre-season forecast into a live rolling predictor that updates playoff odds and coach-change risk week by week as real games are played.
]

== Generative AI Usage Declaration
#block[
  #set text(size: 0.9em)
  #set par(leading: 0.54em)
  - *Tools used:* Generative AI coding and writing assistants (Claude and Gemini) were used during development and slide preparation.
  - *How it assisted:*
    - Project management support (structuring issues and dividing workload).
    - Code refactoring, debugging and modularising the shared Python package (`hockey/`) and CLI flags.
    - Brainstorming and prototyping additional multivariate EDA statistical tests and visualisations.
    - Refining slide layout, Typst formatting, and wording clarity.
  - *Author ownership & verification:* All modelling decisions, feature definitions, temporal validation designs, and experimental interpretations were directed by the authors. Every generated script, notebook cell, statistical test, and reported number was executed and verified directly against the available dataset.
]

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

== Annex F — Task (c): 2010 Philadelphia Flyers (PHI) Predictions <annex_f>
#grid(
  columns: (1.25fr, 1fr),
  gutter: 1.0em,
  align: (center + horizon, center + horizon),
  [
    #figure(
      block[
        #set text(size: 0.58em)
        #set par(leading: 0.38em)
        #table(
          columns: (0.3fr, 1.3fr, 0.35fr, 0.45fr, 0.3fr, 1.3fr, 0.35fr, 0.45fr),
          align: (center, left, center, right, center, left, center, right),
          inset: (x: 3pt, y: 2.2pt),
          stroke: 0.4pt + luma(200),
          fill: (_, y) => if y == 0 { rgb("#003b71").lighten(88%) } else if calc.odd(y) { luma(248) },
          [*\#*], [*Player (1–14)*], [*Pos*], [*PIM*], [*\#*], [*Player (15–28)*], [*Pos*], [*PIM*],
          [1], [*Daniel Carcillo*], [L], [178], [15], [Oskars Bartulis], [D], [25],
          [2], [*Scott Hartnell*], [R], [125], [16], [Claude Giroux], [R], [25],
          [3], [*Jody Shelley*], [L], [93], [17], [Matt Carle], [D], [21],
          [4], [Matt Walker], [D], [70], [18], [Blair Betts], [C], [15],
          [5], [Chris Pronger], [D], [65], [19], [Nikolai Zherdev], [R], [12],
          [6], [Mike Richards], [C], [61], [20], [Andreas Nodl], [R], [8],
          [7], [Braydon Coburn], [D], [60], [21], [Ville Leino], [L], [7],
          [8], [Sean O'Donnell], [D], [53], [22], [Ben Holmstrom _(R)_], [C], [3],
          [9], [Jeff Carter], [C], [49], [23], [Erik Gustafsson _(R)_], [D], [3],
          [10], [Darroll Powe], [C], [46], [24], [Eric Wellwood _(R)_], [L], [3],
          [11], [Danny Briere], [C], [45], [25], [Zac Rinaldo _(R)_], [C], [2],
          [12], [Andrej Meszaros], [D], [43], [26], [Sergei Bobrovsky _(R)_], [G], [2],
          [13], [Kimmo Timonen], [D], [41], [27], [Brian Boucher], [G], [2],
          [14], [J. Van Riemsdyk], [L], [33], [28], [Michael Leighton], [G], [2],
        )
      ],
      caption: [All 28 players starting 2010 with Philadelphia (`PHI`, `--demo`): `1,093` predicted team PIM; _(R)_ = rookie.],
    )
  ],
  [
    #figure(
      image("../figures/05_pim_modeling/pim_ridge_coefficients.png", width: 100%),
      caption: [White-box Ridge coefficients for Task (c), confirming the same key drivers as Gradient Boosting.],
    )
  ],
)

== Annex G — Confusion Matrices: Tasks (a) & (b) <annex_g>
#grid(
  columns: (1fr, 1fr),
  gutter: 1.0em,
  align: center + horizon,
  [
    #figure(
      image("../figures/06_qualification_modeling/confusion_matrix_playoffs.png", width: 100%),
      caption: [Task (a) playoff qualification confusion matrices on 8 rolling seasons (2000–2008) and held-out 2009.],
    )
  ],
  [
    #figure(
      image("../figures/02_coach_change_modeling/confusion_matrix_coach_change.png", width: 100%),
      caption: [Task (b) coach-change confusion matrices across 19 rolling seasons (1990–2009): Logistic Regression vs. baseline.],
    )
  ],
)
