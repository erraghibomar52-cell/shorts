# Runbook: one scheduled run = post ONE short (Instagram + TikTok + YouTube)
User = Omar, writes Moroccan Darija; any message to him in Arabic script. He approved publishing without asking.
Source videos are on his PC (remote-devices): C:\Users\HP\Videos\Series\<channel>\<episode>.mp4 (+ .info.json). Connected folder: C:\Users\HP\Videos.

1. Repo: this repo (erraghibomar52-cell/shorts). Read series.json and state.json.
2. Pick series: series[state.rotation_next % len]. Skip a series whose episodes are all done (unless ongoing: then check the PC folder for newer episodes of it by title in .info.json and append them to series.json). Then rotation_next += 1. Consecutive runs MUST be different series.
3. Episode = episodes[next_ep_idx]. Stage the .mp4 with device_stage_files (wait a few s for the file).
4. Cuts (if not in state.cuts): silencedetect noise=-32dB:d=0.35 on audio; greedy cut from 0 with target 128 s, choose silence midpoints 100-150 s after previous cut; last part = rest (if rest < 60 s merge into previous part). Save cuts in state.
5. Render: python3 tools/make_short.py SRC START END "<series name>" <short_no> "<hook>" clips/<key>_<NN> tools/Cairo-Full-800.ttf
   short_no counts every short of the series (الحلقة 1, 2, 3...). Hook: 4-8 words, emotional, Iraqi/Gulf flavour, based on the episode's YouTube title; different for every part; may end with ! or ؟
   Check the .jpg cover (Read it) and one frame of the mp4.
6. git add clips/<file>.mp4/.jpg, commit, push (git -c push.negotiate=true push). URL: https://raw.githubusercontent.com/erraghibomar52-cell/shorts/main/clips/<file>
7. Windsor (connector ids): instagram account 17841411820557951 action create_video_post {video_url, cover_url, caption, is_ai_generated:true, share_to_feed:true}.
   TikTok: Windsor CANNOT post (TikTok refuses GitHub URLs). Instead write the clip, its cover and a caption .txt to Omar's PC with device_commit_files (copy them to /mnt/user-data/outputs first; files over 25 MB: send with SendUserFile display attach, then commit by its fileUuid) into C:\Users\HP\Videos\TikTok queue\<file>.mp4/.jpg/.txt, so he can schedule them in TikTok Studio.
   youtube account 161424 upload_video {video_url, title (<=100, with "الحلقة N" + #shorts), description, tags, category_id "24", made_for_kids false, privacy_status "public"}.
   Caption: series name 🔥 الحلقة N, hook line, "تابعونا للحلقة N+1 🔔", a comment question, then hashtags: series tags + #مسلسل_عراقي #دراما_عراقية #مسلسلات_عراقية #قصص_حب #مسلسلات_ذكاء_اصطناعي (+ #fyp on TikTok, #shorts on YouTube).
   If YouTube fails (quota, scope), add the file to tiktok_pending / youtube_pending and retry those first on later runs (max 2 retries per run). Never post the same file twice to the same platform (check log).
8. Advance: next_part_idx += 1; when past last part: next_ep_idx += 1, next_part_idx = 0. short_no += 1. Append to log. Commit + push state.json.
9. Delete clips older than 14 days from the repo to keep it small (git rm).
10. If the PC is unreachable: post nothing new; just retry pending items whose clips already exist in the repo; say so in the final message.
