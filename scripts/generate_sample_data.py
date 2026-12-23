#!/usr/bin/env python3
"""Generate fully synthetic data for the demo dashboard.

Nothing here comes from a real ad account. Creative names, producers, tags,
spend and installs are all invented; the numbers follow simple rules (a few tags
get an IPM boost, spend is log-normal) so the charts have a story to tell.

Run:  python3 scripts/generate_sample_data.py   ->  data/sample-db.json
"""
import json, math, random, os

random.seed(2026)
DEMO_TODAY = "2026-12-20"           # the demo behaves as if this is "today"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "sample-db.json")

# ---------------------------------------------------------------- tag dictionary
# key (normalised code) -> (code, label, description)
TAGS = {
  # Creative type
  "ugch": ("ugch", "UGC hybrid", "Creator-style footage mixed with produced game footage."),
  "ugcp": ("ugcp", "UGC pure", "Fully creator-made, native-looking video."),
  "meme": ("meme", "Meme", "Built on a current meme format."),
  "ani": ("ani", "Animation", "Fully animated creative."),
  "real": ("real", "Live action", "Real people filmed on camera."),
  "markt": ("markt", "Marketability test", "A quick concept test, not a full production."),
  # Style
  "2d": ("2d", "2D", "Flat 2D visuals."),
  "3d": ("3d", "3D", "3D rendered visuals."),
  "gam": ("gam", "Gamified", "Playable-feeling interaction in the video."),
  "pov": ("pov", "POV", "Shot from the player's point of view."),
  "story": ("story", "Story", "A narrative with a beginning, middle and end."),
  "react": ("react", "Reaction", "Someone reacting to the game or an event."),
  "splitscreen": ("split screen", "Split screen", "Two scenes shown side by side."),
  # Gameplay
  "gp": ("gp", "Native gameplay", "Footage from the real game."),
  "fab": ("fab", "Fabricated gameplay", "Staged gameplay that is not in the real game."),
  "mini": ("mini", "Mini game", "A small game made for the ad."),
  "nogp": ("nogp", "No gameplay", "No game footage at all."),
  # Audio
  "voh": ("voh", "Human voiceover", "A person recorded the voiceover."),
  "voai": ("voai", "AI voiceover", "Voiceover generated with AI."),
  "novo": ("novo", "No voiceover", "Music or sound effects only."),
  "noaiau": ("no aiau", "No AI audio", "Audio is not AI generated."),
  # AI
  "ai": ("ai", "AI visuals", "AI was used to generate the visuals."),
  "noai": ("noai", "Non-AI", "No AI was used for the visuals."),
  # Tone
  "thum": ("t-hum", "Humorous", "Playful, joke-led tone."),
  "tdram": ("t-dram", "Dramatic", "High-stakes, emotional tone."),
  "tshock": ("t-shock", "Shocking", "Surprising or provocative tone."),
  "trel": ("t-rel", "Relatable", "Everyday situations the viewer recognises."),
  # Player motivation
  "motesc": ("mot-esc", "Escapism", "Appeals to living another life."),
  "motpower": ("mot-power", "Power", "Appeals to winning and achievement."),
  "motcur": ("mot-cur", "Curiosity", "Appeals to finding out what happens."),
  "motsocial": ("mot-social", "Social", "Appeals to friends and rivalry."),
  # Outcome
  "win": ("win", "Positive outcome", "The story ends well."),
  "lose": ("lose", "Negative outcome", "The story ends badly."),
  "cliff": ("cliff", "Cliffhanger", "The story ends unresolved."),
  "neut": ("neut", "Neutral outcome", "No clear win or loss."),
  # Elements
  "cap": ("cap", "Captions", "On-screen captions."),
  "end": ("end", "End card", "A closing end card."),
  "cta": ("cta", "CTA", "A spoken or written call to action."),
  # Hook
  "chal": ("chal", "Challenge hook", "Opens with a challenge."),
  "list": ("list", "Listicle hook", "Opens with a ranked list."),
  "trend": ("trend", "Trend hook", "Opens on a trending format."),
  "hk": ("hk", "Other hook", "A hook that fits no other category."),
  # Character
  "m": ("m", "Male lead", "A male main character."),
  "f": ("f", "Female lead", "A female main character."),
  "celeb": ("celeb", "Celebrity", "A celebrity or lookalike lead."),
  # Format / content bucket / theme / language
  "vid": ("vid", "Video", "Video creative."),
  "stc": ("stc", "Static", "Still-image creative."),
  "cbfam": ("cb-family", "Family", "Content bucket: family stories."),
  "cbwork": ("cb-work", "Work", "Content bucket: careers and money."),
  "thheist": ("th-heist", "Heist", "Theme: a heist or crime plot."),
  "thromance": ("th-romance", "Romance", "Theme: dating and relationships."),
  "langen": ("lang-en", "English", "English-language creative."),
  "langes": ("lang-es", "Spanish", "Spanish-language creative."),
}
# hidden effect of each tag on IPM (multiplier) - this is what the charts should discover
BOOST = {"3d": 1.30, "ugch": 1.15, "gam": 1.20, "pov": 1.10, "voh": 1.10, "voai": 0.80, "ai": 0.85,
         "thum": 1.15, "tshock": 1.20, "cliff": 1.25, "lose": 0.85, "mini": 1.30, "nogp": 0.70,
         "trend": 1.10, "chal": 1.15, "2d": 0.90, "motpower": 1.10, "celeb": 1.25, "splitscreen": 1.10}
