import streamlit as st
import pandas as pd
import plotly.express as px

# 1. PAGE CONFIGURATION
st.set_page_config(
    page_title="Influur Data Ninja | Pro Dashboard",
    page_icon="💹",
    layout="wide"
)

# 2. TARGETED CSS
st.markdown("""
    <style>
    [data-testid="stMetricValue"] { 
        font-size: 30px; 
        color: #007BFF; 
        font-weight: 700;
    }
    [data-testid="stMetricLabel"] { 
        font-size: 14px; 
        color: #6c757d; 
        text-transform: uppercase;
    }
    h3 {
        color: #1a1a1a;
        font-size: 19px !important;
        border-left: 5px solid #007BFF;
        padding-left: 20px; 
        margin-top: 25px;
        margin-bottom: 15px;
    }
    .data-scope {
        font-size: 16px;
        color: #555;
        margin-bottom: 20px;
        display: block; /* Removed background, padding, and border */
    }
    </style>
    """, unsafe_allow_html=True)


# 3. DATA LOADING & CLEANING
@st.cache_data
def load_data():
    df = pd.read_csv("Data Ninja Assignment DB.csv")
    numeric_cols = [
        'followers', 'avg_views', 'er (Engagement Rate)', 'lwt_completed',
        'male', 'female', 'under_18', 'age_18_24', 'age_25_35', 'age_35_45',
        'avg_comments', 'avg_likes', 'posts_count'
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    df['efficiency_score'] = (df['lwt_completed'] / (df['followers'] + 1)) * 10000

    categorical_cols = ['social_type', 'tier', 'audience_1_country', 'country', 'language']
    for col in categorical_cols:
        if col in df.columns:
            df[col] = df[col].fillna('Unknown')

    if 'is_verified' in df.columns:
        df['is_verified'] = df['is_verified'].map({'TRUE': True, 'FALSE': False, True: True, False: False}).fillna(
            False)
    return df


df = load_data()

# 4. SIDEBAR - GLOBAL FILTERS
st.sidebar.title("💎 Filters")
st.sidebar.caption("Use filters to refine creator segments")
platform_select = st.sidebar.multiselect("Social Platform", options=sorted(df['social_type'].unique()),
                                         default=df['social_type'].unique())
tier_select = st.sidebar.multiselect("Creator Tier", options=df['tier'].unique(), default=df['tier'].unique())
lang_select = st.sidebar.multiselect("Language", options=sorted(df['language'].unique()),
                                     default=df['language'].unique())
verified_status = st.sidebar.radio("Verified Status", options=["All", "Verified Only", "Not Verified Only"], index=0)

# Apply Filter Logic
filtered_df = df[
    (df['social_type'].isin(platform_select)) &
    (df['tier'].isin(tier_select)) &
    (df['language'].isin(lang_select))
    ]
if verified_status == "Verified Only":
    filtered_df = filtered_df[filtered_df['is_verified'] == True]
elif verified_status == "Not Verified Only":
    filtered_df = filtered_df[filtered_df['is_verified'] == False]

# 5. HEADER & DYNAMIC DATA SCOPE
st.title("🚀 Influur Creator Intelligence")

# This now uses filtered_df to update based on user selections
st.markdown(
    f'<div class="data-scope"><strong>Data Scope:</strong> Analyzing <strong>{len(filtered_df):,}</strong> profiles matching your filters.</div>',
    unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Creators", f"{filtered_df['user_id'].nunique():,}")
k2.metric("Total Reach", f"{filtered_df['followers'].sum():,.0f}")
k3.metric("Avg Engagement", f"{filtered_df['er (Engagement Rate)'].mean():.2%}")
k4.metric("Campaigns (LWT)", f"{int(filtered_df['lwt_completed'].sum()):,}")

st.divider()

# 6. NATIVE TABS
tab1, tab2, tab3, tab4 = st.tabs(["📊 Market Overview", "👥 Audience Insights", "🗂️ Directory", "💎 Strategic Benchmarks"])

# --- TAB 1: MARKET OVERVIEW ---
with tab1:
    # ROW 1: PLATFORM MIX & ENGAGEMENT BY PLATFORM
    st.subheader("Platform & Engagement Performance")
    r1_col1, r1_col2 = st.columns([1, 1.2])

    with r1_col1:
        # Platform Distribution (Pie)
        fig_pie = px.pie(filtered_df, names='social_type', hole=0.5,
                         color_discrete_sequence=['#007BFF', '#00D4FF'])
        fig_pie.update_layout(margin=dict(t=20, b=20, l=0, r=0))
        st.plotly_chart(fig_pie, use_container_width=True)
        st.caption("🔍 **Insight:** Comparison of creator volume between Instagram and TikTok.")

    with r1_col2:
        # Avg Engagement by Platform (Bar)
        p_er = filtered_df.groupby('social_type')['er (Engagement Rate)'].mean().reset_index()
        fig_p_er = px.bar(p_er, x='social_type', y='er (Engagement Rate)', color='social_type',
                          text_auto='.1%', color_discrete_sequence=['#007BFF', '#00D4FF'])
        fig_p_er.update_layout(showlegend=False, yaxis=dict(tickformat=".1%"), template="plotly_white", xaxis_title="")
        st.plotly_chart(fig_p_er, use_container_width=True)
        st.caption("📈 **Benchmark:** Average engagement rates categorized by social platform.")

    st.divider()

    # ROW 2: TIER ANALYSIS (ENHANCED COLOR & SPACING)
    st.subheader("Tier Performance & Distribution")
    tier_order = ["Nano Followers <10,000", "Micro Followers 10,000–100,000",
                  "Mid-tier Followers 100,000–500,000", "Macro Followers 500,000–1,000,000",
                  "Mega Followers >1,000,000"]

    r2_col1, r2_col2 = st.columns([1.2, 1])

    with r2_col1:
        # TIER DISTRIBUTION - Grouped Bar (Using Influur Blues)
        fig_tier_dist = px.histogram(filtered_df, x='tier', color='social_type', barmode='group',
                                     category_orders={"tier": tier_order},
                                     color_discrete_map={'Instagram': '#007BFF', 'Tiktok': '#00D4FF'},
                                     text_auto=True)
        fig_tier_dist.update_layout(
            template="plotly_white",
            xaxis_title="",
            yaxis_title="Total Creators",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_tier_dist, use_container_width=True)
        st.caption("📊 **Market Volume:** Distribution of Influur talent by follower size and platform.")

    with r2_col2:
        # ENGAGEMENT BY TIER - Color Gradient for "Pop"
        t_er = filtered_df.groupby('tier')['er (Engagement Rate)'].mean().reindex(tier_order).reset_index().dropna()

        # Applying a sequential color scale so it looks high-end
        fig_t_er = px.bar(t_er, x='tier', y='er (Engagement Rate)',
                          color='er (Engagement Rate)',
                          color_continuous_scale="Blues",
                          text_auto='.1%')

        fig_t_er.update_layout(
            yaxis=dict(tickformat=".1%", title="Avg ER%"),
            xaxis=dict(title="", tickmode='array',
                       tickvals=tier_order,
                       # Shorten labels for the axis only
                       ticktext=["Nano", "Micro", "Mid-tier", "Macro", "Mega"]),
            template="plotly_white",
            coloraxis_showscale=False  # Hide the side color bar for a cleaner look
        )
        st.plotly_chart(fig_t_er, use_container_width=True)
        st.caption("🎯 **Efficiency Benchmark:** Average engagement rates across creator sizes.")

    st.divider()

    # ROW 3: STRATEGIC LANGUAGE FOCUS (TOP 7)
    st.subheader("Primary Language Markets")

    # Filter for Top 7 for maximum clarity
    top_7_langs = filtered_df['language'].value_counts().head(7).reset_index()
    top_7_langs.columns = ['Language', 'Creator Count']

    # Create a clean, sorted horizontal bar chart
    fig_lang = px.bar(
        top_7_langs,
        x='Creator Count',
        y='Language',
        orientation='h',
        text_auto=',',  # Shows the exact count on the bar
        color='Creator Count',
        color_continuous_scale='Blues'
    )

    fig_lang.update_layout(
        template="plotly_white",
        yaxis={'categoryorder': 'total ascending'},  # Biggest at the top
        xaxis_title="Total Creators",
        yaxis_title="",
        coloraxis_showscale=False,
        margin=dict(l=0, r=20, t=10, b=10),
        xaxis=dict(showgrid=True, gridcolor='rgba(200, 200, 200, 0.2)')
    )

    st.plotly_chart(fig_lang, use_container_width=True)
    st.caption(
        "🌐 **Market Focus:** Distribution of the top 7 languages. This highlights the core linguistic reach of the selected segment.")

# --- TAB 2: AUDIENCE INSIGHTS ---
with tab2:
    a1, a2 = st.columns([1, 2])
    with a1:
        st.subheader("Gender Mix")
        g_df = pd.DataFrame(
            {"Gender": ["Male", "Female"], "Val": [filtered_df['male'].mean(), filtered_df['female'].mean()]})
        st.plotly_chart(px.pie(g_df, names="Gender", values="Val", hole=0.4,
                               color_discrete_map={"Male": "#007BFF", "Female": "#FF4B4B"}), use_container_width=True)
        st.caption("Average audience gender split.")
    with a2:
        st.subheader("Age Demographics")
        age_avgs = filtered_df[['under_18', 'age_18_24', 'age_25_35', 'age_35_45']].mean().reset_index()
        age_avgs.columns = ['Age', 'Pct']
        age_avgs['Age'] = age_avgs['Age'].str.replace('age_', '').str.replace('_', '-')
        st.plotly_chart(px.bar(age_avgs, x='Age', y='Pct', text_auto='.1%', color_discrete_sequence=['#007BFF']),
                        use_container_width=True)
        st.caption("Primary audience age brackets.")

    st.subheader("Top Audience Countries")
    top_c = filtered_df[filtered_df['audience_1_country'] != 'Unknown']['audience_1_country'].value_counts().head(
            15).reset_index()
    st.plotly_chart(px.bar(top_c, x='count', y='audience_1_country', orientation='h', color='count'),
                    use_container_width=True)

# --- TAB 3: DIRECTORY & EXPORT ---
with tab3:
    st.subheader("Talent Search & Export")

    # NEW: Advanced Search Controls
    s_col1, s_col2 = st.columns([1, 2])
    with s_col1:
        search_mode = st.selectbox("Search By:",
                                   options=["User ID", "Country", "Tier", "Language"])
    with s_col2:
        search_q = st.text_input(f"🔍 Enter {search_mode}...", placeholder="Start typing...")

    # Data Setup
    display_cols = ['user_id', 'social_type', 'tier', 'followers', 'er (Engagement Rate)', 'lwt_completed',
                    'efficiency_score', 'country', 'language']
    table_df = filtered_df[display_cols]

    # Dynamic Filtering Logic
    if search_q:
        search_map = {
            "User ID": "user_id",
            "Country": "country",
            "Tier": "tier",
            "Language": "language"
        }
        col_to_search = search_map[search_mode]
        # Case-insensitive search for text columns
        table_df = table_df[table_df[col_to_search].astype(str).str.contains(search_q, case=False, na=False)]

    st.dataframe(
        table_df.head(1000).style.format({
            'er (Engagement Rate)': '{:.2%}',
            'followers': '{:,.0f}',
            'efficiency_score': '{:.2f}'
        }),
        use_container_width=True,
        height=450
    )

    st.caption(
        f"💡 **Ninja Tip:** Showing top {len(table_df.head(1000))} results matching '{search_q}' in {search_mode}.")

    st.markdown("---")
    st.download_button(
        "📥 Download Filtered List (CSV)",
        data=table_df.to_csv(index=False).encode('utf-8'),
        file_name="influur_talent_export.csv",
        mime="text/csv"
    )

# --- TAB 4: NINJA PRO TOOLS ---
with tab4:
    st.header("Executive Leaderboards")
    l1, l2 = st.columns(2)
    with l1:
        st.subheader("Top Engagement")
        st.table(filtered_df.nlargest(10, 'er (Engagement Rate)')[
                     ['user_id', 'social_type', 'er (Engagement Rate)']].style.format(
            {'er (Engagement Rate)': '{:.2%}'}))
    with l2:
        st.subheader("Top Efficiency", help="Efficiency = (Campaigns Completed / Followers) * 10,000. Higher scores indicate creators who deliver high campaign volume relative to their audience size.")
        st.table(filtered_df.nlargest(10, 'efficiency_score')[['user_id', 'social_type', 'efficiency_score']].style.format({'efficiency_score': '{:.2f}'}))

    st.divider()
    st.subheader("🗺️ Global Reach Heatmap")
    map_data = filtered_df[filtered_df['audience_1_country'] != 'Unknown'][
        'audience_1_country'].value_counts().reset_index()
    map_data.columns = ['Country', 'Creators']
    st.plotly_chart(px.choropleth(map_data, locations="Country", locationmode='country names', color="Creators",
                                  color_continuous_scale="Blues"), use_container_width=True)