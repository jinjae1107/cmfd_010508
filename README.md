# AIAA manuscript

현재 원고, 그림 편집 자료, 수치 데이터 및 컴파일된 PDF를 보관하는 저장소입니다.

- `main.tex`: 원고의 시작 파일. 본문은 `00_*.tex`와 `01_*.tex`~`04_*.tex`에서 수정합니다.
- `main.pdf`: 컴파일된 원고.
- `picture/`, `figure/`: 최종 그림과 그림 편집 자료.
- `data/`, `table/`, `references/`: 수치 데이터, 표 및 참고 자료.

## 다른 컴퓨터에서 받기

```sh
git clone https://github.com/jinjae1107/cmfd_010508.git
cd cmfd_010508
```

이미 연결된 작업 폴더에서는 수정 전에 다음 명령으로 최신 내용을 받습니다.

```sh
git pull --ff-only
```

## 수정 사항 올리기

```sh
git status
git add -A
git commit -m "Update manuscript"
git push
```

현재 작업 폴더는 `main` 브랜치가 `origin/main`을 추적하도록 설정합니다.
양쪽에서 각각 커밋한 경우 `pull --ff-only`는 중단하므로, 변경 이력을 확인한 뒤 병합합니다.

## PDF 컴파일

MiKTeX 또는 TeX Live와 필요한 LaTeX 패키지가 설치된 환경에서 실행합니다.

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

## 업로드 제외 파일

LaTeX 컴파일 중간 파일과 로컬 캐시는 `.gitignore`로 제외합니다.
`main.pdf`와 `data/validation/yplus/`의 Fluent `.out` 보고서는 포함합니다.

아래 Tecplot 작업 파일 3개는 각각 약 3GB여서 일반 Git 업로드에서 제외했습니다.
기존 작업 폴더에는 그대로 남아 있으며, 새로 clone한 폴더에는 포함되지 않습니다.
필요하면 기존 컴퓨터에서 같은 상대 경로로 별도 복사해야 합니다.

| 파일 | 크기 (bytes) |
| --- | ---: |
| `figure/Fig_test/C1_XR09_profile_work.plt` | 3,228,790,272 |
| `figure/Fig_test/C2_XR09_profile_work.plt` | 3,438,165,744 |
| `figure/Fig_test/C3_XR09_profile_work.plt` | 3,309,252,700 |

`파일안내.txt`는 이전 보관본의 설명이므로, 폴더 이름과 PDF 쪽수는 현재 상태와 다를 수 있습니다.
