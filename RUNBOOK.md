# Runbook: one scheduled run = post ONE short (Instagram + TikTok + YouTube)
User = Omar, writes Moroccan Darija; any message to him in Arabic script. He approved publishing without asking.
Source videos are on his PC (remote-devices): C:\Users\HP\Videos\Series\<channel>\<episode>.mp4 (+ .info.json). Connected folder: C:\Users\HP\Videos.

1. Repo: this repo (erraghibomar52-cell/shorts). Read series.json and state.json.
2. Pick series: series[state.rotation_next % len]. Skip a series whose episodes are all done (unless ongoing: then check the PC folder for newer episodes of it by title in .info.json and append them to series.json). Then rotation_next += 1. Consecutive runs MUST be different series.
3. Episode = episodes[next_ep_idx]. Stage the .mp4 with device_stage_files (wait a few s for the file).
4. Cuts (if not in state.cuts): silencedetect noise=-32dB:d=0.35 on audio; greedy cut from 0 with target 128 s, choose silence midpoints 100-150 s after previous cut; last part = rest (if rest < 60 s merge into previous part). Save cuts in state.
5. Render: python3 tools/make_short.py SRC START END "<series name>" <short_no> "<hook>" clips/<key>_<NN> tools/Cairo-Full-800.ttf
   short_no counts every short of the series (الحلقة 1, 2, 3...). Hook: 4-8 words, emotional, Iraqi/Gulf flavour, based on the episode's YouTube title; different for every part; may end with ! or ؟
   Check one frame of the mp4.
5b. COVER FROM CHATGPT (Omar's rule: thumbnails are always made in ChatGPT):
   - Make a reference sheet: 3 frames of the episode stacked (640x1080 jpg) in /home/claude.
   - Claude in Chrome: new tab https://chatgpt.com/ , wait ~8 s, give input[type=file] elements aria-labels, find "attach input 0" (accept image/*), file_upload the sheet.
   - Prompt (execCommand insertText into #prompt-textarea, then click "Envoyer"): vertical 9:16 1080x1920 cover for this episode of an Iraqi romantic drama, same characters as the reference frames, a dramatic moment matching the hook, photorealistic, cinematic, darker calm top 25% and bottom 30%, NO text/letters/logos.
   - Poll until an <img> with naturalWidth > 900 (not the 640x1080 reference) appears; download it with JS (fetch blob -> <a download="cover_<file>.png">) -> lands in C:\Users\HP\Downloads; stage it.
   - python3 tools/make_cover.py ART "<series name>" <short_no> "<hook>" clips/<file>_cover.jpg tools/Cairo-Full-800.ttf ; Read it to check. Close the ChatGPT tab.
   - Use clips/<file>_cover.jpg as Instagram cover_url and as TikTok cover (TikTok Studio: click the cover / "Modifier la couverture", tab to upload an image, file_upload the cover jpg (<3.8 MB), save). If the TikTok cover upload fails, keep the default frame and note it.
   - YouTube Shorts: the API cannot set a custom thumbnail; skip.
6. git add clips/<file>.mp4/.jpg, commit, push (git -c push.negotiate=true push). URL: https://raw.githubusercontent.com/erraghibomar52-cell/shorts/main/clips/<file>
7. Windsor (connector ids): instagram account 17841411820557951 action create_video_post {video_url, cover_url, caption, is_ai_generated:true, share_to_feed:true}.
   TikTok: Windsor CANNOT post (TikTok refuses outside URLs). Post with Claude in Chrome (Omar's Chrome is logged in to TikTok):
     a) Make a TikTok copy <= 3.6 MB in the session's start folder (e.g. /home/claude/<file>_tt.mp4): 540x960, x264 2-pass -preset slow, video bitrate = (3.4*8e6/duration - 32000) bps, aac 32k mono, +faststart.
     b) Load Chrome tools (one ToolSearch incl. file_upload), open a NEW tab at https://www.tiktok.com/tiktokstudio/upload, wait 3 s.
     c) JS: give the input[type=file] aria-label "video file input" and style display:block; opacity:.01; then find "video file input" -> ref; file_upload(origin https://www.tiktok.com).
     d) Close the "new features" popup if shown (button "J'ai compris"). Caption: focus [contenteditable=true], execCommand selectAll+delete, insertText caption text; then insert each hashtag as '#tag ' with 600 ms pauses (TikTok may duplicate the first one; acceptable).
     e) Click "Afficher plus", turn on switch "Contenu généré par IA", confirm "Activer". Wait until page text shows "Importé".
     f) Click "Publier". Check tiktokstudio/content shows the post. Close your tab.
     If Chrome/extension is unreachable: put the file in tiktok_pending and retry next run.
   youtube account 161424 upload_video {video_url, title (<=100, with "الحلقة N" + #shorts), description, tags, category_id "24", made_for_kids false, privacy_status "public"}.
   Caption: series name 🔥 الحلقة N, hook line, "تابعونا للحلقة N+1 🔔", a comment question, then hashtags: series tags + #مسلسل_عراقي #دراما_عراقية #مسلسلات_عراقية #قصص_حب #مسلسلات_ذكاء_اصطناعي (+ #fyp on TikTok, #shorts on YouTube).
   NOTE: Windsor plan allows only 1 YouTube upload per day (resets midnight Pacific). Upload the OLDEST youtube_pending item first, at most one per day; every new clip goes to youtube_pending.
   TikTok: after clicking Publier a dialog 'Continuer à publier ?' may appear -> click 'Publier maintenant'.
   If the ChatGPT download does not reach Downloads (Chrome blocks repeated downloads), use the frame cover made by make_short.py and note it.
   If TikTok or YouTube fails (quota, scope), add the file to tiktok_pending / youtube_pending and retry those first on later runs (max 2 retries per run). Never post the same file twice to the same platform (check log).
8. Advance: next_part_idx += 1; when past last part: next_ep_idx += 1, next_part_idx = 0. short_no += 1. Append to log. Commit + push state.json.
9. Delete clips older than 14 days from the repo to keep it small (git rm).
10. If the PC is unreachable: post nothing new; just retry pending items whose clips already exist in the repo; say so in the final message.
