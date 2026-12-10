import json, pandas as pd

with open("output.txt", "r") as f:
    text = f.read()

raw = text.strip()
raw = raw.replace("\\'", "'")
raw = raw.replace("\\\\u", "\\u").replace("\\\\n", "\\n")
raw = raw[: raw.rfind("}") + 1]   # drop the stray quote and literal \n

data = json.loads(raw)

# temp = pd.json_normalize(data["results"])   # flatten the nested dicts to get all the fields

# or just pull the useful fields:
rows = [{
    "id": r["videoId"],
    "title": r["title"]["runs"][0]["text"],
    "channel": r["ownerText"]["runs"][0]["text"],
    "views": r["viewCountText"]["simpleText"],
    "length": r["lengthText"]["simpleText"],
} for r in data["results"]]
df = pd.DataFrame(rows)

df.to_csv("youtube_results.csv", index=False)