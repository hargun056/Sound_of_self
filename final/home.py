# 🎧 Streamlit Music Dashboard — Premium Version
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import lyricsgenius
from textblob import TextBlob
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

st.set_page_config(layout="wide", page_title="Music Insights 🎧")

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_csv("newfile.csv")
    df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
    return df.dropna(subset=['release_date'])

df = load_data()

# Initialize Genius API
genius_api_key = os.getenv("GENIUS_API_KEY", "")
if genius_api_key:
    genius = lyricsgenius.Genius(genius_api_key)
else:
    genius = None
    st.warning("⚠️ Genius API key not found. Lyrics features will be disabled. Please set GENIUS_API_KEY in your .env file.")

# Sidebar
with st.sidebar:
    st.image("new.png", width=500)
    st.markdown("<h2 style='color:#1DB954;'>🎧 Music Dashboard</h2><hr style='border-color:#444;'>", unsafe_allow_html=True)
    
    
    
    page = st.radio("🚀 Navigate", ["🏠 Home", "📖 About", "🎚️ Filter", "📊 EDA", "📁 Dataset", "🎤 Lyrics & Sentiment","🔎 Insights"])
    # Navigation to other app
    st.markdown("---")
    st.markdown("### 🔄 Switch Dashboard")
    st.markdown('<p style="font-size: 0.9em; color: #888;">Navigate to other dashboards</p>', unsafe_allow_html=True)
    if st.button("📊 Spotify Analysis Dashboard", use_container_width=True, type="secondary", help="Click to open the Spotify Data Analysis dashboard"):
        st.switch_page("pages/1_Spotify_Analysis.py")
    st.markdown("---")

# Page Styling (Global)
st.markdown("""
<style>
    h1, h2, h3, h4, h5, h6, p {
        color: #FFFFFF;
    }
</style>
""", unsafe_allow_html=True)

