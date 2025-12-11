# 🎵 Spotify Music Analysis Dashboard

A comprehensive Streamlit-based dashboard for analyzing Spotify music data, exploring audio features, and performing sentiment analysis on song lyrics.

## ✨ Features

- **📊 Interactive Data Visualization**: Explore music trends, distributions, and correlations
- **🎚️ Advanced Filtering**: Filter songs by popularity, energy, danceability, valence, and more
- **📈 Exploratory Data Analysis**: Multiple visualization tabs including trends, distributions, rankings, and correlation matrices
- **🎤 Lyrics & Sentiment Analysis**: Fetch lyrics from Genius API and analyze sentiment using TextBlob
- **🔍 Track Insights**: Compare audio profiles with radar charts
- **📱 Multi-page Dashboard**: Navigate between different analysis views

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Spotify API credentials (optional, for data collection)
- Genius API key (optional, for lyrics features)

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd project
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy the example environment file
   cp .env.example .env
   # Edit .env and add your API credentials
   ```

5. **Prepare your data**
   - Place your CSV file in the `final/` directory
   - The main dashboard expects `newfile.csv` in the `final/` directory
   - For Spotify Analysis page, place `spotify.csv` in the `final/` directory

### Running the Application

1. **Navigate to the final directory**
   ```bash
   cd final
   ```

2. **Run the Streamlit app**
   ```bash
   streamlit run home.py
   ```

3. **Open your browser**
   - The app will automatically open at `http://localhost:8501`

## 📁 Project Structure

```
project/
├── final/
│   ├── home.py                 # Main dashboard application
│   ├── app1.py                 # Spotify analysis page
│   ├── pages/
│   │   └── 1_Spotify_Analysis.py
│   ├── code.py                 # Utility scripts
│   ├── code2.py
│   ├── lyrics.py
│   └── requirement.txt         # Dependencies (legacy)
├── main.py                     # Spotify API data collection script
├── main1.py                     # Alternative data collection script
├── requirements.txt            # Main dependencies file
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

## 🔑 API Setup

### Spotify API
1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new app
3. Copy your `CLIENT_ID` and `CLIENT_SECRET`
4. Add them to your `.env` file

### Genius API
1. Go to [Genius API Clients](https://genius.com/api-clients)
2. Create a new API client
3. Copy your API key
4. Add it to your `.env` file as `GENIUS_API_KEY`

## 📊 Data Collection

The project includes scripts for collecting Spotify data:

- `main.py`: Fetches tracks from Spotify playlists and extracts audio features
- `main1.py`: Searches for artists and collects their top tracks

**Note**: These scripts require Spotify API credentials configured in your `.env` file.

## 🎯 Usage

### Main Dashboard (`home.py`)
- **Home**: Overview and quick stats
- **About**: Project information
- **Filter**: Advanced filtering options
- **EDA**: Exploratory data analysis with multiple visualization tabs
- **Dataset**: View and download the full dataset
- **Lyrics & Sentiment**: Fetch and analyze song lyrics
- **Insights**: Track insights and radar chart comparisons

### Spotify Analysis (`app1.py` or pages)
- Popularity filtering
- Genre analysis
- Audio feature distributions
- Correlation heatmaps
- Top artists and tracks

## 🛠️ Technologies Used

- **Streamlit**: Web application framework
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive visualizations
- **TextBlob**: Sentiment analysis
- **LyricsGenius**: Lyrics fetching
- **Spotify API**: Music data collection

## 📝 Notes

- Large CSV files and media files are excluded from git (see `.gitignore`)
- API keys should never be committed to the repository
- The dashboard works best with datasets containing columns like: `track_name`, `artist`, `popularity`, `energy`, `valence`, `danceability`, etc.

## 🤝 Contributing

Feel free to fork this project and submit pull requests for any improvements!

## 📄 License

This project is open source and available for personal and educational use.

## 🙏 Acknowledgments

- Spotify API for music data
- Genius API for lyrics
- Streamlit community for the amazing framework

