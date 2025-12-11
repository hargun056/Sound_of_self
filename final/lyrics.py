import lyricsgenius
from textblob import TextBlob



genius = lyricsgenius.Genius("H2fFLDN7Q65CihLVNHRWXW08MRi617lptpZm0LYdSI-JUh0jHJrDGILWWDZV3ocr")




song = genius.search_song("","")
if song:
    print(f"Title: {song.title}")
    print(f"Artist: {song.artist}")
    print("Lyrics:\n", song.lyrics)
else:
    print("Song not found on Genius")