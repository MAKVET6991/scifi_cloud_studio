import asyncio, os, json, random, textwrap, urllib.request, urllib.parse, subprocess
import edge_tts
from PIL import Image, ImageDraw, ImageFont
try:
    from moviepy.editor import ImageClip, AudioFileClip, VideoFileClip, concatenate_videoclips
except ImportError:
    from moviepy import ImageClip, AudioFileClip, VideoFileClip, concatenate_videoclips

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
        "bg_fallback": (10, 25, 47),
        "hashtags": "#scifi #future #space #storytime #shorts",
        "visual_style": "photorealistic cinematic sci-fi movie still realistic human character dramatic lighting 8k",
        "fallback_stories": [
            ("Quantum Mirror", [
                ("In the year 2088, a brilliant Tokyo physicist built a quantum mirror that showed tomorrow instead of today.", "realistic japanese physicist looking into glowing futuristic mirror in dark lab 8k"),
                ("At first, Dr. Kenji only saw small details like tomorrow's rain or messages arriving on his phone.", "realistic male scientist examining glowing holographic glass reflections in laboratory"),
                ("Every morning at six, he watched his future self write stock numbers across the glass surface.", "realistic male scientist taking notes from glowing holographic mirror reflections"),
                ("Within three months, his quiet laboratory became one of the wealthiest research centers in Asia.", "futuristic high tech laboratory interior with glowing blue servers and scientist"),
                ("Until Tuesday morning, when the mirror showed his laboratory completely empty and engulfed in flames.", "shocked realistic man looking at reflection of burning futuristic laboratory"),
                ("He realized he had less than twelve hours to discover who was coming to destroy his invention.", "realistic man running through rainy futuristic tokyo street at night cinematic"),
                ("When the steel door finally opened at midnight, the intruder was wearing his own face. Subscribe for more!", "dramatic face off two identical realistic men in dark sci-fi corridor 8k")
            ])
        ]
    },
    {
        "key": "action",
        "label": "HIGH-OCTANE ACTION",
        "voice": "en-US-GuyNeural",
        "color": (185, 28, 28),
        "bg_fallback": (38, 12, 18),
        "hashtags": "#action #thriller #adventure #storytime #shorts",
        "visual_style": "photorealistic hollywood action movie still realistic human hero dramatic lighting 8k",
        "fallback_stories": [
            ("Midnight Extraction", [
                ("With forty seconds left on the rooftop clock, Agent Maya had only one desperate shot across the gap.", "realistic female secret agent in tactical jacket on skyscraper rooftop at night rain 8k"),
                ("Three armored helicopters locked their blinding spotlights onto her position high above the city.", "realistic action hero shielding eyes from bright helicopter spotlight on rooftop"),
                ("Inside her titanium briefcase was the encrypted drive that could prevent a global power blackout.", "close up realistic human hand gripping metallic briefcase on rainy rooftop"),
                ("Every exit stair below was blocked by mercenaries closing in from all forty floors.", "dramatic action scene armored guards climbing dark skyscraper stairwell with flashlights"),
                ("She sprinted full speed toward the concrete edge and leaped onto the passing cargo crane.", "dramatic mid-air leap realistic stunt woman between skyscrapers at night cinematic"),
                ("Sparks flew as she caught the steel cable just meters above the street traffic below.", "realistic action heroine hanging onto steel crane cable over glowing city night"),
                ("She landed safely on the next roof, only to realize the drive had already been swapped. Subscribe for more!", "shocked realistic female agent opening empty metallic case inside dark alley")
            ])
        ]
    },
    {
        "key": "drama",
        "label": "HUMAN DRAMA",
        "voice": "en-US-JennyNeural",
        "color": (109, 40, 217),
        "bg_fallback": (24, 16, 46),
        "hashtags": "#drama #emotional #lifelessons #storytime #shorts",
        "visual_style": "photorealistic emotional cinema portrait realistic human expression warm lighting 8k",
        "fallback_stories": [
            ("The Unopened Letter", [
                ("For twenty long years, Marcus worked two exhausting jobs so his daughter could attend medical school.", "emotional portrait realistic hardworking father in workshop looking at family photo"),
                ("He wore the same faded jacket every winter so she would never worry about tuition bills.", "realistic older man walking in autumn rain wearing worn coat carrying lunchbox"),
                ("On graduation day, he stood quietly in the back row wearing his only clean dark suit.", "realistic older man smiling proudly in back row of university auditorium"),
                ("When the dean called her name, she walked onto the stage and paused at the microphone.", "realistic young female doctor in graduation gown standing at university podium"),
                ("She refused to accept the gold medal without inviting her father up beside her.", "realistic young female doctor inviting her father onto graduation stage"),
                ("She placed the diploma in his rough hands and whispered that every single page belonged to him.", "heartwarming hug realistic father and daughter on graduation stage cinematic lighting"),
                ("Not a single person in the entire auditorium had dry eyes that afternoon. Subscribe for daily stories!", "emotional audience applauding warmly in sunlit university hall 8k")
            ])
        ]
    },
    {
        "key": "comedy",
        "label": "DAILY COMEDY",
        "voice": "en-US-AriaNeural",
        "color": (217, 119, 6),
        "bg_fallback": (42, 26, 10),
        "hashtags": "#comedy #funny #relatable #storytime #shorts",
        "visual_style": "photorealistic bright comedy movie scene expressive funny human face 8k",
        "fallback_stories": [
            ("The Job Interview Disaster", [
                ("Leo tried to impress his interviewer by claiming on his resume that he spoke fluent Italian.", "funny expressive realistic young man sweating nervously in modern office interview"),
                ("He figured nobody at a small software startup in Ohio would ever actually test him.", "confident funny realistic young man smiling awkwardly across office desk"),
                ("Everything went smoothly until the company CEO walked in and greeted him in rapid Italian.", "shocked hilarious expression realistic man facing smiling executive in suit"),
                ("Leo panicked completely and started naming pizza toppings with a very serious dramatic accent.", "funny realistic man gesturing wildly with hands during office meeting"),
                ("He pointed at the quarterly chart and passionately declared pepperoni and extra mozzarella.", "hilarious office scene young man pointing seriously at business chart"),
                ("Instead of firing him on the spot, the CEO laughed so hard he choked on his espresso.", "two realistic men laughing hysterically inside bright modern boardroom"),
                ("He was hired on the spot for creative marketing. Never underestimate confidence! Subscribe for more!", "happy realistic young man celebrating with coffee cup outside office building")
            ])
        ]
    },
    {
        "key": "truestory",
        "label": "TRUE INCREDIBLE STORIES",
        "voice": "en-US-AndrewNeural",
        "color": (4, 120, 87),
        "bg_fallback": (10, 34, 28),
        "hashtags": "#truestory #history #facts #storytime #shorts",
        "visual_style": "photorealistic historical documentary portrait realistic human subject cinematic 8k",
        "fallback_stories": [
            ("The Man Who Saved Millions", [
                ("In September 1983, Soviet officer Stanislav Petrov noticed five incoming missiles on his radar screen.", "realistic 1980s military radar officer staring in shock at glowing green monitor"),
                ("The early warning computer flashed the word LAUNCH in bright red letters across the bunker.", "close up glowing red alarm screen inside dimly lit 1980s command center"),
                ("Strict protocol required him to report an immediate attack that would trigger nuclear war.", "tense close up realistic officer hand hovering over red alarm button dark bunker"),
                ("Something felt wrong: why would an attack start with only five missiles instead of hundreds?", "thoughtful realistic man sweating in dimly lit 1980s command center"),
                ("With sirens blaring, he had less than four minutes to decide the fate of humanity.", "dramatic portrait realistic officer under red emergency bunker lights"),
                ("He trusted his gut instinct and reported a false alarm, disobeying direct military orders.", "calm determined realistic officer speaking into vintage telephone receiver"),
                ("Later, investigators proved sunlight reflecting off clouds fooled the satellite. One man saved the world!", "inspiring portrait realistic older man looking peacefully at sunrise sky 8k")
            ])
        ]
    }
]

