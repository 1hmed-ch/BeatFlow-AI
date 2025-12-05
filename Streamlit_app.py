
import streamlit as st
import pandas as pd
import pickle
import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import time

# ==========================================
# 1. PAGE CONFIGURATION & CUSTOM CSS
# ==========================================
st.set_page_config(
    page_title="BeatFlow AI - Music Recommendation System",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS with Modern Design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');

    /* Main Background with Gradient */
    .stApp {
        background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
        color: #FFFFFF;
        font-family: 'Poppins', sans-serif;
    }

    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Animated Header with Glow Effect */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700;
        font-size: 4rem;
        margin-bottom: 10px;
        text-align: center;
        animation: glow 2s ease-in-out infinite alternate;
        letter-spacing: 2px;
    }

    @keyframes glow {
        from {
            filter: drop-shadow(0 0 20px rgba(102, 126, 234, 0.5));
        }
        to {
            filter: drop-shadow(0 0 30px rgba(118, 75, 162, 0.8));
        }
    }

    .subtitle {
        color: #b3b3b3;
        font-size: 1.4rem;
        margin-bottom: 40px;
        text-align: center;
        font-weight: 300;
        letter-spacing: 1px;
    }

    /* Hero Section */
    .hero-section {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        border-radius: 20px;
        padding: 40px;
        margin-bottom: 40px;
        border: 1px solid rgba(102, 126, 234, 0.2);
        backdrop-filter: blur(10px);
    }

    /* Enhanced Card Styling */
    .song-card {
        background: linear-gradient(135deg, rgba(24, 24, 24, 0.95) 0%, rgba(40, 40, 40, 0.95) 100%);
        border-radius: 16px;
        padding: 20px;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        margin-bottom: 20px;
        height: 100%;
        border: 2px solid transparent;
        position: relative;
        overflow: hidden;
    }

    .song-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        opacity: 0;
        transition: opacity 0.4s ease;
        border-radius: 16px;
    }

    .song-card:hover::before {
        opacity: 1;
    }

    .song-card:hover {
        transform: translateY(-10px) scale(1.02);
        box-shadow: 0 20px 40px rgba(102, 126, 234, 0.3);
        border-color: rgba(102, 126, 234, 0.5);
    }

    .song-img {
        border-radius: 12px;
        width: 100%;
        aspect-ratio: 1;
        object-fit: cover;
        box-shadow: 0 8px 16px rgba(0,0,0,0.6);
        margin-bottom: 16px;
        transition: transform 0.4s ease;
    }

    .song-card:hover .song-img {
        transform: scale(1.05);
    }

    .song-title {
        font-weight: 700;
        font-size: 1.1rem;
        color: white;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        margin-bottom: 6px;
        position: relative;
        z-index: 1;
    }

    .song-artist {
        font-size: 0.9rem;
        color: #b3b3b3;
        position: relative;
        z-index: 1;
        margin-bottom: 10px;
    }

    .match-score {
        margin-top: 12px;
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        box-shadow: 0 4px 10px rgba(102, 126, 234, 0.4);
        position: relative;
        z-index: 1;
    }

    /* Search Section Enhancement */
    .search-container {
        background: rgba(30, 30, 30, 0.6);
        padding: 30px;
        border-radius: 20px;
        margin-bottom: 30px;
        border: 1px solid rgba(102, 126, 234, 0.2);
        backdrop-filter: blur(10px);
    }

    /* Custom Streamlit Widgets */
    .stSelectbox > div > div {
        background-color: #2a2a2a;
        color: white;
        border: 2px solid rgba(102, 126, 234, 0.3);
        border-radius: 12px;
        padding: 1px;
        font-size: 1rem;
    }

    .stSelectbox > div > div:hover {
        border-color: rgba(102, 126, 234, 0.6);
    }

    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 8px 28px;
        border-radius: 30px;
        font-weight: 700;
        transition: all 0.3s ease;
        width: 100%;
        font-size: 1rem;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
        letter-spacing: 0.5px;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(118, 75, 162, 0.6);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }

    /* Sidebar Enhancement */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
        border-right: 1px solid rgba(102, 126, 234, 0.2);
    }

    [data-testid="stSidebar"] .stSlider {
        padding: 10px 0;
    }

    /* Section Headers */
    .section-header {
        font-size: 2rem;
        font-weight: 700;
        margin: 30px 0 20px 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    /* Stats Cards */
    .stat-card {
        background: rgba(30, 30, 30, 0.6);
        padding: 15px;
        border-radius: 12px;
        border: 1px solid rgba(102, 126, 234, 0.2);
        margin: 10px 0;
        backdrop-filter: blur(10px);
    }

    .stat-number {
        font-size: 2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .stat-label {
        color: #b3b3b3;
        font-size: 0.9rem;
        margin-top: 5px;
    }

    /* Divider */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(102, 126, 234, 0.5), transparent);
        margin: 30px 0;
    }

    /* Loading Animation */
    .stSpinner > div {
        border-top-color: #667eea !important;
    }

    /* Info Box */
    .stInfo {
        background: rgba(102, 126, 234, 0.1);
        border-left: 4px solid #667eea;
        border-radius: 8px;
    }

    /* Feature Badge */
    .feature-badge {
        display: inline-block;
        padding: 8px 16px;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%);
        border-radius: 20px;
        font-size: 0.85rem;
        margin: 5px;
        border: 1px solid rgba(102, 126, 234, 0.3);
    }

    /* Results Grid Enhancement */
    .results-intro {
        text-align: center;
        padding: 20px;
        margin-bottom: 30px;
    }

    .selected-song {
        color: #667eea;
        font-weight: 700;
        font-size: 1.3rem;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 2. LOAD DATA & MODELS
# ==========================================
@st.cache_resource
def load_data():
    """Load the similarity matrix and dataframe efficiently"""
    model_path = 'models/'

    try:
        with open(os.path.join(model_path, 'similarity.pkl'), 'rb') as file:
            similarity = pickle.load(file)

        with open(os.path.join(model_path, 'df.pkl'), 'rb') as file:
            df = pickle.load(file)

        return df, similarity
    except FileNotFoundError:
        return None, None


df, similarity = load_data()


# ==========================================
# 3. SPOTIFY IMAGE FETCHING
# ==========================================
def get_song_album_cover_url(song_name, artist_name):
    CLIENT_ID = ''
    CLIENT_SECRET = ''

    if CLIENT_ID == 'YOUR_SPOTIFY_CLIENT_ID':
        return "https://via.placeholder.com/600x600/667eea/FFFFFF?text=🎵"

    try:
        client_credentials_manager = SpotifyClientCredentials(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET
        )
        sp = spotipy.Spotify(client_credentials_manager=client_credentials_manager)

        search_query = f"track:{song_name} artist:{artist_name}"
        results = sp.search(q=search_query, type='track', limit=1)

        if results['tracks']['items']:
            track = results['tracks']['items'][0]
            return track['album']['images'][0]['url']
        else:
            return "https://via.placeholder.com/600x600/667eea/FFFFFF?text=No+Image"

    except Exception:
        return "https://via.placeholder.com/600x600/667eea/FFFFFF?text=Error"


# ==========================================
# 4. RECOMMENDATION LOGIC
# ==========================================
def recommend(song_name, num_recommendations=5):
    if df is None or similarity is None:
        return []

    song_matches = df[df['song'].str.lower() == song_name.lower()]

    if song_matches.empty:
        return []

    idx = song_matches.index[0]

    distances = sorted(
        list(enumerate(similarity[idx])),
        reverse=True,
        key=lambda x: x[1]
    )

    recommendations = []
    for i in distances[1:num_recommendations + 1]:
        song_idx = i[0]
        rec_song = df.iloc[song_idx]['song']
        rec_artist = df.iloc[song_idx]['artist']
        image_url = get_song_album_cover_url(rec_song, rec_artist)

        recommendations.append({
            'song': rec_song,
            'artist': rec_artist,
            'image': image_url,
            'score': round(i[1] * 100)
        })

    return recommendations


# ==========================================
# 5. LAYOUT & UI COMPONENTS
# ==========================================

# --- Sidebar ---
with st.sidebar:
    st.markdown("<br>", unsafe_allow_html=True)

    # Logo and Title
    col_logo, col_title = st.columns([1, 3])
    with col_logo:
        st.markdown("🎵", unsafe_allow_html=True)
    with col_title:
        st.markdown("### BeatFlow AI")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")

    # Settings Section
    st.markdown("#### ⚙️ Recommendation Settings")
    num_recs = st.slider(
        "Number of recommendations",
        min_value=4,
        max_value=20,
        value=8,
        step=4,
        help="Choose how many similar songs to discover"
    )

    st.markdown("---")

    # About Section
    st.markdown("#### 📖 About This System")
    st.markdown("""
    <div class='stat-card'>
        <div style='color: #b3b3b3; font-size: 0.9rem; line-height: 1.6;'>
        Advanced music recommendation engine powered by:
        <br><br>
        <span class='feature-badge'>🎼 Lyrics Analysis</span>
        <span class='feature-badge'>🎧 Audio Features</span>
        <span class='feature-badge'>🤖 ML Algorithm</span>
        <br><br>
        Using content-based filtering on the Million Song Dataset.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Stats Section
    if df is not None:
        st.markdown("---")
        st.markdown("#### 📊 Dataset Statistics")

        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-number'>{len(df):,}</div>
            <div class='stat-label'>Total Songs Indexed</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-number'>{df['artist'].nunique():,}</div>
            <div class='stat-label'>Unique Artists</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.caption("💡 Built with Streamlit & Machine Learning")

# --- Main Content ---

# Hero Header
st.markdown("""
<div class='hero-section'>
    <div class='main-header'>BeatFlow AI</div>
    <div class='subtitle'>🎵 Discover Your Next Favorite Song</div>
</div>
""", unsafe_allow_html=True)

if df is not None:
    # Search Container
    st.markdown("<div class='search-container'>", unsafe_allow_html=True)

    col1, col2 = st.columns([4, 1])
    with col1:
        song_list = df['song'].values
        selected_song = st.selectbox(
            "🔍 Select a song to start:",
            options=song_list,
            index=None,
            placeholder="Type or select a song name...",
            help="Choose any song from our database to get personalized recommendations"
        )
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        search_pressed = st.button("Get Recommendations", use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # Results Section
    if search_pressed and selected_song:
        # Loading animation
        with st.spinner('🎧 Analyzing musical DNA and finding perfect matches...'):
            time.sleep(0.5)  # Small delay for effect
            recommendations = recommend(selected_song, num_recs)

        if recommendations:
            st.markdown("---")

            # Results Header
            st.markdown(f"""
            <div class='results-intro'>
                <div class='section-header'>Your Personalized Playlist</div>
                <div style='color: #b3b3b3; font-size: 1.1rem;'>
                    Based on <span class='selected-song'>"{selected_song}"</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Grid Layout
            cols_per_row = 4
            for i in range(0, len(recommendations), cols_per_row):
                cols = st.columns(cols_per_row)
                batch = recommendations[i:i + cols_per_row]

                for col, rec in zip(cols, batch):
                    with col:
                        st.markdown(f"""
                        <div class="song-card">
                            <img src="{rec['image']}" class="song-img" alt="{rec['song']}">
                            <div class="song-title" title="{rec['song']}">{rec['song']}</div>
                            <div class="song-artist">🎤 {rec['artist']}</div>
                            <div class="match-score">✨ {rec['score']}% Match</div>
                        </div>
                        """, unsafe_allow_html=True)

            # Footer message
            st.markdown("<br>", unsafe_allow_html=True)
            st.info("💡 **Tip:** Try different songs to discover new music genres and artists!")
        else:
            st.warning("⚠️ No recommendations found. Try another song!")

    elif search_pressed and not selected_song:
        st.warning("⚠️ Please select a song first to get recommendations!")

else:
    # Error State with better messaging
    st.markdown("""
    <div class='hero-section' style='text-align: center; padding: 60px;'>
        <div style='font-size: 4rem; margin-bottom: 20px;'>🚨</div>
        <div style='font-size: 1.5rem; color: #ff6b6b; margin-bottom: 20px;'>
            Model Files Not Found
        </div>
        <div style='color: #b3b3b3; font-size: 1rem;'>
            Please ensure the following files exist in your <code>models/</code> directory:
            <br><br>
            • <code>similarity.pkl</code><br>
            • <code>df.pkl</code>
        </div>
    </div>
    """, unsafe_allow_html=True)