This dataset consists of Eurovision Song Contest data covering the 2004-2025 period.

### Raw Data

#### 1. raw_esc_votes.csv

A CSV file containing the votes that competing countries gave to each other in specific years.

```
Data source: eurovisionworld.com
Collection method: Web scraping
Coverage years: 2004-2025
```

|variable_name|description|data_type|allowed_values|
|--------|----------|----|------|
|Year|Year in which the vote was given|int|2004-2025|
|From_Country|Country giving the vote|string|country name|
|To_Country|Country receiving the vote|string|country name|
|Vote_Type|Type of vote|string|Combined,Jury,Televote|
|Points|How many points the giving country gave to the receiving country|int|{1...,12}|

**Notes:**
1. The voting system changed in 2016. Before 2016, jury and televote were reported as a combined total. After 2016, jury and televote were scored separately and may appear as separate rows in the dataset.

2. Eurovision was cancelled in 2020 because of the Covid-19 pandemic, so the dataset contains no data for that year.

3. By design, the data is sparse. It does not include country pairs that gave no points to each other.

#### 2. raw_esc_details.csv

A data file containing information about the songs that competed in Eurovision between 2004 and 2025.

```
Data source: eurovisionworld.com, trends.google.com
Collection method: Web scraping, pytrends
Coverage years: 2004-2025*
```

|variable_name|description|data_type|allowed_values|
|--------|----------|----|------|
|Year|Year in which the song competed|int|[2004-2025]|
|Rank|Final placement of the country that year*|int|[0, 43]|
|Country|Country name|string|country name|
|Total_Points|Total points received that year|int|[0, 758]|
|Televote_Points|Points received from televote that year|int|[0, 439], missing before 2016|
|Jury_Points|Points received from jury that year|int|[0, 382], missing before 2016|
|Running_Order|The position in which the song performed in the *grand final* that year|int|[-1, 43]|
|YouTube_Trend_April|Trend score obtained from Google Trends in **April** before the contest|float|[0,+)|

**Notes:**
1. Countries eliminated in the semi-final were placed below the final ranking according to their semi-final points. The highest-scoring non-qualifier was placed directly below the lowest-scoring finalist.
2. The voting system changed in 2016. Therefore, before 2016 the `Televote_Points` and `Jury_Points` columns are left empty because the votes were reported as combined.
3. Since Google Trends data starts after 2008, values before 2008 are missing in `YouTube_Trend_April`.
4. Google Trends queries were built in the format `"Artist - Song Title"`.
5. Google Trends scores represent normalized relative interest levels by query and time range. Comparisons across different queries should therefore be interpreted carefully.

### Derived Data

#### 3. derived_esc_song_features.csv

The second derived dataset prepared at the country-year level for point and ranking prediction.

```
Data source: raw_esc_details.csv, raw_esc_votes.csv
Collection method: data merging, feature engineering
Coverage years: 2004-2025
```

|variable_name|description|data_type|allowed_values|
|--------|----------|----|------|
|Year|Year in which the song competed|int|[2004-2025]|
|Country|Country name|string|country name|
|Rank|Country's placement that year; 1 is the best rank|int|[1,43]|
|Total_Points|Total points received by the country that year|int|[0,+)|
|Stable_High_Point_Givers_Previous_6_Contests|Number of stable supporter countries that gave 8, 10, or 12 points in at least 4 of the country's last 6 contests and were able to vote in the target year|int|[0,+)|
|Stable_High_Point_Givers_Previous_6_Contests_ExpWeighted|Block-vote score obtained by applying exponential time weighting to stable supporters' high-point history over the last 6 contests|float|[0,+)|
|Participation_Count_Previous_5_Years|Number of participations in the previous 5 calendar years|int|[0,5]|
|Top10_Rate_Previous_5_Years|Top-10 rate in the previous 5 calendar years|float|[0,1]|
|Worst_Recent_Finish_Previous_5_Years|Worst finish in the previous 5 calendar years; 50 if no history exists|int|[1,50]|
|Median_Rank_Previous_5_Years|Median rank in the previous 5 calendar years; 50 if no history exists|float|[1,50]|
|Median_Rank_Previous_10_Years|Median rank in the previous 10 calendar years; 50 if no history exists|float|[1,50]|
|Final_Rate_Previous_5_Years|Final qualification rate in the previous 5 calendar years|float|[0,1]|
|Final_Rate_Previous_10_Years|Final qualification rate in the previous 10 calendar years|float|[0,1]|
|Running_Order_Bucket|Bucketed version of the final running order; non-finalists are stored as `none`|string|early,middle,late,none|
|Is_Automatic_Finalist|Whether the country was an automatic finalist as host or Big Four/Big Five member that year|int|0,1|
|YouTube_Trend_April|Google Trends score for April of the contest year|float|[0,+)|