def load_best_font(size):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "arialbd.ttf"
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()

def fetch_infinite_ai_story(genre):
    prompt = (
        f"Write a gripping 7-scene short vertical video story in the {genre['label']} genre. "
        "Each scene narration MUST be 22 to 28 words long so the total story is 165 words (62 seconds spoken). "
        "Return ONLY valid JSON with keys: 'title' (max 50 chars) and 'scenes' (list of 7 objects, "
        "each with 'narration' (22-28 words, dramatic hook in #1 and cliffhanger/subscribe CTA in #7) "
        "and 'image_prompt' (photorealistic human character portrait scene description in English, 12 words))."
    )
    url = "https://" + "text.pollinations.ai/" + urllib.parse.quote(prompt) + "?json=true"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "InfiniteStudio/6.0"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw = resp.read().decode("utf-8", errors="ignore").strip()
            start = raw.find("{")
            end = raw.rfind("}") + 1
            data = json.loads(raw[start:end])
            if "title" in data and isinstance(data.get("scenes"), list) and len(data["scenes"]) >= 7:
                scenes = [(s["narration"], s["image_prompt"]) for s in data["scenes"][:7]]
                total_words = sum(len(n.split()) for n, _ in scenes)
                if total_words >= 125:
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
    communicate = edge_tts.Communicate(text, voice, rate="-6%")
    await communicate.save(out_mp3)

