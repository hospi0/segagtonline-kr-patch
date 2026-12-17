# -*- coding: utf-8 -*-
r"""배포 묶음 — dist/SegaGTOnline_Xbox_KR_<버전>/ : xdelta + xdelta.exe + readme.txt(CP949) + 한글패치_적용.bat(CP949) → zip
  python tools/make_dist.py v<버전>  (버전은 하스피에게 물어서 정함) · 되짚어 적용해 md5 대조, F: 설치본과도 대조.
(멕어썰트 2 tools/make_dist.py 옮김 — 원본 xiso 통째 xdelta, 패치md5 = 결과 ISO md5)"""
import hashlib, os, re, shutil, subprocess, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
assert len(sys.argv) == 2 and re.fullmatch(r'v\d+(\.\d+)+', sys.argv[1]), '버전을 주세요: python tools/make_dist.py v<버전>'
VER = sys.argv[1]
SRC = r'C:\claude\roms\xbox\Sega GT Online (Japan).xiso.iso'; NAME = os.path.basename(SRC)
OUT = os.path.join(ROOT, 'work', 'out', NAME)
INST = os.path.join(r'F:\hospi\roms\xbox roms', NAME)
PKG = 'SegaGTOnline_Xbox_KR_' + VER
PATCH = PKG + '.xdelta'
XDELTA = r'C:\claude\utils\xdelta.exe'


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''): h.update(b)
    return h.hexdigest().upper()


README = """1개의 트랙으로 이루어진 {name} 의 트랙 1번에 패치하시면 됩니다.

원본md5 : {src}
패치md5 : {dst}

입니다


세가 GT 온라인 (Sega GT Online, Xbox 일본판) 한글 패치 {ver}
============================================================

[ 적용 방법 ]

  1) 원본 {name} 와 같은 폴더에 이 묶음을 통째로 풉니다.
  2) 한글패치_적용.bat 을 실행합니다. 원본 md5 를 먼저 확인하고, 끝난 뒤 결과 md5 까지 검사합니다.
     원본은 .bak 으로 남겨 둡니다.

  직접 적용:
    xdelta.exe -d -s "원본 iso" "{patch}" "결과 iso"
  (Delta Patcher 같은 xdelta3 GUI 도구로 적용해도 됩니다. 원본이 다르면 xdelta 가 적용을 거부합니다.)


[ 바뀌는 것 ]

  - 메뉴 설명·옵션·저장·차고·파츠·온라인 등 안내문과 질문 창
  - 차 설명 167대, 크로니클 모드의 시대 설명, 거라지 튠즈의 밴드·레이블 소개
  - 라이선스 테스트 설명·감점 사유, 상품 획득 등 안내 그림 16장
  - 화면별 글꼴 35벌에 한글을 넣었습니다.


[ 알려진 점 ]

  - 메뉴 제목과 단추는 영어입니다. 일본판에서도 영어로 나오는 부분이라 그대로 두었습니다.
  - 거라지 튠즈의 노래 가사와 제작진 명단, 음성은 원문 그대로입니다.
  - 본체 언어 설정과 상관없이 한글로 나옵니다.
  - 예전 세이브스테이트는 옛 글꼴이 남아 있어 제대로 안 나올 수 있습니다. 게임을 새로 켜 주세요.
  - 잘못된 곳을 알려 주시면 고치겠습니다.
"""

BAT = r"""@echo off
chcp 949 >nul
setlocal
set "NAME={name}"
set "PATCH={patch}"
set SRCMD5={src}
set DSTMD5={dst}
if not exist "%NAME%" ( echo  [!] "%NAME%" 파일이 이 폴더에 없습니다. & goto END )
echo  [1/3] 원본 검사 중...
set HASH=
for /f "skip=1 tokens=* delims=" %%H in ('certutil -hashfile "%NAME%" MD5') do ( if not defined HASH set HASH=%%H )
set HASH=%HASH: =%
if /I "%HASH%"=="%DSTMD5%" ( echo  [!] 이미 이 버전의 한글 패치가 적용된 파일입니다. & goto END )
if /I not "%HASH%"=="%SRCMD5%" ( echo  [!] 원본 MD5 가 다릅니다. 필요 %SRCMD5% / 현재 %HASH% & goto END )
echo  [2/3] 패치 적용 중...
"%~dp0xdelta.exe" -d -f -B 1073741824 -s "%NAME%" "%~dp0%PATCH%" "%NAME%.kr"
if errorlevel 1 ( echo  [!] 패치에 실패했습니다. & if exist "%NAME%.kr" del "%NAME%.kr" & goto END )
echo  [3/3] 결과 검사 중...
set HASH2=
for /f "skip=1 tokens=* delims=" %%H in ('certutil -hashfile "%NAME%.kr" MD5') do ( if not defined HASH2 set HASH2=%%H )
set HASH2=%HASH2: =%
if /I not "%HASH2%"=="%DSTMD5%" ( echo  [!] 결과 MD5 가 다릅니다. & del "%NAME%.kr" & goto END )
move /y "%NAME%" "%NAME%.bak" >nul
move /y "%NAME%.kr" "%NAME%" >nul
echo  [OK] 한글 패치 완료. 원본은 "%NAME%.bak" 으로 남겨 두었습니다.
:END
pause
endlocal
"""


def cp949(path, text):
    open(path, 'wb').write(text.replace('\r\n', '\n').replace('\n', '\r\n').encode('cp949'))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    src, dst = md5(SRC), md5(OUT)
    assert src == '79F3BBAD4F2EFA305CEEC6FF4C332B25', ('원본 md5 다름', src)
    assert md5(INST) == dst, 'F: 설치본과 빌드본이 다름'
    d = os.path.join(ROOT, 'dist', PKG)
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(d)
    patch = os.path.join(d, PATCH)
    subprocess.run([XDELTA, '-e', '-9', '-B', '1073741824', '-f', '-s', SRC, OUT, patch], check=True)
    chk = os.path.join(ROOT, 'work', 'dist_check.iso')
    subprocess.run([XDELTA, '-d', '-f', '-B', '1073741824', '-s', SRC, patch, chk], check=True)
    ok = md5(chk) == dst; os.remove(chk)
    assert ok, 'xdelta 되짚기 결과가 빌드본과 다름'
    shutil.copy2(XDELTA, os.path.join(d, 'xdelta.exe'))
    v = dict(ver=VER, name=NAME, patch=PATCH, src=src, dst=dst)
    readme = README.format(**v)
    assert ('패치md5 : ' + dst) in readme and md5(patch) not in readme
    cp949(os.path.join(d, 'readme.txt'), readme)
    cp949(os.path.join(d, '한글패치_적용.bat'), BAT.format(**v))
    z = os.path.join(ROOT, 'dist', PKG + '.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for fn in sorted(os.listdir(d)): zf.write(os.path.join(d, fn), PKG + '/' + fn)
    print('✅ 원본md5 %s → 패치md5 %s · xdelta %d B · 되짚기 일치 · F: 일치' % (src, dst, os.path.getsize(patch)))
    print('   zip %s %d B · md5 %s' % (os.path.basename(z), os.path.getsize(z), md5(z)))


if __name__ == '__main__':
    main()
