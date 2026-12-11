import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="ILO Survey Analytics Dashboard (20 Charts)", layout="wide")
st.title("📊 Ultimate ILO Survey Dashboard - 20 Dynamic Charts")

import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(
    BASE_DIR,
    "API_ILO_country_YU (1).csv"
)

df = pd.read_csv(file_path)

@st.cache_data
def load_and_preprocess():
    df = pd.read_csv(file_path)
    data = df.copy()
    data.drop_duplicates(inplace=True)
    data.columns = data.columns.astype(str).str.strip()
    data['Country Name'] = data['Country Name'].astype('string').str.strip()
    data['Country Code'] = data['Country Code'].astype('string').str.strip()
    year_cols = [col for col in data.columns if col.isdigit()]
    for col in year_cols:
        data[col] = pd.to_numeric(data[col], errors='coerce')
    data.dropna(subset=['Country Name', 'Country Code'], inplace=True)
    
    # Convert wide to long
    long_format = data.melt(
        id_vars=['Country Name', 'Country Code'],
        value_vars=year_cols,
        var_name='Year',
        value_name='Value'
    )
    long_format['Year'] = long_format['Year'].astype(int)
    return data, long_format, year_cols

try:
    data, long_df, year_columns = load_and_preprocess()

    # Sidebar Controllers
    st.sidebar.header("Dashboard Controls")
    all_countries = sorted(long_df['Country Name'].unique())
    selected_countries = st.sidebar.multiselect(
        "Select Countries to Compare (Tabs 1 & 5)",
        options=all_countries,
        default=['Bangladesh', 'India', 'Pakistan', 'Nepal', 'Sri Lanka', 'Bhutan']
    )
    selected_year = st.sidebar.selectbox("Select Focus Year (Tabs 2 & 3)", options=year_columns, index=len(year_columns)-1)

    # Creating Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 1. Trends & Progress (5 Charts)",
        "🏆 2. Rankings & Breakdown (5 Charts)",
        "📦 3. Statistical Distributions (4 Charts)",
        "🔥 4. Relationships & Heatmaps (3 Charts)",
        "⭐ 5. Advanced & Multi-Metric (3 Charts)"
    ])

    # ================= TAB 1 =================
    with tab1:
        st.header("Trends & Progress Analytics")
        col1, col2 = st.columns(2)
        
        with col1:
            # Chart 1: Line Chart for Selected Countries
            st.subheader("1. Selected Countries Yearly Trends")
            if selected_countries:
                filt = long_df[long_df['Country Name'].isin(selected_countries)]
                fig1 = px.line(filt, x='Year', y='Value', color='Country Name', markers=True, template='plotly_white')
                st.plotly_chart(fig1, use_container_width=True)
            else:
                st.info("Select countries in the sidebar to display this chart.")

            # Chart 2: YoY Percentage Change of Mean Global Score
            st.subheader("2. YoY Global Mean Percentage Change")
            mean_yearly = long_df.groupby('Year')['Value'].mean().reset_index()
            mean_yearly['YoY Change %'] = mean_yearly['Value'].pct_change() * 100
            fig2 = px.bar(mean_yearly.dropna(), x='Year', y='YoY Change %', text_auto='.2f', color='YoY Change %', color_continuous_scale='RdYlGn', template='plotly_white')
            st.plotly_chart(fig2, use_container_width=True)

            # Chart 3: Max vs Min Score Range per Year
            st.subheader("3. Survey Score Envelope (Max vs Min Range)")
            envelope = long_df.groupby('Year')['Value'].agg(['min', 'max']).reset_index()
            fig3 = go.Figure()
            fig3.add_trace(go.Scatter(x=envelope['Year'], y=envelope['max'], mode='lines', name='Max Value', line_color='crimson'))
            fig3.add_trace(go.Scatter(x=envelope['Year'], y=envelope['min'], mode='lines', name='Min Value', line_color='royalblue', fill='tonexty'))
            fig3.update_layout(template='plotly_white', xaxis_title='Year', yaxis_title='Score Range')
            st.plotly_chart(fig3, use_container_width=True)

        with col2:
            # Chart 4: Filled Area Chart for Global Average Trend
            st.subheader("4. Global Survey Score Cumulative Trend")
            fig4 = px.area(mean_yearly, x='Year', y='Value', title='Global Mean Score Progression', template='plotly_white')
            st.plotly_chart(fig4, use_container_width=True)

            # Chart 5: Peak Performance Years
            st.subheader("5. Distribution of Peak Scoring Years per Country")
            idx_max = long_df.groupby('Country Name')['Value'].idxmax()
            peak_years = long_df.loc[idx_max]
            fig5 = px.strip(peak_years, x='Year', y='Value', color='Year', title='Values during Peak Years', template='plotly_white')
            st.plotly_chart(fig5, use_container_width=True)

    # ================= TAB 2 =================
    with tab2:
        st.header("Rankings & Comparisons")
        col1, col2 = st.columns(2)
        
        with col1:
            # Chart 6: Top 20 Countries
            st.subheader("6. Top 20 Countries")
            top_20 = data.nlargest(20, selected_year)
            fig6 = px.bar(top_20, x=selected_year, y='Country Name', orientation='h', color=selected_year, color_continuous_scale='Viridis', template='plotly_white')
            fig6.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig6, use_container_width=True)

            # Chart 7: Volatility Index (Standard Deviation)
            st.subheader("7. Most Volatile Countries (Highest SD)")
            data['Standard_Deviation'] = data[year_columns].std(axis=1)
            most_volatile = data.nlargest(10, 'Standard_Deviation')
            fig7 = px.bar(most_volatile, x='Country Name', y='Standard_Deviation', color='Standard_Deviation', color_continuous_scale='Oranges', template='plotly_white')
            st.plotly_chart(fig7, use_container_width=True)

            # Chart 8: Stacked Cumulative Scores of Top 5
            st.subheader("8. Cumulative Comparative Values for Selected Countries")
            if selected_countries:
                fig8 = px.bar(long_df[long_df['Country Name'].isin(selected_countries)], x='Year', y='Value', color='Country Name', title='Stacked Score Contributions', template='plotly_white')
                st.plotly_chart(fig8, use_container_width=True)
            else:
                st.info("Select countries to display cumulative stacked bar chart.")

        with col2:
            # Chart 9: Bottom 20 Countries
            st.subheader("9. Bottom 20 Countries")
            bottom_20 = data.dropna(subset=[selected_year]).nsmallest(20, selected_year)
            fig9 = px.bar(bottom_20, x=selected_year, y='Country Name', orientation='h', color=selected_year, color_continuous_scale='Blues', template='plotly_white')
            fig9.update_layout(yaxis={'categoryorder':'total descending'})
            st.plotly_chart(fig9, use_container_width=True)

            # Chart 10: Selected Country Composition Share
            st.subheader("10. Selected Country Composition")
            if selected_countries:
                pie_data = long_df[(long_df['Country Name'].isin(selected_countries)) & (long_df['Year'] == int(selected_year))]
                fig10 = px.pie(pie_data, names='Country Name', values='Value', hole=0.4, title=f'Score Distribution Share ({selected_year})', template='plotly_white')
                st.plotly_chart(fig10, use_container_width=True)
            else:
                st.info("Select countries to view donut distribution share.")

    # ================= TAB 3 =================
    with tab3:
        st.header("Statistical Distributions")
        col1, col2 = st.columns(2)
        
        with col1:
            # Chart 11: Boxplot distribution
            st.subheader("11. Year-wise Box Plot Distributions")
            fig11 = px.box(long_df, x='Year', y='Value', color='Year', template='plotly_white')
            st.plotly_chart(fig11, use_container_width=True)

            # Chart 12: Distribution Violin Plot
            st.subheader("12. Probability Density Violin Spread")
            fig12 = px.violin(long_df, x='Year', y='Value', color='Year', box=True, points='all', template='plotly_white')
            st.plotly_chart(fig12, use_container_width=True)

        with col2:
            # Chart 13: Histogram distribution for selected year
            st.subheader(f"13. Histogram Distribution for {selected_year}")
            fig13 = px.histogram(data, x=selected_year, nbins=30, marginal='rug', color_discrete_sequence=['teal'], template='plotly_white')
            st.plotly_chart(fig13, use_container_width=True)

            # Chart 14: Cumulative Frequency Distribution
            st.subheader(f"14. Cumulative Score Distribution ({selected_year})")
            fig14 = px.histogram(data, x=selected_year, cumulative=True, nbins=30, color_discrete_sequence=['indigo'], template='plotly_white')
            st.plotly_chart(fig14, use_container_width=True)

    # ================= TAB 4 =================
    with tab4:
        st.header("Relationships & Heatmaps")
        col1, col2 = st.columns(2)
        
        with col1:
            # Chart 15: Year-wise Correlation Heatmap
            st.subheader("15. Year-to-Year Correlation Heatmap")
            corr_matrix = data[year_columns].corr()
            fig15 = px.imshow(corr_matrix, text_auto='.2f', color_continuous_scale='RdBu_r', template='plotly_white')
            st.plotly_chart(fig15, use_container_width=True)

            # Chart 16: Inter-Year Scatter Relationships
            first_year = year_columns[0]
            last_year = year_columns[-1]
            st.subheader(f"16. Scatter: {first_year} vs {last_year} Performance Comparison")
            fig16 = px.scatter(data, x=first_year, y=last_year, trendline='ols', hover_name='Country Name', color='Standard_Deviation', template='plotly_white')
            st.plotly_chart(fig16, use_container_width=True)

        with col2:
            # Chart 17: Scatter Plot Matrix (Pair Plot equivalent)
            st.subheader("17. Global Spline Multi-Relationship Graph")
            fig17 = px.scatter_matrix(data, dimensions=year_columns[:3], color='Standard_Deviation', template='plotly_white')
            st.plotly_chart(fig17, use_container_width=True)

    # ================= TAB 5 =================
    with tab5:
        st.header("Advanced & Multi-Metric Insights")
        col1, col2 = st.columns(2)
        
        with col1:
            # Chart 18: Survey Value Funnel Distribution
            st.subheader("18. Average Score Performance Funnel Ranges")
            avg_scores = data[year_columns].mean(axis=1)
            funnel_categories = pd.cut(avg_scores, bins=[0, 10, 25, 40, 100], labels=['Low (<10)', 'Medium-Low (10-25)', 'Medium-High (25-40)', 'High (>40)'])
            funnel_data = funnel_categories.value_counts().reset_index()
            funnel_data.columns = ['Score Bracket', 'Country Count']
            fig18 = px.funnel(funnel_data, x='Country Count', y='Score Bracket', color='Score Bracket', template='plotly_white')
            st.plotly_chart(fig18, use_container_width=True)

            # Chart 19: Mean vs Standard Deviation (Bubble Analysis)
            st.subheader("19. Growth Mean vs Stability (Standard Deviation)")
            data['Overall_Mean'] = data[year_columns].mean(axis=1)
            fig19 = px.scatter(data, x='Overall_Mean', y='Standard_Deviation', size='Overall_Mean', color='Country Name', hover_name='Country Name', template='plotly_white')
            fig19.update_layout(showlegend=False)
            st.plotly_chart(fig19, use_container_width=True)

        with col2:
            # Chart 20: Dial indicator / Gauge chart
            st.subheader("20. KPI Indicator Gauge (First Selected Country)")
            if selected_countries:
                target_country = selected_countries[0]
                country_score = data[data['Country Name'] == target_country][selected_year].values[0]
                fig20 = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = country_score,
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': f"{target_country} Survey Score in {selected_year}"},
                    gauge = {'axis': {'range': [0, 100]},
                             'bar': {'color': "darkblue"}}
                ))
                fig20.update_layout(template='plotly_white')
                st.plotly_chart(fig20, use_container_width=True)
            else:
                st.info("Select countries to display individual KPI indicator gauge.")

except Exception as e:
    st.error(f"An error occurred setting up the 20-chart dashboard: {e}")
