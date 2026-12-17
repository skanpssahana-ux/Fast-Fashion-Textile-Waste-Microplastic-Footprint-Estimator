import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="EcoThread | Sustainability Analytics",
    page_icon="🧵",
    layout="wide"
)

# Material Emission & Microplastic Lookup Table (Industry-average benchmarks)
MATERIAL_FACTORS = {
    "Polyester": {"synthetic_pct": 100, "water_l_kg": 60, "co2_kg_kg": 9.5, "shed_mg_wash_kg": 1200, "prod_waste_pct": 12, "decomp_yrs": 200},
    "Recycled Polyester": {"synthetic_pct": 100, "water_l_kg": 50, "co2_kg_kg": 6.5, "shed_mg_wash_kg": 1100, "prod_waste_pct": 10, "decomp_yrs": 200},
    "Nylon": {"synthetic_pct": 100, "water_l_kg": 185, "co2_kg_kg": 11.2, "shed_mg_wash_kg": 900, "prod_waste_pct": 12, "decomp_yrs": 40},
    "Acrylic": {"synthetic_pct": 100, "water_l_kg": 210, "co2_kg_kg": 13.0, "shed_mg_wash_kg": 1500, "prod_waste_pct": 14, "decomp_yrs": 200},
    "Cotton (Conventional)": {"synthetic_pct": 0, "water_l_kg": 10000, "co2_kg_kg": 8.0, "shed_mg_wash_kg": 0, "prod_waste_pct": 15, "decomp_yrs": 0.5},
    "Cotton (Organic)": {"synthetic_pct": 0, "water_l_kg": 4000, "co2_kg_kg": 5.5, "shed_mg_wash_kg": 0, "prod_waste_pct": 12, "decomp_yrs": 0.5},
    "Cotton-Poly Blend (60/40)": {"synthetic_pct": 40, "water_l_kg": 6024, "co2_kg_kg": 8.6, "shed_mg_wash_kg": 480, "prod_waste_pct": 14, "decomp_yrs": 80},
    "Poly-Cotton Blend (65/35)": {"synthetic_pct": 65, "water_l_kg": 3539, "co2_kg_kg": 9.0, "shed_mg_wash_kg": 780, "prod_waste_pct": 13, "decomp_yrs": 130},
    "Viscose / Rayon": {"synthetic_pct": 0, "water_l_kg": 3000, "co2_kg_kg": 7.0, "shed_mg_wash_kg": 0, "prod_waste_pct": 12, "decomp_yrs": 0.5},
    "Wool": {"synthetic_pct": 0, "water_l_kg": 2500, "co2_kg_kg": 20.0, "shed_mg_wash_kg": 0, "prod_waste_pct": 10, "decomp_yrs": 1.5},
}

GARMENT_DEFAULTS = {
    "T-Shirt": 180,
    "Hoodie": 550,
    "Jeans": 600,
    "Sweater": 460,
    "Dress": 300,
    "Activewear / Leggings": 220,
    "Jacket / Outerwear": 480,
}

def calculate_lifecycle(material, weight_g, washes_per_year, lifespan_yrs, recycled_pct, cold_wash=False, filter_bag=False):
    f = MATERIAL_FACTORS[material]
    weight_kg = weight_g / 1000.0
    total_washes = washes_per_year * lifespan_yrs

    # Reduction multipliers for sustainable laundry habits
    wash_multiplier = 1.0
    if cold_wash:
        wash_multiplier *= 0.70   # ~30% less shedding in cold water
    if filter_bag:
        wash_multiplier *= 0.35   # ~65% captured by microfiber filter bag

    prod_waste_g = weight_g * (f["prod_waste_pct"] / 100.0)
    microplastic_mg = weight_kg * f["shed_mg_wash_kg"] * total_washes * wash_multiplier
    landfill_waste_g = weight_g * (1 - (recycled_pct / 100.0))
    co2_kg = weight_kg * f["co2_kg_kg"]
    water_l = weight_kg * f["water_l_kg"]

    return {
        "Total Washes": int(total_washes),
        "Production Waste (g)": round(prod_waste_g, 1),
        "Microplastic Shed (mg)": round(microplastic_mg, 1),
        "Landfill Waste (g)": round(landfill_waste_g, 1),
        "CO2 Footprint (kg)": round(co2_kg, 2),
        "Water Used (L)": round(water_l, 0),
        "Decomposition (Years)": f["decomp_yrs"],
    }

# --- Header ---
st.title("🧵 EcoThread: Lifecycle Sustainability Analytics")
st.caption("Fast Fashion Textile Waste & Microplastic Footprint Estimator")

tab1, tab2, tab3 = st.tabs([
    "📊 Lifecycle Estimator",
    "⚖️ Fast vs. Sustainable Compare",
    "📂 Kaggle Dataset Explorer"
])

