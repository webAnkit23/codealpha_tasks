# ============================================================
#  TASK 2: EXPLORATORY DATA ANALYSIS (EDA)
#  Works on the scraped data OR any CSV file
#  Covers: structure, trends, anomalies, stats, visualization
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import warnings
import os

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="muted")

# ────────────────────────────────────────────────────────────
# STEP 0: Load Data — scrape live OR use existing CSV
# ────────────────────────────────────────────────────────────
def load_data():
    # Try loading previously scraped file first
    if os.path.exists("all_books.csv"):
        df = pd.read_csv("all_books.csv")
        print("[LOADED] all_books.csv")
        return df

    # Otherwise scrape fresh data
    print("[INFO] Scraping fresh data from books.toscrape.com ...")
    import requests
    from bs4 import BeautifulSoup
    import time

    books = []
    url = "https://books.toscrape.com"
    for page in range(1, 6):
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        for article in soup.find_all("article", class_="product_pod"):
            books.append({
                "title"   : article.h3.a["title"],
                "price"   : article.find("p", class_="price_color").text.strip(),
                "rating"  : article.find("p", class_="star-rating")["class"][1],
                "available": article.find("p", class_="instock").text.strip()
            })
        nxt = soup.find("li", class_="next")
        if nxt:
            href = nxt.a["href"]
            url = "https://books.toscrape.com/catalogue/" + href if page == 1 \
                  else url.rsplit("/", 1)[0] + "/" + href
        time.sleep(1)

    df = pd.DataFrame(books)
    df.to_csv("all_books.csv", index=False)
    print(f"[SAVED] all_books.csv  ({len(df)} rows)")
    return df


# ────────────────────────────────────────────────────────────
# STEP 1: Ask Meaningful Questions
# ────────────────────────────────────────────────────────────
def ask_questions():
    print("\n" + "=" * 55)
    print("  STEP 1 — MEANINGFUL QUESTIONS ABOUT THE DATASET")
    print("=" * 55)
    questions = [
        "Q1. What is the price distribution of books?",
        "Q2. Which rating appears most frequently?",
        "Q3. Are higher-rated books more expensive?",
        "Q4. Are there any unusually priced books (outliers)?",
        "Q5. What percentage of books are in stock?",
        "Q6. Is there a correlation between price and rating?",
        "Q7. Which price range has the most books?",
    ]
    for q in questions:
        print(f"  {q}")


