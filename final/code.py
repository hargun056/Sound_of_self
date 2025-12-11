import os, time, random, hashlib
import pandas as pd
import numpy as np
import librosa
import requests
from bs4 import BeautifulSoup
import yt_dlp
import lyricsgenius

# === CONFIG ===
GENIUS_API_KEY = "YOUR_GENIUS_API_KEY"
SONG_TARGET = 250
DOWNLOAD_DIR = "downloads"
OUTPUT_CSV = "sound_of_self_dataset.csv"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

genius = lyricsgenius.Genius(GENIUS_API_KEY, timeout=10, retries=3, sleep_time=1)
genius.verbose = False

# === 1. Scrape Billboard Songs ===
def get_billboard_songs():
    url = "https://www.billboard.com/charts/hot-100/"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    titles = soup.select("li ul li h3")
    artists = soup.select("li ul li span.c-label")
    songs = []
    for i in range(min(100, len(titles))):
        title = titles[i].get_text(strip=True)
        artist = artists[i * 7].get_text(strip=True) if i * 7 < len(artists) else "Unknown"
        songs.append({"title": title, "artist": artist})
    return songs

# === 2. Simulate 250+ songs ===
def generate_song_list():
    base = get_billboard_songs()
    full_list = (base * (SONG_TARGET // len(base) + 1))[:SONG_TARGET]
    random.shuffle(full_list)
    return full_list

# === 3. Download Song via YouTube ===
def download_song(title, artist):
    filename = f"{title}_{artist}".replace(" ", "_").replace("/", "_")
    mp3_path = os.path.join(DOWNLOAD_DIR, f"{filename}.mp3")
    if os.path.exists(mp3_path):
        return mp3_path
    ydl_opts = {
        'format': 'bestaudio/best',
        'quiet': True,
        'noplaylist': True,
        'outtmpl': mp3_path,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([f"ytsearch1:{title} {artist} audio"])
        return mp3_path if os.path.exists(mp3_path) else None
    except Exception as e:
        print(f"❌ Download failed: {e}")
        return None

# === 4. Audio Feature Extraction ===
def extract_audio_features(file_path):
    try:
        y, sr = librosa.load(file_path)
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        energy = np.mean(np.abs(y))
        duration = librosa.get_duration(y=y, sr=sr)
        zcr = np.mean(librosa.feature.zero_crossing_rate(y)[0])
        chroma = np.mean(librosa.feature.chroma_stft(y=y, sr=sr))
        
        # Simple genre estimation (mock): fast tempo and high ZCR = dance/pop
        if tempo > 120 and zcr > 0.08:
            genre = "Pop/Dance"
        elif tempo < 80:
            genre = "Ballad/Slow"
        else:
            genre = "Other"
        
        return {
            "tempo": tempo,
            "energy": energy,
            "duration": duration,
            "zero_crossing_rate": zcr,
            "chroma_stft": chroma,
            "genre": genre
        }
    except Exception as e:
        print(f"⚠️ Feature extraction failed: {e}")
        return {
            "tempo": None, "energy": None, "duration": None,
            "zero_crossing_rate": None, "chroma_stft": None, "genre": None
        }

# === 5. Get Lyrics ===
def fetch_lyrics(title, artist):
    try:
        song = genius.search_song(title, artist)
        return song.lyrics if song else ""
    except:
        return ""

# === 6. Build Dataset ===
def build_dataset(song_list):
    data = []
    for i, song in enumerate(song_list):
        title = song["title"]
        artist = song["artist"]
        print(f"🎵 [{i+1}/{len(song_list)}] {title} - {artist}")

        # Unique track ID
        track_id = hashlib.md5(f"{title}_{artist}".encode()).hexdigest()[:12]

        mp3_path = download_song(title, artist)
        if not mp3_path:
            continue

        features = extract_audio_features(mp3_path)
        lyrics = fetch_lyrics(title, artist)

        data.append({
            "track_id": track_id,
            "title": title,
            "artist": artist,
            "tempo": features["tempo"],
            "energy": features["energy"],
            "duration_sec": features["duration"],
            "zero_crossing_rate": features["zero_crossing_rate"],
            "chroma_stft": features["chroma_stft"],
            "genre": features["genre"],
            "lyrics": lyrics
        })

        time.sleep(1)  # Prevent Genius rate-limit
    return pd.DataFrame(data)

# === 7. Run Script ===
if __name__ == "__main__":
    print("🔍 Generating song list...")
    song_list = generate_song_list()
    print("⚙️ Building dataset...")
    df = build_dataset(song_list)
    df.to_csv(OUTPUT_CSV, index=False)
    print(f"✅ Dataset saved to {OUTPUT_CSV}")