# --- TAB 1: INTERACTIVE ESTIMATOR ---
with tab1:
    st.subheader("Estimate a Single Garment's Lifetime Impact")
    col_in, col_out = st.columns([1, 2])

    with col_in:
        garment_type = st.selectbox("Garment Type", list(GARMENT_DEFAULTS.keys()))
        material = st.selectbox("Primary Fabric", list(MATERIAL_FACTORS.keys()))
        weight_g = st.slider("Garment Weight (grams)", 100, 1000, GARMENT_DEFAULTS[garment_type], step=10)
        washes_yr = st.slider("Washes per Year", 1, 60, 20)
        lifespan_yrs = st.slider("Lifespan (Years kept)", 0.5, 10.0, 2.0, step=0.5)
        recycled_pct = st.slider("Donated / Recycled at End-of-Life (%)", 0, 100, 15, step=5)

        st.markdown("**Mitigation Options (Use Stage)**")
        cold_wash = st.checkbox("Wash in cold water (~30% less shedding)")
        filter_bag = st.checkbox("Use microfiber filter bag (~65% captured)")

    res = calculate_lifecycle(material, weight_g, washes_yr, lifespan_yrs, recycled_pct, cold_wash, filter_bag)

    with col_out:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Microplastic Shed", f"{res['Microplastic Shed (mg)']:,.0f} mg")
        m2.metric("Landfill Waste", f"{res['Landfill Waste (g)']:,.1f} g")
        m3.metric("CO₂ Emissions", f"{res['CO2 Footprint (kg)']} kg")
        m4.metric("Water Footprint", f"{res['Water Used (L)']:,.0f} L")

        # Bar Chart: Lifecycle Waste Breakdown (in grams)
        waste_df = pd.DataFrame({
            "Stage": ["Production Scraps", "Microplastic Leakage", "End-of-Life Landfill"],
            "Mass (grams)": [
                res["Production Waste (g)"],
                res["Microplastic Shed (mg)"] / 1000.0,
                res["Landfill Waste (g)"]
            ]
        })
        fig_waste = px.bar(
            waste_df,
            x="Stage",
            y="Mass (grams)",
            color="Stage",
            title=f"Lifecycle Waste Breakdown: {material} {garment_type}",
            text_auto=".2f"
        )
        st.plotly_chart(fig_waste, width="stretch")

        st.info(
            f"Over **{lifespan_yrs} years ({res['Total Washes']} washes)**, this garment will take approximately "
            f"**{res['Decomposition (Years)']} years** to decompose in a landfill."
        )

# --- TAB 2: COMPARISON MODE ---
with tab2:
    st.subheader("Fast Fashion vs. Sustainable Fashion Comparison")
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("### ⚡ Fast Fashion Scenario")
        ff_mat = st.selectbox("Fabric (Fast Fashion)", list(MATERIAL_FACTORS.keys()), index=0, key="ff_mat")
        ff_life = st.slider("Lifespan in Years", 0.5, 5.0, 1.0, step=0.5, key="ff_life")
        ff_res = calculate_lifecycle(ff_mat, 200, 25, ff_life, recycled_pct=10)

    with c2:
        st.markdown("### 🌱 Sustainable Scenario")
        sus_mat = st.selectbox("Fabric (Sustainable)", list(MATERIAL_FACTORS.keys()), index=5, key="sus_mat")
        sus_life = st.slider("Lifespan in Years", 1.0, 10.0, 4.0, step=0.5, key="sus_life")
        sus_res = calculate_lifecycle(sus_mat, 200, 25, sus_life, recycled_pct=45, cold_wash=True)

    comp_df = pd.DataFrame({
        "Metric": ["Microplastic Shed (mg)", "Landfill Waste (g)", "CO₂ Footprint (kg)"],
        "Fast Fashion": [ff_res["Microplastic Shed (mg)"], ff_res["Landfill Waste (g)"], ff_res["CO2 Footprint (kg)"]],
        "Sustainable": [sus_res["Microplastic Shed (mg)"], sus_res["Landfill Waste (g)"], sus_res["CO2 Footprint (kg)"]],
    })
    comp_long = comp_df.melt(id_vars="Metric", var_name="Scenario", value_name="Value")
    fig_comp = px.bar(
        comp_long,
        x="Metric",
        y="Value",
        color="Scenario",
        barmode="group",
        facet_col="Metric",
        title="Side-by-Side Environmental Impact (200g Garment)"
    )
    fig_comp.update_yaxes(matches=None)
    st.plotly_chart(fig_comp, width="stretch")

    st.dataframe(comp_df, width="stretch", hide_index=True)

# --- TAB 3: KAGGLE DATASET EXPLORER ---
with tab3:
    st.subheader("Upload & Analyze Your Downloaded Kaggle CSV")
    uploaded_file = st.file_uploader("Upload your Kaggle CSV file", type=["csv"])

    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.success(f"Loaded **{uploaded_file.name}** — {df.shape[0]} rows × {df.shape[1]} columns")
        st.dataframe(df.head(50), width="stretch")

        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        cat_cols = df.select_dtypes(exclude="number").columns.tolist()

        if numeric_cols and cat_cols:
            st.markdown("#### Quick Chart Builder")
            x_col = st.selectbox("Category Column (X-axis)", cat_cols)
            y_col = st.selectbox("Numeric Column (Y-axis)", numeric_cols)
            chart_df = df.groupby(x_col, as_index=False)[y_col].sum().sort_values(y_col, ascending=False).head(15)
            fig_kaggle = px.bar(chart_df, x=x_col, y=y_col, title=f"Total {y_col} by {x_col}")
            st.plotly_chart(fig_kaggle, width="stretch")
    else:
        st.warning("Upload the CSV file you downloaded from Kaggle to explore it interactively here.")
