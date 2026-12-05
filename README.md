# Chhotu vs 10,000 Aalsi Monsters — Instagram automation

Roz **12:30 PM** aur **7:30 PM** (IST) ek naya cartoon Reel apne aap banta hai aur Instagram pe post hota hai.
**1 January 12 baje raat** gate khulta hai (finale), aur 1 Jan 12:30 PM ko "Hall of Fame".

| Kya | Kaise |
|---|---|
| Story | 26 din, roz ek naya monster (Aalas, Mobile, Kal Se, Neend …). 12:30 = monster reveal, 7:30 = ladai + team ke naam + chaabi ka tukda |
| Naam | Series ki posts pe jo bhi **comment** karta hai, uska username agli 7:30 wali video mein aata hai (top fan shield pe) |
| Voice | Hindi male voice (Microsoft Edge neural "Madhur", free) |
| Video | Python + Pillow + ffmpeg se banta hai — koi paid tool nahi |
| Chalta kahan hai | GitHub Actions (free). Dashboard: GitHub Pages |

> Instagram ka official API **follow/like karne walon ke naam nahi deta** — sirf ginti. Isliye naam **comments** se aate hain.

## Ek baar ka setup

1. **Dashboard on karo** — repo → *Settings → Pages* → Source: *Deploy from a branch* → Branch `main`, folder `/docs` → Save.
   Dashboard: `https://chirag639.github.io/chhotu-reel-automation/`
2. **Instagram token** (Creator/Business account chahiye):
   1. <https://developers.facebook.com/apps> → *Create app* → use case **"Manage messaging & content on Instagram"** → app bana lo.
   2. App dashboard → *Instagram* → **API setup with Instagram login** → *Generate access tokens* → *Add account* → apne Instagram se login → token copy karo.
      Permissions: `instagram_business_basic`, `instagram_business_content_publish`, `instagram_business_manage_comments`.
   3. Repo → *Settings → Secrets and variables → Actions* → **New repository secret** → Name `IG_ACCESS_TOKEN`, value = token.
   (Facebook-login wala `EAA…` token bhi chalega — tab `IG_USER_ID` secret bhi daalna.)
3. **Test** — *Actions → Preview episode → Run workflow* → 3–5 min mein video *Releases → videos* aur dashboard pe.
4. Aaj wali pehli video (Episode 0) manually post karo aur caption mein **`#ChhotuVsMonsters`** zaroor likho — usi tag se system series ki posts pehchanta hai.

Token na ho to bhi system chalta hai: videos ban ke dashboard pe download ke liye ready rehti hain.

## Haath se chalana
- *Actions → Post episode → Run workflow*: episode id (jaise `D03-PM`) + "post_now" = turant post.
- *Actions → Sync comments*: naye commenters abhi pull karo (waise har 2 ghante apne aap hota hai).
- Kisi username ko block karna: `docs/data/state.json` mein `"blocklist"` list mein daal do.

## Files
- `series/plan.py` — poori season ki script (26 monsters, AM/PM templates, finale, captions)
- `engine/` — cartoon renderer, voice (edge-tts), music + SFX mixer
- `automation/run.py` — sync / post / preview; `automation/instagram.py` — Graph API (Reels resumable upload)
- `docs/` — dashboard (`index.html`) + live data (`data/dashboard.json`)

Font: Montserrat (SIL Open Font License, `fonts/OFL.txt`).