GROUP_TAGS = {
  "type": ["ugch", "ugcp", "meme", "ani", "real", "markt"],
  "style": ["2d", "3d", "gam", "pov", "story", "react", "splitscreen"],
  "game": ["gp", "fab", "mini", "nogp"],
  "audio": ["voh", "voai", "novo"],
  "tone": ["thum", "tdram", "tshock", "trel"],
  "mot": ["motesc", "motpower", "motcur", "motsocial"],
  "outcome": ["win", "lose", "cliff", "neut"],
  "hook": ["chal", "list", "trend", "hk"],
  "char": ["m", "f", "celeb"],
  "bucket": ["cbfam", "cbwork"],
  "theme": ["thheist", "thromance"],
}
CONCEPTS = ["Castle Heist", "Moving Day", "Late Rent", "Dream Job", "Blind Date", "Lottery Win", "Road Trip",
  "Surprise Party", "Pet Rescue", "Lost Wallet", "New Neighbour", "Garage Sale", "Talent Show", "Night Shift",
  "Family Recipe", "Lucky Break", "Rooftop Chase", "Wedding Crash", "Backyard Farm", "Space Tourist",
  "Quiet Library", "Taxi Tales", "Bake Off", "Tiny House", "Island Escape", "Pop Quiz", "Mystery Box",
  "Camping Fail", "Open Mic", "Flash Sale", "Haunted Flat", "Treasure Map", "Lemonade Boss", "Cousin Drama",
  "Daily Grind", "Big Interview", "Snow Day", "Karaoke Night", "Parking War", "Birthday Mixup", "Gym Rival",
  "Coffee Shop", "Fix It Fast", "Sky Diving", "Tiny Garden", "Boat Party", "Movie Set", "Market Day",
  "Vintage Find", "Bus Stop", "Neighbour Feud", "Tea Time", "Pizza Night", "City Marathon", "Old Photos",
  "Magic Trick", "Train Delay", "Summer Camp", "Yard Sale 2", "Game Night"]
PRODUCERS = ["Ava", "Ben", "Cleo", "Dev"]
CHANNELS = ["Facebook", "TikTok", "Snapchat", "Moloco", "Unity Ads", "AppLovin", "Mintegral", "Google Ads"]
CH_W = [5, 4, 2, 2, 2, 2, 1, 2]

def iso_add(d, n):
    import datetime
    return (datetime.date.fromisoformat(d) + datetime.timedelta(days=n)).isoformat()

def tag_dict():
    return {k: {"code": c, "label": l, "desc": d} for k, (c, l, d) in TAGS.items()}

