"""Core logic for TikTok Campaign Helper (no network, no login)."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path

DEFAULT_STORE = Path.home() / ".tiktok-campaign-helper.json"


@dataclass
class Campaign:
    name: str
    theme: str = ""
    deadline: str = ""          # ISO date YYYY-MM-DD
    rules: str = ""
    hashtags: list = field(default_factory=list)
    game_link: str = ""
    created: str = ""

    def days_left(self, today: date | None = None) -> int | None:
        if not self.deadline:
            return None
        try:
            end = date.fromisoformat(self.deadline)
        except ValueError:
            return None
        return (end - (today or date.today())).days

    def status(self, today: date | None = None) -> str:
        left = self.days_left(today)
        if left is None:
            return "no deadline"
        if left < 0:
            return "EXPIRED"
        if left == 0:
            return "LAST DAY"
        return f"{left} day(s) left"


@dataclass
class PostedVideo:
    campaign: str
    title: str
    url: str = ""
    views: int = 0
    likes: int = 0
    posted: str = ""


class Store:
    """JSON file store for campaigns and posted videos."""

    def __init__(self, path: Path | str | None = None):
        self.path = Path(path) if path else Path(
            os.environ.get("TCH_STORE", DEFAULT_STORE))
        self.campaigns: list[Campaign] = []
        self.videos: list[PostedVideo] = []
        self.load()

    def load(self) -> None:
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.campaigns = [Campaign(**c) for c in data.get("campaigns", [])]
            self.videos = [PostedVideo(**v) for v in data.get("videos", [])]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "campaigns": [asdict(c) for c in self.campaigns],
            "videos": [asdict(v) for v in self.videos],
        }
        self.path.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                             encoding="utf-8")

    def add_campaign(self, campaign: Campaign) -> Campaign:
        if any(c.name.lower() == campaign.name.lower() for c in self.campaigns):
            raise ValueError(f"Campaign already exists: {campaign.name}")
        if campaign.deadline:
            date.fromisoformat(campaign.deadline)  # validate
        campaign.hashtags = [h if h.startswith("#") else "#" + h
                             for h in campaign.hashtags]
        campaign.created = campaign.created or datetime.now().isoformat(timespec="seconds")
        self.campaigns.append(campaign)
        self.save()
        return campaign

    def get_campaign(self, name: str) -> Campaign:
        for c in self.campaigns:
            if c.name.lower() == name.lower():
                return c
        raise KeyError(f"No campaign named: {name}")

    def remove_campaign(self, name: str) -> None:
        c = self.get_campaign(name)
        self.campaigns.remove(c)
        self.save()

    def log_video(self, video: PostedVideo) -> PostedVideo:
        self.get_campaign(video.campaign)  # must exist
        video.posted = video.posted or datetime.now().isoformat(timespec="seconds")
        self.videos.append(video)
        self.save()
        return video

    def totals(self) -> dict:
        return {
            "campaigns": len(self.campaigns),
            "videos": len(self.videos),
            "views": sum(v.views for v in self.videos),
            "likes": sum(v.likes for v in self.videos),
        }


CHECKLIST = [
    ("duration", "Video is longer than 15 seconds"),
    ("public", "Video visibility is Public (not Private / Only me)"),
    ("ai_label", "AI-generated content label is ON (if AI was used)"),
    ("game_link_only", "Only the official game link is added, no other links"),
    ("theme", "Video matches exactly ONE campaign theme"),
    ("no_watermark", "No watermark / logo from another app on the video"),
    ("hashtags", "Required hashtags added exactly as in the rules"),
    ("original", "Video is your own work, not re-uploaded from someone else"),
]


def run_checklist(answers: dict) -> tuple[bool, list[str]]:
    """answers: {key: bool}. Returns (all_ok, list of failed labels)."""
    failed = [label for key, label in CHECKLIST if not answers.get(key)]
    return (not failed, failed)


def script_outline(campaign: Campaign, seconds: int = 20) -> str:
    """Urdu (Roman) dialogue script outline for the campaign theme."""
    theme = campaign.theme or campaign.name
    lines = [
        f"Script outline - {campaign.name} ({theme}), ~{seconds}s vertical video",
        "",
        "[0-3s HOOK]  Character camera ki taraf dekhe:",
        f'  "Ruko! {theme} aa gaya hai, aur ye scene miss mat karna!"',
        "",
        "[3-8s PROBLEM]  Dusra character pareshan:",
        '  "Yaar, main to haar gaya tha... ab kya karun?"',
        "",
        "[8-14s ACTION]  Pehla character theme dikhaye, funny harkat:",
        f'  "Dekho, {theme} mein aise khelte hain. Samjhe?"',
        "",
        "[14-18s TWIST]  Achanak funny ulta scene, dono hans dein:",
        '  "Aray! Ye to ulta ho gaya!"',
        "",
        "[18-20s END]  Camera ki taraf, sawal poochho (comments ke liye):",
        '  "Tum batao, tum hote to kya karte? Comment karo!"',
        "",
        "Note: dialogue apni awaz mein record karo ya AI voice use karo to",
        "TikTok par AI label ON rakho.",
    ]
    if campaign.rules:
        lines += ["", f"Campaign rules yaad rakho: {campaign.rules}"]
    return "\n".join(lines)


def make_caption(campaign: Campaign, hook: str = "") -> str:
    theme = campaign.theme or campaign.name
    first = hook or f"{theme} mein ye scene dekh kar hansi nahi rukegi! 😂"
    parts = [first, "Tum hote to kya karte? Comment mein batao 👇"]
    if campaign.hashtags:
        parts.append(" ".join(campaign.hashtags))
    if campaign.game_link:
        parts.append(campaign.game_link)
    return "\n".join(parts)
