from flask import Flask, render_template, request, jsonify
import pickle
import pandas as pd
import os

app = Flask(__name__)

# Load the model and data
MODEL_PATH = 'models/'

try:
    with open(os.path.join(MODEL_PATH, 'similarity.pkl'), 'rb') as file:
        similarity = pickle.load(file)

    with open(os.path.join(MODEL_PATH, 'df.pkl'), 'rb') as file:
        df = pickle.load(file)

    print(f"✓ Model loaded successfully! Dataset contains {len(df)} songs")
except Exception as e:
    print(f"✗ Error loading model: {e}")
    similarity = None
    df = None


def get_recommendations(song_name, num_recommendations=20):
    """
    Get song recommendations based on similarity

    Args:
        song_name: Name of the song to base recommendations on
        num_recommendations: Number of recommendations to return

    Returns:
        List of recommended songs with details
    """
    try:
        # Find the song index
        song_matches = df[df['song'].str.lower() == song_name.lower()]

        if song_matches.empty:
            return {'error': 'Song not found in database'}

        idx = song_matches.index[0]

        # Get similarity scores
        distances = sorted(
            list(enumerate(similarity[idx])),
            reverse=True,
            key=lambda x: x[1]
        )

        # Get top recommendations (excluding the input song itself)
        recommendations = []
        for i, (song_idx, score) in enumerate(distances[1:num_recommendations + 1]):
            recommendations.append({
                'rank': i + 1,
                'song': df.iloc[song_idx]['song'],
                'artist': df.iloc[song_idx]['artist'],
                'similarity_score': round(score * 100, 2)
            })

        return recommendations

    except Exception as e:
        return {'error': str(e)}


@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')


@app.route('/api/songs', methods=['GET'])
def get_songs():
    """API endpoint to get all song names (for autocomplete)"""
    if df is None:
        return jsonify({'error': 'Model not loaded'}), 500

    try:
        search_query = request.args.get('q', '').lower()

        if search_query:
            # Filter songs based on search query
            filtered_songs = df[
                                 df['song'].str.lower().str.contains(search_query, na=False)
                             ]['song'].unique().tolist()[:50]  # Limit to 50 results
        else:
            filtered_songs = df['song'].unique().tolist()[:100]

        return jsonify({'songs': filtered_songs})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/recommend', methods=['POST'])
def recommend():
    """API endpoint to get recommendations"""
    if df is None or similarity is None:
        return jsonify({'error': 'Model not loaded'}), 500

    try:
        data = request.get_json()
        song_name = data.get('song_name', '')
        num_recommendations = data.get('num_recommendations', 20)

        if not song_name:
            return jsonify({'error': 'Song name is required'}), 400

        recommendations = get_recommendations(song_name, num_recommendations)

        if isinstance(recommendations, dict) and 'error' in recommendations:
            return jsonify(recommendations), 404

        return jsonify({
            'input_song': song_name,
            'recommendations': recommendations
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get dataset statistics"""
    if df is None:
        return jsonify({'error': 'Model not loaded'}), 500

    try:
        stats = {
            'total_songs': len(df),
            'total_artists': df['artist'].nunique(),
            'top_artists': df['artist'].value_counts().head(10).to_dict()
        }
        return jsonify(stats)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)