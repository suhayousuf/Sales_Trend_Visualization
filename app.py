import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="SalesPulse | Sales Analytics", page_icon="📈", layout="wide", initial_sidebar_state="expanded")
DATA_PATH = Path(__file__).parent / "data" / "sales.csv"

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH, parse_dates=["Date"])

def clean_data(df):
    required = ["Date", "Product", "Category", "Region", "Sales", "Units", "Profit", "Channel"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    d = df[required].copy()
    d["Date"] = pd.to_datetime(d["Date"], errors="coerce")
    for c in ["Sales", "Units", "Profit"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.dropna(subset=["Date", "Sales", "Units", "Profit"])
    d = d[(d["Sales"] >= 0) & (d["Units"] >= 0)]
    d["Month"] = d["Date"].dt.to_period("M").astype(str)
    d["Year"] = d["Date"].dt.year.astype(str)
    d["Profit Margin"] = (d["Profit"] / d["Sales"].replace(0, pd.NA) * 100).fillna(0)
    return d

def inr(x):
    return f"₹{x:,.0f}"

if "sales_data" not in st.session_state:
    st.session_state.sales_data = clean_data(load_data())

data = st.session_state.sales_data.copy()
st.sidebar.markdown("# 📈 SalesPulse")
st.sidebar.caption("Sales Trend & Performance Analytics")
page = st.sidebar.radio("Navigation", ["Executive Overview", "Sales Explorer", "Product & Region", "Data Management"])
st.sidebar.divider()
st.sidebar.metric("Records loaded", f"{len(data):,}")
if st.sidebar.button("Restore demo dataset", use_container_width=True):
    st.session_state.sales_data = clean_data(load_data())
    st.rerun()

st.title("SalesPulse")
st.caption("Track revenue, understand performance and uncover growth opportunities.")

if page == "Executive Overview":
    with st.container(border=True):
        a,b,c,d = st.columns([1,1,1,1])
        min_date, max_date = data.Date.min().date(), data.Date.max().date()
        start = a.date_input("Start date", min_date)
        end = b.date_input("End date", max_date)
        regions = c.multiselect("Region", sorted(data.Region.unique()), default=sorted(data.Region.unique()))
        categories = d.multiselect("Category", sorted(data.Category.unique()), default=sorted(data.Category.unique()))
    if start > end:
        st.error("Start date must be on or before end date.")
        st.stop()
    f = data[(data.Date.dt.date >= start) & (data.Date.dt.date <= end) & data.Region.isin(regions) & data.Category.isin(categories)]
    revenue = f.Sales.sum()
    profit = f.Profit.sum()
    units = f.Units.sum()
    orders = len(f)
    margin = profit / revenue * 100 if revenue else 0
    k1,k2,k3,k4,k5 = st.columns(5)
    k1.metric("Revenue", inr(revenue))
    k2.metric("Profit", inr(profit))
    k3.metric("Units sold", f"{units:,.0f}")
    k4.metric("Sales records", f"{orders:,}")
    k5.metric("Profit margin", f"{margin:.1f}%")
    st.markdown("### Revenue performance")
    left,right = st.columns([1.4,1])
    with left:
        trend = f.groupby("Month", as_index=False).agg(Sales=("Sales","sum"), Profit=("Profit","sum")).sort_values("Month")
        fig = px.line(trend, x="Month", y=["Sales","Profit"], markers=True, title="Monthly revenue and profit",
                      labels={"value":"Amount (₹)", "Month":"Month", "variable":"Metric"})
        fig.update_layout(height=360, margin=dict(l=10,r=10,t=55,b=10), hovermode="x unified", legend_title="")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        cat = f.groupby("Category", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
        fig = px.pie(cat, names="Category", values="Sales", hole=.58, title="Revenue by category")
        fig.update_layout(height=360, margin=dict(l=10,r=10,t=55,b=10), legend_title="")
        st.plotly_chart(fig, use_container_width=True)
    left,right = st.columns(2)
    with left:
        region = f.groupby("Region", as_index=False).agg(Sales=("Sales","sum"), Profit=("Profit","sum")).sort_values("Sales", ascending=False)
        fig = px.bar(region, x="Region", y="Sales", color="Profit", title="Regional sales performance", color_continuous_scale="Teal")
        fig.update_layout(height=330, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        channel = f.groupby("Channel", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
        fig = px.bar(channel, x="Channel", y="Sales", color="Channel", title="Sales by channel")
        fig.update_layout(height=330, margin=dict(l=10,r=10,t=55,b=10), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("### Top products")
    top = f.groupby("Product", as_index=False).agg(Revenue=("Sales","sum"), Profit=("Profit","sum"), Units=("Units","sum")).sort_values("Revenue", ascending=False).head(8)
    st.dataframe(top.style.format({"Revenue":"₹{:,.0f}","Profit":"₹{:,.0f}","Units":"{:,.0f}"}), hide_index=True, use_container_width=True)

elif page == "Sales Explorer":
    st.markdown("### Explore sales records")
    c1,c2,c3 = st.columns(3)
    search = c1.text_input("Search product")
    channels = c2.multiselect("Sales channel", sorted(data.Channel.unique()))
    products = c3.multiselect("Products", sorted(data.Product.unique()))
    f = data.copy()
    if search:
        f = f[f.Product.str.contains(search, case=False, na=False)]
    if channels:
        f = f[f.Channel.isin(channels)]
    if products:
        f = f[f.Product.isin(products)]
    st.caption(f"{len(f):,} matching records")
    table = f.copy()
    table["Date"] = table.Date.dt.strftime("%d %b %Y")
    st.dataframe(table[["Date","Product","Category","Region","Channel","Units","Sales","Profit","Profit Margin"]].style.format({"Sales":"₹{:,.0f}","Profit":"₹{:,.0f}","Profit Margin":"{:.1f}%"}), hide_index=True, use_container_width=True)
    st.download_button("⬇️ Download filtered sales CSV", f.drop(columns=["Month","Year","Profit Margin"], errors="ignore").to_csv(index=False).encode("utf-8"), "filtered_sales.csv", "text/csv")
    st.markdown("#### Revenue distribution")
    fig = px.histogram(f, x="Sales", color="Category", nbins=25, title="Distribution of sales record values")
    fig.update_layout(height=330, margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(fig, use_container_width=True)

elif page == "Product & Region":
    st.markdown("### Product and regional insights")
    c1,c2 = st.columns(2)
    with c1:
        metric = st.selectbox("Rank products by", ["Sales","Profit","Units"])
    with c2:
        top_n = st.slider("Number of products", 3, 15, 8)
    product = data.groupby("Product", as_index=False).agg(Sales=("Sales","sum"), Profit=("Profit","sum"), Units=("Units","sum")).sort_values(metric, ascending=False).head(top_n)
    fig = px.bar(product.sort_values(metric), x=metric, y="Product", orientation="h", title=f"Top {top_n} products by {metric.lower()}", color=metric)
    fig.update_layout(height=430, margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(fig, use_container_width=True)
    region = data.groupby(["Region","Category"], as_index=False)["Sales"].sum()
    fig = px.density_heatmap(region, x="Region", y="Category", z="Sales", histfunc="sum", title="Sales heatmap: region vs category", color_continuous_scale="Teal")
    fig.update_layout(height=400, margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("#### Regional summary")
    summary = data.groupby("Region", as_index=False).agg(Revenue=("Sales","sum"), Profit=("Profit","sum"), Units=("Units","sum"))
    st.dataframe(summary.style.format({"Revenue":"₹{:,.0f}","Profit":"₹{:,.0f}","Units":"{:,.0f}"}), hide_index=True, use_container_width=True)

else:
    st.markdown("### Manage your sales dataset")
    st.write("Upload a CSV with the required columns to replace the current dataset for this session.")
    st.code("Date, Product, Category, Region, Sales, Units, Profit, Channel", language="text")
    uploaded = st.file_uploader("Upload sales CSV", type=["csv"])
    if uploaded is not None:
        try:
            new_data = clean_data(pd.read_csv(uploaded))
            if new_data.empty:
                st.error("The uploaded file contains no valid sales records.")
            else:
                st.session_state.sales_data = new_data
                st.success(f"Loaded {len(new_data)} sales records.")
                st.rerun()
        except Exception as e:
            st.error(f"Could not load file: {e}")
    st.markdown("#### Current dataset preview")
    st.dataframe(data.head(20), hide_index=True, use_container_width=True)
    st.download_button("⬇️ Download current dataset", data.drop(columns=["Month","Year","Profit Margin"], errors="ignore").to_csv(index=False).encode("utf-8"), "sales_data.csv", "text/csv")
    st.info("Uploaded data replaces the current data only for this Streamlit session. Download it if you want to keep a copy.")

st.sidebar.divider()
st.sidebar.caption("SalesPulse · Python · Pandas · Plotly · Streamlit")
