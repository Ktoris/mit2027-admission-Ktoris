import pandas as pd

file_path = "plays.txt"

column_names = ["date_ended", "artist", "track", "seconds_played"]
plays_file = pd.read_csv(file_path, sep=r"\s*\|\s*", engine="python", names=column_names)
#sep set to remove whitespaces before and after |

total_seconds_played = plays_file['seconds_played'].sum()
total_minutes_played = total_seconds_played // 60


seconds_per_artist = plays_file.groupby("artist")["seconds_played"].sum().reset_index()
seconds_per_artist = seconds_per_artist.sort_values(by="seconds_played", ascending=False)

top_arist = seconds_per_artist.iloc[0]["artist"] 
top_artist_minutes = seconds_per_artist.iloc[0]["seconds_played"] // 60 #No minutes column since rounding down can lose minutes

print(f"Minutes listened: {total_minutes_played}")
print(f"Top artist: {top_arist}, {top_artist_minutes} min")