# 세가 GT 온라인 (Sega GT Online, Xbox 일본판) 한글 패치

Sega GT Online(Xbox)의 한글 패치입니다. 배포 묶음(xdelta)은 릴리즈에 있습니다.

- 적용 대상: Sega GT Online (Japan).xiso.iso
- 원본 md5: `79F3BBAD4F2EFA305CEEC6FF4C332B25`

## 방식

- 바탕: 일본판입니다. 북미판은 속도·출력·토크를 mph·hp·lb-ft 로 환산하지만, 일본판은 km/h·ps·kgm 을 그대로 씁니다.
- 글: `default.xbe` 의 영어 구역(UTF-16, 1,702칸)을 한글로 다시 쌓고, 언어를 이 구역으로 고정해 본체 언어와 상관없이 한글이 나옵니다.
- 글꼴: `fontpack.afs` 의 화면별 글꼴(XPR0)에 필요한 한글 음절을 더하고 장을 넓힙니다. 공용 글꼴은 실행 파일 안에서 바꿉니다.
- 그림: 일본어 그림이 따로 있던 안내 그림 16장을 한글로 바꿉니다(`sprite.afs`). 실행 파일에 그림 위치·압축 크기 표가 박혀 있어 압축 크기를 원본과 똑같이 맞춥니다.
- 하드 사본: 게임은 afs 를 본체 하드에 복사해 두고 크기만 비교하므로, 내용이 바뀐 afs 는 이전 판보다 크게 만듭니다.

## 폴더

- `data/` — 메뉴·안내(`ui_ko.tsv`)·차 설명(`car_ko.tsv`)·거라지 튠즈 소개(`gtg_ko.tsv`) 번역
- `tools/` — 빌드(`build_all.py`)·디스크(`build_iso.py`·`xiso.py`)·묶음(`afs.py`)·그림(`jpimg.py`·`pictable.py`)·주소(`lang.py`)·배포(`make_dist.py`)
- `docs/` — 조사·작업 기록

빌드: `merge_ui.py`·`merge_car.py`·`merge_gtg.py` → `build_all.py` → `build_iso.py <원본> <출력>`

원본 게임 데이터(디스크·글·그림)와 글꼴 파일은 들어 있지 않습니다.
