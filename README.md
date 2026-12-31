# 카카오톡 테마

## iOS v0.39.9 동작 확인 방법

[갤러리](https://ruminem.github.io/kakaotalk-theme/docs/)에서 수공예를 선택하면 뜨개 구름 공방, 자수 꽃 정원, 펠트 곰돌이 마을이 표시됩니다. 대화방, 채팅 목록, 잠금 화면을 전환할 수 있습니다. 수공예 3종은 패키지 검증을 마쳤고 iPhone 실기 적용은 미확인입니다.

    gh release download v0.39.9 --dir ios399 --pattern "*.ktheme"
    python tools/stage_catalog.py ios399 archive0393 staged399

Python 3.11 이상과 v0.39.3 보관 파일 폴더 archive0393이 필요합니다. SHA-256과 CRC 검증 후 현행 13종, 기존 iOS 292종, APK 169개가 준비됩니다.

## iOS v0.39.8 동작 확인 방법

Windows x64의 CPython 3.14.6과 Pillow 12.3.0을 설치하고 빈 경로에서 다음 명령을 실행한다. 압축 결과까지 재현하려면 zlib-ng 1.3.1을 포함한 해당 Windows 배포판을 사용한다. 일반 5종은 그대로 복사하고 네온 5종은 PNG만 교체한다. 두 테스트가 OK이고 tools/catalog-0398.json의 10개 해시와 일치해야 한다.

    gh release download v0.39.7 --dir ios397 --pattern "*.ktheme"
    python tools/neon398.py ios397 ios398
    python tools/test_first_bubble.py
    python tools/test_neon398.py ios397

현재 갤러리는 일반 5종, 네온 5종, 수공예 3종을 iOS 전용으로 제공합니다. [기존 Android 및 iOS 보관본](https://github.com/Ruminem/kakaotalk-theme/releases/tag/v0.39.3)도 유지합니다.

> [!IMPORTANT]
> **안드로이드는 권장하지 않음. 이 저장소는 사실상 iOS 전용으로 봐야 함.**
>
> One UI 6.1.1 부터 갤럭시의 `보안 위험 자동 차단` 이 **기본으로 켜져 있고**, 켜져 있으면
> 공식 스토어 밖에서 받은 `.apk` 는 전부 거부됨. 깔려면 쓰는 사람이 **보안 기능을 직접
> 꺼야 함** — 보이스피싱이 시키는 것과 모양이 같아서 남에게 권할 수가 없음.
>
> 우회할 길이 없는 것도 확인했음. **서명이나 인증으로는 안 풀림** — 안드로이드에는 CA 가
> 보증하는 앱 인증서가 없고(서명은 「누구인지」가 아니라 「같은 사람인지」만 증명함),
> 차단이 보는 것은 서명이 아니라 **출처**임. 우리 `.apk` 는 이미 v1·v2·v3 로 서명돼 있는데도
> 막힘. 스토어에 올리는 길은 카톡이 패키지를 하나씩 세는 구조라 **1테마 = 1앱**이 되는데,
> 292벌은 Play 의 `반복되는 콘텐츠` 정책에 걸림.
>
> `.apk` 는 지금처럼 계속 나옴. **아는 사람이 직접 까는 용도**로만 두는 것임 —
> [안드로이드 설치 안내](https://ruminem.github.io/kakaotalk-theme/docs/install.html)
>
> 아이폰은 영향 없음. `.ktheme` 은 카카오톡이 직접 설치하므로 보안 설정을 건드릴 일이 없음.

---

## 받는 법

### 폰에서 바로 받기

PC로 받아서 폰으로 옮길 필요 없음. 카메라로 찍으면 이 문서가 폰에서 열림 —
아래 테마 목록에서 고르면 각 플랫폼의 설치 안내를 타고 감.

<a href="https://github.com/Ruminem/kakaotalk-theme#user-content-받는-법"><img src="assets/qr.png" width="150" alt="받는 법 QR"></a>

**iOS** — **저장소를 카카오톡 안에서 열면 제일 빠름.** 이 주소를 나와의 채팅에 보내고
거기서 열면, 테마 문서의 `iOS` 를 누르는 순간 `테마 다운로드 완료` 가 뜨고 끝임.
채팅방에 보낼 것도, 파일 앱을 뒤질 것도 없음.

사파리나 깃허브 앱에서 눌러도 됨. 그때는 **공유 시트**가 뜸 —
`링크 보내기` 로 카카오톡에 보내고 채팅방에서 그걸 누르면 설치됨.
방에 파일 자체를 남기고 싶으면 `파일 보내기`.

> 사파리는 `.ktheme` 을 그냥 내려받아 버려서 한 번에 안 됨. 카톡 인앱 브라우저만
> 파일을 가로채서 바로 설치함. 그래서 카톡 안에서 여는 걸 권함.

**Android** — ⚠️ **권장하지 않음.** 맨 위 안내를 먼저 볼 것. 아래는 그래도 깔 사람용임.

`Android` 를 누르면 **설치 준비 안내**가 먼저 뜸. 요즘 갤럭시는
`보안 위험 자동 차단` 이 기본으로 켜져 있어서(One UI 6.1.1 부터) 그걸 끄지 않으면
받아도 안 깔림. 안내대로 두 가지만 해두면 그다음부터는 바로 받아짐.
설치 후 카톡 더보기 > 설정 > 테마 설정.

> 테마는 **권한을 하나도 요구하지 않음.** 코드 없는 그림과 색 모음임. 경고가 뜨는 건
> 이 파일이 위험해서가 아니라 안드로이드가 스토어 밖 앱을 전부 막기 때문임.
>
> **카카오톡 안에서 열면 `.apk` 는 안 받아짐.** 위의 iOS 설명은 아이폰 얘기임 —
> 안드로이드는 크롬이나 삼성 인터넷으로 열어야 함.

---

## 커스텀 테마 제작

**[→ 폰에서 바로 만들기](https://ruminem.github.io/kakaotalk-theme/docs/make.html)**

배경과 말풍선을 서로 다른 테마에서 하나씩 골라 섞음. 캠핑 밤하늘에 빵집 식빵 말풍선 같은 조합.
깔 것도 로그인도 없음. **아이폰·안드로이드 다 됨** — 연 폰에 맞는 파일이 나옴.

### 아이폰

1. 위 링크를 **사파리**에서 엶
2. `배경` · `말풍선` 을 고름. 고를 때마다 미리보기가 바뀜
3. **카카오톡으로 보내기** → 아무 채팅방에나 보냄 (나와의 채팅도 됨)
4. 보낸 파일을 눌러 **설치**

**네온 계열은 말풍선 색도 고를 수 있음.** 열두 짝이 준비돼 있고 직접 골라도 됨.
프로필·탭 아이콘·글자색까지 같이 따라감.

### 안드로이드

1. 위 링크를 안드로이드에서 엶
2. `배경` · `말풍선` 을 고름
3. **테마 파일 받기** → 받은 `.apk` 를 눌러 **설치**. 요즘 갤럭시는 `보안 위험 자동 차단` 을
   먼저 꺼야 깔림 — [설치 준비 안내](https://ruminem.github.io/kakaotalk-theme/docs/install.html)

> **안드로이드 7 이상.** 그리고 커스텀 테마는 **한 번에 한 벌**만 깔림 — 새로 만들면
> 앞서 만든 것을 덮어씀. 나와 있는 테마는 몇 개든 같이 깔려 있어도 됨.

**말풍선 색 고르기는 아이폰만 됨.** 안드로이드 말풍선은 늘어나는 자리가 그림 안에 구워져
있어서 색만 돌릴 수가 없음. 색까지 바꾸고 싶으면 아래로.

### 안드로이드에서 색까지 바꾸고 싶으면

깃허브에 맡기면 말풍선을 아예 다시 그림. **네온이 아닌 계열도 색을 바꿀 수 있고**
포인트색(알림 숫자·전송 단추)도 따로 고를 수 있음. 3분쯤 걸림.

1. 만들기 페이지에서 `배경` · `말풍선` 을 고름
2. 맨 아래 **색까지 바꾸려면 깃허브에 맡기기** → 고른 값이 채워진 창이 열림 → **Create** 를 누름
3. 3분쯤 뒤 그 글에 받는 곳이 댓글로 달림. 눌러서 zip 을 받고 풀면 `.apk` 가 있음

> 포크도 Actions 도 필요 없음. **깃허브 계정만 있으면 됨** — 로그인창이 떠도 고른 값은
> 안 날아가고 로그인하면 그대로 이어짐. 처음 한 번만 하면 됨.

직접 돌리고 싶으면 이 저장소를 **Fork** 하고 포크의 **Actions** 탭 → **커스텀 테마 제작**
→ **Run workflow** 에서 같은 값을 넣으면 됨.

> 이쪽은 만들 때마다 서명이 새로 생김. 같은 조합을 다시 만들면 안드로이드가 다른 앱으로
> 보니까 **폰에서 먼저 지우고 깔아야 함**.

받는 파일 이름에는 테마 이름이 들어감 — `캠핑 어두움 식빵 (custom).ktheme` 처럼.

### 내 컴퓨터에서

```powershell
python tools/mix.py --list                       # 고를 수 있는 이름 전부
python tools/mix.py --bg camp-dark-image --bubble bakery-light --name "내 테마"
python tools/mix.py --bg neon-double --bubble neon-double --send "#B6FF4D" --recv "#A96BFF"
powershell -ExecutionPolicy Bypass -File build-one.ps1 -Theme build-src\custom -Dist dist
```

만드는 규칙과 왜 그렇게 했는지는 [CLAUDE.md](CLAUDE.md) 의 `커스텀 테마 제작` 에 있음.

---

## 테마

[iOS 테마 13종 보기](https://ruminem.github.io/kakaotalk-theme/docs/index.html) · [iOS 13종](https://github.com/Ruminem/kakaotalk-theme/releases/tag/v0.39.9) · [이전 iOS 10종](https://github.com/Ruminem/kakaotalk-theme/releases/tag/v0.39.5)

v0.39.6에서 카카오톡 다운로드에 실패했다면 v0.39.7 파일을 새로 받아 주세요. v0.39.7은 정상본의 압축 구조와 CSS를 유지해 테마 내부에는 기존 버전이 표시될 수 있습니다. 고양이 필사 문구점은 iPhone에서 확인했고, 나머지 9종은 파일 구조를 검사했습니다.

같은 사람이 연달아 말할 때 첫 말풍선과 단독 메시지만 강조합니다. 일반 테마는 보조색, 네온은 기존 빛과 어울리는 색을 씁니다.

Python 3.11 이상과 Pillow로 v0.39.5 릴리스 10종이 담긴 폴더에서 새 폴더로 다시 만듭니다.

    python -X utf8 tools/first_bubble.py original current
    python -X utf8 tools/test_first_bubble.py

입력 해시가 다르면 중단합니다. 출력은 iOS 파일 10개와 표준 출력의 카탈로그이며 테스트는 OK가 나와야 합니다. PNG 압축 환경에 따라 해시가 달라질 수 있으므로 사이트 구성에는 해당 버전 릴리스 파일을 사용합니다.

### 동작 확인 방법

기존 전체 생성 명령은 보관본용입니다. 현재 공개 목록은 docs/catalog.json에서 관리합니다. Python 3.11 이상에서 새 10종 폴더와 v0.39.3 설치 파일 폴더를 준비한 후 다음 명령으로 새 출력 폴더를 구성합니다.

    python tools/stage_catalog.py current archive new-site/files

해시와 CRC 검증 후 iOS 10개와 기존 iOS 292개, 제작용 APK 169개가 준비되어야 합니다. 공개 사이트는 main에서 Pages를 수동 실행합니다.

<details>
<summary>이전 테마 목록과 설치 안내</summary>

<!-- THEMES:START -->

<a name="theme-list"></a>

<sub>썸네일을 누르면 카테고리 문서의 그 계열로 감</sub>

**[ImageGen](docs/themes/imagegen.md)** — 이미지 생성 모델로 그린 테마

<table>
<tr>
<td width="33%" align="center"><a href="docs/themes/imagegen.md#user-content-클로버-우체국"><img src="assets/preview-clover-post-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/imagegen.md#user-content-토끼-소다-상점"><img src="assets/preview-bunny-soda-chat.webp" width="190"></a></td>
<td width="33%"></td>
</tr>
<tr>
<td align="center"><b><a href="docs/themes/imagegen.md#user-content-클로버-우체국"><img src="assets/icon-clover-post.png" width="20" valign="middle"> 클로버 우체국</a></b><br>편지를 전하는 양모 햄스터</td>
<td align="center"><b><a href="docs/themes/imagegen.md#user-content-토끼-소다-상점"><img src="assets/icon-bunny-soda.png" width="20" valign="middle"> 토끼 소다 상점</a></b><br>딸기 소다와 네온 간판</td>
<td width="33%"></td>
</tr>
</table>

<p align="right"><a href="docs/themes/imagegen.md">ImageGen 계열 2개 전부 보기 →</a></p>

**[무늬](docs/themes/pattern.md)** — 바탕에 색과 도형만. 담백한 쪽

<table>
<tr>
<td width="33%" align="center"><a href="docs/themes/pattern.md#user-content-먹빛-민트"><img src="assets/preview-inkmint-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/pattern.md#user-content-캔디-팝"><img src="assets/preview-candy-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/pattern.md#user-content-깅엄-체크"><img src="assets/preview-gingham-light-image-chat.webp" width="190"></a></td>
</tr>
<tr>
<td align="center"><b><a href="docs/themes/pattern.md#user-content-먹빛-민트"><img src="assets/icon-inkmint-image.png" width="20" valign="middle"> 먹빛 민트</a></b><br><sub>기본 · 배경 · 글로우 · 글로우+배경</sub><br>먹색 바탕에 민트 포인트. 말풍선은 민트에서 하늘로, 보라에서 자주로 흐름</td>
<td align="center"><b><a href="docs/themes/pattern.md#user-content-캔디-팝"><img src="assets/icon-candy-image.png" width="20" valign="middle"> 캔디 팝</a></b><br><sub>기본 · 사탕 배경 · 글로우 · 글로우+배경</sub><br>밝은 쪽 알록달록. 말풍선 네 칸이 전부 다르고 배경도 있음</td>
<td align="center"><b><a href="docs/themes/pattern.md#user-content-깅엄-체크"><img src="assets/icon-gingham-light-image.png" width="20" valign="middle"> 깅엄 체크</a></b><br><sub>밝음 · 밝음+배경 · 어두움 · 어두움+배경</sub><br>크림 바탕에 리본 단 말풍선</td>
</tr>
</table>

<p align="right"><a href="docs/themes/pattern.md">무늬 계열 10개 전부 보기 →</a></p>

**[편안함](docs/themes/comfort.md)** — 채도를 낮춰 눈이 편한 쪽

<table>
<tr>
<td width="33%" align="center"><a href="docs/themes/comfort.md#user-content-수채화"><img src="assets/preview-watercolor-light-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/comfort.md#user-content-수묵화"><img src="assets/preview-inkwash-light-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/comfort.md#user-content-페이퍼컷"><img src="assets/preview-papercut-light-image-chat.webp" width="190"></a></td>
</tr>
<tr>
<td align="center"><b><a href="docs/themes/comfort.md#user-content-수채화"><img src="assets/icon-watercolor-light-image.png" width="20" valign="middle"> 수채화</a></b><br><sub>밝음 · 밝음+배경 · 어두움 · 어두움+배경</sub><br>물감 번진 말풍선. 첫 말엔 물감 방울</td>
<td align="center"><b><a href="docs/themes/comfort.md#user-content-수묵화"><img src="assets/icon-inkwash-light-image.png" width="20" valign="middle"> 수묵화</a></b><br><sub>밝음 · 밝음+배경 · 어두움 · 어두움+배경</sub><br>한지 말풍선에 먹선. 첫 말엔 붉은 낙관</td>
<td align="center"><b><a href="docs/themes/comfort.md#user-content-페이퍼컷"><img src="assets/icon-papercut-light-image.png" width="20" valign="middle"> 페이퍼컷</a></b><br><sub>밝음 · 밝음+배경 · 어두움 · 어두움+배경</sub><br>그림자 진 종이 말풍선. 첫 말엔 접힌 귀퉁이</td>
</tr>
</table>

<p align="right"><a href="docs/themes/comfort.md">편안함 계열 6개 전부 보기 →</a></p>

**[유리](docs/themes/glass.md)** — 말풍선이 반투명하다

<table>
<tr>
<td width="33%" align="center"><a href="docs/themes/glass.md#user-content-리퀴드-글래스"><img src="assets/preview-glass-light-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/glass.md#user-content-스테인드-글래스"><img src="assets/preview-stained-amber-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/glass.md#user-content-레진"><img src="assets/preview-resin-light-image-chat.webp" width="190"></a></td>
</tr>
<tr>
<td align="center"><b><a href="docs/themes/glass.md#user-content-리퀴드-글래스"><img src="assets/icon-glass-light.png" width="20" valign="middle"> 리퀴드 글래스</a></b><br><sub>라이트 · 다크 · 라이트 단색 · 다크 단색</sub><br>유리 너머로 빛이 번지는 밝은 쪽. 말풍선과 목록이 반투명이라 배경이 비침</td>
<td align="center"><b><a href="docs/themes/glass.md#user-content-스테인드-글래스"><img src="assets/icon-stained-amber.png" width="20" valign="middle"> 스테인드 글래스</a></b><br><sub>앰버 · 에메랄드 · 자수정 · 로즈</sub><br>납선으로 이은 호박색 유리창. 등불이 뒤에서 비침</td>
<td align="center"><b><a href="docs/themes/glass.md#user-content-레진"><img src="assets/icon-resin-light-image.png" width="20" valign="middle"> 레진</a></b><br><sub>밝음 · 밝음+배경 · 어두움 · 어두움+배경</sub><br>꿀빛 레진 말풍선. 첫 말엔 갇힌 잎</td>
</tr>
</table>

<p align="right"><a href="docs/themes/glass.md">유리 계열 11개 전부 보기 →</a></p>

**[자연](docs/themes/nature.md)** — 배경이 장면을 그린다

<table>
<tr>
<td width="33%" align="center"><a href="docs/themes/nature.md#user-content-벚꽃-그늘"><img src="assets/preview-sakura-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/nature.md#user-content-오로라"><img src="assets/preview-aurora-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/nature.md#user-content-설원"><img src="assets/preview-snow-image-chat.webp" width="190"></a></td>
</tr>
<tr>
<td align="center"><b><a href="docs/themes/nature.md#user-content-벚꽃-그늘"><img src="assets/icon-sakura-image.png" width="20" valign="middle"> 벚꽃 그늘</a></b><br><sub>기본 · 벚꽃 배경 · 글로우 · 글로우+배경</sub><br>밝은 분홍. 채팅방 배경 이미지가 깔림</td>
<td align="center"><b><a href="docs/themes/nature.md#user-content-오로라"><img src="assets/icon-aurora-image.png" width="20" valign="middle"> 오로라</a></b><br><sub>기본 · 배경 · 글로우 · 글로우+배경</sub><br>오로라를 걷어낸 가장 어두운 바탕</td>
<td align="center"><b><a href="docs/themes/nature.md#user-content-설원"><img src="assets/icon-snow-image.png" width="20" valign="middle"> 설원</a></b><br><sub>기본 · 배경 · 글로우 · 글로우+배경</sub><br>눈을 걷어낸 얼음빛 바탕</td>
</tr>
</table>

<p align="right"><a href="docs/themes/nature.md">자연 계열 6개 전부 보기 →</a></p>

**[불빛](docs/themes/lights.md)** — 어두운 바탕에 인공 불빛

<table>
<tr>
<td width="33%" align="center"><a href="docs/themes/lights.md#user-content-야경"><img src="assets/preview-city-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/lights.md#user-content-불꽃놀이"><img src="assets/preview-firework-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/lights.md#user-content-연등"><img src="assets/preview-lantern-image-chat.webp" width="190"></a></td>
</tr>
<tr>
<td align="center"><b><a href="docs/themes/lights.md#user-content-야경"><img src="assets/icon-city-image.png" width="20" valign="middle"> 야경</a></b><br><sub>기본 · 배경 · 글로우 · 글로우+배경</sub><br>담백한 남색 바탕. 네온 네 색 말풍선</td>
<td align="center"><b><a href="docs/themes/lights.md#user-content-불꽃놀이"><img src="assets/icon-firework-image.png" width="20" valign="middle"> 불꽃놀이</a></b><br><sub>기본 · 배경 · 글로우 · 글로우+배경</sub><br>남색 밤 바탕에 금빛·분홍 말풍선</td>
<td align="center"><b><a href="docs/themes/lights.md#user-content-연등"><img src="assets/icon-lantern-image.png" width="20" valign="middle"> 연등</a></b><br><sub>기본 · 배경 · 글로우 · 글로우+배경</sub><br>자줏빛 밤 바탕에 분홍·노랑 연등 색</td>
</tr>
</table>

<p align="right"><a href="docs/themes/lights.md">불빛 계열 13개 전부 보기 →</a></p>

**[불빛 - 네온사인](docs/themes/lights-neon.md)** — 벽에 건 네온관 말풍선

<table>
<tr>
<td width="33%" align="center"><a href="docs/themes/lights-neon.md#user-content-네온사인"><img src="assets/preview-neon-double-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/lights-neon.md#user-content-네온사인-v7"><img src="assets/preview-neonpetal-octagon-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/lights-neon.md#user-content-네온-동물"><img src="assets/preview-neonzoo-sea-chat.webp" width="190"></a></td>
</tr>
<tr>
<td align="center"><b><a href="docs/themes/lights-neon.md#user-content-네온사인"><img src="assets/icon-neon-double.png" width="20" valign="middle"> 네온사인</a></b><br><sub>이중관 · 간판 · 전극 · 말꼬리</sub><br>벽돌 벽에 관 두 줄 네온. 첫 말엔 네온 별</td>
<td align="center"><b><a href="docs/themes/lights-neon.md#user-content-네온사인-v7"><img src="assets/icon-neonpetal-octagon.png" width="20" valign="middle"> 네온사인 v7</a></b><br><sub>팔각 · 꺾쇠 · 밑줄 · 두 가닥</sub><br>흐린 꽃잎이 떠다니는 어둠에 팔각 네온관</td>
<td align="center"><b><a href="docs/themes/lights-neon.md#user-content-네온-동물"><img src="assets/icon-neonzoo-sea.png" width="20" valign="middle"> 네온 동물</a></b><br><sub>바다 · 숲 · 얼음 · 모둠</sub><br>별밤에 걸린 해파리·고래·문어 네온관</td>
</tr>
</table>

<p align="right"><a href="docs/themes/lights-neon.md">불빛 - 네온사인 계열 14개 전부 보기 →</a></p>

**[캐릭터](docs/themes/character.md)** — 말풍선 모양과 캐릭터 프로필

<table>
<tr>
<td width="33%" align="center"><a href="docs/themes/character.md#user-content-우체국"><img src="assets/preview-post-light-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/character.md#user-content-빵집"><img src="assets/preview-bakery-light-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/character.md#user-content-우주"><img src="assets/preview-space-light-image-chat.webp" width="190"></a></td>
</tr>
<tr>
<td align="center"><b><a href="docs/themes/character.md#user-content-우체국"><img src="assets/icon-post-light-image.png" width="20" valign="middle"> 우체국</a></b><br><sub>밝음 · 밝음+배경 · 어두움 · 어두움+배경</sub><br>크림빛 편지지 바탕. 첫 말풍선엔 우표 붙은 봉투</td>
<td align="center"><b><a href="docs/themes/character.md#user-content-빵집"><img src="assets/icon-bakery-light-image.png" width="20" valign="middle"> 빵집</a></b><br><sub>밝음 · 밝음+배경 · 어두움 · 어두움+배경</sub><br>버터빛 바탕에 식빵 말풍선. 첫 장엔 흘러내리는 잼</td>
<td align="center"><b><a href="docs/themes/character.md#user-content-우주"><img src="assets/icon-space-light-image.png" width="20" valign="middle"> 우주</a></b><br><sub>밝음 · 밝음+배경 · 어두움 · 어두움+배경</sub><br>연보라 바탕에 우주선 판 말풍선. 첫 장엔 안테나</td>
</tr>
</table>

<p align="right"><a href="docs/themes/character.md">캐릭터 계열 8개 전부 보기 →</a></p>

**[도트](docs/themes/pixel.md)** — 8비트 도트로 그린 말풍선과 화면

<table>
<tr>
<td width="33%" align="center"><a href="docs/themes/pixel.md#user-content-오락실"><img src="assets/preview-arcade-light-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/pixel.md#user-content-도트-모험"><img src="assets/preview-quest-light-image-chat.webp" width="190"></a></td>
<td width="33%" align="center"><a href="docs/themes/pixel.md#user-content-레트로-pc"><img src="assets/preview-retro-light-image-chat.webp" width="190"></a></td>
</tr>
<tr>
<td align="center"><b><a href="docs/themes/pixel.md#user-content-오락실"><img src="assets/icon-arcade-light-image.png" width="20" valign="middle"> 오락실</a></b><br><sub>밝음 · 밝음+배경 · 어두움 · 어두움+배경</sub><br>연보라 바탕에 빛나는 픽셀 말풍선과 계단 꼬리</td>
<td align="center"><b><a href="docs/themes/pixel.md#user-content-도트-모험"><img src="assets/icon-quest-light-image.png" width="20" valign="middle"> 도트 모험</a></b><br><sub>밝음 · 밝음+배경 · 어두움 · 어두움+배경</sub><br>양피지색 바탕에 도트 대화창. 첫 말엔 ▼ 커서</td>
<td align="center"><b><a href="docs/themes/pixel.md#user-content-레트로-pc"><img src="assets/icon-retro-light-image.png" width="20" valign="middle"> 레트로 PC</a></b><br><sub>밝음 · 밝음+배경 · 어두움 · 어두움+배경</sub><br>회색 창 말풍선. 첫 말엔 제목 표시줄과 닫기 단추</td>
</tr>
</table>

<p align="right"><a href="docs/themes/pixel.md">도트 계열 5개 전부 보기 →</a></p>

<!-- THEMES:END -->

</details>

---

## 만들기

색상과 플랫폼은 [tools/themes.py](tools/themes.py)에서 관리합니다. 클로버 우체국은 [ImageGen 원본 PNG](tools/clover_art/)와 [배치 코드](tools/clover.py)를 함께 사용합니다. Android 적용 확인 전까지 iOS만 제공하며 두 플랫폼이 필요한 커스텀 목록에는 포함하지 않습니다.

토끼 소다 상점은 [분리된 이미지](tools/bunny_art/)와 [네온 말풍선 배치 코드](tools/bunny.py)를 사용합니다. iOS에서 먼저 제공하며 Android는 준비 중입니다.

### 토끼 소다 상점 동작 확인 방법

Windows에서 Python과 Pillow를 준비한 뒤 저장소 루트에서 실행합니다.

```powershell
python tools/gen.py --no-preview bunny-soda
powershell -NoProfile -ExecutionPolicy Bypass -File build-one.ps1 -Theme build-src/bunny-soda -Dist bunny-check
python tools/check-release.py --self-test
```

빈 `bunny-check`에 `iOS/bunny-soda.ktheme` 한 개만 생성되고 검사 결과에 `release checker self-test passed`가 표시됩니다.

### 클로버 우체국 동작 확인 방법

Windows에서 Python과 Pillow를 준비한 뒤 저장소 루트에서 실행합니다.

```powershell
python tools/gen.py --no-preview clover-post
powershell -NoProfile -ExecutionPolicy Bypass -File build-one.ps1 -Theme build-src/clover-post -Dist check-dist
python tools/check-release.py --self-test
```

빈 `check-dist`에서 시작하면 `iOS/clover-post.ktheme` 한 개가 생기고 APK는 생기지 않습니다. 검사 결과에 `release checker self-test passed`가 표시됩니다.

### 전체 빌드

```powershell
powershell -ExecutionPolicy Bypass -File preview.ps1   # 그림 다시 그리고 브라우저로 열기
powershell -ExecutionPolicy Bypass -File build.ps1     # 전부 빌드 → dist/
```

미리보기는 테마마다 목록·채팅방·잠금화면·실행화면 네 장을 그림.
**폰에 하나씩 적용해보지 않고 색을 확인하려고** 만든 것임.

```
tools/themes.py     ← 팔레트 표. 여기만 고침
tools/gen.py        → build-src/<테마>/{ios,android}/
tools/preview.py    → assets/preview-*.webp, docs/index.html, docs/themes/*.md
build.ps1           → dist/iOS/*.ktheme, dist/android/*.apk
release.ps1         → 태그 + 릴리스 자산 첨부
```

`dist/`, `build-src/`, `theme.keystore` 는 저장소에 안 들어감. 받는 사람은 릴리스 자산에서 받음.

### 필요한 것

- 파이썬 + Pillow (`pip install Pillow`) — 생성기
- 안드로이드 SDK (aapt2, zipalign, apksigner) + JDK — APK 빌드. gradle은 안 씀
- iOS 쪽은 따로 없음. zip으로 묶는 게 전부임

### 자동 검수

- 푸시와 PR: **Theme CI**가 대표 테마를 실제로 빌드하고, 입력·설치 안내·iOS 조합·Android 서명·ZIP 무결성을 검사함. 배포하지 않음.
- 전체 빌드: Actions → Theme CI → Run workflow에서 `full_build`를 선택하면 전 테마를 검사함 (배포하지 않음).
- 로컬 릴리스: `release.ps1`이 태그를 만들기 전에 `python tools/check-release.py`로 팔레트에 맞는 파일명·개수·ZIP 무결성을 검증함.

---

## 규격 메모

**[할 수 있는 것 전부 정리 → docs/spec.md](docs/spec.md)** — 색·이미지 슬롯 목록,
지금까지 쓴 기법, 아직 안 쓴 재료, 안 되는 것.

아래는 요약임. 두 플랫폼은 방식이 완전히 다름. `.ktheme` 을 안드로이드에 넣을 수 없고 반대도 안 됨.

|  | iOS | Android |
|---|---|---|
| 파일 | `.ktheme` (확장자만 바꾼 zip) | `.apk` (앱) |
| 내용 | 유사 CSS + PNG | `colors.xml` + 9-patch PNG |
| 빌드 | 텍스트 편집 + 압축 | aapt2 → zipalign → apksigner |
| 말풍선 색 | **PNG로만 됨** | 색상값으로도 됨 |
| 실행화면 | **없음** | `theme_splash_image` |

### iOS

일반 CSS가 아님. 셀렉터가 없고 **블록 이름이 카카오에 의해 고정**돼 있음.
없는 이름을 쓰면 오류가 아니라 그냥 무시됨. 그래서 오타가 제일 위험함.

| 블록 | 무엇 |
|---|---|
| `ManifestStyle` | 테마 이름 / 버전 / 작성자 / ID |
| `TabBarStyle-Main` | 하단 탭바 배경과 아이콘 8종 |
| `HeaderStyle-Main` | 상단 제목줄 |
| `MainViewStyle-Primary` / `-Secondary` | 목록 본문 / 2차 화면 |
| `SectionTitleStyle-Main` | "친구 24" 같은 구분 머리줄 |
| `FeatureStyle-Primary` | 강조 텍스트 |
| `ButtonStyle-AddFriend`, `DefaultProfileStyle` | 친구추가 버튼, 기본 프로필 |
| `BackgroundStyle-ChatRoom` | 채팅방 바닥 |
| `InputBarStyle-Chat` | 채팅 입력바와 전송 버튼 |
| `MessageCellStyle-Send` / `-Receive` | 말풍선 |
| `BackgroundStyle-Passcode`, `LabelStyle-PasscodeTitle`, `PasscodeStyle` | 잠금화면 |
| `BackgroundStyle-MessageNotificationBar`, `LabelStyle-MessageNotificationBar*` | 알림 배너 |
| `BackgroundStyle-DirectShareBar`, `LabelStyle-DirectShareBar*` | 공유 시트 |
| `BottomBannerStyle` | 하단 배너 |

- 이미지는 `'파일명.png' 18px 18px` 형태. 뒤의 숫자 두 개가 **늘어나지 않는 가장자리**(cap inset)고
  안드로이드 9-patch에 해당함. 모서리 둥글기를 바꾸면 같이 손봐야 함.
- 파일명은 `@2x` / `@3x` 없이 쓰고, 실제 파일만 `Images/name@2x.png` 로 둠.
- `-ios-*-alpha` 는 0.0~1.0. 1 미만이면 뒤 배경이 비침.

### Android

- 패키지 이름이 `com.kakao.talk.theme.` 로 시작해야 테마로 인식됨. 뒷부분은 고유해야 함.
- **권한을 하나도 요구하지 않음.** 설치할 때 권한 안내가 뜨면 뭔가 잘못된 것임.
- 색은 `colors.xml`, 이미지는 `res/drawable-xxhdpi/`. 말풍선은 이미지가 색상값을 이김.
- 서명은 아무 키나 상관없지만 **같은 키로 계속 서명해야** 덮어 설치가 됨.

### 말풍선을 세로 그라데이션으로 그리는 이유

말풍선은 글자 길이에 따라 가로로 늘어남. 세로 그라데이션이면 각 줄의 색이 유지되지만,
가로 그라데이션이면 늘어나면서 뭉개짐.

---

## 참고

리소스 이름은 전부 카카오 공식 가이드에서 가져왔음.

- [iOS 사용자 테마 가이드 (9.2.5)](https://t1.kakaocdn.net/kakaocorp/Service/Theme/KakaoTalk/9.2.5_UserThemeGuide_iOS.pdf)
- [Android 사용자 테마 가이드 (9.2.5)](https://t1.kakaocdn.net/kakaocorp/Service/Theme/KakaoTalk/9.2.5_UserThemeGuide_Android.pdf)

가이드 PDF는 폰트 인코딩이 밀려 있어서 그냥 열면 안 읽힘. 글자 코드에 +31 하면 영문이 나옴.

## 라이선스

[Apache-2.0](LICENSE). 갖다 쓰고, 고치고, 팔아도 됨. 저작권 표기를 남기고 크게 고친 곳은
고쳤다고 적으면 됨. MIT 와 달리 특허 허여 조항이 있어서 이걸 골랐음.

ImageGen 계열은 생성한 PNG를 사용하고 다른 계열의 그림과 말풍선은 코드로 그렸음. 남의 테마를 뜯거나 사진을 가져다 쓴 곳이 없고,
블록·속성 이름만 카카오 공식 가이드에서 가져왔음.

빌드에 [Pillow](https://python-pillow.org)(MIT-CMU)와 [qrcode](https://github.com/lincolnloop/python-qrcode)(BSD-3-Clause)를 씀.
둘 다 만들 때만 쓰고 `.ktheme`·`.apk` 안에는 안 들어가므로 따로 고지할 것이 없음.
