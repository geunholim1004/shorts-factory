# shorts-factory · Silicon in Seconds 자동 공장

매일 GitHub Actions가 한 회차(KO/EN/HI 20초 Shorts 3편)를 만들어 Edward의 Apps Script 웹앱으로 보낸다.
Edward는 메일의 [승인] 버튼만 누르면 유튜브에 비공개로 올라간다. Claude가 멈춰도 돈다.

## 칩 시티 스튜디오
칩 속 도시에 사는 작은 전자 **비티(Bitty)** 가 매일 다른 형식(재난 영화·탐정·스포츠 중계·요리 쇼·마술쇼·부품의 고백)으로 반도체를 겪는다.

```
투입함 inbox/*.json ─┐ (있으면 먼저 사용, AI 호출 0회)
Gemini 기획 → ChatGPT 심사(열쇠 없으면 Gemini) → 고쳐 쓰기 ─┴→ 검사 → 장면별 음성 → 음악·효과음 → 촬영 → 승인 메일
```

| 모듈 (`factory/studio/`) | 하는 일 | 바꾸고 싶을 때 |
|---|---|---|
| `taste.json` | Edward의 취향: 좋아하는/금지 형식, 주문, 비밀 메시지 | 여기만 고쳐도 다음 편부터 반영 |
| `formats.json` | 형식 6종(색·모자·음악 빠르기) | 한 칸 복사해 새 형식 추가 |
| `catalog.json` + `web/stages.js` | 움직이는 장면 15종 | 함수 1개 + 설명 1줄(+ `sound.py` 효과음 1개) |
| `web/cast.js` | 캐릭터와 표정·모자 | |
| `web3d/look.js` + `catalog3d.json` | 새 3D 화면(주인공 나노, 장면 5종). 스토리보드에 `"look": "nano3d"` 를 적은 편만 사용 | 색·재료·장면은 look.js |
| `director.py` | 기획·심사·고쳐 쓰기 | |
| `inbox.py` | 다른 AI가 만든 스토리보드 받기 | |
| `voice.py` / `sound.py` / `render.py` | 음성 / 음악 / 촬영 | |
| `schema.py` | AI 결과 검사(형식·길이·출처) | |

- **비밀 글자**: 마지막 장면의 불빛 8개는 글자 하나(ASCII 이진수)다. 매 편 한 글자씩 모으면 문장이 된다.
- 스튜디오가 실패하면 자동으로 예전 방식(그림 3장)으로 만든다.
- 스토리보드 형식 예: `tests/sample.json`
- 내 컴퓨터에서 미리보기(음성 없음): `python factory/preview.py inbox/파일.json EN`

## 다시 만들기 (수정요청)
- **메모만으로**: Actions → **remake** → Run workflow → 회차(`auto-20261225`)와 고칠 점을 적는다. AI가 대본을 다시 쓰고, 점검을 통과하면 승인 메일이 새로 온다(옛 파일은 교체).
- **대본까지 직접**: 브랜치에서 `remake/0번호-이름.json`(스토리보드 + date·pipeline·episode)을 올리면 영상만 만들고 `remake/check/` 에 점검 그림을 남긴다. 확인한 뒤 `remake/send.json` 에 실행 번호와 회차를 적으면 그 파일 그대로 승인함에 올라간다.
- `remake/requests/auto-날짜.json` 에 `{"pipeline","note"}` 를 올리면 메모 방식으로 만들기만 하고 보내지 않는다.
- 유튜브 업로드는 언제나 Edward가 메일의 [승인]을 눌렀을 때만 된다.

## 실행과 비밀값
- 수동 실행: Actions → shorts-daily → Run workflow (dry_run=1 전송 없이 시험, studio=0 예전 방식, no_inbox=1 AI가 새로 기획)
- 필수: `GEMINI_API_KEY`, `HUB_WEBAPP_URL`, `HUB_SECRET` / 선택(유료): `OPENAI_API_KEY`

공개 자료만 사용. 회사 내부 자료·고객명·미공개 사양 금지. 글꼴: Jua, Baloo 2, Pretendard, Poppins (OFL). 3D: three.js (MIT).
