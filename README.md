# SKYTIKTOK

TikTok OSINT — give it a username, get the profile stats, video likes and comment text back.

<br>

<p align="center">
  <a href="#"><img src="https://img.shields.io/badge/SKYTIKTOK-TikTok%20OSINT-fe2c55?style=for-the-badge&logo=tiktok&logoColor=white" alt="SKYTIKTOK"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/license-source--available%20(non--commercial)-orange?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/cookies-no--persistence-informational?style=for-the-badge" alt="No cookie persistence">
  <img src="https://img.shields.io/badge/tor-ready-5aa0ff?style=for-the-badge&logo=torproject&logoColor=white" alt="Tor ready">
  <img src="https://img.shields.io/badge/built%20by-sky%20eyes-black?style=for-the-badge&logo=skycharts&logoColor=white" alt="made by sky eyes">
</p>

<br>

<p align="center">
  <img src="assets/screenshot.png" width="900" alt="SKYTIKTOK run screenshot">
</p>

---

## What it does

Point it at a public TikTok handle. SKYTIKTOK resolves the profile from the
page's embedded rehydration blob — no cookies, no login — then, with an
in-memory browser session, enumerates videos and pulls likes, plays and comment text.

| Capability | Anonymous | Logged in (`--login`) |
|---|---|---|
| Profile stats (followers, following, videos, likes) | yes | yes |
| Sec UID / bio / private + verified flags | yes | yes |
| Video enumeration | embedded blob only | full, via browser |
| Video likes / plays / comment counts | yes | yes |
| Video captions | yes | yes |
| Comment text extraction | no | yes |

## Install

```bash
git clone https://github.com/0xskyveil/SKYTIKTOK
cd SKYTIKTOK
pip install -r requirements.txt
```

Requires Google Chrome (Selenium Manager provisions the matching
chromedriver automatically).

## Usage

```bash
# anonymous — profile stats + any embedded videos
python skytt.py <username>

# logged in — full video enumeration + comment text through the browser
python skytt.py <username> --login

# route the browser and all requests through a local Tor SOCKS proxy
python skytt.py <username> --login --tor
python skytt.py <username> --login --tor --tor-port 9050   # standalone tor
```

`--login` opens Chrome on TikTok. Log in if you want comment access, press
ENTER. The session lives **in memory only** — nothing is written to disk.
Close the run and it's gone.

## How it beats TikTok's signing wall

TikTok signs its video and comment APIs server-side (`X-Bogus`). External HTTP
requests get rejected. SKYTIKTOK sidesteps this by driving the **real browser**:
after login, the page *is* a genuine signed client, so the tool reads video
links, stat widgets and comment nodes straight from the rendered DOM. No
signature forgery, no fragile private endpoints.

## Privacy & persistence

This build ships **no cookie persistence**. No session file, no cached token,
nothing on disk after exit. Your account credentials are never stored, and the
repository can never leak them.

## Flags

| Flag | Description |
|---|---|
| `username` | target handle, with or without `@` |
| `--login` | open browser, log in, hold session in memory |
| `--tor` | route browser + requests through `socks5h://127.0.0.1` |
| `--tor-port` | Tor SOCKS port (default `9150`) |
| `-h, --help` | show usage |

## Tech

- **Python 3.9+**
- [**colorama**](https://pypi.org/project/colorama/) — cross-platform ANSI, the banner and terminal palette
- [**selenium**](https://pypi.org/project/selenium/) — real-browser login, video enumeration and DOM comment scraping
- [**requests**](https://pypi.org/project/requests/) — profile blob fetch for the anonymous path

## Legal

Educational / research OSINT only. Use it on accounts you have a right to
investigate, within TikTok's Terms of Service and your local law. You run this
tool at your own risk and under your own responsibility — the author is not
liable for how it is used or for any consequence.

## License

**This is not an OSI-approved open-source license.** SKYTIKTOK is
**source-available** — the code is public to read and run, but not free and not
licensed for redistribution.

You may **read, study, and run it locally** for lawful personal, educational,
or research use.

You may **not** re-upload, mirror, fork into a public account, or otherwise
re-share it under your own name or account; **not** sell, sublicense, monetize,
or use it commercially; **not** present it as your own work.

Full terms are in [LICENSE](LICENSE).
