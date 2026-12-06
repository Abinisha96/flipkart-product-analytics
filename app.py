"""Flipkart Product Analytics - Streamlit + MySQL. Run setup.sql once before starting."""
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from streamlit_option_menu import option_menu

st.set_page_config(page_title="Flipkart Product Analytics", page_icon="🛒", layout="wide")

# Official Flipkart Palette (aligned with Power BI theme)
FLIPKART_BLUE = "#2874F0"
FLIPKART_ROYAL = "#112AB8"
FLIPKART_YELLOW = "#FFC200"
FLIPKART_PURPLE = "#6D4AFF"
FLIPKART_GREEN = "#17B26A"
FLIPKART_DARK = "#101828"

PALETTE = [
    FLIPKART_BLUE,
    FLIPKART_YELLOW,
    FLIPKART_PURPLE,
    FLIPKART_GREEN,
    "#F09120",
    "#38BDF8",
    "#F87171",
    "#2DD4BF",
    "#94A3B8",
]

# Editable columns of each real table (views are read-only here)
TABLES = {
    "flipkart_other_products": [
        "product_name", "category", "sub_category", "brand", "retail_price",
        "discount_percentage", "rating", "num_reviews", "seller_name", "stock_status"
    ],
    "category_catalog": [
        "product_name", "brand", "retail_price", "discount_percentage",
        "rating", "num_reviews", "product_url"
    ],
    "seller_performance": [
        "product_name", "rating", "num_reviews", "seller_name", "stock_status"
    ],
}


# ---------------------------------------------------------------- data access
@st.cache_resource
def get_engine():
    cfg = st.secrets["mysql"]  # kept in .streamlit/secrets.toml, never in the code
    return create_engine(
        URL.create(
            "mysql+pymysql",
            username=cfg["user"],
            password=cfg["password"],
            host=cfg["host"],
            port=int(cfg["port"]),
            database=cfg["database"],
        ),
        pool_pre_ping=True,
    )


@st.cache_data(ttl=300)
def run_query(sql):
    with get_engine().connect() as conn:
        return pd.read_sql(text(sql), conn)


# ---------------------------------------------------------------- helpers
def render_banner():
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(90deg, {FLIPKART_ROYAL} 0%, {FLIPKART_BLUE} 100%);
            padding: 16px 24px;
            border-radius: 12px;
            margin-bottom: 18px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: 0 2px 8px rgba(40, 116, 240, 0.2);
        ">
            <div style="display: flex; align-items: center; gap: 12px;">
                <span style="
                    background-color: {FLIPKART_YELLOW};
                    color: {FLIPKART_BLUE};
                    font-weight: 900;
                    font-style: italic;
                    font-size: 22px;
                    padding: 2px 10px;
                    border-radius: 6px;
                ">f</span>
                <span style="color: #FFFFFF; font-size: 24px; font-weight: 700; letter-spacing: 0.3px;">
                    Flipkart Product Analytics Dashboard
                </span>
            </div>
            <span style="color: {FLIPKART_YELLOW}; font-size: 13px; font-weight: 600;">
                Smarter Insights. Better Decisions.
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def chart(fig, title, height=340):
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=FLIPKART_DARK)),
        height=height,
        margin=dict(l=12, r=12, t=48, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend_title_text="",
    )
    with st.container(border=True):
        st.plotly_chart(fig, use_container_width=True)


def table(df, file_name, key):
    st.dataframe(df.head(1000), use_container_width=True, hide_index=True)
    st.caption(f"Showing {min(len(df), 1000):,} of {len(df):,} rows. The download has all of them.")
    st.download_button(
        "⬇️ Download CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name,
        "text/csv",
        key=key,
    )

def reset_filter_keys(key_prefix):
    for suffix in ["cat", "brand", "seller", "subcat", "rcat", "stock"]:
        k = f"{key_prefix}_{suffix}"
        if k in st.session_state:
            st.session_state[k] = []


