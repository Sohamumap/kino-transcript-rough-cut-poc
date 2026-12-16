# Transcript-driven rough cut to EDL

**An independent proof of concept for Kino, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Kino. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Kino builds AI tools for video editors that work from footage and transcripts to speed up editing.

## The problem I think you face

The slowest part of an interview edit is the first pass: scrubbing hours of footage for the lines that tell the story, trimming the ums and dead air, and laying them on a timeline. Editors don't want an AI that replaces their NLE; they want a rough cut that lands in Premiere or Resolve as normal, editable events.

## What this proof of concept does

- Splits word-level transcripts into sentences at punctuation or pauses longer than 0.8 seconds.
- Finds sentences that match the editor's keywords and trims leading filler words such as um and uh.
- Orders picks by the editor's keyword order, pads each cut by a few frames and keeps the cut under a target length.
- Exports a CMX3600 EDL with reel names, source and record timecodes, and the spoken line as a comment, so any NLE can import it.

## How it works

```mermaid
flowchart TD
    T[Word-level transcripts per clip] --> S[Split into sentences by punctuation and pauses]
    S --> C[Trim leading filler: um, uh]
    K[Editor keywords in story order] --> M{Sentence matches a keyword?}
    C --> M
    M -->|no| X[Skip]
    M -->|yes| P[Pick with padding]
    P --> O[Order by keyword, cap total length]
    O --> E[Write CMX3600 EDL]
    E --> N[Import into Premiere / Resolve / Avid]
```

## Architecture

```mermaid
flowchart LR
    MEDIA[(Footage)] --> ASR[Speech to text with word times]
    ASR --> RC[roughcut.select]
    ED[Editor request] --> RC
    RC --> EDL[roughcut.edl]
    EDL --> NLE[Editor's NLE timeline]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
interview_A.mov     1.25- 3.25  [started]  we started the company in a garage.
broll_office.mov    0.35- 2.75  [customer]  Every customer call teaches us something.
interview_A.mov     9.25-11.15  [customer]  our customers love the product.
interview_A.mov     4.35- 6.55  [hiring]  The hardest part was hiring engineers.

TITLE: ROUGH CUT - STORY
FCM: NON-DROP FRAME

001  A001     V     C        00:00:01:06 00:00:03:06 01:00:00:00 01:00:02:00
* FROM CLIP NAME: interview_A.mov
* we started the company in a garage.
002  B004     V     C        00:00:00:09 00:00:02:19 01:00:02:00 01:00:04:10
* FROM CLIP NAME: broll_office.mov
* Every customer call teaches us something.
003  A001     V     C        00:00:09:06 00:00:11:04 01:00:04:10 01:00:06:08
* FROM CLIP NAME: interview_A.mov
* our customers love the product.
004  A001     V     C        00:00:04:09 00:00:06:14 01:00:06:08 01:00:08:12
* FROM CLIP NAME: interview_A.mov
* The hardest part was hiring engineers.
```

## What's in the repo

| File | What it does |
|---|---|
| `roughcut.py` | Sentence split, filler trim, selection and EDL export |
| `data/transcripts.json` | Two mock clips with word timings |
| `demo.py` | Builds a three-event rough cut and prints the EDL |
| `tests/` | Tests for timecode, splitting, trimming, selection and EDL format |

## What I inferred, and the limits

I inferred this from Kino's public description of AI-assisted video editing. I don't know your pipeline or which NLEs your users favour; keyword matching stands in for semantic search, and the EDL assumes 25 fps non-drop frame.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