def download_scene_image(ep_num, idx, genre, img_prompt):
    W, H = 1080, 1920
    full_prompt = f"{img_prompt}, {genre['visual_style']}"
    encoded = urllib.parse.quote(full_prompt)
    for attempt in range(3):
        seed = ep_num * 100 + idx * 10 + attempt
        url = "https://" + f"image.pollinations.ai/prompt/{encoded}?width=1080&height=1920&model=flux&nologo=true&seed={seed}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"InfiniteStudio/6.{attempt}"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
                if len(data) > 15000:
                    tmp = f"scenes/inf_{ep_num}_{idx}.jpg"
                    with open(tmp, "wb") as f:
                        f.write(data)
                    return Image.open(tmp).convert("RGB").resize((W, H))
        except Exception:
            pass
    # Rich cinematic gradient fallback instead of flat blue
    img = Image.new("RGB", (W, H), genre["bg_fallback"])
    draw_bg = ImageDraw.Draw(img)
    r, g, b = genre["color"]
    for y in range(H):
        factor = 1.0 - (y / H) * 0.65
        draw_bg.line([(0, y), (W, y)], fill=(int(r * factor * 0.45), int(g * factor * 0.45), int(b * factor * 0.45)))
    return img

def download_real_ai_video_clip(ep_num, idx, genre, img_prompt, target_dur):
    full_prompt = f"{img_prompt}, {genre['visual_style']}, smooth natural character movement, cinematic camera"
    encoded = urllib.parse.quote(full_prompt)
    vid_tmp = f"scenes/raw_vid_{ep_num}_{idx}.mp4"
    for model_name in ["wan", "ltx-video", "seedance"]:
        url = "https://" + f"video.pollinations.ai/prompt/{encoded}?model={model_name}&width=720&height=1280&nologo=true&seed={ep_num*100+idx}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "InfiniteVideoStudio/1.0"})
            with urllib.request.urlopen(req, timeout=55) as resp:
                data = resp.read()
                if len(data) > 50000 and b"ftyp" in data[:64]:
                    with open(vid_tmp, "wb") as f:
                        f.write(data)
                    vclip = VideoFileClip(vid_tmp)
                    vclip = vclip.without_audio() if hasattr(vclip, "without_audio") else vclip.set_audio(None)
                    vclip = vclip.resized((1080, 1920)) if hasattr(vclip, "resized") else vclip.resize((1080, 1920))
                    if vclip.duration < target_dur:
                        loops = int(target_dur / max(vclip.duration, 0.5)) + 1
                        vclip = concatenate_videoclips([vclip] * loops)
                    vclip = vclip.subclipped(0, target_dur) if hasattr(vclip, "subclipped") else vclip.subclip(0, target_dur)
                    print(f"REAL_AI_VIDEO_CLIP_GENERATED ({model_name}) for scene {idx+1}!")
                    return vclip
        except Exception:
            pass
    return None

