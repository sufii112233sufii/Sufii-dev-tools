# TikTok Campaign Helper

A small, dependency-free Python CLI that helps you plan TikTok **Gaming
Incentive / campaign** videos the legitimate way: you read the campaign in
the TikTok app yourself, enter it here, and the tool keeps track of themes,
deadlines, rules, hashtags and the game link — then helps with a posting
checklist, an Urdu dialogue script outline, a caption, and a log of videos
you posted.

**What it does NOT do:** no auto-login, no cookies or passwords, no fake
followers/likes/views, no scraping, no auto-upload. You always post
manually in the TikTok app. That keeps your account safe.

## Install

```bash
pip install tiktok-campaign-helper
```

Or run from source:

```bash
git clone https://github.com/sufii112233sufii/tiktok-campaign-helper
cd tiktok-campaign-helper
PYTHONPATH=src python3 -m tiktok_campaign_helper --help
```

## Usage

Add a campaign (copy the details from the TikTok app):

```bash
tch add "PUBG December" --theme "Frost Festival" --deadline 2026-12-26 \
  --rules "One theme only, video over 15s, only the game link" \
  --hashtags PUBGMOBILE FrostFestival --game-link "https://..."
```

See campaigns with a countdown:

```bash
tch list
```

Get an Urdu dialogue script outline and caption:

```bash
tch script "PUBG December"
tch caption "PUBG December" --hook "Victor ne phir kamaal kar diya 😂"
```

Before posting, run the checklist (video > 15s, Public, AI label on,
only the game link, one theme, no watermark, required hashtags, original):

```bash
tch checklist "PUBG December"
```

After posting manually, log it and track views:

```bash
tch log "PUBG December" "Funny Victor Frost" --url "https://www.tiktok.com/..." --views 183 --likes 10
tch stats
```

Data is stored locally in `~/.tiktok-campaign-helper.json`
(override with `--store FILE` or the `TCH_STORE` environment variable).

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## License

MIT - see [LICENSE](LICENSE).