def top_filters(df, key_prefix="dash", include_extra=False):
    """Top horizontal filter bar placed below KPI cards (with optional extra filters)."""
    out = df
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
        cat = c1.multiselect(
            "Category", sorted(out["category"].dropna().unique()), placeholder="All", key=f"{key_prefix}_cat"
        )
        if cat:
            out = out[out["category"].isin(cat)]

        brand = c2.multiselect(
            "Brand", sorted(out["brand"].dropna().unique()), placeholder="All", key=f"{key_prefix}_brand"
        )
        if brand:
            out = out[out["brand"].isin(brand)]

        seller = c3.multiselect(
            "Seller", sorted(out["seller_name"].dropna().unique()), placeholder="All", key=f"{key_prefix}_seller"
        )
        if seller:
            out = out[out["seller_name"].isin(seller)]

        with c4:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            st.button(
                "Reset Filters",
                key=f"{key_prefix}_reset",
                use_container_width=True,
                on_click=reset_filter_keys,
                args=(key_prefix,),
            )

        if include_extra:
            e1, e2, e3 = st.columns(3)
            subcat = e1.multiselect(
                "Sub-category", sorted(out["sub_category"].dropna().unique()), placeholder="All", key=f"{key_prefix}_subcat"
            )
            if subcat:
                out = out[out["sub_category"].isin(subcat)]

            rcat = e2.multiselect(
                "Rating Category",
                sorted(out["rating_category"].dropna().unique()),
                placeholder="All",
                key=f"{key_prefix}_rcat",
            )
            if rcat:
                out = out[out["rating_category"].isin(rcat)]

            stock = e3.multiselect(
                "Stock Status", sorted(out["stock_status"].dropna().unique()), placeholder="All", key=f"{key_prefix}_stock"
            )
            if stock:
                out = out[out["stock_status"].isin(stock)]

    return out


def kpi_cards(df):
    def card(col, label, series, fmt):
        n = series.count()
        col.metric(label, fmt.format(series.mean()) if n else "N/A", border=True)
        col.caption(f"Based on {n:,} listings")

    k = st.columns(4)
    k[0].metric("📦 Total Products", f"{len(df):,}", border=True)
    k[0].caption("All three tables")
    card(k[1], "⭐ Average Rating", df["rating"], "{:.2f}")
    card(k[2], "🏷️ Average Discount %", df["discount_percentage"], "{:.2f}%")
    card(k[3], "₹ Average Retail Price", df["retail_price"], "₹ {:,.0f}")


def counts(df, cols):
    return df.dropna(subset=cols).groupby(cols, as_index=False).size().rename(columns={"size": "listings"})


def mean_by(df, group, value):
    return (
        df.dropna(subset=[group, value])
        .groupby(group, as_index=False)[value]
        .mean()
        .round(2)
        .sort_values(value, ascending=False)
    )