def render_scene(ep_num, idx, genre, caption, img_prompt, out_img):
    W, H = 1080, 1920
    img = download_scene_image(ep_num, idx, genre, img_prompt)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 95))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    font_title = load_best_font(42)
    font_cap = load_best_font(58)

    badge = f"{genre['label']} • EP #{ep_num}"
    draw.rounded_rectangle([120, 120, 960, 210], radius=24, fill=genre["color"])
    draw.text((540, 165), badge, fill=(255, 255, 255), font=font_title, anchor="mm")

    wrapped = textwrap.fill(caption.upper(), width=22)
    y_center = H // 2 + 210
    for dx, dy in [(-4,-4),(4,-4),(-4,4),(4,4),(0,5),(-5,0),(5,0)]:
        draw.multiline_text((540 + dx, y_center + dy), wrapped, fill=(0, 0, 0), font=font_cap, anchor="mm", align="center", spacing=14)
    draw.multiline_text((540, y_center), wrapped, fill=(255, 255, 255), font=font_cap, anchor="mm", align="center", spacing=14)
    img.save(out_img, quality=95)

def upload_video(yt, file_path, title, desc, tags):
    req = yt.videos().insert(
        part="snippet,status",
        body={
            "snippet": {"title": title[:95], "description": desc, "tags": tags, "categoryId": "24"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}
        },
        media_body=MediaFileUpload(file_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    )
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    return resp["id"]

async def produce_next_infinite_episode():
    os.makedirs("scenes", exist_ok=True)
    state_path = "infinite_state.json"
    state = json.load(open(state_path)) if os.path.exists(state_path) else {"episode_counter": 6, "genre_index": 0, "recent_files": []}
    recent_files = state.get("recent_files", [])

    ep_num = state["episode_counter"]
    g_idx = state["genre_index"] % len(GENRES)
    genre = GENRES[g_idx]

    title_base, scenes = fetch_infinite_ai_story(genre)
    out_file = f"Infinite_Ep{ep_num}_{genre['key']}.mp4"

    clips = []
    for i, (narration, img_prompt) in enumerate(scenes):
        mp3_path = f"scenes/v_inf_{ep_num}_{i}.mp3"
        img_path = f"scenes/f_inf_{ep_num}_{i}.jpg"
        print(f"[Ep #{ep_num} | {genre['label']} | Scene {i+1}/{len(scenes)}] Rendering HD 62s+ Episode...")
        await generate_voice(narration, genre["voice"], mp3_path)
        audio = AudioFileClip(mp3_path)
        dur = audio.duration + 0.55
        real_vclip = download_real_ai_video_clip(ep_num, i, genre, img_prompt, dur)
        if real_vclip is not None:
            clip = real_vclip
        else:
            render_scene(ep_num, i, genre, narration, img_prompt, img_path)
            base_clip = ImageClip(img_path)
            base_clip = base_clip.with_duration(dur) if hasattr(base_clip, "with_duration") else base_clip.set_duration(dur)
            if hasattr(base_clip, "resized"):
                clip = base_clip.resized(lambda t: 1.0 + 0.14 * (t / max(dur, 0.1)))
            elif hasattr(base_clip, "resize"):
                clip = base_clip.resize(lambda t: 1.0 + 0.14 * (t / max(dur, 0.1)))
            else:
                clip = base_clip
        clip = clip.with_audio(audio) if hasattr(clip, "with_audio") else clip.set_audio(audio)
        clips.append(clip)

    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(out_file, fps=30, codec="libx264", audio_codec="aac", logger=None)

    yt = get_youtube_service()
    yt_title = f"{title_base} (Ep #{ep_num}) {genre['hashtags']}"
    yt_desc = (
        f"{title_base} — Full 1-Minute Story! Subscribe for daily Sci-Fi, Action, Drama, Comedy & True Stories!\n"
        "Practice English with MakLingo AI: https://railway.app"
        "Shop & Explore MakVet: Link in Bio! " + genre["hashtags"]
    )
    vid_id = upload_video(yt, out_file, yt_title, yt_desc, [genre["key"], "shorts", "storytime", "series"])
    print(f"PUBLISHED_62S_EPISODE_{ep_num}! Video ID: {vid_id}")

    try:
        h_url = os.environ.get("TIKTOK_WEBHOOK_URL", "").strip()
        if h_url and os.path.exists(out_file):
            tag_name = f"vid-{ep_num}"
            subprocess.run(["gh", "release", "create", tag_name, out_file, "--title", f"Ep {ep_num}", "--notes", "Public MP4"], check=True)
            up = "https://" + "github." + f"com/MAKVET6991/scifi_cloud_studio/releases/download/{tag_name}/{out_file}"
            pl = json.dumps({"title": yt_title, "description": yt_desc, "video_url": up, "episode": ep_num}).encode("utf-8")
            ans = urllib.request.urlopen(urllib.request.Request(h_url, data=pl, headers={"Content-Type": "application/json", "User-Agent": "SciFiBot/8.0"}), timeout=25).read().decode()
            print("TIKTOK_WEBHOOK_SENT_OK:", ans, up)
    except Exception as ex:
        print("TIKTOK_WEBHOOK_ERR:", ex)

    recent_files.append(out_file)
    existing_recent = [f for f in recent_files if os.path.exists(f)]
    if len(existing_recent) >= 7:
        comp_file = f"Compilation_Mega_Stories_Vol_{ep_num}.mp4"
        print(f"Building 8-minute Compilation Video: {comp_file}...")
        vclips = [VideoFileClip(f) for f in existing_recent[-7:]]
        comp_final = concatenate_videoclips(vclips, method="compose")
        comp_final.write_videofile(comp_file, fps=30, codec="libx264", audio_codec="aac", logger=None)
        comp_id = upload_video(
            yt, comp_file,
            f"Best Sci-Fi, Action, Drama & True Stories Compilation (Vol #{ep_num}) #stories #movie",
            "8+ Minutes of gripping AI-narrated stories! Subscribe for daily episodes! https://railway.app",
            ["stories", "scifi", "action", "drama", "compilation"]
        )
        print(f"PUBLISHED_8MIN_COMPILATION_VIDEO! Video ID: {comp_id}")
        for vc in vclips:
            vc.close()
        for old_f in existing_recent:
            if os.path.exists(old_f):
                os.remove(old_f)
        if os.path.exists(comp_file):
            os.remove(comp_file)
        recent_files = []

    for i in range(len(scenes)):
        for p in [f"scenes/v_inf_{ep_num}_{i}.mp3", f"scenes/f_inf_{ep_num}_{i}.jpg", f"scenes/inf_{ep_num}_{i}.jpg", f"scenes/raw_vid_{ep_num}_{i}.mp4"]:
            if os.path.exists(p):
                os.remove(p)

    state["episode_counter"] = ep_num + 1
    state["genre_index"] = g_idx + 1
    state["recent_files"] = recent_files
    json.dump(state, open(state_path, "w"))

if __name__ == "__main__":
    asyncio.run(produce_next_infinite_episode())
