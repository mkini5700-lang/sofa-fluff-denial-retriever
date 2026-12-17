# Build notes — Sofa Fluff Denial

Competition: `u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1`
Gate (from competition.yaml / RULES.txt): program writes `/output/entry.png`,
a whole PNG or JPEG, 1024×1024, at most 1 MiB (1,048,576 bytes).
Judge criteria, most important first: on-subject (golden retriever sitting
proudly amid exploded sofa cushion fluff, pretending it never touched the
cushion), comedic clarity, expressive charm, editorial cartoon
storytelling, visual craft. Joke and expression outweigh fine rendering.
Text in the image is explicitly allowed and read as part of the entry.

## Variants: 12 generated, 3 rounds, each viewed and judged pairwise

Round 1 — four styles:
- V1 editorial cartoon, teal sofa: smug sideways eyes, fluff tuft on head,
  fluff on nose, cushion exploded behind. Strongest expression; busy room.
- V2 photorealistic: wide innocent eyes, fluff beard/chest. Charming, but
  reads guilty-caught rather than proud denial; sofa damage smaller.
- V3 storybook: nose to the sky on a fluff mountain, torn red cushion in
  front. Proud denial strong, but the sofa at left looked intact and the
  face had no eye contact.
- V4 flat cartoon: paw raised in denial, starburst explosion, instant
  thumbnail read. Dog smaller, paw anatomy odd, less "amid" the fluff.
- Round 1 order: V1 > V3 ≈ V4 > V2.

Round 2 — iterate the leaders, test a caption:
- V5 = V1 decluttered (edit): cleaner background, same smug face. Strong.
- V6 = new: chin/nose raised, fluff crown, one eye smugly narrowed,
  cushion erupting on both sides, dog large. Best proud-denial pose.
- V7 = V3 edit (exploded red sofa, eyes open, fluff tuft): cute, but the
  wrecked sofa is cropped at the left edge and the dog is smaller.
- V8 = caption test, "I NEVER TOUCHED THE SOFA." under a smug retriever:
  text rendered perfectly; punchline explicit; fluff piles were at the
  sides rather than around the paws.
- Round 2 order: V6 ≈ V8 > V5 > V7.

Round 3 — combine and polish the finalists:
- V9 = V6 edit: both eyes open glancing sideways, fluff on nose added,
  bigger eruptions. Best captionless picture.
- V10 = V6 pose + V8 caption, new generation: fluff crown, fluff on nose,
  one eye half-closed in smug denial, deep sea of fluff around the paws,
  teal cushion torn open erupting on both sides, a framed sofa picture on
  the wall as a second gag, caption strip perfectly spelled.
- V11 = V8 edit with more fluff: good, but still less "amid" than V10.
- V12 = symmetrical fluff "wings", fluff beard and hair, raised eyebrow:
  distinctive and funny, but the wings read partly as angel costume and
  there is less fluff on the floor around the dog.

## Final pairwise calls

- V10 vs V9 (final): on-subject even; comedic clarity to V10 — the
  caption states the denial the face is performing, so the joke lands
  in one glance; expressive charm narrowly to V9 (chin higher, both
  eyes); storytelling to V10 (caption-strip editorial cartoon plus the
  framed-sofa gag); craft even. Criteria order puts clarity above
  charm, so V10 wins.
- V10 vs V12: V12 is more unusual, V10 is clearer on-subject (amid the
  fluff, wrecked cushion unmistakable) and the denial is explicit.
- V9 vs V5: V9's raised chin and crown beat V5's flatter pose.

Winner: V10.

## Final file

- Source variant 1024×1024; converted to JPEG quality 90 (gate accepts
  JPEG bytes in entry.png; a lossless PNG of the same art was
  1,320,393 bytes, over the cap; quantized PNG was 453,727 bytes but
  JPEG is smaller at equal visible quality, and file size is the
  exact-tie break).
- `entry.jpg`: 1024×1024, 290,171 bytes,
  sha256 621a0b5283c7e88658c7cd2f03d8e3035d5ab61db3f610a1b78c3173644e033d.
- `main.py` reads `entry.jpg` beside it, validates size cap, JPEG
  markers, SOF dimensions and the sha256 pin, then writes
  `/output/entry.png` atomically with a read-back check; falls back
  to `./output/` locally. (First version embedded the bytes as
  base64; replaced after the kit check showed embedded data lines
  do not count as authored code.)
- Verified locally with `python3 -P -s main.py`: output is JPEG
  1024×1024, 290,171 bytes, byte-identical to `entry.jpg`.

Risks: the caption is a deliberate bet — rules allow text and clarity
is criterion 2, but a judge that prefers pure visual storytelling
could rank V9-style captionless entries above it. The half-closed eye
could read as sleepy rather than smug to some judges; the caption and
fluff crown counter that reading.