# Home Page
if page == "🏠 Home":
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)),
                    url('https://images.unsplash.com/photo-1587825140708-dfaf72ae4b04');
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    .pulse-text {
        font-size: 64px;
        font-weight: bold;
        color: #1DB954;
        text-align: center;
        animation: pulse 2s infinite;
        text-shadow: 0 0 10px #1DB954, 0 0 20px #1DB954;
    }
    @keyframes pulse {
        0% { text-shadow: 0 0 5px #1DB954; }
        50% { text-shadow: 0 0 20px #1DB954; }
        100% { text-shadow: 0 0 5px #1DB954; }
    }
    </style>
    """, unsafe_allow_html=True)
    st.title("🏠 Home")
    st.markdown("<div class='pulse-text'>🎧 Turn Sound into Insights</div><br><br>", unsafe_allow_html=True)
    st.image("https://cdn.dribbble.com/users/502130/screenshots/15413524/media/e7f5f4314212f4b5ee38e2ceff9c40ee.gif", use_container_width=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("### 🎼 What This App Does")
        st.markdown("- Analyze audio features\n- Explore music trends\n- Visual storytelling")
    with col2:
        st.markdown("### 🔍 Key Features")
        st.markdown("- Filters, Charts, EDA\n- Sentiment via lyrics\n- Radar comparisons")
    with col3:
        st.markdown("### 🎉 Fun Music Facts")
        st.markdown(f"- Songs: **{len(df)}**\n- Artists: **{df['artist'].nunique()}**\n- Avg Tempo: **{df['tempo'].mean():.1f} BPM**")

    st.markdown("---")
    st.markdown("### 📈 Sneak Peek: Song Releases Over Time")
    timeline = df['release_date'].dt.year.value_counts().sort_index()
    fig = px.area(x=timeline.index, y=timeline.values, labels={'x': 'Year', 'y': 'Tracks Released'}, template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### 🧠 Quick Stats")
    c1, c2, c3= st.columns(3)
    c1.metric("🎧 Albums", df['album'].nunique())
    c2.metric("🎼 Danceability", f"{df['danceability'].mean():.2f}")
    c3.metric("🔥 Popularity Max", df['popularity'].max())

# About Page
elif page == "📖 About":
    st.markdown("""
    <style>.stApp {
        background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)),
                    url('https://64.media.tumblr.com/56270d5860f30d3c77986390ec2e190d/tumblr_o0nvgpEaG51qlwx02o1_500.gif');
        background-size: cover; background-attachment: fixed;
    }</style>
    """, unsafe_allow_html=True) 
    st.title("📖 About This Dashboard")
    st.markdown("""
    This dashboard empowers you to:
    - 🎵 Explore global music metadata
    - 📊 Visualize trends by year, genre, mood
    - 🔍 Analyze features like energy, valence, tempo
    - 🎤 Fetch lyrics and analyze emotions with sentiment
    """)
    st.subheader("🔍 Preview")
    st.dataframe(df.head(10))

# Filter Page
if page == "🎚️ Filter":
    st.markdown("""
    <style>.stApp {
        background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)),
                    url('https://giffiles.alphacoders.com/173/173171.gif');
        background-size: cover; background-attachment: fixed;
    }</style>
    """, unsafe_allow_html=True) 
    st.title("🎚️ Advanced Music Filter")
    col1, col2 = st.columns(2)

    with col1:
        artist = st.multiselect("🎤 Artist", sorted(df['artist'].unique()))
        key = st.multiselect("🎼 Key", sorted(df['key'].unique()))
        mode = st.radio("🎶 Mode", ["All", 0, 1], horizontal=True)
        date_range = st.date_input("📅 Date Range", [df['release_date'].min(), df['release_date'].max()])

    with col2:
        pop_range = st.slider("🔥 Popularity", 0, 100, (50, 100))
        energy = st.slider("⚡ Energy", 0.0, 1.0, (0.3, 1.0))
        dance = st.slider("💃 Danceability", 0.0, 1.0, (0.3, 1.0))
        valence = st.slider("😊 Valence (Mood)", 0.0, 1.0, (0.2, 0.8))
        duration = st.slider("🕐 Duration (ms)", int(df.duration.min()), int(df.duration.max()), (100000, 300000))

    filtered = df[
        df['popularity'].between(*pop_range) &
        df['energy'].between(*energy) &
        df['danceability'].between(*dance) &
        df['valence'].between(*valence) &
        df['duration'].between(*duration) &
        df['release_date'].between(*pd.to_datetime(date_range))
    ]
    if artist:
        filtered = filtered[filtered['artist'].isin(artist)]
    if key:
        filtered = filtered[filtered['key'].isin(key)]
    if mode != "All":
        filtered = filtered[filtered['mode'] == int(mode)]

    st.success(f"🎼 {len(filtered)} tracks found")
    st.dataframe(filtered)
    st.download_button("⬇️ Download Filtered Data", filtered.to_csv(index=False), "filtered_music.csv")


# EDA Page
elif page == "📊 EDA":
    st.markdown("""
    <style>.stApp {
        background: linear-gradient(rgba(0,0,0,0.8), rgba(0,0,0,0.8)),
                    url('https://images.pexels.com/photos/164934/pexels-photo-164934.jpeg');
        background-size: cover; background-attachment: fixed;
    }</style>
    """, unsafe_allow_html=True)

    st.title("📊 Exploratory Data Analysis")
    st.markdown("<h5 style='color:#1DB954;'>Visualize the rhythm of your dataset 🎶 with trends, distributions, comparisons & patterns</h5>", unsafe_allow_html=True)

    tabs = st.tabs(["🎵 Trends", "🔢 Distributions", "🌟 Top Rankings", "🔄 Feature Scatter", "🧰 Correlation Matrix", "🎼 Genre Analysis"])

    # 🎵 Trends Tab
    with tabs[0]:
        st.subheader("📅 Songs Released Over Time")
        timeline = df['release_date'].dt.year.value_counts().sort_index()
        fig = px.area(
            x=timeline.index,
            y=timeline.values,
            title="🎼 Annual Song Release Trend",
            labels={'x': 'Year', 'y': 'Tracks Released'},
            template='plotly_dark',
            color_discrete_sequence=px.colors.sequential.Magenta
        )
        fig.update_traces(mode="lines+markers", line_shape="spline")
        fig.update_layout(margin=dict(t=40, b=40))
        st.plotly_chart(fig, use_container_width=True)

    # 🔢 Distributions Tab
    with tabs[1]:
        st.subheader("📈 Audio Feature Distributions")
        features_to_compare = st.multiselect("🎚️ Select Features to Compare", 
            ['energy', 'valence', 'danceability', 'acousticness', 'instrumentalness', 'speechiness'], 
            default=['energy', 'danceability']
        )
        for feat in features_to_compare:
            fig = px.histogram(
                df, x=feat, nbins=30,
                title=f"📊 Distribution of {feat.title()}",
                template="plotly_dark",
                color_discrete_sequence=px.colors.sequential.Sunset
            )
            fig.update_layout(margin=dict(t=50, b=40))
            st.plotly_chart(fig, use_container_width=True)

    # 🌟 Top Rankings Tab
    with tabs[2]:
        st.subheader("🌟 Top Artists by Feature")
        ranking_type = st.selectbox("🏅 Rank by", ['popularity', 'energy', 'valence', 'danceability'])
        top_artists = df.groupby('artist')[ranking_type].mean().sort_values(ascending=False).head(10)
        fig = px.bar(
            top_artists,
            x=top_artists.index,
            y=top_artists.values,
            labels={'x': 'Artist', 'y': f'Avg {ranking_type.title()}'},
            color=top_artists.values,
            color_continuous_scale='Agsunset',
            title=f"🔝 Top 10 Artists by {ranking_type.title()}",
            template="plotly_dark"
        )
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    # 🔄 Feature Scatter Tab
    with tabs[3]:
        st.subheader("🎯 Feature Comparisons")

        st.markdown("🔍 **Danceability vs Valence** — Color by Popularity")
        fig2 = px.scatter(
            df, x='danceability', y='valence', color='popularity',
            hover_data=['title', 'artist'],
            color_continuous_scale='Turbo',
            template='plotly_dark'
        )
        fig2.update_layout(margin=dict(t=20, b=30))
        st.plotly_chart(fig2, use_container_width=True)

        st.markdown("🔊 **Acousticness vs Loudness** — Color by Energy")
        fig3 = px.scatter(
            df, x='acousticness', y='loudness', color='energy',
            hover_data=['title', 'artist'],
            color_continuous_scale='Inferno',
            template='plotly_dark'
        )
        fig3.update_layout(margin=dict(t=20, b=30))
        st.plotly_chart(fig3, use_container_width=True)

    # 🧰 Correlation Matrix Tab
    with tabs[4]:
        st.subheader("📡 Audio Feature Correlation")
        corr = df.select_dtypes(include='number').corr()
        fig4 = px.imshow(
            corr,
            text_auto=".2f",
            color_continuous_scale='Cividis',
            title="🧠 Correlation Matrix of Audio Features",
            template='plotly_dark'
        )
        fig4.update_layout(margin=dict(t=50, b=40))
        st.plotly_chart(fig4, use_container_width=True)

    # 🎼 Genre Proxy Analysis Tab
    with tabs[5]:
        st.subheader("🎼 Album-Level Feature Insights")
        genre_stats = df.groupby('album')[['energy', 'valence', 'danceability', 'popularity']].mean()
        genre_stats = genre_stats.sort_values('popularity', ascending=False).head(10)

        fig5 = px.bar(
            genre_stats,
            x=genre_stats.index,
            y=['energy', 'valence', 'danceability', 'popularity'],
            barmode='group',
            title="🎤 Top 10 Albums by Audio Features",
            labels={'value': 'Avg Score', 'album': 'Album'},
            template='plotly_dark',
            color_discrete_sequence=px.colors.sequential.Sunsetdark
        )
        fig5.update_layout(xaxis_tickangle=-35, margin=dict(t=50, b=50))
        st.plotly_chart(fig5, use_container_width=True)




# Dataset Page
elif page == "📁 Dataset":
    st.markdown("""
    <style>.stApp {
        background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)),
                    url('https://media.istockphoto.com/id/894058154/photo/musical-instruments.jpg?s=612x612&w=0&k=20&c=uB0TFyqeY1wu1BPyH2EB7NMoOCaSb86pk7YNQ5QVCGQ=');
        background-size: cover; background-attachment: fixed;
    }</style>
    """, unsafe_allow_html=True)

    st.title("📁 Full Dataset")
    st.dataframe(df)
    st.download_button("⬇️ Download Dataset", df.to_csv(index=False), "music_dataset.csv")

# Lyrics & Sentiment
elif page == "🎤 Lyrics & Sentiment":
    st.markdown("""
    <style>.stApp {
        background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)),
                    url('https://cdn.dribbble.com/userupload/24777404/file/original-7371fc0a0aa3cc7e00dc614a8d2b4071.gif');
        background-size: cover; background-attachment: fixed;
    }</style>
    """, unsafe_allow_html=True)
    st.title("🎤 Lyrics & Sentiment Analysis")
    st.write("This section contains the lyrics and sentiment analysis of the songs in the dataset.")

    song_title = st.text_input("🎵 Enter Song Title")
    artist_name = st.text_input("👤 Enter Artist Name")

    if st.button("🔍 Get Lyrics & Mood"):
        if not genius:
            st.error("❌ Genius API key is not configured. Please set GENIUS_API_KEY in your .env file.")
        elif song_title and artist_name:
            with st.spinner("Fetching from Genius..."):
                song = genius.search_song(song_title, artist_name)
                if song:
                    st.subheader(f"🎶 {song.title} by {song.artist}")
                    st.text_area("Lyrics", song.lyrics, height=300)

                    blob = TextBlob(song.lyrics)
                    polarity = blob.sentiment.polarity
                    subjectivity = blob.sentiment.subjectivity
                    mood = "😄 Positive" if polarity > 0.1 else "😢 Negative" if polarity < -0.1 else "😐 Neutral"

                    col1, col2, col3 = st.columns(3)
                    col1.metric("Mood", mood)
                    col2.metric("Polarity", f"{polarity:.2f}")
                    col3.metric("Subjectivity", f"{subjectivity:.2f}")
                else:
                    st.error("Lyrics not found. Try another track.")
        else:
            st.warning("Please enter both title and artist.")

elif page == "🔎 Insights":
    st.markdown("""
    <style>.stApp {
        background: linear-gradient(rgba(0,0,0,0.9), rgba(0,0,0,0.9)),
                    url('https://64.media.tumblr.com/c5f57b27df909e565dab5a84faa6ce33/tumblr_oltkz9tSqE1sky8woo1_500.gif');
        background-size: cover; background-attachment: fixed; background-position: right center;
    }</style>
    """, unsafe_allow_html=True)
    st.title("🔍 Track Insights")
    longest = df[df['duration'] == df['duration'].max()].iloc[0]
    most_dance = df[df['danceability'] == df['danceability'].max()].iloc[0]
    most_energy = df[df['energy'] == df['energy'].max()].iloc[0]
    top_popular = df[df['popularity'] == df['popularity'].max()].iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🕒 Longest Song", longest['title'])
    c2.metric("💃 Most Danceable", most_dance['title'])
    c3.metric("⚡ Most Energetic", most_energy['title'])
    c4.metric("🔥 Highest Popularity", top_popular['title'])

    st.markdown("---")
    st.subheader("📊 Radar Chart: Audio Profile Comparison")
    songs = st.multiselect("Compare Songs", df['title'].unique()[:50], default=df['title'].unique()[:2])
    radar_df = df[df['title'].isin(songs)][['title', 'energy', 'valence', 'danceability', 'acousticness']]
    fig_radar = go.Figure()
    for _, row in radar_df.iterrows():
        fig_radar.add_trace(go.Scatterpolar(r=row[1:].values, theta=row.index[1:], fill='toself', name=row['title']))
    fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1])), showlegend=True)
    st.plotly_chart(fig_radar, use_container_width=True)

