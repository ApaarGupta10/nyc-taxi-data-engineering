
import os
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="NYC Taxi Analytics",
    page_icon="🚕",
    layout="wide"
)

st.markdown(
    """
    <div style="padding: 10px 0 20px 0;">
        <h1 style="margin-bottom: 0; color: #0F766E;">
            🚕 NYC Taxi Analytics
        </h1>
        <p style="font-size: 16px; color: #64748B; margin-top: 6px;">
            Data Engineering & Analytics Platform
            &nbsp; | &nbsp; January – March 2024
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    st.error("DATABASE_URL not found. Check your .env file.")
    st.stop()


@st.cache_resource
def get_engine():
    return create_engine(DATABASE_URL)


engine = get_engine()


# --------------------------------------------------
# LOAD ANALYTICS DATA
# --------------------------------------------------


@st.cache_data(ttl=300)
def load_data():

    queries = {
        "hourly": """
            SELECT *
            FROM analytics.v_hourly_demand
            ORDER BY pickup_hour
        """,

        "weekday": """
            SELECT *
            FROM analytics.v_weekday_demand
            ORDER BY day_number
        """,

        "revenue": """
            SELECT *
            FROM analytics.v_weekday_weekend_revenue
            ORDER BY day_category, pickup_hour
        """,

        "distance_hourly": """
            SELECT
                EXTRACT(HOUR FROM pickup_datetime)::integer AS pickup_hour,
                AVG(trip_distance) AS avg_trip_distance,
                AVG(trip_distance) FILTER (
                    WHERE is_plausible_distance
                ) AS cleaned_avg_trip_distance
            FROM analytics.yellow_taxi_trips
            WHERE eligible_for_trip_analytics = TRUE
            GROUP BY EXTRACT(HOUR FROM pickup_datetime)
            ORDER BY pickup_hour
        """,

        "kpis": """
            SELECT
                COUNT(*) FILTER (
                    WHERE eligible_for_trip_analytics
                ) AS total_trips,

                COUNT(*) FILTER (
                    WHERE eligible_for_trip_analytics
                    AND total_amount >= 0
                ) AS revenue_trips,

                SUM(total_amount) FILTER (
                    WHERE eligible_for_trip_analytics
                    AND total_amount >= 0
                ) AS total_revenue,

                AVG(total_amount) FILTER (
                    WHERE eligible_for_trip_analytics
                    AND total_amount >= 0
                ) AS avg_revenue_per_trip,

                AVG(trip_distance) FILTER (
                    WHERE eligible_for_trip_analytics
                    AND trip_distance > 0
                ) AS avg_trip_distance,

                AVG(trip_distance) FILTER (
                    WHERE eligible_for_trip_analytics
                    AND is_plausible_distance
                ) AS cleaned_avg_trip_distance,

                COUNT(*) FILTER (
                    WHERE eligible_for_trip_analytics
                    AND NOT is_plausible_distance
                ) AS flagged_distance_trips

            FROM analytics.yellow_taxi_trips
        """,
        "distance_weekday": """
            SELECT
                EXTRACT(DOW FROM pickup_datetime)::integer AS day_number,
                TO_CHAR(pickup_datetime, 'FMDay') AS day_name,
                AVG(trip_distance) AS cleaned_avg_trip_distance
            FROM analytics.yellow_taxi_trips
            WHERE eligible_for_trip_analytics = TRUE
            AND is_plausible_distance = TRUE
            GROUP BY
                EXTRACT(DOW FROM pickup_datetime),
                TO_CHAR(pickup_datetime, 'FMDay')
            ORDER BY day_number
        """,
    }

    with engine.connect() as connection:
        hourly = pd.read_sql(text(queries["hourly"]), connection)
        weekday = pd.read_sql(text(queries["weekday"]), connection)
        revenue = pd.read_sql(text(queries["revenue"]), connection)
        distance_hourly = pd.read_sql(
            text(queries["distance_hourly"]), connection
        )
        kpis = pd.read_sql(text(queries["kpis"]), connection)
        distance_weekday = pd.read_sql(
            text(queries["distance_weekday"]), connection
        )

    return hourly, weekday, revenue, distance_hourly, distance_weekday, kpis



try:
    hourly, weekday, revenue, distance_hourly, distance_weekday, kpis = load_data()
except Exception as e:
    st.error(f"Could not load dashboard data: {e}")
    st.stop()


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

kpi = kpis.iloc[0]

st.markdown("### 📊 Executive Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    with st.container(border=True):
        st.metric("🚕 Total Trips", f"{int(kpi['total_trips']):,}")

with col2:
    with st.container(border=True):
        st.metric(
            "💰 Total Recorded Revenue",
            f"${kpi['total_revenue'] / 1_000_000:,.2f}M"
        )

with col3:
    with st.container(border=True):
        st.metric(
            "📈 Average Revenue / Trip",
            f"${kpi['avg_revenue_per_trip']:.2f}"
        )

with col4:
    with st.container(border=True):
        st.metric(
            "🛣️ Average Trip Distance",
            f"{kpi['avg_trip_distance']:.2f} miles"
        )

st.markdown(
    "<div style='margin-top: 8px; margin-bottom: 8px;'></div>",
    unsafe_allow_html=True
)

st.markdown("### 🔎 Distance Quality")

quality_col1, quality_col2, quality_col3 = st.columns(3)

with quality_col1:
    with st.container(border=True):
        st.metric(
            "Plausible Distance Trips",
            f"{int(kpi['total_trips'] - kpi['flagged_distance_trips']):,}"
        )

with quality_col2:
    with st.container(border=True):
        st.metric(
            "Flagged Distance Trips",
            f"{int(kpi['flagged_distance_trips']):,}",
            "2.34% of eligible trips"
        )

with quality_col3:
    with st.container(border=True):
        st.metric(
            "Cleaned Average Distance",
            f"{kpi['cleaned_avg_trip_distance']:.2f} miles"
        )

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

hour_range = st.sidebar.slider(
    "Select Pickup Hour",
    min_value=0,
    max_value=23,
    value=(0, 23)
)

categories = st.sidebar.multiselect(
    "Select Day Category",
    options=sorted(revenue["day_category"].unique()),
    default=sorted(revenue["day_category"].unique())
)

st.sidebar.caption("Data period: Q1 2024")


# --------------------------------------------------
# FILTER DATA
# --------------------------------------------------

filtered_hourly = hourly[
    hourly["pickup_hour"].between(
        hour_range[0], hour_range[1]
    )
]

filtered_revenue = revenue[
    revenue["pickup_hour"].between(
        hour_range[0], hour_range[1]
    )
    & revenue["day_category"].isin(categories)
]


# --------------------------------------------------
# BUSINESS INSIGHTS
# --------------------------------------------------

st.divider()
st.subheader("📌 Key Business Insights")
st.caption("Q1 2024 insights based on the complete analytics dataset")

peak_hour = hourly.loc[hourly["total_trips"].idxmax()]
busiest_day = weekday.loc[weekday["total_trips"].idxmax()]

weekday_revenue = revenue[revenue["day_category"] == "Weekday"]
weekend_revenue = revenue[revenue["day_category"] == "Weekend"]

weekday_peak_revenue = weekday_revenue.loc[
    weekday_revenue["avg_revenue_per_trip"].idxmax()
]

weekend_peak_revenue = weekend_revenue.loc[
    weekend_revenue["avg_revenue_per_trip"].idxmax()
]

insight1, insight2, insight3 = st.columns(3)

with insight1:
    with st.container(border=True):
        st.metric(
            "🔥 Peak Demand Hour",
            f"{int(peak_hour['pickup_hour']):02d}:00",
            f"{int(peak_hour['total_trips']):,} trips"
        )

with insight2:
    with st.container(border=True):
        st.metric(
            "🏆 Busiest Weekday",
            str(busiest_day["day_name"]),
            f"{int(busiest_day['total_trips']):,} trips"
        )

with insight3:
    with st.container(border=True):
        st.metric(
            "💰 Highest Revenue / Trip",
            f"${max(weekday_peak_revenue['avg_revenue_per_trip'], weekend_peak_revenue['avg_revenue_per_trip']):.2f}",
            "Weekday vs weekend peak"
        )

st.info(
    f"Weekday revenue per trip peaks at "
    f"{int(weekday_peak_revenue['pickup_hour']):02d}:00 "
    f"(${weekday_peak_revenue['avg_revenue_per_trip']:.2f}), "
    f"while weekend revenue per trip peaks at "
    f"{int(weekend_peak_revenue['pickup_hour']):02d}:00 "
    f"(${weekend_peak_revenue['avg_revenue_per_trip']:.2f})."
)




# --------------------------------------------------
# CHART THEME
# --------------------------------------------------

def style_chart(fig):
    fig.update_layout(
        template="plotly_white",
        font=dict(
            family="Arial",
            size=13,
            color="#0F172A"
        ),
        title=dict(
            font=dict(size=19, color="#0F172A"),
            x=0,
            xanchor="left"
        ),
        height=420,
        margin=dict(l=20, r=20, t=65, b=30),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        xaxis=dict(
            showgrid=False,
            zeroline=False
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#E2E8F0",
            zeroline=False
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font_size=13,
            font_color="#0F172A"
        )
    )
    return fig


# --------------------------------------------------
# TABS
# --------------------------------------------------

tab1, tab2, tab3 = st.tabs([
    "📊 Demand Analysis",
    "💰 Revenue Analysis",
    "🚕 Trip Analysis"
])


# --------------------------------------------------
# TAB 1: DEMAND ANALYSIS
# --------------------------------------------------

with tab1:

    st.subheader("Hourly Taxi Demand")

    fig_hourly = px.bar(
        filtered_hourly,
        x="pickup_hour",
        y="total_trips",
        title="Taxi Trips by Hour",
        labels={
            "pickup_hour": "Pickup Hour",
            "total_trips": "Total Trips"
        },
        color_discrete_sequence=["#0F766E"]
    )

    fig_hourly.update_traces(
        hovertemplate="Hour: %{x}:00<br>Trips: %{y:,.0f}<extra></extra>"
    )

    fig_hourly.update_xaxes(dtick=2)
    style_chart(fig_hourly)

    st.plotly_chart(fig_hourly, width="stretch")

    st.subheader("Taxi Demand by Weekday")

    fig_weekday = px.bar(
        weekday,
        x="day_name",
        y="total_trips",
        title="Trips by Day of Week",
        labels={
            "day_name": "Weekday",
            "total_trips": "Total Trips"
        },
        color_discrete_sequence=["#0F766E"]
    )

    fig_weekday.update_traces(
        hovertemplate="%{x}<br>Trips: %{y:,.0f}<extra></extra>"
    )
    style_chart(fig_weekday)

    st.plotly_chart(fig_weekday, width="stretch")


# --------------------------------------------------
# TAB 2: REVENUE ANALYSIS
# --------------------------------------------------

with tab2:

    st.subheader("Weekday vs Weekend Revenue")

    fig_revenue = px.line(
        filtered_revenue,
        x="pickup_hour",
        y="avg_revenue_per_trip",
        color="day_category",
        color_discrete_map={
            "Weekday": "#0F766E",
            "Weekend": "#F59E0B"
        },
        markers=True,
        title="Average Revenue per Trip by Hour",
        labels={
            "pickup_hour": "Pickup Hour",
            "avg_revenue_per_trip": "Average Revenue ($)",
            "day_category": "Day Category"
        }
    )

    fig_revenue.update_traces(
        line=dict(width=3),
        marker=dict(size=7),
        hovertemplate="Hour: %{x}:00<br>Revenue: $%{y:.2f}<extra>%{fullData.name}</extra>"
    )
    style_chart(fig_revenue)

    st.plotly_chart(fig_revenue, width="stretch")

    st.subheader("Average Daily Revenue by Hour")

    fig_daily = px.bar(
        filtered_revenue,
        x="pickup_hour",
        y="avg_revenue_per_day",
        color="day_category",
        color_discrete_map={
            "Weekday": "#0F766E",
            "Weekend": "#F59E0B"
        },
        barmode="group",
        title="Average Daily Revenue by Hour",
        labels={
            "pickup_hour": "Pickup Hour",
            "avg_revenue_per_day": "Average Daily Revenue ($)",
            "day_category": "Day Category"
        }
    )

    fig_daily.update_traces(
        hovertemplate="Hour: %{x}:00<br>Revenue: $%{y:,.2f}<extra>%{fullData.name}</extra>"
    )
    style_chart(fig_daily)

    st.plotly_chart(fig_daily, width="stretch")


# --------------------------------------------------
# TAB 3: TRIP ANALYSIS
# --------------------------------------------------

with tab3:

    st.subheader("Average Trip Distance by Hour")

    fig_distance_hour = px.line(
        distance_hourly,
        x="pickup_hour",
        y=["avg_trip_distance", "cleaned_avg_trip_distance"],
        markers=True,
        title="Original vs Cleaned Average Trip Distance by Hour",
        labels={
            "pickup_hour": "Pickup Hour",
            "value": "Distance (miles)",
            "variable": "Metric"
        },
        color_discrete_map={
            "avg_trip_distance": "#94A3B8",
            "cleaned_avg_trip_distance": "#0F766E"
        }
    )
    fig_distance_hour.for_each_trace(
    lambda trace: trace.update(
        name={
            "avg_trip_distance": "Original Average",
            "cleaned_avg_trip_distance": "Cleaned Average"
        }.get(trace.name, trace.name)
    )
    )

    fig_distance_hour.update_traces(
        line=dict(width=3)
    )

    style_chart(fig_distance_hour)

    st.plotly_chart(
        fig_distance_hour,
        width='stretch'
    )

    st.subheader("Average Trip Distance by Weekday")

    fig_distance_weekday = px.bar(
        distance_weekday,
        x="day_name",
        y="cleaned_avg_trip_distance",
        title="Cleaned Average Trip Distance by Weekday",
        labels={
            "day_name": "Weekday",
            "cleaned_avg_trip_distance": "Distance (miles)"
        },
        color_discrete_sequence=["#0F766E"]
    )

    fig_distance_weekday.update_traces(
        hovertemplate="%{x}<br>Distance: %{y:.2f} miles<extra></extra>"
    )

    style_chart(fig_distance_weekday)

    st.plotly_chart(fig_distance_weekday, width='stretch')


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "NYC Taxi Data Engineering & Analytics Platform | "
    "Data Source: NYC Taxi & Limousine Commission | Q1 2024"
)