# ---------------------------------------------------------------- dashboard
def dashboard():
    render_banner()
    raw_df = run_query("SELECT * FROM all_products")

    # 1. KPI Cards first
    kpi_cards(raw_df)

    # 2. Horizontal Filters second
    df = top_filters(raw_df, key_prefix="dash", include_extra=False)
    if df.empty:
        st.warning("No products match the selected filters.")
        return

    # 3. Four Power BI-aligned tabs with 2x2 grids
    tabs = st.tabs(["Product & Category", "Pricing & Discount", "Ratings & Reviews", "Seller Performance"])

    # --- Tab 1: Product & Category (2x2 Grid + Key Insights strip) ---
    with tabs[0]:
        r1c1, r1c2 = st.columns(2)
        with r1c1:
            cat_df = counts(df, ["category"]).sort_values("listings", ascending=True)
            chart(
                px.bar(
                    cat_df,
                    x="listings",
                    y="category",
                    orientation="h",
                    text_auto=True,
                    color="category",
                    color_discrete_sequence=[FLIPKART_YELLOW, FLIPKART_PURPLE, FLIPKART_BLUE],
                ),
                "Total Products by Category",
            )
        with r1c2:
            sub_df = counts(df, ["category", "sub_category"])
            chart(
                px.bar(
                    sub_df,
                    x="category",
                    y="listings",
                    color="sub_category",
                    color_discrete_sequence=PALETTE,
                ),
                "Products by Category & Sub-category",
            )

        r2c1, r2c2 = st.columns(2)
        with r2c1:
            top_brands = counts(df, ["brand"]).sort_values("listings", ascending=False).head(10)
            chart(
                px.bar(
                    top_brands.sort_values("listings", ascending=True),
                    x="listings",
                    y="brand",
                    orientation="h",
                    text_auto=True,
                    color_discrete_sequence=[FLIPKART_BLUE],
                ),
                "Total Products by Brand (Top 10)",
            )
        with r2c2:
            with st.container(border=True):
                st.markdown("**Top 5 Brands by Category**")
                top5 = (
                    counts(df, ["category", "brand"])
                    .sort_values(["category", "listings"], ascending=[True, False])
                    .groupby("category")
                    .head(5)
                )
                top5["Brand Rank"] = top5.groupby("category")["listings"].rank(method="dense", ascending=False).astype(int)
                st.dataframe(
                    top5.rename(columns={"category": "Category", "brand": "Brand", "listings": "Total Products"}),
                    use_container_width=True,
                    hide_index=True,
                    height=295,
                )

        # Bottom Key Insights strip matching Power BI
        with st.container(border=True):
            i1, i2, i3, i4 = st.columns([1.1, 2, 2, 2])
            i1.markdown(f"<h4 style='color:{FLIPKART_BLUE}; margin:0;'>💡 Key Insights</h4>", unsafe_allow_html=True)
            by_cat = counts(df, ["category"]).sort_values("listings", ascending=False)
            if not by_cat.empty:
                top_c = by_cat.iloc[0]
                i2.markdown(
                    f"**{top_c['category']}** leads the catalogue with **{top_c['listings']:,}** products "
                    f"({top_c['listings'] / len(df):.0%} share)."
                )
            if len(by_cat) > 1:
                others = ", ".join(
                    f"**{row['category']}** ({row['listings']:,})" for _, row in by_cat.iloc[1:3].iterrows()
                )
                i3.markdown(f"Followed by {others}.")
            by_brand = counts(df, ["brand"]).sort_values("listings", ascending=False)
            if not by_brand.empty:
                top_b = by_brand.iloc[0]
                i4.markdown(
                    f"**{top_b['brand']}** is the top brand overall with **{top_b['listings']:,}** listed products."
                )

    # --- Tab 2: Pricing & Discount (2x2 Grid) ---
    with tabs[1]:
        r1c1, r1c2 = st.columns(2)
        with r1c1:
            price = df.dropna(subset=["category", "retail_price"]).groupby("category", as_index=False)[
                ["retail_price", "discount_price"]
            ].mean()
            chart(
                px.bar(
                    price,
                    x="category",
                    y=["retail_price", "discount_price"],
                    barmode="group",
                    color_discrete_sequence=[FLIPKART_BLUE, FLIPKART_YELLOW],
                ),
                "Average Retail Price vs Discount Price (₹)",
            )
        with r1c2:
            with st.container(border=True):
                st.markdown("**Top 10 Products by Discount Amount**")
                top_disc = (
                    df.dropna(subset=["discount_amount"])
                    .sort_values(["discount_amount", "product_id"], ascending=[False, True])
                    .head(10)[["product_id", "product_name", "discount_amount"]]
                )
                st.dataframe(
                    top_disc.rename(columns={"discount_amount": "Discount Amount (₹)"}),
                    use_container_width=True,
                    hide_index=True,
                    height=295,
                )

        r2c1, r2c2 = st.columns(2)
        with r2c1:
            disc_cat = mean_by(df, "category", "discount_percentage").sort_values("discount_percentage", ascending=True)
            chart(
                px.bar(
                    disc_cat,
                    x="discount_percentage",
                    y="category",
                    orientation="h",
                    text_auto=True,
                    color_discrete_sequence=[FLIPKART_BLUE],
                ),
                "Average Discount % by Category",
            )
        with r2c2:
            bands = pd.cut(
                df["discount_percentage"].dropna(),
                [0, 10, 20, 30, 40, 50, 100],
                include_lowest=True,
                labels=["0-10%", "10-20%", "20-30%", "30-40%", "40-50%", "50-60%+"],
            )
            dist = bands.value_counts(sort=False).rename_axis("discount_range").reset_index(name="listings")
            chart(
                px.bar(
                    dist,
                    x="discount_range",
                    y="listings",
                    text_auto=True,
                    color_discrete_sequence=[FLIPKART_BLUE],
                ),
                "Product Distribution by Discount Range",
            )

    # --- Tab 3: Ratings & Reviews (2x2 Grid + Correlation Callout) ---
    with tabs[2]:
        r1c1, r1c2 = st.columns(2)
        with r1c1:
            rating_bins = pd.cut(
                df["rating"].dropna(),
                [0, 3.49, 3.99, 4.49, 5.0],
                include_lowest=True,
                labels=["3.0-3.4", "3.5-3.9", "4.0-4.4", "4.5-5.0"],
            )
            r_dist = rating_bins.value_counts(sort=False).rename_axis("rating_range").reset_index(name="listings")
            chart(
                px.bar(
                    r_dist,
                    x="rating_range",
                    y="listings",
                    text_auto=True,
                    color_discrete_sequence=[FLIPKART_BLUE],
                ),
                "Product Distribution by Rating Range",
            )
        with r1c2:
            rc_df = counts(df, ["rating_category"])
            fig_donut = px.pie(
                rc_df,
                names="rating_category",
                values="listings",
                hole=0.55,
                color="rating_category",
                color_discrete_map={"Excellent": FLIPKART_BLUE, "Good": FLIPKART_YELLOW, "Average": FLIPKART_DARK},
            )
            fig_donut.update_traces(textinfo="percent+value")
            chart(fig_donut, "Products by Rating Category")

        r2c1, r2c2 = st.columns(2)
        with r2c1:
            rcat_mean = mean_by(df, "category", "rating").sort_values("rating", ascending=True)
            chart(
                px.bar(
                    rcat_mean,
                    x="rating",
                    y="category",
                    orientation="h",
                    text_auto=True,
                    color_discrete_sequence=[FLIPKART_BLUE],
                ),
                "Average Rating by Category",
            )
        with r2c2:
            with st.container(border=True):
                st.markdown("**Top 10 Products by Reviews**")
                top_rev = (
                    df.dropna(subset=["num_reviews"])
                    .sort_values(["num_reviews", "product_id"], ascending=[False, True])
                    .head(10)[["product_id", "product_name", "num_reviews"]]
                )
                st.dataframe(
                    top_rev.rename(columns={"num_reviews": "Reviews"}),
                    use_container_width=True,
                    hide_index=True,
                    height=295,
                )

        corr_val = df["rating"].corr(df["num_reviews"])
        if pd.notna(corr_val):
            st.info(f"**Rating Review Correlation:** `{corr_val:.3f}`")

    #  Seller Performance 
    with tabs[3]:
        sellers = df.dropna(subset=["seller_name"])
        if sellers.empty:
            st.info("The selected rows have no seller information.")
            return

        r1c1, r1c2 = st.columns(2)
        with r1c1:
            s_counts = counts(sellers, ["seller_name"]).sort_values("listings", ascending=True)
            chart(
                px.bar(
                    s_counts,
                    x="listings",
                    y="seller_name",
                    orientation="h",
                    text_auto=True,
                    color_discrete_sequence=[FLIPKART_BLUE],
                ),
                "Products by Seller",
            )
        with r1c2:
            stock_df = counts(sellers, ["stock_status"])
            fig_stock = px.pie(
                stock_df,
                names="stock_status",
                values="listings",
                hole=0.55,
                color="stock_status",
                color_discrete_map={
                    "In Stock": FLIPKART_BLUE,
                    "Limited Stock": FLIPKART_YELLOW,
                    "Out of Stock": FLIPKART_DARK,
                },
            )
            fig_stock.update_traces(textinfo="percent+label")
            chart(fig_stock, "Overall Stock Status Distribution")

        r2c1, r2c2 = st.columns(2)
        with r2c1:
            s_disc = mean_by(sellers, "seller_name", "discount_percentage").sort_values(
                "discount_percentage", ascending=True
            )
            chart(
                px.bar(
                    s_disc,
                    x="discount_percentage",
                    y="seller_name",
                    orientation="h",
                    text_auto=True,
                    color_discrete_sequence=[FLIPKART_BLUE],
                ),
                "Average Discount % by Seller",
            )
        with r2c2:
            s_stock = counts(sellers, ["seller_name", "stock_status"])
            chart(
                px.bar(
                    s_stock,
                    x="seller_name",
                    y="listings",
                    color="stock_status",
                    barmode="group",
                    color_discrete_map={
                        "In Stock": FLIPKART_BLUE,
                        "Limited Stock": FLIPKART_YELLOW,
                        "Out of Stock": FLIPKART_DARK,
                    },
                ),
                "In Stock vs Out of Stock by Seller",
            )

        with st.container(border=True):
            st.markdown("**Seller Performance Summary**")
            summary = (
                sellers.groupby("seller_name", as_index=False)
                .agg(
                    total_products=("product_id", "count"),
                    avg_rating=("rating", "mean"),
                    total_reviews=("num_reviews", "sum"),
                    avg_discount_pct=("discount_percentage", "mean"),
                )
                .round(2)
                .sort_values("total_products", ascending=False)
            )
            st.dataframe(summary, use_container_width=True, hide_index=True)


