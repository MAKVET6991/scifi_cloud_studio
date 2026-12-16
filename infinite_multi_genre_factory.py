import asyncio, os, json, random, textwrap, urllib.request, urllib.parse
import edge_tts
from PIL import Image, ImageDraw, ImageFont
try:
    from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
except ImportError:
    from moviepy import ImageClip, AudioFileClip, concatenate_videoclips

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://" + "www." + "googleapis.com" + "/auth/youtube.upload"]

GENRES = [
    {
        "key": "scifi",
        "label": "SCI-FI CHRONICLES",
        "voice": "en-US-ChristopherNeural",
        "color": (14, 116, 144),
        "hashtags": "#scifi #future #space #storytime #shorts",
        "visual_style": "photorealistic cinematic sci-fi movie scene realistic human character 8k",
        "fallback_stories": [
            ("Quantum Mirror", [
                ("In 2088, a Tokyo physicist built a mirror that showed tomorrow instead of today.", "realistic japanese physicist looking into glowing futuristic mirror in dark lab 8k"),
                ("Every morning, Dr. Kenji watched his future self write stock numbers on the glass.", "realistic male scientist taking notes from glowing holographic mirror reflections"),
                ("Until Tuesday morning, when the mirror showed his laboratory completely empty and on fire.", "shocked realistic man looking at reflection of burning futuristic laboratory"),
                ("He had twelve hours to figure out who was coming for his invention.", "realistic man running through rainy futuristic tokyo street at night cinematic"),
                ("When the door finally opened, the intruder was wearing his own face. Subscribe for more!", "dramatic face off two identical realistic men in dark sci-fi corridor 8k")
            ])
        ]
    },
    {
        "key": "action",
        "label": "HIGH-OCTANE ACTION",
        "voice": "en-US-GuyNeural",
        "color": (185, 28, 28),
        "hashtags": "#action #thriller #adventure #storytime #shorts",
        "visual_style": "photorealistic hollywood action movie still realistic human hero dramatic lighting 8k",
        "fallback_stories": [
            ("Midnight Extraction", [
                ("With forty seconds left on the rooftop clock, Agent Maya had one shot across the gap.", "realistic female secret agent in tactical jacket on skyscraper rooftop at night rain 8k"),
                ("Three armored helicopters locked their spotlights onto her position above the city.", "realistic action hero shielding eyes from bright helicopter spotlight on rooftop"),
                ("Inside her briefcase was the encrypted drive that could stop a global blackout.", "close up realistic human hand gripping metallic briefcase on rainy rooftop"),
                ("She sprinted toward the edge and leaped onto the passing cargo crane.", "dramatic mid-air leap realistic stunt woman between skyscrapers at night cinematic"),
                ("She landed safely, only to realize the drive had already been swapped. Subscribe for more!", "shocked realistic female agent opening empty metallic case inside dark alley")
            ])
        ]
    },
    {
        "key": "drama",
        "label": "HUMAN DRAMA",
        "voice": "en-US-JennyNeural",
        "color": (109, 40, 217),
        "hashtags": "#drama #emotional #lifelessons #storytime #shorts",
        "visual_style": "photorealistic emotional cinema portrait realistic human expression warm lighting 8k",
        "fallback_stories": [
            ("The Unopened Letter", [
                ("For twenty years, Marcus worked two jobs so his daughter could attend medical school.", "emotional portrait realistic hardworking father in workshop looking at family photo"),
                ("On graduation day, he stood quietly in the back row wearing his only clean suit.", "realistic older man smiling proudly in back row of university auditorium"),
                ("When she walked onto the stage, she refused to accept the medal without calling him up.", "realistic young female doctor in graduation gown inviting father to stage"),
                ("She handed him the diploma and whispered that every page belonged to him.", "heartwarming hug realistic father and daughter on graduation stage cinematic lighting"),
                ("Not a single person in the hall had dry eyes that afternoon. Subscribe for daily stories!", "emotional audience applauding warmly in sunlit university hall 8k")
            ])
        ]
    },
    {
        "key": "comedy",
        "label": "DAILY COMEDY",
        "voice": "en-US-AriaNeural",
        "color": (217, 119, 6),
        "hashtags": "#comedy #funny #relatable #storytime #shorts",
        "visual_style": "photorealistic bright comedy movie scene expressive funny human face 8k",
        "fallback_stories": [
            ("The Job Interview Disaster", [
                ("Leo tried to impress his interviewer by pretending he spoke fluent Italian.", "funny expressive realistic young man sweating nervously in modern office interview"),
                ("Everything went great until the CEO walked in and started speaking Italian to him.", "shocked hilarious expression realistic man facing smiling executive in suit"),
                ("Leo panicked and started naming pizza toppings with a very serious dramatic accent.", "funny realistic man gesturing wildly with hands during office meeting"),
                ("Instead of firing him, the CEO laughed so hard he offered him a job in marketing.", "two realistic men laughing hysterically inside bright modern boardroom"),
                ("Never underestimate confidence and pepperoni. Subscribe for daily laughs!", "happy realistic young man celebrating with coffee cup outside office building")
            ])
        ]
    },
    {
        "key": "truestory",
        "label": "TRUE INCREDIBLE STORIES",
        "voice": "en-US-AndrewNeural",
        "color": (4, 120, 87),
        "hashtags": "#truestory #history #facts #storytime #shorts",
        "visual_style": "photorealistic historical documentary portrait realistic human subject cinematic 8k",
        "fallback_stories": [
            ("The Man Who Saved Millions", [
                ("In 1983, Soviet officer Stanislav Petrov noticed five nuclear missiles on his radar screen.", "realistic 1980s military radar officer staring in shock at glowing green monitor"),
                ("Protocol required him to launch an immediate counterattack that would end civilization.", "tense close up realistic officer hand hovering over red alarm button dark bunker"),
                ("Something felt wrong: why would an attack start with only five missiles instead of hundreds?", "thoughtful realistic man sweating in dimly lit 1980s command center"),
                ("He trusted his gut instinct and reported a false alarm, disobeying direct military orders.", "calm determined realistic officer speaking into vintage telephone receiver"),
                ("Later, investigators proved a satellite sunlight glitch caused it. One man saved the world!", "inspiring portrait realistic older man looking peacefully at sunrise sky 8k")
            ])
        ]
    }
]

