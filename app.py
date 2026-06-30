import os
import requests
from datetime import datetime
from flask import Flask, render_template_string, send_from_directory, jsonify, request

app = Flask(__name__)

# Configurations
PHOTOS_DIR = os.path.abspath("./photos")  # Updated to match your 'photos' folder
GORSE_API_URL = "http://localhost:8088"
USER_ID = "prabhu_kiran"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Smart Local Photo Gallery</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #121212; color: #fff; margin: 0; padding: 20px; }
        h1 { text-align: center; color: #00adb5; }
        
        /* Search Box Styling */
        .search-container { max-width: 500px; margin: 20px auto; display: flex; gap: 10px; }
        .search-input { flex: 1; padding: 12px; border-radius: 6px; border: 1px solid #333; background: #222; color: #fff; font-size: 16px; }
        .search-input:focus { border-color: #00adb5; outline: none; }
        
        .section-title { margin-top: 30px; border-bottom: 2px solid #333; padding-bottom: 10px; color: #eee; }
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 20px; padding: 20px 0; }
        .card { background: #222831; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.3); transition: transform 0.2s; }
        .card:hover { transform: scale(1.02); }
        .card img { width: 100%; height: 200px; object-fit: cover; display: block; }
        .card-actions { padding: 15px; display: flex; justify-content: space-between; align-items: center; }
        .btn { background: #393e46; border: none; color: white; padding: 8px 15px; border-radius: 4px; cursor: pointer; }
        .btn-like { background: #e23e57; }
        .btn:hover { opacity: 0.9; }
        .hidden { display: none !important; }
    </style>
</head>
<body>

    <h1>Smart Gallery Engine</h1>
    
    <div class="search-container">
        <input type="text" id="searchBar" class="search-input" placeholder="Search photos by label (e.g., sony, jpg)..." oninput="executeSearch()">
    </div>
    
    <div id="search-section" class="hidden">
        <h2 class="section-title" style="color: #00adb5;">Search Results</h2>
        <div class="grid" id="searchResults"></div>
    </div>
    
    <h2 class="section-title">Recommended For You</h2>
    <div class="grid" id="recommendations">
        <p style="grid-column: 1/-1; text-align: center; color: #888;">No recommendations yet. Interact with photos below, then refresh!</p>
    </div>

    <div id="main-gallery">
        <h2 class="section-title">All Local Photos</h2>
        <div class="grid">
            {% for photo in photos %}
            <div class="card">
                <img src="/images/{{ photo }}" alt="Photo">
                <div class="card-actions">
                    <span style="font-size: 12px; color: #aaa; text-overflow: ellipsis; overflow: hidden; white-space: nowrap; max-width: 120px;">{{ photo }}</span>
                    <button class="btn btn-like" onclick="sendFeedback('{{ photo }}')">❤️ Like</button>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
    <script>
        function sendFeedback(itemId) {
            fetch('/api/feedback', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ item_id: itemId })
            })
            .then(res => res.json())
            .then(data => { alert('Liked ' + itemId + '!'); window.location.reload(); })
            .catch(err => console.error(err));
        }

        // FIX: Changed 'join' back to 'function'
        async function loadRecommendations() {
            try {
                const response = await fetch('/api/recommend');
                const recommendedIds = await response.json();
                
                if (recommendedIds && recommendedIds.length > 0) {
                    const recGrid = document.getElementById('recommendations');
                    recGrid.innerHTML = '';
                    
                    recommendedIds.forEach(id => {
                        recGrid.innerHTML += `
                            <div class="card" style="border: 2px solid #00adb5;">
                                <img src="/images/${id}" alt="Recommended Photo">
                                <div class="card-actions">
                                    <span style="font-size: 12px; color: #00adb5;">Rec: ${id}</span>
                                    <button class="btn btn-like" onclick="sendFeedback('${id}')">❤️ Like</button>
                                </div>
                            </div>
                        `;
                    });
                }
            } catch (e) { console.log("Waiting for Gorse optimization models..."); }
        }

        let searchTimeout;
        function executeSearch() {
            clearTimeout(searchTimeout);
            const query = document.getElementById('searchBar').value.trim();
            
            const searchSection = document.getElementById('search-section');
            const mainGallery = document.getElementById('main-gallery');
            const searchResultsGrid = document.getElementById('searchResults');
            
            if (query.length === 0) {
                searchSection.classList.add('hidden');
                mainGallery.classList.remove('hidden');
                return;
            }

            searchTimeout = setTimeout(async () => {
                try {
                    const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
                    const matches = await response.json();
                    
                    searchSection.classList.remove('hidden');
                    mainGallery.classList.add('hidden');
                    searchResultsGrid.innerHTML = '';
                    
                    if (!matches || matches.length === 0) {
                        searchResultsGrid.innerHTML = '<p style="grid-column:1/-1; text-align:center; color:#888;">No matching image tags found.</p>';
                        return;
                    }
                    
                    matches.forEach(id => {
                        searchResultsGrid.innerHTML += `
                            <div class="card">
                                <img src="/images/${id}" alt="Search Match">
                                <div class="card-actions">
                                    <span style="font-size: 12px; color: #aaa;">${id}</span>
                                    <button class="btn btn-like" onclick="sendFeedback('${id}')">❤️ Like</button>
                                </div>
                            </div>
                        `;
                    });
                } catch (err) { console.error("Search failed:", err); }
            }, 300);
        }
        
        window.onload = loadRecommendations;
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    supported = ('.jpg', '.jpeg', '.png', '.webp')
    photos = [f for f in os.listdir(PHOTOS_DIR) if f.lower().endswith(supported)]
    return render_template_string(HTML_TEMPLATE, photos=photos)

@app.route('/images/<path:filename>')
def serve_image(filename):
    return send_from_directory(PHOTOS_DIR, filename)

@app.route('/api/feedback', methods=['POST'])
def post_feedback():
    data = request.json
    item_id = data.get('item_id')
    feedback_payload = [{
        "FeedbackType": "like", "UserId": USER_ID, "ItemId": item_id, "Value": 1.0, "Timestamp": datetime.utcnow().isoformat() + "Z"
    }]
    r = requests.post(f"{GORSE_API_URL}/api/feedback", json=feedback_payload)
    return jsonify({"status": "success"})

@app.route('/api/recommend')
def get_recommendations():
    try:
        r = requests.get(f"{GORSE_API_URL}/api/recommend/{USER_ID}?n=4")
        if r.status_code == 200: return jsonify(r.json())
    except: pass
    return jsonify([])

# New Search Route connecting to Gorse API
@app.route('/api/search')
def search_items():
    query = request.args.get('q', '').strip().lower()
    if not query:
        return jsonify([])
    
    try:
        # Query items specifically within the "photos" category from Gorse
        # Gorse stores categorised items under /api/category/{category}
        response = requests.get(f"{GORSE_API_URL}/api/category/photos?n=100")
        
        if response.status_code == 200:
            data = response.json()
            
            # Gorse can return either a direct list or an object containing an 'Items' array/list
            all_items = data if isinstance(data, list) else data.get('Items', [])
            filtered_matches = []
            
            for item in all_items:
                item_id = item.get('ItemId', '').lower()
                labels = [l.lower() for l in item.get('Labels', [])]
                comment = item.get('Comment', '').lower()
                
                # Check if the query matches the filename or any EXIF labels
                if query in item_id or any(query in label for label in labels) or query in comment:
                    filtered_matches.append(item.get('ItemId'))
                    
            return jsonify(filtered_matches)
        else:
            print(f"Gorse API error: status {response.status_code}, body: {response.text}")
    except Exception as e:
        print("Gorse backend search error:", e)
        
    return jsonify([])
    query = request.args.get('q', '').strip().lower()
    if not query:
        return jsonify([])
    
    try:
        # Pull items from Gorse catalog to scan their labels
        response = requests.get(f"{GORSE_API_URL}/api/items?n=100")
        if response.status_code == 200:
            all_items = response.json()
            filtered_matches = []
            
            for item in all_items:
                item_id = item.get('ItemId', '').lower()
                labels = [l.lower() for l in item.get('Labels', [])]
                comment = item.get('Comment', '').lower()
                
                # If query matches the ID, the EXIF camera labels, or the comment string
                if query in item_id or any(query in label for label in labels) or query in comment:
                    filtered_matches.append(item.get('ItemId'))
                    
            return jsonify(filtered_matches)
    except Exception as e:
        print("Gorse backend search error:", e)
        
    return jsonify([])
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)