# ---------------------------------------------------------------- creatives
creatives = []
for i, concept in enumerate(CONCEPTS):
    num = 2101 + i
    tags = ["vid"]
    for g, opts in GROUP_TAGS.items():
        p = {"type": 1, "style": 1, "game": 1, "audio": 1, "tone": .8, "mot": .7, "outcome": .8, "hook": .6, "char": .6, "bucket": .5, "theme": .4}[g]
        if random.random() < p: tags.append(random.choice(opts))
    tags.append(random.choice(["langen"] * 5 + ["langes"]))
    if random.random() < .12: tags = [t for t in tags if t != "vid"] + ["stc"]
    tags = list(dict.fromkeys(tags))
    if "ai" not in tags and random.random() < .2: tags.append("ai")
    fmt = "static" if "stc" in tags else "video"
    ipm = 1.5 * math.prod(BOOST.get(t, 1.0) for t in tags) * random.lognormvariate(0, .22)
    ipm = min(max(ipm, .5), 7.5)
    spend = max(300, random.lognormvariate(8.4, .9))
    producer = random.choice(PRODUCERS)
    produced = iso_add(DEMO_TODAY, -random.randint(6, 85))
    length = random.choice([15, 22, 28, 33, 37, 45]) if fmt == "video" else None
    ext = ".mp4" if fmt == "video" else ".png"
    name = f"DEMO_{num}_{concept}_BAU_9x16" + (f"_{length}s" if length else "") + ext
    creatives.append(dict(num=str(num), concept=concept, tags=tags, fmt=fmt, ipm=ipm, spend=spend, producer=producer,
                          produced=produced, length=length, name=name, live=True))
# last six are fresh and not live yet
for c in creatives[-6:]:
    c["live"] = False; c["produced"] = iso_add(DEMO_TODAY, -random.randint(1, 5)); c["spend"] = 0
LIVE = [c for c in creatives if c["live"]]

def metrics(c, spend=None):
    spend = c["spend"] if spend is None else spend
    cpm = random.uniform(5, 11)
    imp = spend / cpm * 1000
    ctr = random.uniform(.7, 2.4)
    installs = imp * c["ipm"] / 1000
    clicks = imp * ctr / 100
    return dict(cost=spend, imp=imp, clk=clicks, installs=installs, ctr=ctr)

# ---------------------------------------------------------------- inh snapshot
rows, byNum, masterTags, masterDates = [], {}, {}, {}
for c in creatives:
    masterTags[c["num"]] = c["tags"]; masterDates[c["num"]] = c["produced"]
    m = metrics(c) if c["live"] else dict(cost=0, imp=0, clk=0, installs=0)
    rows.append(dict(producer=c["producer"], name=c["name"], cost=round(m["cost"], 2), installs=round(m["installs"]),
                     tags=c["tags"], tagged=True, cpi=(m["cost"] / m["installs"]) if m["installs"] else None,
                     format=c["fmt"], **({"fromMaster": True} if not c["live"] else {})))
    if not c["live"]: continue
    chs = random.sample(CHANNELS, random.choice([1, 2, 3]))
    roas1 = random.uniform(.18, .5); ret1 = random.uniform(.28, .46)
    byNum[c["num"]] = dict(cost=round(m["cost"], 2), installs=round(m["installs"]), imp=round(m["imp"]), clk=round(m["clk"]),
                           rev1=round(m["cost"] * roas1, 2), u1=round(m["installs"] * ret1, 1), name=c["name"].rsplit(".", 1)[0],
                           ctype="video" if c["fmt"] == "video" else "image", ch={x: 1 for x in chs}, url="",
                           first=iso_add(c["produced"], random.randint(1, 4)))
# one creative with broken tracking (clicks lower than installs) to show the CVR > 100% flag
bad = LIVE[3]["num"]; byNum[bad]["clk"] = round(byNum[bad]["installs"] * .6)
inh = dict(rows=rows, dict=tag_dict(), unknown={}, masterTags=masterTags, masterDates=masterDates,
           af=dict(range={"days": 90}, window={"start": iso_add(DEMO_TODAY, -89), "end": DEMO_TODAY}, byNum=byNum,
                   truncated={}, hasRates=True, hasD1=True, hasFirst=True, at=1797000000000))