# ---------------------------------------------------------------- explorer
def data_explorer():
    render_banner()
    st.subheader("🔍 Data Explorer")
    df = top_filters(run_query("SELECT * FROM all_products"), key_prefix="exp", include_extra=True)
    term = st.text_input("Search by product name or brand")
    if term:
        df = df[
            df["product_name"].str.contains(term, case=False, na=False, regex=False)
            | df["brand"].str.contains(term, case=False, na=False, regex=False)
        ]
    table(df, "flipkart_filtered_products.csv", "explorer")


# ---------------------------------------------------------------- CRUD
def rating_category(rating):
    return "Excellent" if rating >= 4.2 else ("Good" if rating >= 3.5 else "Average")


def inputs(table_name, row, key):
    values, cols = {}, st.columns(3)
    for i, name in enumerate(TABLES[table_name]):
        box, label, old, k = cols[i % 3], name.replace("_", " ").title(), row.get(name), f"{key}_{name}"
        if name in ("retail_price", "discount_percentage", "rating"):
            top = {"retail_price": 10_000_000.0, "discount_percentage": 100.0, "rating": 5.0}[name]
            values[name] = box.number_input(label, 0.0, top, float(old or 0), key=k)
        elif name == "num_reviews":
            values[name] = box.number_input(label, min_value=0, value=int(old or 0), key=k)
        elif name == "stock_status":
            options = ["In Stock", "Limited Stock", "Out of Stock"]
            values[name] = box.selectbox(label, options, index=options.index(old) if old in options else 0, key=k)
        else:
            values[name] = box.text_input(label, old or "", key=k).strip()
    return values


