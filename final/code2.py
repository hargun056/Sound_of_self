import pandas as pd
import requests
import librosa
import numpy as np
from tqdm import tqdm
import tempfile
import os
import time
import warnings
from scipy import stats
from sklearn.preprocessing import MinMaxScaler
warnings.filterwarnings('ignore')

class SpotifyStyleFeaturesExtractor:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.processed_count = 0
        self.success_count = 0

    def clean_search_query(self, title, artist):
        title = title.replace('(feat.', '').replace('(with', '').replace('[From', '')
        title = title.replace('- Remix', '').replace('- 2004 Remaster', '')
        title = title.replace('- 2017 Remaster', '').replace('- Radio Mix', '')

        if 'GENRE:NONE' in artist:
            artist = ''

        import re
        title = re.sub(r'\[.*?\]', '', title)
        title = re.sub(r'\(.*?\)', '', title)
        title = title.strip()

        return title, artist

    def search_multiple_apis(self, title, artist):
        cleaned_title, cleaned_artist = self.clean_search_query(title, artist)
        search_queries = [
            f"{cleaned_title} {cleaned_artist}",
            f"{title} {artist}",
            cleaned_title if cleaned_title else title
        ]

        for query in search_queries:
            if not query.strip():
                continue

            preview_url = self.search_deezer(query)
            if preview_url:
                return preview_url, 'deezer'

            preview_url = self.search_itunes(query)
            if preview_url:
                return preview_url, 'itunes'

        return None, None

    def search_deezer(self, query):
        try:
            search_query = query.replace(' ', '+')
            url = f"https://api.deezer.com/search?q={search_query}&limit=3"
            response = self.session.get(url, timeout=10)
            data = response.json()
            if data.get('data'):
                for track in data['data']:
                    if track.get('preview') and len(track['preview']) > 10:
                        return track['preview']
        except Exception as e:
            print(f"Deezer search error: {e}")
        return None

    def search_itunes(self, query):
        try:
            search_query = query.replace(' ', '+')
            url = f"https://itunes.apple.com/search?term={search_query}&media=music&limit=3"
            response = self.session.get(url, timeout=10)
            data = response.json()
            if data.get('results'):
                for track in data['results']:
                    if track.get('previewUrl'):
                        return track['previewUrl']
        except Exception as e:
            print(f"iTunes search error: {e}")
        return None

    def estimate_key_and_mode(self, y, sr):
        try:
            chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
            chroma_mean = np.mean(chroma, axis=1)

            major_profile = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09,
                                      2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
            minor_profile = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53,
                                      2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

            major_profile /= np.sum(major_profile)
            minor_profile /= np.sum(minor_profile)

            key_correlations = []
            for shift in range(12):
                major_corr = np.corrcoef(chroma_mean, np.roll(major_profile, shift))[0, 1]
                minor_corr = np.corrcoef(chroma_mean, np.roll(minor_profile, shift))[0, 1]
                key_correlations.append(('major', shift, major_corr))
                key_correlations.append(('minor', shift, minor_corr))

            best_match = max(key_correlations, key=lambda x: x[2])
            mode, key, _ = best_match
            return key, 1 if mode == 'major' else 0
        except:
            return 0, 1

    def estimate_time_signature(self, y, sr):
        try:
            tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
            if len(beats) < 4:
                return 4
            beat_times = librosa.frames_to_time(beats, sr=sr)
            beat_intervals = np.diff(beat_times)
            if np.std(beat_intervals) < 0.1:
                return 4
            median_interval = np.median(beat_intervals)
            return 3 if median_interval > 0.6 else 4
        except:
            return 4

    def calculate_spotify_features(self, y, sr):
        try:
            duration = len(y) / sr
            tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
            key, mode = self.estimate_key_and_mode(y, sr)
            time_signature = self.estimate_time_signature(y, sr)
            rms = librosa.feature.rms(y=y)[0]
            loudness = 20 * np.log10(np.mean(rms) + 1e-10)
            spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
            energy = min(1.0, max(0.0, (np.mean(rms) * np.mean(spectral_centroid)) / 1000))
            beat_strength = librosa.onset.onset_strength(y=y, sr=sr)
            beat_regularity = 1 / (1 + np.std(np.diff(beats)) * 10)
            tempo_factor = 1 / (1 + abs(tempo - 120) / 120)
            danceability = min(1.0, max(0.0, (beat_regularity * 0.4 + tempo_factor * 0.4 + energy * 0.2)))
            chroma = librosa.feature.chroma_stft(y=y, sr=sr)
            major_triad_strength = np.mean([chroma[0], chroma[4], chroma[7]])
            tempo_valence = min(1.0, tempo / 150)
            valence = min(1.0, max(0.0, (mode * 0.3 + major_triad_strength * 0.4 + tempo_valence * 0.3)))
            spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
            harmonic, percussive = librosa.effects.hpss(y)
            harmonic_ratio = np.sum(harmonic*2) / (np.sum(y*2) + 1e-10)
            spectral_complexity = np.std(spectral_centroid) / (np.mean(spectral_centroid) + 1e-10)
            acousticness = min(1.0, max(0.0, harmonic_ratio * (1 / (1 + spectral_complexity))))
            mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            vocal_like_features = np.mean(mfcc[1:4], axis=0)
            vocal_variance = np.var(vocal_like_features)
            instrumentalness = min(1.0, max(0.0, 1 / (1 + vocal_variance * 100)))
            zcr = librosa.feature.zero_crossing_rate(y)[0]
            spectral_bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
            speech_indicators = np.mean(zcr) * np.mean(spectral_bandwidth) / 1000
            speechiness = min(1.0, max(0.0, speech_indicators))
            spectral_contrast = librosa.feature.spectral_contrast(y=y, sr=sr)
            contrast_variance = np.var(spectral_contrast)
            reverb_estimate = np.std(rms) / (np.mean(rms) + 1e-10)
            liveness = min(1.0, max(0.0, (contrast_variance + reverb_estimate) / 10))

            return {
                'tempo': float(tempo),
                'key': int(key),
                'mode': int(mode),
                'time_signature': int(time_signature),
                'loudness': float(loudness),
                'duration': float(duration),
                'danceability': float(danceability),
                'energy': float(energy),
                'valence': float(valence),
                'acousticness': float(acousticness),
                'instrumentalness': float(instrumentalness),
                'speechiness': float(speechiness),
                'liveness': float(liveness)
            }

        except Exception as e:
            print(f"Error calculating Spotify features: {e}")
            return {}

    def extract_mir_features(self, y, sr):
        try:
            mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            mfcc_features = {f'mfcc_{i}': float(np.mean(mfcc[i])) for i in range(13)}
            chroma = librosa.feature.chroma_stft(y=y, sr=sr)
            chroma_features = {f'chroma_{i}': float(np.mean(chroma[i])) for i in range(12)}
            spectral_contrast = librosa.feature.spectral_contrast(y=y, sr=sr)
            contrast_features = {f'spectral_contrast_{i}': float(np.mean(spectral_contrast[i])) for i in range(spectral_contrast.shape[0])}
            zcr = librosa.feature.zero_crossing_rate(y)[0]
            zero_crossing_rate = float(np.mean(zcr))
            tonnetz = librosa.feature.tonnetz(y=y, sr=sr)
            tonnetz_features = {f'tonnetz_{i}': float(np.mean(tonnetz[i])) for i in range(6)}
            onset_frames = librosa.onset.onset_detect(y=y, sr=sr)
            onset_rate = float(len(onset_frames) / (len(y) / sr))

            return {
                'zero_crossing_rate': zero_crossing_rate,
                'onset_rate': onset_rate,
                **mfcc_features,
                **chroma_features,
                **contrast_features,
                **tonnetz_features
            }

        except Exception as e:
            print(f"Error extracting MIR features: {e}")
            return {}

    def extract_all_features(self, file_path, duration=30):
        try:
            y, sr = librosa.load(file_path, duration=duration)
            if len(y) == 0:
                return None
            return {
                **self.calculate_spotify_features(y, sr),
                **self.extract_mir_features(y, sr)
            }
        except Exception as e:
            print(f"Feature extraction error: {e}")
            return None

    def process_single_track(self, title, artist, album, release_date, popularity):
        self.processed_count += 1
        preview_url, source = self.search_multiple_apis(title, artist)
        result = {
            'title': title,
            'artist': artist,
            'album': album,
            'release_date': release_date,
            'popularity': popularity,
            'extraction_status': 'failed',
            'audio_source': None
        }

        if preview_url:
            try:
                response = self.session.get(preview_url, timeout=30)
                with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp_file:
                    tmp_file.write(response.content)
                    tmp_path = tmp_file.name

                features = self.extract_all_features(tmp_path, duration=30)
                os.unlink(tmp_path)

                if features:
                    result.update(features)
                    result['extraction_status'] = 'success'
                    result['audio_source'] = source
                    self.success_count += 1

            except Exception as e:
                print(f"Error processing {title} by {artist}: {e}")

        return result

    def process_csv(self, csv_file='english_songs.csv', output_file='english_songs_spotify_features.csv',
                    max_tracks=None, delay=0.5):
        print("Loading CSV file...")
        df = pd.read_csv(csv_file)

        if max_tracks:
            df = df.head(max_tracks)
            print(f"Processing first {max_tracks} tracks for testing...")

        print(f"Processing {len(df)} tracks...")
        all_results = []

        for idx, row in tqdm(df.iterrows(), total=len(df), desc="Extracting features"):
            result = self.process_single_track(
                row['Title'],
                row['Artist'],
                row['Album'],
                row['Release Date'],
                row['Popularity']
            )
            result['original_csv_index'] = idx
            all_results.append(result)

            if (idx + 1) % 10 == 0:
                success_rate = (self.success_count / self.processed_count) * 100
                print(f"Progress: {idx + 1}/{len(df)} | Success rate: {success_rate:.1f}%")

            time.sleep(delay)

        results_df = pd.DataFrame(all_results)
        results_df.to_csv(output_file, index=False)
        print(f"\n=== PROCESSING COMPLETE ===")
        print(f"Total tracks processed: {self.processed_count}")
        print(f"Successfully extracted features: {self.success_count}")
        print(f"Results saved to: {output_file}")

        successful_tracks = results_df[results_df['extraction_status'] == 'success']
        if len(successful_tracks) > 0:
            sample_track = successful_tracks.iloc[0]
            print(f"\nSample extracted: {sample_track['title']} by {sample_track['artist']}")
            print(f"Tempo: {sample_track.get('tempo', 'N/A'):.1f} BPM")
            print(f"Danceability: {sample_track.get('danceability', 'N/A'):.3f}")
            print(f"Energy: {sample_track.get('energy', 'N/A'):.3f}")

        return results_df


# === RUN SCRIPT ===
if __name__ == "__main__":
    extractor = SpotifyStyleFeaturesExtractor()
    print("=== TESTING WITH FIRST 5 TRACKS ===")
    test_results = extractor.process_csv(
        csv_file='english_songs.csv',
        output_file='english_features.csv',
        max_tracks=5,
        delay=1.0
    )

    # Uncomment below to process the full dataset
    # print("\n=== PROCESSING FULL DATASET ===")
    # full_results = extractor.process_csv(
    #     csv_file='english_songs.csv',
    #     output_file='english_songs_spotify_features.csv',
    #     delay=0.5
    # )
