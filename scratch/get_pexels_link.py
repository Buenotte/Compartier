import requests, json, os

# Load Pexels API Key from config
base_dir = r"c:\Projekte\Compartier"
with open(os.path.join(base_dir, "config.json")) as f:
    config = json.load(f)
api_key = config["pexels_api_key"]

video_id = "26383204"
url = f"https://api.pexels.com/videos/videos/{video_id}"
headers = {"Authorization": api_key}

r = requests.get(url, headers=headers)
if r.status_code == 200:
    data = r.json()
    # Find a good HD/UHD link
    video_files = data.get("video_files", [])
    for vf in video_files:
        if vf.get("width") == 1280 or vf.get("height") == 720:
             print(f"Direct Link (HD): {vf['link']}")
             break
    else:
        if video_files:
            print(f"Direct Link (Original): {video_files[0]['link']}")
else:
    print(f"Error: {r.status_code}")
