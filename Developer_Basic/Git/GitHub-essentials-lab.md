# GitHub 필수 기능 강의교안

> 개발자가 꼭 알아야 할 GitHub 기능 6가지를 **맛집 목록 하나**로 실습합니다.
> 프로그래밍 코드는 없습니다. GitHub 기능은 모두 GitHub CLI(`gh`) 명령어로 다룹니다.

## 목차

- [1. 오늘 배울 것](#1-오늘-배울-것)
- [2. 명령어 먼저 보기](#2-명령어-먼저-보기)
- [3. 준비하기](#3-준비하기)
- [4. 실습 1: 저장소와 README](#4-실습-1-저장소와-readme)
- [5. 실습 2: 비밀 값 지키기](#5-실습-2-비밀-값-지키기)
- [6. 실습 3: 이슈 등록하기](#6-실습-3-이슈-등록하기)
- [7. 실습 4: Pull request 만들기](#7-실습-4-pull-request-만들기)
- [8. 실습 5: 코드 리뷰하고 합치기](#8-실습-5-코드-리뷰하고-합치기)
- [9. 실습 6: 충돌 해결하기](#9-실습-6-충돌-해결하기)
- [10. 짝 활동: 역할 나누기](#10-짝-활동-역할-나누기)
- [11. 문제 해결](#11-문제-해결)
- [12. 확인 문제](#12-확인-문제)

---

## 1. 오늘 배울 것

`food-map`이라는 저장소에 동네 맛집 목록을 만들고, 가게를 추가하고, 가격을 고칩니다.

```mermaid
flowchart LR
    A["Repository<br/>저장소"] --> B["Issue<br/>할 일 등록"]
    B --> C["Branch<br/>따로 작업"]
    C --> D["Pull request<br/>합치기 요청"]
    D --> E["Review<br/>검토"]
    E --> F["Merge<br/>반영"]
    F -.->|"다음 할 일"| B
```

| 필수 기능 | 쉬운 설명 | 실습 |
|---|---|---|
| Repository | 파일과 변경 이력을 보관하는 곳 | 1 |
| README | 저장소의 첫 화면 안내문 | 1 |
| 보안 기본 | 비밀번호와 API 키를 올리지 않기 | 2 |
| Issue | 할 일과 문제를 적는 게시판 | 3 |
| Pull request | 수정한 내용을 합쳐 달라는 요청 | 4, 6 |
| Code review | 합치기 전에 다른 사람이 검토 | 5 |

---

## 2. 명령어 먼저 보기

### 2.1 git과 gh의 차이

```mermaid
flowchart LR
    A["내 컴퓨터의 파일"] -->|"git<br/>commit, push"| B["GitHub 저장소"]
    C["내 터미널"] -->|"gh<br/>이슈, PR, 리뷰"| B
```

- **`git`**: 파일의 변경 이력을 기록하고 GitHub으로 보냅니다.
- **`gh`**: GitHub 웹사이트의 버튼을 대신합니다. 이슈와 Pull request는 바로 GitHub에 반영되어 `push`가 필요 없습니다.

### 2.2 gh 명령어

규칙은 하나입니다. **`gh` + 대상 + 동작**

| 대상 | 명령어 | 하는 일 |
|---|---|---|
| 로그인 | `gh auth login` | GitHub에 로그인 |
| | `gh auth status` | 로그인 상태 확인 |
| 저장소 | `gh repo create 이름` | 저장소 만들기 |
| | `gh repo clone 주인/이름` | 저장소 내려받기 |
| | `gh browse` | 저장소를 브라우저로 열기 |
| 비밀 값 | `gh secret set 이름` | 암호화해서 등록 |
| | `gh secret list` | 등록된 이름 보기 |
| 이슈 | `gh issue create` | 이슈 만들기 |
| | `gh issue list` | 목록 보기 |
| | `gh issue view 번호` | 내용 보기 |
| Pull request | `gh pr create` | 합치기 요청 만들기 |
| | `gh pr diff` | 바뀐 내용 보기 |
| | `gh pr review` | 검토 의견 남기기 |
| | `gh pr merge` | 합치기 |

> [!TIP]
> 외울 필요는 없습니다. `gh pr --help`처럼 뒤에 `--help`를 붙이면 사용법이 나옵니다.

### 2.3 함께 쓰는 git 명령어

| 명령어 | 하는 일 |
|---|---|
| `git status` | 현재 상태 보기 (막히면 이것부터) |
| `git add .` | 바뀐 파일 담기 |
| `git commit -m "설명"` | 기록하기 |
| `git push` | GitHub으로 보내기 |
| `git switch -c 이름` | 브랜치를 만들고 이동 |
| `git switch 이름` | 있는 브랜치로 이동 |

---

## 3. 준비하기

> [!NOTE]
> Windows는 **Git Bash**, Mac은 터미널을 사용합니다. PowerShell에서는 일부 명령어(`cat <<`, `sed`)가 동작하지 않습니다.

설치를 확인합니다. 없다면 [git-scm.com](https://git-scm.com)과 [cli.github.com](https://cli.github.com)에서 설치하고 터미널을 새로 엽니다.

```text
git --version
gh --version
```

로그인합니다. 화면의 8자리 코드를 브라우저에 입력하면 됩니다.

```text
gh auth login --web --git-protocol https
gh auth status
```

Git을 처음 쓴다면 커밋에 남길 이름과 이메일을 등록합니다.

```text
git config --global user.name "내 이름"
git config --global user.email "me@example.com"
```

---

## 4. 실습 1: 저장소와 README

**목표:** 저장소를 만들고 첫 화면을 꾸밉니다.

### 저장소 만들기

```bash
gh repo create food-map --public --add-readme --clone
cd food-map
```

GitHub에 저장소가 생기고, 내 컴퓨터에도 `food-map` 폴더가 만들어집니다.

### README 작성하기

아래 내용을 한 번에 복사해 붙여 넣습니다. `EOF` 사이의 내용이 `README.md`에 저장됩니다.

```bash
cat > README.md <<'EOF'
# 우리 동네 맛집 지도

점심 메뉴를 고를 때 참고하는 맛집 목록입니다.

## 참여 방법

추천할 가게가 있으면 이슈로 알려 주세요.

## 맛집 목록

- 국밥집: 9000원
- 분식집: 5000원
EOF
```

### GitHub으로 보내기

```bash
git add .
git commit -m "맛집 목록 작성"
git push
gh browse
```

- [ ] 브라우저에서 맛집 목록이 보인다

> **핵심:** 좋은 README는 **무엇인지, 어떻게 쓰는지, 어떻게 참여하는지**를 알려줍니다.

---

## 5. 실습 2: 비밀 값 지키기

**목표:** 비밀 값이 GitHub에 올라가지 않도록 막습니다.

지도 서비스를 쓰려고 API 키를 받았다고 가정합니다. 키는 보통 `.env` 파일에 적습니다.

```bash
echo "API_KEY=test-1234" > .env
git status
```

`.env`가 목록에 보입니다. 이대로 `git add .`를 하면 **공개 저장소에 키가 올라갑니다.** `.gitignore`에 적어 제외합니다.

```bash
echo ".env" > .gitignore
git status
```

이제 `.env`는 사라지고 `.gitignore`만 보입니다.

```bash
git add .
git commit -m "비밀 파일 제외"
git push
```

### GitHub에 안전하게 등록하기

GitHub Actions에서 키가 필요하면 파일 대신 Secret으로 등록합니다.

```bash
gh secret set API_KEY --body "test-1234"
gh secret list
```

목록에는 **이름만** 나오고 값은 보이지 않습니다.

- [ ] `git status`에 `.env`가 나오지 않는다
- [ ] `gh secret list`에 `API_KEY`가 있다

> [!WARNING]
> - 실제 키는 `--body` 없이 `gh secret set API_KEY`만 입력하고, 물어볼 때 붙여 넣으세요. `--body`에 적으면 터미널 기록에 남습니다.
> - 이미 올린 키는 파일을 지워도 **이전 커밋에 남아 있습니다.** 바로 폐기하고 새로 발급받아야 합니다.
> - 계정 보호를 위해 GitHub 웹의 **Settings → Password and authentication**에서 2단계 인증을 켜세요.

---

## 6. 실습 3: 이슈 등록하기

**목표:** 할 일을 이슈로 남깁니다.

```bash
gh issue create --title "카페 추가하기" --body "학원 앞 카페를 목록에 넣어 주세요." --assignee "@me"
gh issue list
gh issue view 1
```

| 옵션 | 의미 |
|---|---|
| `--title`, `--body` | 제목과 내용 |
| `--assignee "@me"` | 담당자를 나로 지정 |

- [ ] 1번 이슈가 등록되었다

> **핵심:** 이슈는 "누가, 무엇을, 왜" 하는지 남기는 기록입니다. 말로만 부탁하면 잊히지만 이슈는 남습니다.

---

## 7. 실습 4: Pull request 만들기

**목표:** `main`을 직접 고치지 않고, 브랜치에서 작업해 합치기를 요청합니다.

```mermaid
flowchart LR
    A["main"] -->|"git switch -c"| B["add-cafe<br/>브랜치"]
    B --> C["카페 추가<br/>commit, push"]
    C -->|"gh pr create"| D["합치기 요청"]
```

### 브랜치에서 수정하기

```bash
git switch -c add-cafe
echo "- 카페: 4500원" >> README.md
git diff
```

`+- 카페: 4500원`이 보이면 잘 추가된 것입니다. 화면이 멈춘 것 같으면 `q`를 누르세요. `>>`는 파일의 **맨 끝에 덧붙이라**는 뜻입니다. `>`를 하나만 쓰면 전체를 덮어쓰니 주의하세요.

### 올리고 요청하기

```bash
git commit -am "카페 추가"
git push -u origin add-cafe
gh pr create --title "카페 추가" --body "Closes #1"
```

| 부분 | 의미 |
|---|---|
| `commit -am` | 수정한 파일을 담고 기록까지 한 번에 |
| `push -u origin add-cafe` | 새 브랜치를 GitHub에 올리기 (처음 한 번만) |
| `Closes #1` | 합쳐지면 1번 이슈를 자동으로 닫기 |

- [ ] `gh pr list`에 "카페 추가"가 보인다

---

## 8. 실습 5: 코드 리뷰하고 합치기

**목표:** 바뀐 내용을 검토하고, 의견을 반영한 뒤 합칩니다.

### 검토하기

```bash
gh pr diff
gh pr review --comment --body "영업시간도 적어 주세요."
```

> [!NOTE]
> 자기 Pull request는 **스스로 승인할 수 없어서** 의견(`--comment`)만 남깁니다. 승인은 [짝 활동](#10-짝-활동-역할-나누기)에서 해 봅니다.

### 의견 반영하기

```bash
sed -i 's/4500원/4500원 (10시~22시)/' README.md
git commit -am "카페 영업시간 추가"
git push
```

`sed`는 파일에서 글자를 찾아 바꿉니다. 편집기로 `README.md`를 열어 직접 고쳐도 됩니다. 같은 브랜치에 push하면 **Pull request에도 자동으로 반영**됩니다.

> [!TIP]
> Mac에서는 `sed -i` 대신 `sed -i ''`를 입력합니다.

### 합치기

```bash
gh pr merge --squash --delete-branch
gh issue list --state all
cat README.md
```

| 옵션 | 의미 |
|---|---|
| `--squash` | 여러 커밋을 하나로 묶어 합치기 |
| `--delete-branch` | 다 쓴 브랜치 삭제 |

- [ ] `README.md`에 카페와 영업시간이 있다
- [ ] 1번 이슈가 자동으로 닫혔다

---

## 9. 실습 6: 충돌 해결하기

**목표:** 충돌을 일부러 만들고 해결합니다.

충돌은 **두 사람이 같은 줄을 다르게 고쳤을 때** 생깁니다. 오류가 아니라 "어느 쪽이 맞는지 정해 주세요"라는 질문입니다.

```mermaid
flowchart TD
    M["main<br/>국밥집: 9000원"] --> A["price-a<br/>10000원으로 수정"]
    M --> B["price-b<br/>9500원으로 수정"]
    A -->|"먼저 합침"| N["main<br/>국밥집: 10000원"]
    B -->|"합치려 하면"| X{"충돌<br/>10000원? 9500원?"}
    N --> X
```

### 같은 줄을 다르게 고치기

첫 번째 사람이 10000원으로 고칩니다.

```bash
git switch -c price-a
sed -i 's/9000원/10000원/' README.md
git commit -am "국밥집 가격을 10000원으로 수정"
git push -u origin price-a
gh pr create --title "국밥집 10000원" --body "가격 인상"
```

두 번째 사람은 `main`에서 새로 시작해 9500원으로 고칩니다.

```bash
git switch main
git switch -c price-b
sed -i 's/9000원/9500원/' README.md
git commit -am "국밥집 가격을 9500원으로 수정"
git push -u origin price-b
gh pr create --title "국밥집 9500원" --body "가격 인상"
```

### 하나를 먼저 합치기

```bash
gh pr merge price-a --squash --delete-branch
gh pr view price-b --json mergeable
```

`CONFLICTING`이 나오면 충돌입니다. `UNKNOWN`이면 GitHub이 아직 확인하는 중이니 몇 초 뒤 다시 입력하세요.

### 충돌 확인하기

최신 `main`을 가져와 내 브랜치(`price-b`)에 합칩니다.

```bash
git fetch origin
git merge origin/main
cat README.md
```

`CONFLICT`라는 메시지가 나오고, 파일에 다음과 같은 표시가 생깁니다.

```text
<<<<<<< HEAD
- 국밥집: 9500원
=======
- 국밥집: 10000원
>>>>>>> origin/main
```

| 표시 | 의미 |
|---|---|
| `<<<<<<< HEAD` 아래 | 내 브랜치의 내용 |
| `=======` | 경계선 |
| `>>>>>>> origin/main` 위 | `main`의 내용 |

### 해결하기

가게에 확인해 보니 **9500원**이 맞았다고 하겠습니다. 편집기로 `README.md`를 열어 표시 세 줄과 틀린 가격 줄을 지우고, 맞는 한 줄만 남깁니다.

```text
- 국밥집: 9500원
```

편집기 대신 명령어로 지우려면 다음과 같이 입력합니다.

```bash
sed -i -e '/^<<<<<<< /d' -e '/^=======$/d' -e '/^>>>>>>> /d' -e '/10000원/d' README.md
cat README.md
```

기록하고 합칩니다.

```bash
git commit -am "충돌 해결: 9500원으로 결정"
git push
gh pr merge price-b --squash --delete-branch
```

- [ ] `main`의 `README.md`에 `국밥집: 9500원`이 있다
- [ ] `<<<<<<<` 같은 표시가 남아 있지 않다

> **핵심:** 충돌 해결은 **사람이 맞는 내용을 고르는 일**입니다. 최신 `main`을 자주 가져오면 충돌이 줄어듭니다.

---

## 10. 짝 활동: 역할 나누기

두 사람이 **저장소 주인**과 **참여자**가 되어 실습 3~5를 다시 해 봅니다. 이번에는 진짜 승인을 경험합니다.

```mermaid
sequenceDiagram
    participant A as 주인
    participant G as GitHub
    participant B as 참여자
    A->>G: 참여자 초대
    B->>G: 초대 수락, 저장소 clone
    A->>G: 이슈 등록
    B->>G: 브랜치 push, PR 만들기
    A->>G: 수정 요청
    B->>G: 고쳐서 push
    A->>G: 승인하고 합치기
```

### 1단계. 주인: 초대하고 이슈 등록하기

`food-map` 폴더에서 실행합니다. `짝아이디`는 상대의 GitHub 아이디로 바꿉니다.

```text
gh api --method PUT repos/{owner}/{repo}/collaborators/짝아이디
gh issue create --title "좋아하는 가게 추가하기" --body "한 곳을 추천해 주세요."
```

`{owner}`와 `{repo}`는 그대로 입력합니다. `gh`가 현재 저장소로 바꿔 줍니다.

### 2단계. 참여자: 작업하고 요청하기

이메일로 온 초대를 수락합니다. 본인의 `food-map` 폴더와 겹치지 않도록 다른 이름으로 내려받습니다.

```text
cd ..
gh repo clone 주인아이디/food-map food-map-pair
cd food-map-pair
git switch -c add-shop
echo "- 돈가스집: 11000원" >> README.md
git commit -am "돈가스집 추가"
git push -u origin add-shop
gh pr create --title "돈가스집 추가" --body "Closes #이슈번호"
```

### 3단계. 주인: 검토하고 수정 요청하기

```text
gh pr list
gh pr diff PR번호
gh pr review PR번호 --request-changes --body "영업시간도 적어 주세요."
```

### 4단계. 참여자: 고쳐서 다시 올리기

```text
sed -i 's/11000원/11000원 (11시~20시)/' README.md
git commit -am "영업시간 추가"
git push
```

### 5단계. 주인: 승인하고 합치기

```text
gh pr review PR번호 --approve --body "확인했습니다. 감사합니다!"
gh pr merge PR번호 --squash --delete-branch
```

- [ ] 상대의 Pull request를 승인하고 합쳤다
- [ ] 역할을 바꿔서 한 번 더 해 보았다

---

## 11. 문제 해결

| 증상 | 원인 | 해결 |
|---|---|---|
| `gh: command not found` | 설치 후 터미널을 다시 열지 않음 | 터미널을 새로 열기 |
| Git Bash에서 방향키로 선택이 안 됨 | 터미널 호환 문제 | 앞에 `winpty`를 붙여 `winpty gh auth login` |
| push할 때 비밀번호를 물음 | Git에 로그인 정보가 연결되지 않음 | `gh auth setup-git` |
| `Please tell me who you are` | 커밋 작성자 미등록 | [3장](#3-준비하기)의 `git config` 실행 |
| `not a git repository` | 저장소 폴더 밖에 있음 | `cd food-map` |
| `No commits between main and ...` | 커밋하지 않았거나 `main`에서 작업함 | `git status`와 `git branch`로 확인 |
| 이슈나 PR 번호가 문서와 다름 | 연습하며 여러 개를 만듦 | `gh issue list`, `gh pr list`로 번호 확인 |
| 충돌 해결을 처음부터 다시 하고 싶음 | | `git merge --abort` 후 다시 `git merge origin/main` |

---

## 12. 확인 문제

1. 폴더에 파일을 만들었는데 GitHub에 보이지 않습니다. 무엇을 해야 할까요?
2. 이슈는 만들자마자 GitHub에 보입니다. 왜 `push`가 필요 없을까요?
3. API 키가 든 파일을 실수로 올렸습니다. 파일을 삭제하고 커밋하면 안전할까요?
4. 충돌은 언제 생기나요?

<details>
<summary>정답 보기</summary>

1. `git add .` → `git commit -m "설명"` → `git push`를 실행합니다.
2. `gh`가 내 컴퓨터가 아니라 GitHub에 직접 요청하기 때문입니다.
3. 안전하지 않습니다. 이전 커밋에 남아 있으므로 키를 폐기하고 새로 발급받아야 합니다.
4. 두 브랜치가 같은 줄을 서로 다르게 고친 뒤 합칠 때 생깁니다.

</details>

---

### 실습을 마친 뒤

공용 컴퓨터라면 반드시 로그아웃하세요.

```text
gh auth logout
```
