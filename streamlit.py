import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(
    page_title="Coffee Shop Sales Dashboard",
    layout="wide"
)

st.title("☕ Coffee Shop Sales Dashboard")


@st.cache_data
def load_data():
    url = r"data/Afficionado Coffee Roasters.xlsx - Transactions.csv"
    df = pd.read_csv(url)

    # Time conversion
    df['transaction_time'] = pd.to_datetime(
        df['transaction_time'],
        format='%H:%M:%S'
    )

    # Revenue
    df['revenue'] = (
        df['transaction_qty'] *
        df['unit_price']
    )

    # Hour
    df['hour'] = df['transaction_time'].dt.hour

    # Time Bucket
    def get_bucket(hour):
        if 6 <= hour <= 11:
            return "Morning"
        elif 12 <= hour <= 16:
            return "Afternoon"
        elif 17 <= hour <= 21:
            return "Evening"
        else:
            return "Late Hours"

    df['time_bucket'] = df['hour'].apply(get_bucket)

    return df


df = load_data()



st.sidebar.header("Filters")

selected_store = st.sidebar.multiselect(
    "Store Location",
    options=df['store_location'].unique(),
    default=df['store_location'].unique()
)

hour_range = st.sidebar.slider(
    "Hour Range",
    0,
    23,
    (0, 23)
)

metric = st.sidebar.radio(
    "Metric",
    ["Revenue", "Quantity"]
)

selected_category = st.sidebar.multiselect(
    "Product Category",
    options=df['product_category'].unique(),
    default=df['product_category'].unique()
)



filtered_df = df[
    (df['store_location'].isin(selected_store))
    &
    (df['hour'] >= hour_range[0])
    &
    (df['hour'] <= hour_range[1])
    &
    (df['product_category'].isin(selected_category))
]



total_revenue = filtered_df['revenue'].sum()
total_transactions = filtered_df.shape[0]
total_quantity = filtered_df['transaction_qty'].sum()
avg_transaction = filtered_df['revenue'].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"${total_revenue:,.2f}"
)

col2.metric(
    "Transactions",
    f"{total_transactions:,}"
)

col3.metric(
    "Quantity Sold",
    f"{total_quantity:,}"
)

col4.metric(
    "Avg Transaction Value",
    f"${avg_transaction:.2f}"
)

st.divider()



st.subheader("Hourly Demand Analysis")

if metric == "Revenue":
    hourly_data = (
        filtered_df.groupby('hour')['revenue']
        .sum()
    )
    ylabel = "Revenue"

else:
    hourly_data = (
        filtered_df.groupby('hour')['transaction_qty']
        .sum()
    )
    ylabel = "Quantity"

fig, ax = plt.subplots(figsize=(10, 4))

hourly_data.plot(
    ax=ax,
    marker='o'
)

ax.set_xlabel("Hour")
ax.set_ylabel(ylabel)
ax.set_title(f"{ylabel} by Hour")

st.pyplot(fig)



st.subheader("Time Bucket Analysis")

bucket_data = (
    filtered_df.groupby('time_bucket')['revenue']
    .sum()
    .sort_values(ascending=False)
)

fig, ax = plt.subplots(figsize=(8, 4))

bucket_data.plot(
    kind='bar',
    ax=ax
)

ax.set_ylabel("Revenue")

st.pyplot(fig)



st.subheader("Store Comparison")

store_summary = (
    filtered_df.groupby('store_location')
    .agg(
        revenue=('revenue', 'sum'),
        quantity=('transaction_qty', 'sum'),
        transactions=('transaction_id', 'count')
    )
)

st.dataframe(store_summary)

fig, ax = plt.subplots(figsize=(8, 4))

store_summary['revenue'].sort_values().plot(
    kind='barh',
    ax=ax
)

ax.set_xlabel("Revenue")

st.pyplot(fig)



st.subheader("Product Category Analysis")

category_data = (
    filtered_df.groupby('product_category')['revenue']
    .sum()
    .sort_values(ascending=False)
)

fig, ax = plt.subplots(figsize=(10, 4))

category_data.plot(
    kind='bar',
    ax=ax
)

ax.set_ylabel("Revenue")

st.pyplot(fig)



st.subheader("Hourly Demand Heatmap")

heatmap_data = pd.pivot_table(
    filtered_df,
    index='store_location',
    columns='hour',
    values='transaction_id',
    aggfunc='count',
    fill_value=0
)

fig, ax = plt.subplots(figsize=(12, 4))

sns.heatmap(
    heatmap_data,
    annot=True,
    fmt='g',
    ax=ax
)

st.pyplot(fig)



st.subheader("Peak Hours")

peak_hours = (
    filtered_df.groupby('hour')
    .size()
    .sort_values(ascending=False)
    .head(5)
)

st.dataframe(
    peak_hours.reset_index(
        name='Transactions'
    )
)



with st.expander("View Data"):
    st.dataframe(filtered_df)