def add_derived(table_name, values, old=None):
    if "rating" in values and table_name != "category_catalog":
        values["rating_category"] = rating_category(values["rating"])
    if "retail_price" in values:
        retail, pct = values["retail_price"], values["discount_percentage"]
        changed = (
            old is None
            or retail != float(old["retail_price"] or 0)
            or pct != float(old["discount_percentage"] or 0)
        )
        if changed:
            values["discount_price"] = round(retail * (1 - pct / 100), 2)
            values["discount_amount"] = round(retail - values["discount_price"], 2)
            if table_name == "flipkart_other_products":
                values["price_difference"] = values["discount_amount"]
    return values


def execute(sql, params):
    with get_engine().begin() as conn:
        result = conn.execute(text(sql), params)
    st.cache_data.clear()
    return result.rowcount


def fetch_row(table_name, product_id):
    with get_engine().connect() as conn:
        row = (
            conn.execute(
                text(f"SELECT * FROM {table_name} WHERE product_id = :pid"),
                {"pid": product_id},
            )
            .mappings()
            .first()
        )
    return dict(row) if row else None


def crud():
    render_banner()
    st.subheader("🛠️ CRUD Operations")
    table_name = st.selectbox("Table", list(TABLES))
    create, read, update, delete = st.tabs(["➕ Create", "📖 Read", "✏️ Update", "🗑️ Delete"])

    with create:
        with st.form(f"create_{table_name}"):
            values = inputs(table_name, {}, f"c_{table_name}")
            if st.form_submit_button("Insert record"):
                if not values["product_name"]:
                    st.error("Product name is required.")
                else:
                    union = " UNION ALL ".join(f"SELECT product_id FROM {t}" for t in TABLES)
                    with get_engine().connect() as conn:
                        new_id = int(
                            conn.execute(text(f"SELECT COALESCE(MAX(product_id), 0) + 1 FROM ({union}) x")).scalar()
                        )
                    data = {"product_id": new_id, **add_derived(table_name, values)}
                    cols = ", ".join(data)
                    marks = ", ".join(f":{c}" for c in data)
                    execute(f"INSERT INTO {table_name} ({cols}) VALUES ({marks})", data)
                    st.success(f"Inserted with Product ID {new_id}.")

    with read:
        pid = st.number_input("Product ID", min_value=1, step=1, key="read_id")
        row = fetch_row(table_name, pid)
        if row:
            st.dataframe(pd.DataFrame([row]), use_container_width=True, hide_index=True)
        else:
            st.info("No record with this ID in the selected table.")

    with update:
        pid = st.number_input("Product ID", min_value=1, step=1, key="update_id")
        row = fetch_row(table_name, pid)
        if not row:
            st.info("Enter an ID that exists in the selected table.")
        else:
            with st.form("update_form"):
                values = inputs(table_name, row, f"u_{table_name}_{pid}")
                if st.form_submit_button("Save changes"):
                    data = add_derived(table_name, values, row)
                    sets = ", ".join(f"{c} = :{c}" for c in data)
                    execute(
                        f"UPDATE {table_name} SET {sets} WHERE product_id = :pid",
                        {**data, "pid": pid},
                    )
                    st.success("Record updated.")

    with delete:
        pid = st.number_input("Product ID", min_value=1, step=1, key="delete_id")
        row = fetch_row(table_name, pid)
        if not row:
            st.info("No record with this ID in the selected table.")
        else:
            st.dataframe(pd.DataFrame([row]), use_container_width=True, hide_index=True)
            sure = st.checkbox("I want to permanently delete this record", key=f"sure_{table_name}_{pid}")
            if st.button("Delete record", type="primary", disabled=not sure):
                execute(f"DELETE FROM {table_name} WHERE product_id = :pid", {"pid": pid})
                st.success("Record deleted.")