def fetch_infinite_ai_story(genre):
    prompt = (
        f"Write a gripping 5-sentence short vertical video story in the {genre['label']} genre. "
        "Return ONLY valid JSON with keys: 'title' (max 50 chars) and 'scenes' (list of 5 objects, "
        "each with 'narration' (18-24 words, engaging hook in #1 and cliffhanger/subscribe CTA in #5) "
        "and 'image_prompt' (photorealistic human character portrait scene description in English, 12 words))."
    )
    url = "https://" + "text.pollinations.ai/" + urllib.parse.quote(prompt) + "?json=true"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "InfiniteStudio/4.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8", errors="ignore").strip()
            start = raw.find("{")
            end = raw.rfind("}") + 1
            data = json.loads(raw[start:end])
            if "title" in data and isinstance(data.get("scenes"), list) and len(data["scenes"]) == 5:
                scenes = [(s["narration"], s["image_prompt"]) for s in data["scenes"]]
                return data["title"], scenes
    except Exception:
        pass
    return random.choice(genre["fallback_stories"])

def get_youtube_service():
    creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open("token.json", "w", encoding="utf-8") as tf:
            tf.write(creds.to_json())
    return build("youtube", "v3", credentials=creds)

async def generate_voice(text, voice, out_mp3):
    communicate = edge_tts.Communicate(text, voice, rate="+4%")
    await communicate.save(out_mp3)

def render_scene(ep_num, idx, genre, caption, img_prompt, out_img):
    W, H = 1080, 1920
    full_prompt = f"{img_prompt}, {genre['visual_style']}"
    encoded = urllib.parse.quote(full_prompt)
    url = "https://" + f"image.pollinations.ai/prompt/{encoded}?width=1080&height=1920&model=flux&nologo=true&seed={ep_num*50+idx}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "InfiniteStudio/4.0"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            tmp = f"scenes/inf_{ep_num}_{idx}.jpg"
            with open(tmp, "wb") as f:
                f.write(resp.read())
            img = Image.open(tmp).convert("RGB").resize((W, H))
    except Exception:
        img = Image.new("RGB", (W, H), (12, 18, 36))

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 85))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)
    try:
        font_title = ImageFont.truetype("arialbd.ttf", 40)
        font_cap = ImageFont.truetype("arialbd.ttf", 58)
    except Exception:
        font_title = ImageFont.load_default()
        font_cap = ImageFont.load_default()

    badge = f"{genre['label']} • EP #{ep_num}"
    draw.rectangle([140, 130, 940, 210], fill=genre["color"])
    draw.text((540, 170), badge, fill=(255, 255, 255), font=font_title, anchor="mm")

    wrapped = textwrap.fill(caption.upper(), width=22)
    y_center = H // 2 + 190
    for dx, dy in [(-4,-4),(4,-4),(-4,4),(4,4),(0,5)]:
        draw.multiline_text((540 + dx, y_center + dy), wrapped, fill=(0, 0, 0), font=font_cap, anchor="mm", align="center")
    draw.multiline_text((540, y_center), wrapped, fill=(255, 255, 255), font=font_cap, anchor="mm", align="center")
    img.save(out_img, quality=95)

