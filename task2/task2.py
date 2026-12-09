import pandas as pd

column_names = ["date_ended", "artist", "track", "seconds_played"]
plays_file = pd.read_csv('plays.txt', sep=r"\s*\|\s*", engine="python", names=column_names)
seconds_per_artist = plays_file.groupby("artist")["seconds_played"].sum().reset_index()
seconds_per_artist = seconds_per_artist.sort_values(by="seconds_played", ascending=False)


print("Top 5 artists:")

for i in range(5):

    artist_name = seconds_per_artist.iloc[i]["artist"]
    artist_minutes = seconds_per_artist.iloc[i]["seconds_played"] // 60


    print(f"{i+1}. {artist_name}: {artist_minutes} min")