# shorts-factory · Silicon in Seconds 자동 공장

매일 06:07(KST) GitHub Actions가 한 회차(KO/EN/HI 20초 Shorts 3편)를 만들어 Edward의 Apps Script 웹앱으로 보낸다.
Edward는 메일의 [승인] 버튼만 누르면 유튜브에 비공개로 올라간다. Claude가 멈춰도 돈다.

- 주제: `factory/series.json` 의 backlog 순서, 다 쓰면 Gemini가 새 주제 제안
- 대본·그림: Gemini API / 음성: edge-tts(실패 시 Gemini TTS) / 합성: ffmpeg (1080×1920, 자막 포함)
- 만든 주제 기록: `state/history.json`
- 수동 실행: Actions → shorts-daily → Run workflow (dry_run=1 이면 전송 없이 시험만, 결과 MP4는 실행 결과의 Artifacts에서 받기)

필요한 비밀값 (Settings → Secrets and variables → Actions):
`GEMINI_API_KEY`, `HUB_WEBAPP_URL`, `HUB_SECRET`

공개 자료만 사용. 회사 내부 자료·고객명·미공개 사양 금지.
