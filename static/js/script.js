// DOM Elements
const songInput = document.getElementById('songInput');
const autocompleteDiv = document.getElementById('autocomplete');
const recommendBtn = document.getElementById('recommendBtn');
const numRecommendations = document.getElementById('numRecommendations');
const loading = document.getElementById('loading');
const error = document.getElementById('error');
const results = document.getElementById('results');
const inputSong = document.getElementById('inputSong');
const recommendationsList = document.getElementById('recommendationsList');
const stats = document.getElementById('stats');

let allSongs = [];
let currentFocus = -1;

// Load dataset statistics on page load
window.addEventListener('DOMContentLoaded', loadStats);

// Autocomplete functionality
songInput.addEventListener('input', async function() {
    const value = this.value;
    closeAllLists();

    if (!value) {
        return;
    }

    currentFocus = -1;

    try {
        const response = await fetch(`/api/songs?q=${encodeURIComponent(value)}`);
        const data = await response.json();

        if (data.songs && data.songs.length > 0) {
            const div = document.createElement('div');
            div.setAttribute('class', 'autocomplete-items');
            autocompleteDiv.appendChild(div);

            data.songs.forEach(song => {
                const item = document.createElement('div');
                item.innerHTML = highlightMatch(song, value);
                item.addEventListener('click', function() {
                    songInput.value = song;
                    closeAllLists();
                });
                div.appendChild(item);
            });
        }
    } catch (err) {
        console.error('Error fetching songs:', err);
    }
});

// Keyboard navigation for autocomplete
songInput.addEventListener('keydown', function(e) {
    let items = autocompleteDiv.getElementsByClassName('autocomplete-items');
    if (items.length > 0) {
        items = items[0].getElementsByTagName('div');

        if (e.keyCode === 40) { // Down arrow
            currentFocus++;
            addActive(items);
            e.preventDefault();
        } else if (e.keyCode === 38) { // Up arrow
            currentFocus--;
            addActive(items);
            e.preventDefault();
        } else if (e.keyCode === 13) { // Enter
            e.preventDefault();
            if (currentFocus > -1 && items[currentFocus]) {
                items[currentFocus].click();
            } else {
                getRecommendations();
            }
        }
    }
});

// Get recommendations button
recommendBtn.addEventListener('click', getRecommendations);

// Allow Enter key on input
songInput.addEventListener('keypress', function(e) {
    if (e.key === 'Enter' && !autocompleteDiv.querySelector('.autocomplete-items')) {
        getRecommendations();
    }
});

// Main recommendation function
async function getRecommendations() {
    const songName = songInput.value.trim();

    if (!songName) {
        showError('Please enter a song name');
        return;
    }

    const numRecs = parseInt(numRecommendations.value);

    // Show loading
    loading.style.display = 'block';
    error.style.display = 'none';
    results.style.display = 'none';

    try {
        const response = await fetch('/api/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                song_name: songName,
                num_recommendations: numRecs
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Failed to get recommendations');
        }

        displayRecommendations(data);

    } catch (err) {
        showError(err.message);
    } finally {
        loading.style.display = 'none';
    }
}

// Display recommendations
function displayRecommendations(data) {
    inputSong.textContent = data.input_song;
    recommendationsList.innerHTML = '';

    data.recommendations.forEach(rec => {
        const item = document.createElement('div');
        item.className = 'recommendation-item';

        item.innerHTML = `
            <div class="rank">#${rec.rank}</div>
            <div class="song-info">
                <div class="song-name">${escapeHtml(rec.song)}</div>
                <div class="artist-name">${escapeHtml(rec.artist)}</div>
            </div>
            <div class="similarity">
                <div class="similarity-bar">
                    <div class="similarity-fill" style="width: ${rec.similarity_score}%"></div>
                </div>
                <span class="similarity-score">${rec.similarity_score}%</span>
            </div>
        `;

        recommendationsList.appendChild(item);
    });

    results.style.display = 'block';

    // Smooth scroll to results
    setTimeout(() => {
        results.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }, 100);
}

// Load dataset statistics
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();

        if (data.error) {
            stats.innerHTML = '<p>Statistics unavailable</p>';
            return;
        }

        const topArtists = Object.entries(data.top_artists)
            .slice(0, 5)
            .map(([artist, count]) => `${artist} (${count})`)
            .join(', ');

        stats.innerHTML = `
            <p><strong>Dataset:</strong> ${data.total_songs.toLocaleString()} songs from ${data.total_artists.toLocaleString()} artists</p>
            <p><strong>Top Artists:</strong> ${topArtists}</p>
        `;
    } catch (err) {
        console.error('Error loading stats:', err);
        stats.innerHTML = '<p>Statistics unavailable</p>';
    }
}

// Helper functions
function showError(message) {
    error.textContent = message;
    error.style.display = 'block';
    results.style.display = 'none';
}

function closeAllLists() {
    autocompleteDiv.innerHTML = '';
    currentFocus = -1;
}

function addActive(items) {
    if (!items) return false;
    removeActive(items);

    if (currentFocus >= items.length) currentFocus = 0;
    if (currentFocus < 0) currentFocus = items.length - 1;

    items[currentFocus].classList.add('autocomplete-active');
}

function removeActive(items) {
    for (let i = 0; i < items.length; i++) {
        items[i].classList.remove('autocomplete-active');
    }
}

function highlightMatch(text, query) {
    const regex = new RegExp(`(${escapeRegex(query)})`, 'gi');
    return escapeHtml(text).replace(regex, '<strong>$1</strong>');
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function escapeRegex(text) {
    return text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

// Close autocomplete when clicking outside
document.addEventListener('click', function(e) {
    if (e.target !== songInput) {
        closeAllLists();
    }
});