# ---------------------------------------------------------------- SQL explorer
O = "flipkart_other_products"
QUERIES = {
    "1. Total listings and average rating":
        "SELECT COUNT(*) AS product_listings, ROUND(AVG(rating), 2) AS avg_rating\nFROM all_products",
    "2. Min, max and average retail price":
        "SELECT MIN(retail_price) AS min_price, MAX(retail_price) AS max_price,\n       ROUND(AVG(retail_price), 2) AS avg_price\nFROM all_products",
    "3. Min, max and average discount %":
        "SELECT MIN(discount_percentage) AS min_pct, MAX(discount_percentage) AS max_pct,\n       ROUND(AVG(discount_percentage), 2) AS avg_pct\nFROM all_products",
    "4. Products with discount above 30%":
        "SELECT product_id, product_name, discount_percentage\nFROM all_products\nWHERE discount_percentage > 30\nORDER BY discount_percentage DESC",
    "5. Products rated 4.0 or higher":
        "SELECT product_id, product_name, rating\nFROM all_products\nWHERE rating >= 4.0\nORDER BY rating DESC",
    "6. Listings per category and sub-category":
        "SELECT category, sub_category, COUNT(*) AS listings\nFROM all_products\nGROUP BY category, sub_category\nORDER BY category, listings DESC",
    "7. Average discount % per category":
        "SELECT category, ROUND(AVG(discount_percentage), 2) AS avg_discount_pct\nFROM all_products\nGROUP BY category\nORDER BY avg_discount_pct DESC",
    "8. Categories with more than 100 listings":
        "SELECT category, COUNT(*) AS listings\nFROM all_products\nGROUP BY category\nHAVING COUNT(*) > 100",
    "9. Brands with more than 10 listings":
        "SELECT brand, COUNT(*) AS listings\nFROM all_products\nGROUP BY brand\nHAVING COUNT(*) > 10\nORDER BY listings DESC",
    "10. Top 10 products by discount %":
        "SELECT product_id, product_name, discount_percentage\nFROM all_products\nORDER BY discount_percentage DESC\nLIMIT 10",
    "11. Sellers by average rating and total reviews":
        "SELECT seller_name, ROUND(AVG(rating), 2) AS avg_rating, SUM(num_reviews) AS total_reviews\nFROM all_products\nWHERE seller_name IS NOT NULL\nGROUP BY seller_name\nORDER BY avg_rating DESC",
    "12. Sellers with more than 10,000 total reviews":
        "SELECT seller_name, SUM(num_reviews) AS total_reviews\nFROM all_products\nWHERE seller_name IS NOT NULL\nGROUP BY seller_name\nHAVING SUM(num_reviews) > 10000\nORDER BY total_reviews DESC",
    "13. Discount price above average (subquery)":
        "SELECT product_id, product_name, discount_price\nFROM all_products\nWHERE discount_price > (SELECT AVG(discount_price) FROM all_products)",
    "14. Combine the three tables (UNION ALL)":
        f"SELECT product_id, product_name, rating, num_reviews, seller_name FROM {O}\nUNION ALL\n"
        "SELECT product_id, product_name, rating, num_reviews, NULL FROM category_catalog\nUNION ALL\n"
        "SELECT product_id, product_name, rating, num_reviews, seller_name FROM seller_performance",
    "15. Listings joined to seller summary (JOIN + view)":
        "SELECT p.product_name, p.rating, p.num_reviews, p.stock_status,\n       s.avg_rating AS seller_avg_rating, s.total_reviews AS seller_total_reviews\n"
        "FROM all_products p\nJOIN seller_summary s ON p.seller_name = s.seller_name",
}


def sql_explorer():
    render_banner()
    st.subheader("🧮 SQL Query Explorer")
    title = st.selectbox("Business question", list(QUERIES))
    st.code(QUERIES[title], language="sql")
    if st.button("▶️ Run query", type="primary"):
        st.session_state["ran"] = title
    if st.session_state.get("ran") == title:
        try:
            table(run_query(QUERIES[title]), "query_result.csv", "sql")
        except Exception as e:
            st.error(f"Query failed: {e}")


# ---------------------------------------------------------------- navigation
PAGES = {
    "Dashboard": dashboard,
    "Data Explorer": data_explorer,
    "CRUD Operations": crud,
    "SQL Query Explorer": sql_explorer,
}

with st.sidebar:
    st.title("🛒 Flipkart Analytics")
    page = option_menu(
        None,
        list(PAGES),
        icons=["bar-chart", "search", "pencil-square", "database"],
        styles={"nav-link-selected": {"background-color": FLIPKART_BLUE, "color": "#FFFFFF"}},
    )

try:
    PAGES[page]()
except Exception as e:
    st.error(f"Something went wrong: {e}")
    st.info("Check that MySQL is running, secrets.toml is correct and setup.sql has been run.")