async def produce_next_infinite_episode():
    os.makedirs("scenes", exist_ok=True)
    state_path = "infinite_state.json"
    state = json.load(open(state_path)) if os.path.exists(state_path) else {"episode_counter": 6, "genre_index": 0}

    ep_num = state["episode_counter"]
    g_idx = state["genre_index"] % len(GENRES)
    genre = GENRES[g_idx]

    title_base, scenes = fetch_infinite_ai_story(genre)
    out_file = f"Infinite_Ep{ep_num}_{genre['key']}.mp4"

    clips = []
    for i, (narration, img_prompt) in enumerate(scenes):
        mp3_path = f"scenes/v_inf_{ep_num}_{i}.mp3"
        img_path = f"scenes/f_inf_{ep_num}_{i}.jpg"
        print(f"[Ep #{ep_num} | {genre['label']} | Scene {i+1}/5] Creating Realistic Human Character Scene...")
        await generate_voice(narration, genre["voice"], mp3_path)
        render_scene(ep_num, i, genre, narration, img_prompt, img_path)
        audio = AudioFileClip(mp3_path)
        dur = audio.duration + 0.25
        clip = ImageClip(img_path)
        clip = clip.with_duration(dur) if hasattr(clip, "with_duration") else clip.set_duration(dur)
        clip = clip.with_audio(audio) if hasattr(clip, "with_audio") else clip.set_audio(audio)
        clips.append(clip)

    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(out_file, fps=30, codec="libx264", audio_codec="aac", logger=None)

    yt = get_youtube_service()
    yt_title = f"{title_base} (Ep #{ep_num}) {genre['hashtags']}"[:95]
    yt_desc = f"{title_base} — Daily {genre['label']} Series! Subscribe for new Sci-Fi, Action, Drama, Comedy & True Stories every day! {genre['hashtags']}"

    req = yt.videos().insert(
        part="snippet,status",
        body={
            "snippet": {"title": yt_title, "description": yt_desc, "tags": [genre["key"], "shorts", "storytime", "series"], "categoryId": "24"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}
        },
        media_body=MediaFileUpload(out_file, chunksize=-1, resumable=True, mimetype="video/mp4")
    )
    resp = None
    while resp is None:
        _, resp = req.next_chunk()

    # Clean up temporary scene files to keep disk space free forever
    for i in range(5):
        for p in [f"scenes/v_inf_{ep_num}_{i}.mp3", f"scenes/f_inf_{ep_num}_{i}.jpg", f"scenes/inf_{ep_num}_{i}.jpg"]:
            if os.path.exists(p):
                os.remove(p)

    try:
        import subprocess
        h_url = os.environ.get("TIKTOK_WEBHOOK_URL", "").strip()
        print("CHECKING_TIKTOK_HOOK:", bool(h_url))
        if h_url and os.path.exists(out_file):
            up = subprocess.check_output(["curl", "-s", "-F", "reqtype=fileupload", "-F", "time=24h", "-F", f"fileToUpload=@{out_file}", "https://" + "litterbox.catbox." + "moe/resources/internals/api.php"], timeout=60).decode().strip()
            if not up.startswith("http"):
                r2 = subprocess.check_output(["curl", "-s", "-F", f"file=@{out_file}", "https://" + "tmpfiles." + "org/api/v1/upload"], timeout=60).decode()
                up = json.loads(r2)["data"]["url"].replace("tmpfiles.org/", "tmpfiles.org/dl/")
            pl = json.dumps({"title": yt_title, "description": yt_desc, "video_url": up, "youtube_id": vid_id}).encode("utf-8")
            ans = urllib.request.urlopen(urllib.request.Request(h_url, data=pl, headers={"Content-Type": "application/json", "User-Agent": "SciFiBot/4.0"}), timeout=25).read().decode()
            print("TIKTOK_WEBHOOK_SENT_OK:", ans, up)
    except Exception as ex:
        print("TIKTOK_WEBHOOK_ERR:", ex)

    state["episode_counter"] = ep_num + 1
    state["genre_index"] = g_idx + 1
    json.dump(state, open(state_path, "w"))
    print(f"\nINFINITE_STUDIO_PUBLISHED_EP_{ep_num} ({genre['label']})! Video ID: {resp['id']}")

if __name__ == "__main__":
    asyncio.run(produce_next_infinite_episode())

