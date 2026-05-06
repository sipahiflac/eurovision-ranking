# Model Card

## 1. Model Details

- **Model name:** Eurovision Ranking Model
- **Model type:** Learning-to-rank
- **Default algorithm:** `XGBRanker`
- **Objective function:** `rank:ndcg`
- **Code location:** `scripts/train_ranking_ml.py`
- **Data generation pipeline:** `scripts/build_derived_song_features.py` -> `scripts/build_ranking_ml_dataset.py`
- **Developer:** Project owner
- **Version note:** This card was prepared for the current pipeline in the `github` folder.

This model is not designed to predict a country's absolute point total. It is designed to learn the relative ranking among countries competing in the same year.

## 2. Intended Use

The main intended use of the model is to predict Eurovision final rankings on a contest-year basis. It is especially suitable for identifying countries with a high probability of finishing in the top 10 and for observing where countries are positioned relative to one another.

This model is most suitable for the following use cases:

- experimental ranking prediction
- comparing the effect of feature engineering choices
- observing the relative contribution of block voting, past performance, and trend data

Unsuitable use cases:

- exact point prediction
- betting, financial decisions, or high-risk automation
- early real-time predictions before finalists and running order are known

## 3. Factors

The main factors that most affect model behavior are:

- historical performance
- running order bucket information
- automatic finalist status
- Google Trends-based early popularity
- block voting relationships

Because of the structure of the data, the following external factors remain outside the model:

- live performance quality
- staging and camera direction
- current political atmosphere
- betting odds
- professional commentary and rehearsal effects

## 4. Metrics

This project does not rely on a single metric.

- **`NDCG@10`**: measures how well the model places the top ranks.
- **`Precision@10`**: shows how many of the predicted top 10 countries are actually in the real top 10.
- **`MAE`**: shows the average absolute difference between predicted rank and actual rank.

`NDCG@10` is more aligned with the training objective. `Precision@10` is also reported because it is easier to interpret.

## 5. Training Data

The model is built from two main raw data sources:

- `data/raw/raw_esc_details.csv`
- `data/raw/raw_esc_votes.csv`

From these raw files, `derived_esc_song_features.csv` is generated first at the country-year level, followed by `ranking_ml_dataset.csv`, which is the model input table.

Coverage years:

- raw data: `2004-2025`
- modeling dataset: `2004-2025`

Main features used by the model:

- count of stable high-point giver countries
- exponentially weighted block voting score
- participation count in the previous 5 years
- top-10 rate in the previous 5 years
- worst finish in the previous 5 years
- median rank in the previous 5 and 10 years
- final qualification rate in the previous 5 and 10 years
- automatic finalist flag
- April trend score
- running order buckets

## 6. Evaluation Data

Instead of a fixed held-out test set, walk-forward validation is used.

In this setup, for each target year the model is trained only on earlier years. For example, when producing the 2016 prediction, the training data covers 2004-2015. Information from the same target year is not included in training.

The current script's average report is produced over the `2016-2025` range, excluding the cancelled 2020 contest.

## 7. Quantitative Analyses

According to the current `github/scripts/train_ranking_ml.py` pipeline, the average results are:

- **Mean NDCG@10:** `0.8882`
- **Mean Precision@10:** `0.6778`
- **Mean MAE:** `5.2199`

These results are generated from `data/derived/ranking_ml_walk_forward_metrics.csv`.

In additional comparisons, the full model performed better than single-feature baselines. In particular, models using only Google Trends or only running order remained behind the full feature set. This suggests that model strength does not come from a single variable, but from the joint use of several signals.

## 8. Ethical Considerations

This model is not a system that measures pure musical quality. Eurovision itself is not a contest that can be explained by music alone. Geographic proximity, diaspora effects, voting blocs, and the structural rules of the contest all directly affect the outcome.

For that reason, some of the relationships learned by the model may reflect cultural proximity or historical voting habits. That is not necessarily an error; it is part of the nature of the problem. Still, such relationships should not be interpreted as normative truths.

## 9. Caveats and Recommendations

- The model is more meaningful when finalists and running order are known.
- The running order feature is practically strong, but it also carries finalist information indirectly.
- Because the point system changed after 2016, total points are not fully comparable across years.
- The dataset is small; each year contains a limited number of countries.
- Results should be interpreted for experimental purposes.

The most appropriate way to use this model is not as a final decision-maker, but as an experimental analysis model that summarizes ranking signals.
