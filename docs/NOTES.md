# Notes about the project

This documents all the decision made in the project, so that by the end with all that stuff for presentation/evaluation.

There is no need for an interactive interface, we can use only the CLI. For the submission the most important thing is the slides.

## Business Understanding

The final objective is to predict in the NHL league, not the other leagues. However, the other league's data can be useful for training/testing. The only problem is that the older leagues may have different formats and it bias (?) our model.

For assignment `a`, the main focus is the _conference_ standings. The _league_ standing is just an a aggregation of the _conference_ results. The _division_ determine which teams goes to playoffs. There is no problem not worrying about Ties (pre 2005) and Shootouts (post 2005), because we rely on `pts_pct`.

## Data Understanding

Notebook 1 has tips on how to do that:

- Describe the data
- etc (I can't remeber the rest now :) )

We only have to do that to data we actually use, there is no point in describing all tables.

# Skeleton to help with CRISP-MD structure: 

## 1. Business Understanding

### 1.1 Determine business objectives

#### Background
In the NHL, each season has two phases. In the **regular season** (82 games per team) teams earn
points: 2 per win, 1 per tie or overtime/shootout loss. The top 8 teams of each conference then
play the **playoffs**. The league has 30 teams in 2 conferences (Eastern and Western), each with
3 divisions. Division winners take the top 3 seeds of their conference, but qualification
depends on points.

Teams sometimes replace their head coach **during** the season, usually after a bad start. This
happens to about 5 teams per season.

We have historical data (1909–2009) about teams, players, goalies, coaches, awards and playoffs.
All predictions are made **the day before the first game of a new season**, for that season.

#### Client
The **front office (general manager and management) of an NHL team**. Before the season starts,
the front office has to set goals for the season, decide on roster and budget investments, and
prepare for possible changes in the coaching staff, both in its own team and in the league.

#### Business objectives
- **BO1 – Season outlook:** know in advance the expected final standings of every team in the
  conference, and therefore which teams will reach the playoffs. This supports decisions on the
  roster and budget and helps set realistic goals for the season.
- **BO2 – Coaching changes:** know in advance which teams are likely to replace their head coach
  during the season. This lets the front office prepare a succession plan if its own team is
  at risk and anticipate which coaches and staff may become available in the market.
- **BO3 – Player discipline:** know in advance how many penalty minutes (PIM) each player on the
  roster will accumulate during the regular season. This helps plan the penalty kill and line
  deployment, and decide whether to keep or sign "enforcers".

#### Business success criteria
- **BO1:** the predicted standings are clearly better than the simple rule a manager would use
  without a model ("each team finishes where it finished last season"), and most playoff teams
  are identified correctly.
- **BO2:** most of the coaching changes that happen are flagged before the season, and the list
  of flagged teams is short enough to act on. **Missing a change that happens is worse than a
  false alarm.** A false alarm only costs some preparation; a missed change leaves the front
  office without a plan.
- **BO3:** the predicted PIM are clearly better than the simple rule "each player repeats last
  season's PIM", and the players with the most PIM are identified.


### 1.2 Assess situation

#### Requirements gathering with the client
The lecturer acted as the client. Questions sent by email and answers received (Oct 2026):

| # | Question | Answer |
|---|---|---|
| 1 | Is the ranking by division, conference or league? | Predict the final **conference** ranking (the league ranking follows from it); use divisions to determine playoff qualification |
| 2 | Is the target test season a new season? | Yes. Temporal split: as many seasons as possible for training, a few for validation, at most 1 for test |
| 3 | Do we know the rosters the day before the season? | Yes |
| 4 | What counts as a coaching change? | Changes **during** the season; changes between seasons are a bonus if possible |
| 5 | Who is the user of the predictions? | Defining a client helps, but it can be generic → we chose a team's front office (1.1) |
| 6 | What is the business motivation? | Left to the group → see 1.1 |
| 7 | Which error is worse in (b)? | Left to the group; the lecturer suggested that missing a change is worse than a false alarm |
| 8 | Are our metrics and baselines adequate? | Rank correlation is a good choice; the baseline for (b) is too broad and should be more restrictive |

#### Inventory of resources
- **Data:** 22 CSV tables (1909–2009), several leagues (NHL, WHA, NHA, PCHA, WCHL). Main tables:
  `Teams`, `Coaches`, `Scoring`, `Goalies`, `Master`, `AwardsPlayers`, `AwardsCoaches`,
  `TeamsPost`, `SeriesPost`, `TeamsHalf`, `TeamSplits`.
- **Software:** Python (uv), pandas, numpy, matplotlib, seaborn, scikit-learn; Typst (slides);
  GitHub + GitHub Projects.
- **Knowledge:** course slides, labs and books (Moreira et al.; Aggarwal).
- **Time:** 8 weeks (12/10 – 04/12/2026).

#### Requirements
- (a) Predict the final regular season **conference ranking** of every team and derive playoff
  qualification (top 8 per conference); (b) predict the set of teams that will change head coach
  **during** the season; (c) predict the regular season **penalty minutes (PIM)** of every player
  on the opening roster, rookies and goalies included.
- Only information available the day before the first game of the season may be used.
- Temporal train / validation / test split; the target test season is a new season.
- Deliverable: a presentation that also serves as the report (15 min, ≤ 40 slides including
  annexes), plus code and data to reproduce the results, on Moodle by **06/12/2026 22:36**
  (internal deadline 04/12).
- Generative AI is allowed in the project, **with a mandatory usage declaration**.

#### Assumptions
- The day before the season, the **roster** and **opening-day coach** of every team are known;
  their statistics for the new season are not.
- The target season has the same structure as 2009–10 (30 teams, 2 conferences, 6 divisions,
  82 games, top 8 per conference qualify).
- Confirmed by the test season released by the lecturers (2010, `hockey_test_season/`): it only
  has the rosters (player, team, position), the opening coach of each team, the team structure
  and the profile of new players. There is no target for 2010, so it is used for the final
  predictions, not for evaluation.

#### Constraints
- **No data leakage:** features for season *t* only use seasons ≤ *t−1*, plus the roster and
  opening coach of season *t*.
- **Data scope (initial, to be confirmed in Data Understanding):**
  - (a) NHL seasons **from 1995**: 14 seasons, 403 team-seasons. The league structure (26–30 teams,
    EC/WC conferences, 82 games) is close to the target season, and the ranking depends on it.
  - (b) NHL seasons **from 1979**: 30 seasons, 753 team-seasons, 147 coaching changes. The
    reasons for firing a coach do not depend much on league structure, and using 1995+ would leave
    only 76 positive cases.
  - (c) NHL seasons **from 1995**, the same era as (a). The role of "enforcers" and the rules on
    penalties changed over time, so older seasons may bias the model (to be confirmed in notebook 05).
- Small dataset and imbalanced target in (b) (≈ 20% positives).

#### Risks and contingencies
| Risk | Contingency |
|---|---|
| League structure changed over time (expansions, conference names, shootouts from 2005) | Restrict the data scope (above); use per-game / percentage metrics |
| 2004–05 lockout (no season); 1994–95 had only 48 games | "Previous season" = previous **available** season; normalise per game |
| Relocated teams change `tmID` (QUE→COL, WIN→PHO, HAR→CAR, ANA→AND) | Follow teams over time with `franchID` |
| Overfitting (small data) | Simple / regularised models, temporal cross-validation, baselines |
| Few positive cases in (b) | Class weights, resampling on training data only, threshold tuning |
| Test season data late or in a different format | Pipeline parametrised by season; use 2009 as internal test |
| Task (c): no history for rookies (~15% of the 2010 roster) | Use their `Master` profile (position, age, height, weight); evaluate rookies separately |

#### Terminology
- **Regular season / playoffs:** the 82-game phase vs. the elimination phase.
- **Conference / division:** groups of 15 / 5 teams (since 2000).
- **Points (Pts):** 2 per win, 1 per tie or overtime/shootout loss.
- **Stint:** order of a coach within a team in a season; `stint > 1` = mid-season change.
- **Franchise (`franchID`) vs. team (`tmID`):** a franchise keeps its id when it relocates.
- **Coaching change:** a team has more than one head coach during the regular season.

### 1.3 Determine data mining goals

#### Data mining goals
- **DMG1 (from BO1) – regression + ranking.** For every team in the target season, predict its
  regular season **points percentage** (Pts / (2 × games)) using only information available the
  day before the season: previous seasons' team statistics, previous-season statistics of the
  players in the known roster, and the history of the opening-day coach. Rank the teams **within
  each conference** by the predicted value to get the predicted conference ranking. The top 8 of
  each conference are the predicted playoff teams.
  *Why points instead of rank:* points carry more information (the distance between teams) and
  ranking them afterwards guarantees a valid ranking with no ties.
- **DMG2 (from BO2) – binary classification.** For every team in the target season, predict
  whether it will have more than one head coach during the regular season (target:
  `max(stint) > 1` in `Coaches`). The model outputs a probability; the predicted set is the teams
  above a threshold tuned on the validation seasons.
- **DMG3 (from BO3) – regression.** For every player on the opening roster of the target season,
  predict their total regular season **PIM** (sum over all stints), using only information
  available the day before the season: their NHL history up to the previous season (PIM, games
  played, PIM per game, points, +/−), their `Master` profile (position, age, height, weight) and
  their team in the new season. Rookies (~15% of the 2010 roster) only have the profile.

#### Data mining success criteria
- **DMG1:** main metric is the **Spearman rank correlation** between predicted and real conference
  rankings (averaged per conference and season). We also report the mean absolute error in
  positions and the playoff qualification accuracy.
  Baseline: "each team finishes where it finished last season" (seasons 1996–2009): Spearman 0.50,
  MAE 3.1 positions, playoff accuracy 68%.
- **DMG2:** main metric is **F2** of the positive class ("changes coach"), which weighs recall more
  than precision, because missing a change is worse than a false alarm (BO2). We also report
  recall, precision, F1 and PR-AUC. Accuracy is not used, because the classes are imbalanced (19%
  positives): always predicting "no change" would give 81% accuracy.
  Baseline: "the 3 worst teams of each conference last season change coach" (seasons 1980–2009):
  precision 0.25, recall 0.29, F1 0.27, F2 0.28. Random guessing: F1 0.20.
- **DMG3:** main metric is the **mean absolute error (MAE)** in penalty minutes: easy to explain
  and robust to the few players with very high PIM (the distribution is very skewed: median 27,
  max 372). We also report RMSE and the Spearman correlation (are players ordered correctly?).
  Baseline: "each player repeats last season's PIM" (rookies get the median): MAE 17.5 in 2009 on
  the players with a previous season; predicting the median for them gives MAE 25.1. The exact
  values for all players are computed in notebook 05.
- **Success** = beating the baseline on the validation and test seasons, with the difference
  checked by a statistical test (for DMG3: Wilcoxon test on the paired absolute errors per player).


### 1.4 Produce project plan

#### Project plan
Methodology: **CRISP-DM**. The phases are iterative: decisions taken in one phase are checked and, if needed, revised in later phases. Tasks, owners and deadlines are
tracked in the GitHub Project; decisions are logged in this file.

| Week | Dates | Phase | Main deliverables |
|---|---|---|---|
| W1–W2 | 12/10 – 23/10 | Business Understanding | Objectives, requirements (email Q&A), data mining goals and baselines|
| W2 | 19/10 – 23/10 | Data Understanding | Description of the selected tables, EDA, data quality report |
| W3 | 26/10 – 30/10 | Data Preparation | Integration of tables (SQLite), missing values, outliers |
| W4 | 02/11 – 06/11 | Data Preparation | Feature engineering (previous seasons, roster, coach history), temporal splits |
| W5 | 09/11 – 13/11 | Modeling | (a) conference ranking |
| W6 | 16/11 – 20/11 | Modeling | (b) coaching change |
| W7 | 23/11 – 27/11 | Evaluation | Task (c), model comparison, statistical tests, interpretation |
| W8 | 30/11 – 04/12 | Deployment | Final predictions, slides, reproducibility check, submission (Moodle deadline 06/12) |


#### Initial assessment of tools and techniques
- **Tools:** Python (pandas, numpy, scikit-learn, scipy, matplotlib, seaborn); Jupyter notebooks for
  analysis; GitHub and GitHub Projects for version control and project management.
- **Candidate algorithms** (course chapters 8–11):
  - (a) regression: linear regression, ridge/lasso, k-NN, regression/model trees, SVM,
    random forest, boosting.
  - (b) classification: logistic regression, k-NN, Naive Bayes, decision tree, SVM,
    random forest, AdaBoost.


## 2. Data Understanding

### 2.1 Collect initial data
### 2.2 Describe data
### 2.3 Explore data
### 2.4 Verify data quality


## 3. Data Preparation

### 3.1 Select data
### 3.2 Clean data
### 3.3 Construct data
### 3.4 Integrate data
### 3.5 Format data


## 4. Modeling

### 4.1 Select modeling techniques
### 4.2 Generate test design
### 4.3 Build models
#### (a) Ranking
#### (b) Coach change
#### (c) Penalty minutes
### 4.4 Assess models


## 5. Evaluation

### 5.1 Evaluate results
### 5.2 Review process
### 5.3 Determine next steps


## 6. Deployment

### 6.1 Final predictions
### 6.2 Final report (slides)
### 6.3 Review project


## Decision log