**Notes:**
1. `Rank` and `Total_Points` are included as target variables and should not be used as model features.
2. Top-10 rates are calculated only from records before the target year; the same year and future years are not used.
3. Missing Google Trends values before 2008 are coded as `0.0` to keep the derived dataset consistent.
4. Bayesian shrinkage is applied to top-10 and final rates in order to reduce small-sample effects; the rates are smoothed toward the global historical average.
5. `Running_Order_Bucket = none` represents cases where the country had no grand final running order, meaning it did not appear in the final.

#### 4. ranking_ml_dataset.csv

The modeling dataset prepared at the country-year level for ranking ML models.

```
Data source: derived_esc_song_features.csv
Collection method: target/feature split, year-based ranking label generation
Coverage years: 2004-2025
```

|variable_name|description|data_type|allowed_values|
|--------|----------|----|------|
|Group_Year|Query/group identifier for the ranking problem; countries in the same year are ranked together|int|[2004-2025]|
|Country|Item identifier to be ranked|string|country name|
|Relevance_Label|Rank-derived label for ranking algorithms, where a higher value is better|int|[1,+)|
|Rank_Target|Original ranking target; 1 is the best rank|int|[1,43]|
|Total_Points_Target|Original total-points target|int|[0,+)|
|Feature_Stable_High_Point_Givers_Previous_6_Contests|Feature: number of stable supporter countries that gave high points at least 4 times across the country's last 6 contests and could vote in the target year; past years are linearly weighted|int|[0,+)|
|Feature_Stable_High_Point_Givers_Previous_6_Contests_ExpWeighted|Feature: exponentially weighted version of the same stable supporter signal; after 2016, a high score in either jury or televote is sufficient|float|[0,+)|
|Feature_Participation_Count_Previous_5_Years|Feature: participation count in the previous 5 calendar years|int|[0,5]|
|Feature_Top10_Rate_Previous_5_Years|Feature: top-10 rate in the previous 5 calendar years|float|[0,1]|
|Feature_Worst_Recent_Finish_Previous_5_Years|Feature: worst finish in the previous 5 calendar years; 50 if no history exists|int|[1,50]|
|Feature_Median_Rank_Previous_5_Years|Feature: median rank in the previous 5 calendar years; 50 if no history exists|float|[1,50]|
|Feature_Median_Rank_Previous_10_Years|Feature: median rank in the previous 10 calendar years; 50 if no history exists|float|[1,50]|
|Feature_Final_Rate_Previous_5_Years|Feature: final qualification rate in the previous 5 calendar years|float|[0,1]|
|Feature_Final_Rate_Previous_10_Years|Feature: final qualification rate in the previous 10 calendar years|float|[0,1]|
|Feature_Is_Automatic_Finalist|Feature: host or Big Four/Big Five automatic finalist flag|int|0,1|
|Feature_YouTube_Trend_April|Feature: April Google Trends score|float|[0,+)|
|Feature_Running_Order_Bucket_Early|Feature: flag for being in the early running-order bucket|int|0,1|
|Feature_Running_Order_Bucket_Middle|Feature: flag for being in the middle running-order bucket|int|0,1|
|Feature_Running_Order_Bucket_Late|Feature: flag for being in the late running-order bucket|int|0,1|

**Notes:**
1. Feature columns are separated by the `Feature_` prefix; target columns are `Relevance_Label`, `Rank_Target`, and `Total_Points_Target`.
2. `Relevance_Label` is calculated so that the worst rank in a year maps to 1 and the winner gets the highest value.
3. These block-vote features use only contests before the target year; votes from the same year do not enter the feature calculation.
4. There is no genre column in the ML dataset.
5. Running order is represented with `early/middle/late` bucket columns rather than a single continuous column.
6. Rows where `Feature_Running_Order_Bucket_Early`, `Feature_Running_Order_Bucket_Middle`, and `Feature_Running_Order_Bucket_Late` are all `0` correspond to the `Running_Order_Bucket = none` case.
