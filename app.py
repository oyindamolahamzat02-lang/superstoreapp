import streamlit as st
import pandas as pd
import altair as alt
import urllib.error as URLError
import plotly.express as px  #new

@st.cache_data 
def load_data():
    data = pd.read_excel("Super+Store+Data.xlsx")
    df = data.copy()
    df = df.rename(columns={
        "Row ID": "Row_ID",
        "Order ID": "Order_ID",
        "Order Date": "Order_Date",
        "Ship Date": "Ship_Date",
        "Sub-Category": "Sub_Category",
        "Customer Name": "Customer_Name",
        "Product Name": "Product_Name",
        "Customer ID": "Customer_ID",
        "Product ID" : "Product_ID",
        "Ship Mode": "Ship_Mode"
    })
    # add Year column, Month, Quarter etc.
    df["Year"] = df["Order_Date"].dt.year
    df["Month"] = df["Order_Date"].dt.month_name()
    df["Quarter"] = df["Order_Date"].dt.quarter
    df["Month_No"] = df["Order_Date"].dt.month
    df["Year_Month"] = df["Order_Date"].dt.to_period("M").dt.to_timestamp()

    df["Shipping_days"] = (
        df["Ship_Date"] - df["Order_Date"]
        ).dt.days
    df["Profit_Margin"] = (df["Profit"] / df["Sales"])
    df["Loss"] = df["Profit"] < 0
    return df
    
    

    # display to the browser
try:
    df = load_data()
    st.title("SUPER STORE ANALYSIS")
    
    # filters
    filters = {
        "Year":df["Year"].unique(),
        "Month":df["Month"].unique(),
        "Ship_Mode":df["Ship_Mode"].unique(),
        "Segment":df["Segment"].unique(),
        "State":df["State"].unique(),
        "City":df["City"].unique(),
        "Category":df["Category"].unique(),
    }
    # store user selection
    selected_filters = {}

    # generated multi-select widgets dynamically
    for key, options in filters.items():
        selected_filters[key] = st.sidebar.multiselect(key, options)
        
    # selected data filtered 
    filtered_df = df.copy()

    # apply user selections to the data 
    for key, selected_values in selected_filters.items():
        if selected_values:
            filtered_df = filtered_df[filtered_df[key].isin(selected_values)]

    # view data 
    st.dataframe(filtered_df)
     
    # section 2: Calculations
    total_sales = filtered_df["Sales"].sum()
    total_profit = filtered_df["Profit"].sum()
    no_orders = len(filtered_df)
    no_customers = filtered_df["Customer_ID"].nunique()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Sales", f"${total_sales:,.2f}")
   
    with col2:
        st.metric("Total Profit", f"${total_profit:,.2f}")

    with col3:
        st.metric("Orders", f"{no_orders}")

    with col4:
        st.metric("Customers", f"{no_customers}")
   
# Charts
    # Chart data 
    temp_df = (
        filtered_df.groupby("Year", as_index=False)
        .agg(Sales=("Sales","sum"), Profit=("Profit","sum"))
        .sort_values("Year")
    )

    st.header("Yearly Trend - Sales & Profit")

    metric_choice = st.radio(
        "Trend Metric",
        ["Sales", "Profit"],
        horizontal=True, key="trend_metric"
    )
    trend = (
        alt.Chart(temp_df)
        .mark_line(point=True)
        .encode(
            x=alt.X("Year:O", title="Year"),
            y=alt.Y(f"{metric_choice}:Q", title=metric_choice),
            tooltip=[
                alt.Tooltip("Year:O", title="Year"),
                alt.Tooltip(f"{metric_choice}:Q",format="$,.2f")
            ],
        )
        .properties(height=360)
        .interactive()
    )

    st.altair_chart(trend, use_container_width=True)

    # Chart 2

    st.header("Locations")

    geo_col, ship_col = st.columns([1.2,1])
    # Chart data
    state_df = (
        filtered_df.groupby(["State","Region"], as_index=False)
        .agg(Sales=("Sales","sum"), Profit=("Profit","sum"))
        .sort_values("Sales", ascending=False)
        .head(15)
    )

    with geo_col:
        fig_state = px.bar(
            state_df.sort_values("Profit"), x="Profit", y="State",
            orientation="h", color="Region",
            title="Top states by sales, ranked by profit",
            hover_data={"Sales": ":,.2f"},
        )
        fig_state.add_vline(x=0, line_dash="dash")
        fig_state.update_layout(height=480,
                                margin=dict(l=10, r=10, t=50, b=10))
        st.plotly_chart(fig_state, use_container_width=True)

        # shipping data
        ship_df = (
            filtered_df.groupby("Ship_Mode", as_index=False)
            .agg(
                Average_Shipping_days=("Shipping_days","mean"),
                Sales=("Sales","sum"),
                Profit=("Profit","sum"),
                Orders=("Order_ID", "nunique"),
            )
        )
        # Charts
        with ship_col:
            ship_chart = (
                alt.Chart(ship_df).mark_bar()
                .encode(
                    x=alt.X("Average_Shipping_days:Q",
                            title="Average Shipping days"),
                    y=alt.Y("Ship_Mode:N", sort="-x", title=None,
                            )
                )
                .properties(title="Delivery speed by ship mode", height=380)
            )
            st.altair_chart(ship_chart, use_container_width=True)


    # Summary
    st.header("Summary")
    st.write(("""
The Superstore generated $2.297,200 in total sales and $286,397 in total profit"
"A total of 9994 orders were placed by 793 customers"
"Sales showed an upward trend from 2014 to 2017 with the highest sales recorded in 2017"
"California was the top-performing state in terms of profitability"
"Standard class had the longest average shipping time"""))



except Exception as e:
    st.exception(e)

