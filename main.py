import os
import base64
import requests
import csv
from dotenv import load_dotenv
from langdetect import detect, LangDetectException

# Load CLIENT_ID and CLIENT_SECRET from .env file
load_dotenv()
client_id = os.getenv("CLIENT_ID")
client_secret = os.getenv("CLIENT_SECRET")

# Get Spotify API token
def get_token():
    auth = f"{client_id}:{client_secret}"
    b64_auth = base64.b64encode(auth.encode()).decode()
    headers = {"Authorization": f"Basic {b64_auth}"}
    data = {"grant_type": "client_credentials"}

    r = requests.post("https://accounts.spotify.com/api/token", headers=headers, data=data)
    r.raise_for_status()
    return r.json()["access_token"]

# Get tracks from a playlist
def get_playlist_tracks(token, playlist_id):
    tracks = []
    headers = {"Authorization": f"Bearer {token}"}
    limit = 50
    offset = 0

    while True:
        url = f"https://api.spotify.com/v1/playlists/{playlist_id}/tracks?limit={limit}&offset={offset}"
        r = requests.get(url, headers=headers)
        if r.status_code == 404:
            print("❌ Playlist not found.")
            break
        r.raise_for_status()
        data = r.json()
        items = data.get("items", [])
        if not items:
            break

        for item in items:
            track = item.get("track")
            if not track or not track.get("id"):
                continue
            try:
                lang = detect(track["name"])
                if lang == 'en':
                    tracks.append({
                        "id": track["id"],
                        "name": track["name"],
                        "artist": track["artists"][0]["name"],
                        "popularity": track.get("popularity"),
                        "explicit": track.get("explicit"),
                        "duration_ms": track.get("duration_ms")
                    })
            except LangDetectException:
                continue
        offset += limit

    print(f"🎧 Fetched {len(tracks)} English tracks")
    return tracks

# Fetch audio features for a list of track IDs
def get_audio_features(token, track_ids="2takcwOaAZWiXQijPHIx7B"):
    headers = {"Authorization": f"Bearer {token}"}
    features = []

    for i in range(0, len(track_ids), 100):
        batch = track_ids[i:i+100]
        ids = ",".join(batch)
        ids= "2takcwOaAZWiXQijPHIx7B"
        url = f"https://api.spotify.com/v1/audio-features?id={ids}"
        r = requests.get(url, headers=headers)
        if r.status_code == 403:
            print("❌ Forbidden - Check token or credentials")
            return []
        r.raise_for_status()
        features += r.json().get("audio_features", [])

    return features

# Merge track info with features and save to CSV
def save_to_csv(tracks, features):
    merged = []
    feature_map = {f["id"]: f for f in features if f}

    for track in tracks:
        feat = feature_map.get(track["id"])
        if not feat:
            continue
        row = {
            "name": track["name"],
            "artist": track["artist"],
            "popularity": track["popularity"],
            "explicit": track["explicit"],
            "duration_ms": track["duration_ms"],
            "danceability": feat["danceability"],
            "energy": feat["energy"],
            "key": feat["key"],
            "loudness": feat["loudness"],
            "mode": feat["mode"],
            "speechiness": feat["speechiness"],
            "acousticness": feat["acousticness"],
            "instrumentalness": feat["instrumentalness"],
            "liveness": feat["liveness"],
            "valence": feat["valence"],
            "tempo": feat["tempo"],
            "time_signature": feat["time_signature"]
        }
        merged.append(row)

    # with open("spotify_english_songs.csv", "w", newline="", encoding="utf-8") as f:
    #     writer = csv.DictWriter(f, fieldnames=merged[0].keys())
    #     writer.writeheader()
    #     writer.writerows(merged)

    print("✅ Data saved to spotify_english_songs.csv")

# MAIN
def main():
    token = get_token()
    print("🔑 Token fetched.")
    playlist_id = "37i9dQZF1DXcBWIGoYBM5M"  # Today's Top Hits
    tracks = get_playlist_tracks(token, playlist_id)
    print("---",tracks)
    track_ids = [t["id"] for t in tracks]
    print("🎯 Fetching audio features...")
    print("Track Ids",track_ids)
    features = get_audio_features(token, track_ids)
    print(features)
    save_to_csv(tracks, features)

if __name__ == "__main__":
    main()
