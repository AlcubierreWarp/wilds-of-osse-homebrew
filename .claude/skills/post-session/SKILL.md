---
name: post-session
description: Run the whole end-of-session sync for the Wilds of Ossë campaign, start to finish. Transcribes the Craig recording, reads the session's speaker-labelled Discord transcript (and the screen's Export, and Tom's corrections), writes what actually happened at the table into the Ossë vault as canon (session note, Session Log rows, state and location changes, new notes, revealed secrets, threads), marks plans played or overtaken, runs the build so impossible plans are pruned and the DM pages and codex are rebuilt, publishes the players' chronicle, archives the played session on the Session planner so it opens on the next one, checks the table hub has moved on to the next session, and refreshes the names for the transcript bot. Use when Tom says the session is done, wrapped or over, "we just played", or asks to sync, update the lore or reconcile play against the vault.
---

# Ossë post-session sync

The rules are in `docs/osse/` (README first, then `notes.md` and `plans.md`). This skill is the order of work, and a sync is not done until every step below is (see **Done means**). Everything runs from this repo; the vault is read and written as files. Mind the two boundaries in `docs/osse/README.md`: the chronicle is a player screen, so it shows only what came out in play.

Sources: from S14 on, Craig (a Discord bot) records the voice channel, one track per person, and `tools/transcript.py` turns that into a transcript labelled by speaker. Sessions up to S13 came from Notion AI summaries; their canon is already in the vault, so Notion is no longer read.

## Rules that never bend
- **Propose before writing.** Show Tom the whole proposal and wait for a clear yes. Then write, build, and report.
- **Canon comes only from play.** Only what the transcript records (or Tom's correction of what happened at the table) gets a session stamp. Nothing becomes canon because it was planned.
- **The table wins.** Tom's corrections beat the transcript: keep every detail he gives, terse, and add nothing he did not say.
- **Prep that play contradicts is a conflict.** Show both versions and their sources; Tom rules. Never fix it silently.
- **Direct tie test** for every line (`docs/osse/notes.md`).
- Tom often works by voice on his phone. Keep messages short and scannable; group questions into one numbered list.

## Step 1: Pick the session
The session is the one after the current session (`osse.py brief`), unless Tom named one. Get its transcript:
1. **Already made?** It lives outside this public repo, in the campaign folder: `~/Documents/Hobbies & Activities/Gaming/D&D/Wilds of Ossë/Transcripts/S<n>.txt`. If it is there, use it.
2. **If not, make it.** After `/stop`, Craig sends Tom a direct message with a download link (kept 7 days). Tom picks **FLAC**, multi-track zip; it lands in `~/Downloads` or iCloud Drive's Downloads. Then run `uv run tools/transcript.py --session <n>` in the background (it takes the newest Craig zip in Downloads, or pass the zip's path). It takes about 11 minutes per hour of speech on the M1 (longer if the Mac is busy). Leave Craig's normalize option off. If there is no zip, ask Tom for it and stop.
3. **Speakers.** The script maps each Discord username through `speakers.json` (same folder) to a player, then the pc notes' `player` property to a character; Tom is the DM. Craig records usernames, not server nicknames. An unknown username is listed at the top of the file: ask Tom who it is, add it to `speakers.json`, and rerun with `--render` (no new transcription).
4. **Shared account.** When two players speak from one Discord account (Ally and Peter did in S14), set that username to both names (`"Ally or Peter"`) in `speakers.json`, run `--render`, tell their lines apart by context, then set it back to the account's usual player.

The file is one line per utterance, `[01:12:34] Peter (Gabriele): we go to the docks`, with times from the start of the recording, sorted across speakers. Its header lists the names Whisper was prompted with; its last lines list the names it corrected and the ones to check. Also take the screen's Export if Tom gives it (what was reached, which clues were found, the fight).

Read the transcript yourself; there is no AI summary to lean on any more.
- **Speakers.** Each line already names the player and character. Tom is the DM: he narrates and voices every NPC, so name the NPC from context when he speaks in character. A line you cannot place goes to Tom as a question.
- **In play or out.** Table talk, rules talk and out-of-character jokes are not canon. When a line could be either, ask.
- **Spelling.** Speech-to-text garbles names. The script fixes close misses against `Glossary.md` and lists the rest under "Names to check". Match those and any other odd name to `Glossary.md` and `osse.py find`; list the ones you had to guess.
- Write the session's own summary for the session note (`summary`, What happened, What changed) from the transcript.

## Step 2: Read what was planned
`python3 tools/osse/osse.py brief` and `python3 tools/osse/osse.py plans`: every `ready` plan, and every live plan aimed at this session or earlier. `osse.py card "<plan>"` for each one that matters. `osse.py card NAME` for each entity the summary touches.

