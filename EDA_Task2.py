
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3
import squarify

df = pd.read_csv("C:/Users/GUGULOTH/OneDrive/Desktop/project/cleaned_MTA_Metro_North_Delays.csv")

df.columns = (
    df.columns
    .str.strip()
    .str.replace(" ", "_")
    .str.lower()
)
df["service_date"] = pd.to_datetime(
    df["service_date"],
    errors="coerce"
)

df["month"] = df["service_date"].dt.month_name()
df["year"] = df["service_date"].dt.year

print("Dataset Loaded Successfully")
print(df.head())
print(df.info())
print(df.describe(include="all"))

conn = sqlite3.connect("mta_delays.db")

df.to_sql(
    "delays",
    conn,
    if_exists="replace",
    index=False
)

queries = {

"Q1 Total Delay Minutes by Branch":
"""
SELECT branch,
SUM(minutes_late) AS total_delay
FROM delays
GROUP BY branch
ORDER BY total_delay DESC
""",

"Q2 Average Delay by Branch":
"""
SELECT branch,
AVG(minutes_late) AS avg_delay
FROM delays
GROUP BY branch
ORDER BY avg_delay DESC
""",

"Q3 Top 10 Delay Locations":
"""
SELECT location_name,
COUNT(*) AS delays
FROM delays
GROUP BY location_name
ORDER BY delays DESC
LIMIT 10
""",

"Q4 Most Common Delay Categories":
"""
SELECT delay_category,
COUNT(*) AS total
FROM delays
GROUP BY delay_category
ORDER BY total DESC
""",

"Q5 Peak vs Off Peak":
"""
SELECT period,
AVG(minutes_late) AS avg_delay
FROM delays
GROUP BY period
""",

"Q6 Top Delayed Trains":
"""
SELECT train,
COUNT(*) AS delays
FROM delays
GROUP BY train
ORDER BY delays DESC
LIMIT 10
""",

"Q7 Monthly Delay Trend":
"""
SELECT month,
SUM(minutes_late) AS total_delay
FROM delays
GROUP BY month
""",

"Q8 Most Delayed Arrival Stations":
"""
SELECT arrive_station,
COUNT(*) AS delays
FROM delays
GROUP BY arrive_station
ORDER BY delays DESC
LIMIT 10
""",

"Q9 Most Delayed Departure Stations":
"""
SELECT depart_station,
COUNT(*) AS delays
FROM delays
GROUP BY depart_station
ORDER BY delays DESC
LIMIT 10
""",

"Q10 Delay Category Causing Maximum Delay":
"""
SELECT delay_category,
SUM(minutes_late) AS total_delay
FROM delays
GROUP BY delay_category
ORDER BY total_delay DESC
"""
}

for title, query in queries.items():
    print("\n" + "="*50)
    print(title)
    print("="*50)
    print(pd.read_sql_query(query, conn))

plt.figure(figsize=(8,5))
df["minutes_late"].hist(bins=30)
plt.title("Distribution of Delay Minutes")
plt.xlabel("Minutes Late")
plt.ylabel("Frequency")
plt.savefig("1_histogram.png")
plt.show()

plt.figure(figsize=(8,5))
plt.boxplot(df["minutes_late"].dropna())
plt.title("Delay Minutes Boxplot")
plt.savefig("2_boxplot.png")
plt.show()

monthly_delay = (
    df.groupby("month")["minutes_late"]
    .sum()
)

plt.figure(figsize=(10,5))
monthly_delay.plot(
    kind="line",
    marker="o"
)
plt.title("Monthly Delay Trend")
plt.ylabel("Delay Minutes")
plt.savefig("3_line_chart.png")
plt.show()


plt.figure(figsize=(10,5))
monthly_delay.plot(kind="area")
plt.title("Monthly Delay Area Chart")
plt.savefig("4_area_chart.png")
plt.show()


branch_delay = (
    df.groupby("branch")["minutes_late"]
    .sum()
)

plt.figure(figsize=(10,5))
branch_delay.plot(kind="bar")
plt.title("Total Delay By Branch")
plt.savefig("5_branch_bar.png")
plt.show()

top_locations = (
    df["location_name"]
    .value_counts()
    .head(10)
)

plt.figure(figsize=(10,5))
top_locations.plot(kind="barh")
plt.title("Top Delay Locations")
plt.savefig("6_locations.png")
plt.show()

delay_cat = (
    df["delay_category"]
    .value_counts()
    .head(8)
)

plt.figure(figsize=(8,8))
delay_cat.plot(
    kind="pie",
    autopct="%1.1f%%"
)
plt.ylabel("")
plt.title("Delay Categories")
plt.savefig("7_pie_chart.png")
plt.show()

plt.figure(figsize=(10,5))
plt.scatter(
    range(len(df)),
    df["minutes_late"],
    alpha=0.5
)
plt.title("Delay Distribution")
plt.ylabel("Minutes Late")
plt.savefig("8_scatter.png")
plt.show()

heatmap_data = pd.crosstab(
    df["branch"],
    df["delay_category"]
)

plt.figure(figsize=(12,8))
sns.heatmap(
    heatmap_data,
    cmap="YlGnBu"
)
plt.title("Branch vs Delay Category")
plt.savefig("9_heatmap.png")
plt.show()

stacked = pd.crosstab(
    df["branch"],
    df["delay_category"]
)

stacked.plot(
    kind="bar",
    stacked=True,
    figsize=(12,6)
)

plt.title("Delay Categories by Branch")
plt.savefig("10_stacked_bar.png")
plt.show()

plt.figure(figsize=(12,6))

sns.violinplot(
    data=df,
    x="branch",
    y="minutes_late"
)

plt.xticks(rotation=45)
plt.title("Delay Distribution by Branch")
plt.savefig("11_violin_plot.png")
plt.show()

treemap_data = (
    df["delay_category"]
    .value_counts()
)

plt.figure(figsize=(12,6))

squarify.plot(
    sizes=treemap_data.values,
    label=treemap_data.index,
    alpha=0.8
)

plt.axis("off")
plt.title("Delay Category Treemap")
plt.savefig("12_treemap.png")
plt.show()

conn.close()

print("\nTASK 2 COMPLETED SUCCESSFULLY")