# ────────────────────────────────────────────────────────────
# STEP 2: Explore Data Structure
# ────────────────────────────────────────────────────────────
def explore_structure(df):
    print("\n" + "=" * 55)
    print("  STEP 2 — DATA STRUCTURE & TYPES")
    print("=" * 55)

    print(f"\n  Shape        : {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"\n  Columns      : {list(df.columns)}")
    print(f"\n  Data Types:\n{df.dtypes.to_string()}")
    print(f"\n  Missing Values:\n{df.isnull().sum().to_string()}")
    print(f"\n  Duplicate Rows: {df.duplicated().sum()}")
    print(f"\n  Sample (first 3 rows):\n{df.head(3).to_string(index=False)}")

    return df


# ────────────────────────────────────────────────────────────
# STEP 3: Clean & Prepare Data
# ────────────────────────────────────────────────────────────
def clean_data(df):
    print("\n" + "=" * 55)
    print("  STEP 3 — CLEANING & PREPARING DATA")
    print("=" * 55)

    # Convert price to float
    df["price_gbp"] = (
        df["price"]
        .str.replace("£", "", regex=False)
        .str.replace("Â", "", regex=False)
        .str.strip()
        .astype(float)
    )

    # Map rating words to numbers
    rating_map = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
    df["rating_num"] = df["rating"].map(rating_map)

    # Binary availability
    df["in_stock"] = df["available"].str.contains("In stock", case=False).astype(int)

    # Price bucket
    df["price_range"] = pd.cut(
        df["price_gbp"],
        bins=[0, 10, 20, 30, 40, 60],
        labels=["£0–10", "£10–20", "£20–30", "£30–40", "£40–60"]
    )

    print(f"  price_gbp   → float  ✅")
    print(f"  rating_num  → int    ✅")
    print(f"  in_stock    → 0/1    ✅")
    print(f"  price_range → bins   ✅")
    return df


# ────────────────────────────────────────────────────────────
# STEP 4: Identify Trends, Patterns & Anomalies
# ────────────────────────────────────────────────────────────
def analyze_trends(df):
    print("\n" + "=" * 55)
    print("  STEP 4 — TRENDS, PATTERNS & ANOMALIES")
    print("=" * 55)

    # Descriptive stats
    print("\n  [Price Statistics]")
    stats = df["price_gbp"].describe()
    for k, v in stats.items():
        print(f"    {k:<10}: £{v:.2f}")

    # Rating distribution
    print("\n  [Rating Distribution]")
    rc = df["rating"].value_counts()
    for r, c in rc.items():
        bar = "█" * (c // 2)
        print(f"    {r:<8}: {c:>3}  {bar}")

    # Avg price per rating
    print("\n  [Average Price per Rating]")
    avg = df.groupby("rating_num")["price_gbp"].mean().sort_index()
    for rating, price in avg.items():
        print(f"    {rating} stars → £{price:.2f}")

    # Outlier detection using IQR
    print("\n  [Outlier Detection — IQR Method]")
    Q1 = df["price_gbp"].quantile(0.25)
    Q3 = df["price_gbp"].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    outliers = df[(df["price_gbp"] < lower) | (df["price_gbp"] > upper)]
    print(f"    Normal range : £{lower:.2f} – £{upper:.2f}")
    print(f"    Outliers found: {len(outliers)}")
    if not outliers.empty:
        print(outliers[["title", "price_gbp"]].to_string(index=False))

    return outliers


# ────────────────────────────────────────────────────────────
# STEP 5: Hypothesis Testing
# ────────────────────────────────────────────────────────────
def test_hypotheses(df):
    print("\n" + "=" * 55)
    print("  STEP 5 — HYPOTHESIS TESTING")
    print("=" * 55)

    from scipy import stats

    # H1: Do 5-star books cost more than 1-star books?
    five_star = df[df["rating_num"] == 5]["price_gbp"]
    one_star  = df[df["rating_num"] == 1]["price_gbp"]
    t_stat, p_val = stats.ttest_ind(five_star, one_star)
    print(f"\n  H1: 5-star books are pricier than 1-star books")
    print(f"    Mean 5-star: £{five_star.mean():.2f}  |  Mean 1-star: £{one_star.mean():.2f}")
    print(f"    T-statistic: {t_stat:.3f}  |  P-value: {p_val:.4f}")
    print(f"    Result: {'SUPPORTED ✅' if p_val < 0.05 else 'NOT supported ❌'} (α=0.05)")

    # H2: Correlation between price and rating
    corr, p2 = stats.pearsonr(df["price_gbp"], df["rating_num"])
    print(f"\n  H2: Price and rating are correlated")
    print(f"    Pearson r  : {corr:.4f}")
    print(f"    P-value    : {p2:.4f}")
    print(f"    Result: {'SUPPORTED ✅' if p2 < 0.05 else 'NOT supported ❌'} (α=0.05)")

    # H3: Most books are under £30
    under30 = (df["price_gbp"] < 30).sum()
    pct = under30 / len(df) * 100
    print(f"\n  H3: Majority of books are under £30")
    print(f"    Books under £30: {under30}/{len(df)} ({pct:.1f}%)")
    print(f"    Result: {'SUPPORTED ✅' if pct > 50 else 'NOT supported ❌'}")


# ────────────────────────────────────────────────────────────
# STEP 6: Visualizations (all in one figure)
# ────────────────────────────────────────────────────────────
def visualize(df, outliers):
    print("\n" + "=" * 55)
    print("  STEP 6 — GENERATING VISUALIZATIONS")
    print("=" * 55)

    fig = plt.figure(figsize=(16, 12))
    fig.suptitle("EDA Dashboard — Book Dataset", fontsize=16, fontweight="bold", y=0.98)
    gs = gridspec.GridSpec(3, 3, figure=fig, hspace=0.45, wspace=0.35)

    # 1. Price Distribution (histogram)
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.hist(df["price_gbp"], bins=20, color="#4A90D9", edgecolor="white")
    ax1.set_title("Price Distribution")
    ax1.set_xlabel("Price (£)")
    ax1.set_ylabel("Count")

    # 2. Rating Count (bar)
    ax2 = fig.add_subplot(gs[0, 1])
    order = ["One", "Two", "Three", "Four", "Five"]
    counts = [df[df["rating"] == r].shape[0] for r in order]
    colors = ["#e74c3c","#e67e22","#f1c40f","#2ecc71","#27ae60"]
    ax2.bar(order, counts, color=colors, edgecolor="white")
    ax2.set_title("Rating Distribution")
    ax2.set_xlabel("Rating")
    ax2.set_ylabel("Count")

    # 3. Avg Price by Rating (line)
    ax3 = fig.add_subplot(gs[0, 2])
    avg = df.groupby("rating_num")["price_gbp"].mean()
    ax3.plot(avg.index, avg.values, marker="o", color="#8E44AD", linewidth=2)
    ax3.set_title("Avg Price by Rating")
    ax3.set_xlabel("Rating (stars)")
    ax3.set_ylabel("Avg Price (£)")
    ax3.set_xticks([1, 2, 3, 4, 5])

    # 4. Boxplot — Price by Rating
    ax4 = fig.add_subplot(gs[1, 0])
    rating_groups = [df[df["rating_num"] == r]["price_gbp"].values for r in [1,2,3,4,5]]
    bp = ax4.boxplot(rating_groups, labels=["1★","2★","3★","4★","5★"], patch_artist=True)
    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    ax4.set_title("Price Spread by Rating")
    ax4.set_ylabel("Price (£)")

    # 5. Price Range (pie)
    ax5 = fig.add_subplot(gs[1, 1])
    pr = df["price_range"].value_counts().sort_index()
    ax5.pie(pr.values, labels=pr.index, autopct="%1.1f%%",
            colors=sns.color_palette("pastel"), startangle=140)
    ax5.set_title("Books by Price Range")

    # 6. Scatter — Price vs Rating
    ax6 = fig.add_subplot(gs[1, 2])
    sc = ax6.scatter(df["rating_num"], df["price_gbp"],
                     alpha=0.5, c=df["price_gbp"], cmap="viridis", edgecolors="none")
    if not outliers.empty:
        ax6.scatter(outliers["rating_num"], outliers["price_gbp"],
                    color="red", s=80, label="Outlier", zorder=5)
        ax6.legend(fontsize=8)
    ax6.set_title("Price vs Rating (outliers in red)")
    ax6.set_xlabel("Rating")
    ax6.set_ylabel("Price (£)")
    ax6.set_xticks([1, 2, 3, 4, 5])
    plt.colorbar(sc, ax=ax6)

    # 7. Cumulative price distribution
    ax7 = fig.add_subplot(gs[2, 0])
    sorted_p = np.sort(df["price_gbp"])
    cdf = np.arange(1, len(sorted_p)+1) / len(sorted_p)
    ax7.plot(sorted_p, cdf, color="#16A085", linewidth=2)
    ax7.axvline(30, color="red", linestyle="--", linewidth=1, label="£30 mark")
    ax7.set_title("Cumulative Price Distribution")
    ax7.set_xlabel("Price (£)")
    ax7.set_ylabel("Cumulative %")
    ax7.legend(fontsize=8)

    # 8. Heatmap — Avg price per rating & price range
    ax8 = fig.add_subplot(gs[2, 1:])
    pivot = df.groupby(["rating_num", "price_range"])["price_gbp"].count().unstack(fill_value=0)
    sns.heatmap(pivot, ax=ax8, annot=True, fmt="d", cmap="YlGnBu", linewidths=0.5)
    ax8.set_title("Book Count: Rating vs Price Range")
    ax8.set_xlabel("Price Range")
    ax8.set_ylabel("Rating (stars)")

    plt.savefig("eda_dashboard.png", dpi=150, bbox_inches="tight")
    print("  [SAVED] eda_dashboard.png")
    plt.show()


# ────────────────────────────────────────────────────────────
# STEP 7: Data Issues Summary
# ────────────────────────────────────────────────────────────
def report_issues(df, outliers):
    print("\n" + "=" * 55)
    print("  STEP 7 — DATA ISSUES TO ADDRESS")
    print("=" * 55)
    issues = []
    if df.isnull().sum().sum() > 0:
        issues.append(f"Missing values: {df.isnull().sum().sum()} cells")
    if df.duplicated().sum() > 0:
        issues.append(f"Duplicate rows: {df.duplicated().sum()}")
    if not outliers.empty:
        issues.append(f"Price outliers: {len(outliers)} books (consider removing or capping)")
    if df["price_gbp"].skew() > 1:
        issues.append(f"Price is right-skewed (skew={df['price_gbp'].skew():.2f}) — consider log transform")
    if issues:
        for i, issue in enumerate(issues, 1):
            print(f"  {i}. ⚠️  {issue}")
    else:
        print("  ✅ No major data issues found.")

    print("\n" + "=" * 55)
    print("  EDA COMPLETE — all outputs saved")
    print("=" * 55)


# ────────────────────────────────────────────────────────────
# MAIN
# ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    df              = load_data()
    ask_questions()
    df              = explore_structure(df)
    df              = clean_data(df)
    outliers        = analyze_trends(df)
    test_hypotheses(df)
    visualize(df, outliers)
    report_issues(df, outliers)