# ---------------------------------------------------------------- top creatives snapshot
raw = []
for c in LIVE[:34]:
    chs = list(byNum[c["num"]]["ch"].keys())
    for ch in chs:
        for os_ in random.sample(["android", "ios"], random.choice([1, 2])):
            share = random.uniform(.15, .6); m = metrics(c, c["spend"] * share * (.35 if len(chs) > 1 else 1))
            roas7 = random.uniform(.25, .7); ret7 = random.uniform(.1, .2)
            cid = f"{c['num']}{ch[:2].lower()}{os_[0]}"
            w2 = m["cost"] / 4 * random.uniform(.6, 1.4); w1 = m["cost"] / 4 * random.uniform(.6, 1.4)
            fmt = "image" if c["fmt"] == "static" else ("playable" if c["num"] in ("2110", "2124") else "video")
            raw.append(dict(id=cid, name=c["name"], channel=ch, os=os_, format=fmt, strategy="ENG", car=False,
                            len=c["length"] if fmt == "video" else None, url="", spend=round(m["cost"], 2), installs=round(m["installs"]),
                            imp=round(m["imp"]), clk=round(m["clk"]), rev7=round(m["cost"] * roas7, 2), u7=round(m["installs"] * ret7, 1),
                            p25=round(m["imp"] * random.uniform(.18, .35)) if ch == "Facebook" else None,
                            w=dict(c1=round(w1, 2), c2=round(w2, 2), i1=round(w1 / 3.2), i2=round(w2 / 3.2 * random.uniform(.7, 1.1)),
                                   m1=round(w1 / 8 * 1000), m2=round(w2 / 8 * 1000))))
top = dict(raw=raw, window=dict(start="2026-11-20", end="2026-12-19", w1s="2026-11-30", w1e="2026-12-06", w2s="2026-12-07", w2e="2026-12-13"),
           truncated={}, range={"days": 30}, ctv=None, stratLog=[], metaHook={}, metaFreq={}, schema=3)

# ---------------------------------------------------------------- creative test winners snapshot
tests, winners = [], []
weeks = [("2026-12-10", "2026-12-15"), ("2026-12-03", "2026-12-08"), ("2026-11-26", "2026-12-01")]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
def md(s): return f"{MON[int(s[5:7]) - 1]} {int(s[8:])}"
pool = [c for c in LIVE]
control_of = {}
for wi, (since, until) in enumerate(weeks):
    sync = iso_add(until, 1)
    rng = md(since).split()[0] == md(until).split()[0]
    label = f"{md(sync)} {sync[:4]} ({md(since)}-{until[8:] if rng else md(until)} Batch)"
    for plat in ("Android", "iOS"):
        tid = f"{since}-{plat}"; tests.append(dict(id=tid, label=f"{label} \u00b7 {plat}", testWindow=f"{since} to {until}"))
        picks = random.sample(pool, 9)
        ctl = picks[0]["num"]; control_of[tid] = ctl
        for c in picks:
            spend = random.uniform(250, 900); imp = spend / random.uniform(6, 10) * 1000
            ipm = c["ipm"] * random.uniform(.85, 1.15) * (1.6 if plat == "iOS" else 1)
            ins = imp * ipm / 1000; clk = imp * random.uniform(.8, 2.2) / 100
            winners.append(dict(testId=tid, adId=f"{wi}{plat[0]}{c['num']}", name=c["name"], creativeNumber=c["num"], platform=plat,
                                campaign=f"Demo_CT_{plat}", impressions=round(imp), clicks=round(clk), spend=round(spend, 2),
                                installs=round(ins), ctr=clk / imp * 100, ipm=ins / imp * 1000, cpi=spend / ins, cvr=ins / clk * 100,
                                hook=random.uniform(18, 38) if c["fmt"] == "video" else None, tags=[], length=c["length"],
                                dataSource="appsflyer", fallback=[], isControl=False))
win = dict(tests=tests, winners=winners)

# ---------------------------------------------------------------- db image the shim serves
def snap(key, obj):
    s = json.dumps(obj, separators=(",", ":")); chunk = 180000
    parts = [s[i:i + chunk] for i in range(0, len(s), chunk)] or [""]
    docs = {f"snap/{key}": {"at": 1797000000000, "by": "Demo data", "parts": len(parts), "bytes": len(s)}}
    for i, p in enumerate(parts): docs[f"snap-{key}/part{i}"] = {"s": p}
    return docs
db = {}
for k, v in (("inh", inh), ("top", top), ("win", win)): db.update(snap(k, v))
db["config/winners"] = {"benchmarks": [{"from": "2026-09-11", "ctr": 0.85, "ipm": 4.0, "cpi": 1.90, "note": "Demo benchmarks"}],
                        "controls": control_of}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f: json.dump(db, f, separators=(",", ":"))
print("wrote", os.path.abspath(OUT), round(os.path.getsize(OUT) / 1024), "KB;", len(creatives), "creatives,", len(raw), "top rows,", len(winners), "test rows")
