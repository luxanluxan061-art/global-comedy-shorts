import os, random, time, requests
import numpy as np
from moviepy.editor import VideoFileClip, AudioClip, concatenate_videoclips

PIXABAY_KEY = os.environ.get("PIXABAY_API_KEY", "")
p_host = "pixabay" + "." + "com"
headers = {"User-Agent": "Mozilla/5.0"}

ANIMAL_QUERIES = [
    "funny cat", "cute puppy playing", "funny dog", "cat jumping",
    "kitten playing", "funny monkey", "cute hamster", "ducklings walking"
]

def get_clip(query, idx, target_dur=6.0):
    r = requests.get(
        "https://" + p_host + "/api/videos/",
        params={"key": PIXABAY_KEY, "q": query, "per_page": 15},
        headers=headers,
        timeout=25
    )
    hits = r.json().get("hits", []) if r.status_code == 200 else []
    if not hits:
        return None
    random.shuffle(hits)
    for item in hits:
        videos = item.get("videos", {})
        link = videos.get("medium", {}).get("url") or videos.get("small", {}).get("url")
        if link:
            vid_file = f"clip_{idx}.mp4"
            with open(vid_file, "wb") as f:
                f.write(requests.get(link, timeout=40).content)
            clip = VideoFileClip(vid_file).without_audio()
            if clip.duration < 2.5:
                continue
            dur = min(clip.duration, target_dur)
            clip = clip.subclip(0, dur)
            w, h = clip.size
            target_w = int(h * 9 / 16)
            if w > target_w:
                clip = clip.crop(x_center=w / 2, width=target_w)
            return clip.resize((720, 1280))
    return None

def make_cheerful_bgm(duration):
    notes = [523.25, 659.25, 783.99, 1046.50, 783.99, 659.25, 587.33, 698.46]
    def sound_frame(t):
        if isinstance(t, np.ndarray):
            beat_idx = (t * 4).astype(int) % len(notes)
            freq = np.array([notes[i] for i in beat_idx])
            env = np.exp(-6.0 * ((t * 4) % 1.0))
            wave = 0.18 * env * (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t))
            return np.column_stack((wave, wave))
        beat_idx = int(t * 4) % len(notes)
        freq = notes[beat_idx]
        env = np.exp(-6.0 * ((t * 4) % 1.0))
        val = 0.18 * env * (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t))
        return [val, val]
    return AudioClip(sound_frame, duration=duration, fps=44100)

def build_comedy_short():
    selected = random.sample(ANIMAL_QUERIES, 5)
    clips = []
    for i, q in enumerate(selected):
        c = get_clip(q, i, target_dur=6.0)
        if c is not None:
            clips.append(c)
        time.sleep(1)

    final_vid = concatenate_videoclips(clips, method="compose")
    bgm = make_cheerful_bgm(final_vid.duration)
    final_vid = final_vid.set_audio(bgm)
    final_vid.write_videofile("final_short.mp4", fps=24, codec="libx264", audio_codec="aac", preset="fast", ffmpeg_params=["-crf", "26"])

if __name__ == "__main__":
    build_comedy_short()
