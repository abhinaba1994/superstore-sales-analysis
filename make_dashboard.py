"""Run the SQL against the database and draw the dashboard image."""
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

con = sqlite3.connect("data/superstore.db")
q = lambda s: pd.read_sql(s, con)

kpi = q("""SELECT SUM(sales) s, SUM(profit) p, COUNT(DISTINCT order_id) o, COUNT(DISTINCT customer_id) c FROM orders""").iloc[0]
monthly = q("""WITH m AS (SELECT SUBSTR(order_date,1,7) month, SUM(sales) sales FROM orders GROUP BY month)
 SELECT month, sales, AVG(sales) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) ma FROM m""")
sub = q("""SELECT sub_category, SUM(profit) profit FROM orders GROUP BY sub_category ORDER BY profit""")
disc = q("""SELECT CASE WHEN discount=0 THEN '0%' WHEN discount<=0.2 THEN '1-20%' WHEN discount<=0.4 THEN '21-40%' ELSE '41%+' END band,
 100.0*SUM(profit)/SUM(sales) margin FROM orders GROUP BY band ORDER BY MIN(discount)""")
reg = q("""SELECT region, SUM(sales) sales, SUM(profit) profit FROM orders GROUP BY region ORDER BY sales DESC""")

NAVY, TEAL, RED, GREY = "#1f3864", "#2a9d8f", "#d1495b", "#8d99ae"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
fig = plt.figure(figsize=(15, 9.5), facecolor="white")
gs = fig.add_gridspec(3, 4, height_ratios=[0.5, 2.1, 2.1], hspace=0.55, wspace=0.45)
fig.suptitle("Superstore Sales Dashboard (2015-2018)", x=0.06, ha="left", fontsize=20, fontweight="bold", color=NAVY)

for i, (lab, val) in enumerate([("Sales", f"${kpi.s/1e6:.2f}M"), ("Profit", f"${kpi.p/1e3:.0f}K"),
                                ("Profit margin", f"{100*kpi.p/kpi.s:.1f}%"), ("Orders / customers", f"{int(kpi.o):,} / {int(kpi.c)}")]):
    ax = fig.add_subplot(gs[0, i]); ax.axis("off")
    ax.text(0, 0.55, val, fontsize=24, fontweight="bold", color=NAVY)
    ax.text(0, 0.05, lab, fontsize=11, color=GREY)

ax = fig.add_subplot(gs[1, :2])
x = range(len(monthly))
ax.bar(x, monthly.sales, color="#c9d6ea", label="Monthly sales")
ax.plot(x, monthly.ma, color=NAVY, lw=2.2, label="3-month moving average")
ticks = [i for i, m in enumerate(monthly.month) if m.endswith("-01")]
ax.set_xticks(ticks); ax.set_xticklabels([monthly.month[i][:4] for i in ticks])
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e3:.0f}K"))
ax.set_title("Monthly sales and trend", loc="left", fontweight="bold"); ax.legend(frameon=False, fontsize=9)

ax = fig.add_subplot(gs[1, 2:])
ax.barh(sub.sub_category, sub.profit, color=[RED if v < 0 else TEAL for v in sub.profit])
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e3:.0f}K"))
ax.set_title("Profit by sub-category (3 lose money)", loc="left", fontweight="bold")

ax = fig.add_subplot(gs[2, :2])
ax.bar(disc.band, disc.margin, color=[TEAL if v > 0 else RED for v in disc.margin])
for i, v in enumerate(disc.margin): ax.text(i, v + (2 if v > 0 else -7), f"{v:.1f}%", ha="center", fontsize=10)
ax.axhline(0, color="black", lw=0.8); ax.set_ylim(-90, 40)
ax.set_title("Profit margin by discount level", loc="left", fontweight="bold"); ax.set_xlabel("Discount band")

ax = fig.add_subplot(gs[2, 2:])
w = 0.38; xs = range(len(reg))
ax.bar([i - w/2 for i in xs], reg.sales, w, color="#c9d6ea", label="Sales")
ax.bar([i + w/2 for i in xs], reg.profit, w, color=NAVY, label="Profit")
ax.set_xticks(list(xs)); ax.set_xticklabels(reg.region)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e3:.0f}K"))
ax.set_title("Sales vs profit by region", loc="left", fontweight="bold"); ax.legend(frameon=False, fontsize=9)

fig.savefig("dashboard/dashboard.png", dpi=130, bbox_inches="tight")
print("saved")