## Step 3: Classify
- **Event**: happened, now canon.
- **Divergence**: play went where the plan did not. The plan is overtaken.
- **Conflict**: play contradicts prep. Needs a ruling.
- **New entity**: first appeared. Create a note (check `osse.py find` first), or promote a prep or draft note (`first_seen`, `stage: canon`).
- **Reveal**: the party learned a secret. Set `revealed`, change matching `prep` links to the session stamp.
- **Summary error**: the summary garbled it. Correct it; do not carry it forward.
Then two checks: every load-bearing clue (the screen's Export says which were found) (carry the ones that did not land as `not landed` on the thread), and the ripple check (which notes still assert the old state of anything that changed).

## Step 4: Plans
For each plan from Step 2, propose one of:
- **played**: `status: played`, `played: S<n>`, a Log line pointing to the session note. Canon comes from Step 3, not from the plan. A played reveal's `reveals:` names the secret to mark `revealed` when the table heard it; of a scene's exits, the one play took is played and the others are dropped.
- **partly played**: mark it played and propose a new draft for the part still ahead.
- **overtaken**: `status: pruned`, `pruned: S<n>`, `pruned_by: "overtaken by S<n>: <why>"`. Suggest the requirement that would have caught it.
- **untouched**: stays live; propose a new `target` or `dropped`.

## Step 4b: Character sheets
Hit points and spell slots come from D&D Beyond, where the players keep their sheets. Open each player character's sheet in Claude's browser (the `ddb` property on the character note is its address; if it is empty, find the character on the campaign page and record the address). Tom signs in to D&D Beyond there once; never type his password. Read current, maximum and temporary hit points, spell slots left by level, and conditions or lasting effects. Propose them as properties on the character note: `hp`, `hp_max`, `hp_temp`, `slots` (like `1st 2/4 · 2nd 1/3`), `conditions`, and `sheet_at: S<n>`. They are canon for the end of that session. If the sheets were reset after the session (a long rest), say so and ask Tom for the end-of-session values. A long rest Tom called during play explains full sheets. Update `class` from the sheet too (class, level, subclass), and record `ddb` as `https://www.dndbeyond.com/characters/<id>` (no profile names).

## Step 5: Propose
Grouped by note, phone-sized:
- The new session note (`Sessions/S<n> - <title>.md`), in full.
- Each entity: the Session Log row, property changes quoted, link lines to add or end.
- New notes, with their front matter.
- Plans: played, overtaken, retargeted.
- Character sheets: hit points, slots and conditions per character.
- Conflicts for a ruling. Clues that did not land. Anything held back.
Then preview the automatic pruning: `python3 tools/osse/build.py --dry` with one `--assume "Note: key=value"` per proposed property change, and list what it would prune and why. Link changes cannot be assumed; reason those out from the plans' `## Requires`. Tom should never be surprised by what the build drops.

## Step 6: Write, build, report
On approval, write every change with a short script (never re-type a note). Run `python3 tools/osse/build.py` (it also rebuilds the `vault/` DM pages). Fix every PROBLEM line. Commit `vault/` and push. Report: notes created and updated, plans played, **plans pruned by the build (with reasons)**, stale plans, and the judgment calls (`osse.py plans --checks`) for next time.

## Step 7: Players' chronicle
Follow the `chronicle` skill: write `Chronicle/S<n> - <title>.md` with `tools/chronicle.py note`, export, check, commit and push. Only what the table saw; no secrets, plans or prep. Add any new quest line to `Chronicle/Quest lines.md`. The note links every alias it finds, so check for common words bolded as a name (for example `[[GUS|Steven]]` where Steven is a kind of unit) and unlink them before you export.

## Step 8: Archive the session on the Session planner
The planner opens on its first session tab, so the played session has to come off it.
1. `python3 tools/osse/paths_sync.py archive S<n>` previews: what goes to the archive, which live vault plans move on to the session they now aim at, and which go back to the tray.
2. Show Tom any of his own cards that were not reached (they go to the archive with the rest), in the same message as the report; he says which to bring forward.
3. `python3 tools/osse/paths_sync.py archive S<n> --write`. It keeps the board in the vault (`Sessions/S<n> planner.canvas`, openable in Obsidian, and the raw records in `.osse/paths-archive/S<n>.json`) and takes the tab off, so the planner opens on S<n+1>. `unarchive S<n> --write` puts it back.
4. Run it only after Step 6, so the vault already says which plans were played.

## Step 9: Check the table hub
Nothing in `index.html` changes from session to session: the hub's game master section reads `vault/status.json` (written by the build) and `chronicle/chronicle.json`. Once Steps 6 and 7 are pushed, check it on the `hub` preview (or the live site):
- The heading says "Next up Session <n+1>, after S<n>" with the new title.
- The DM screen tile is S<n+1> ("Not built yet" until the next screen is built), with S<n> under Past.
- The checklist is the Session <n+1> checklist, fresh (ticks are kept per session), with "Previous session synced" ticked automatically. If it is not ticked, the chronicle export or the vault push is missing.
To check it without the passcode, run `await loadStatus()` in the page and read `#dm-next` and `#dm-body`.

## Step 10: Names for the transcript bot
Run this again before each session, after prep (see `docs/osse/README.md`, Before a session).
The build rewrites the vault's `Glossary.md`: every proper noun in canon and prep. Craig takes no word list; `tools/transcript.py` reads `Glossary.md` itself each time it runs. It prompts Whisper with the party, then the names from the last two session notes, then the rest as room allows (about 45 names), and fixes near-misses against the whole Glossary afterward. So the only step is `python3 tools/osse/build.py`, so the Glossary holds every name added during prep. Never remove or respell a Glossary name to suit the transcript.

## Done means
| Step | Check |
| --- | --- |
| Transcript | `Wilds of Ossë/Transcripts/S<n>.txt` exists; `speakers.json` back to normal |
| Vault | session note, entity rows, plans; `build.py` prints no PROBLEM; `vault/` and `codex/` pushed |
| Sheets | `hp`, `slots`, `sheet_at: S<n>` on every character who played |
| Chronicle | `Chronicle/S<n>` note, export clean, `chronicle/chronicle.json` pushed |
| Planner | `archive S<n> --write` run; the planner opens on S<n+1> |
| Hub | Next up S<n+1>; DM screen tile S<n+1>; fresh checklist with "Previous session synced" ticked |
| Glossary | rebuilt by the build, with the session's new names |
Report this table to Tom at the end, with anything left open.

## Output style
Plain prose and short bullets. No em dashes. No "it's not X, it's Y". Never claim a write landed without checking it.
