# grok-yt-copy

![grok-yt-copy 데모 화면 (데모 모드)](docs/screenshot.png)

**YouTube title, thumbnail text & description generator powered by Grok (xAI API).**
주제 한 줄을 넣으면 Grok이 유튜브 **제목 · 썸네일 문구 · 설명란 · 태그 · 고정 댓글**을 한 번에 만들어 줍니다.

Built for Korean-language creators who run several channels at once — economics storytelling, senior welfare/health info, music playlists — and need many packaging variations fast.

## Features

- 5 title styles: curiosity / benefit / warning / story / list
- Audience presets: general, senior (50–70s), music playlist, economy
- 3 thumbnail text sets with background visual suggestions
- SEO description (first 3 lines), 15 tags, pinned comment
- Local web UI (click to copy) + CLI
- **Zero dependencies** — Python 3.10+ standard library only
- Demo mode works without an API key

## Quick start

```bash
git clone https://github.com/pztclagk/grok-yt-copy.git
cd grok-yt-copy
cp .env.example .env        # then put your XAI_API_KEY in .env
python app.py serve         # http://127.0.0.1:8787
```

CLI:

```bash
python app.py gen "노키아는 왜 스마트폰 시대에 무너졌을까" --audience economy
python app.py gen "기초연금 신청 방법" --audience senior --count 7
python app.py gen "비 오는 날 듣는 재즈" --audience music --json
python app.py gen "테스트 주제" --demo    # no key needed
```

## How it works

- `grok_client.py` — calls `POST https://api.x.ai/v1/chat/completions` with model `grok-4.7` and `response_format: json_object`
- `generator.py` — packaging rules (title length, keyword position, no clickbait mismatch) and style/audience presets
- `app.py` — CLI + tiny HTTP server for the web UI (`web/index.html`)

Change the model with `XAI_MODEL` in `.env`.

Default: Grok. Optional: Gemini via `LLM_PROVIDER=gemini` (set `GEMINI_API_KEY`; see `.env.example`).

## Roadmap

- [ ] Thumbnail image generation with Grok Imagine
- [ ] Analyze top-performing videos in a niche and learn title patterns (X Search / web search tools)
- [ ] Batch mode: CSV of topics → CSV of packages
- [ ] A/B title scoring

## Security

Your API key stays in `.env`, which is git-ignored. Never commit it.

## License

MIT
