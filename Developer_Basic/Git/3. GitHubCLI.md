# GitHub CLI

**GitHub CLI(`gh`)는 GitHub 웹사이트에서 하던 일을 명령어로 하는 공식 도구**입니다.

## 규칙은 하나

```text
gh  +  대상  +  동작
gh    issue    create     → 이슈를 만든다
gh    pr       list       → Pull request 목록을 본다
```

## 자주 쓰는 명령어

| 대상 | 명령어 | 하는 일 |
|---|---|---|
| **로그인** | `gh auth login` | 로그인 |
| | `gh auth status` | 로그인 상태 확인 |
| **저장소** | `gh repo create 이름 --public --clone` | 만들고 내려받기 |
| | `gh repo clone 주인/이름` | 기존 저장소 내려받기 |
| | `gh browse` | 브라우저로 열기 |
| **이슈** | `gh issue create` | 만들기 |
| | `gh issue list` | 목록 보기 |
| | `gh issue close 번호` | 닫기 |
| **Pull request** | `gh pr create` | 합치기 요청 |
| | `gh pr diff` | 바뀐 내용 보기 |
| | `gh pr review --approve` | 승인 |
| | `gh pr merge` | 합치기 |
| **Actions** | `gh workflow run 파일명` | 워크플로 실행 |
| | `gh run list` | 실행 기록 보기 |
| | `gh run view 실행ID --log` | 로그 보기 |
| **비밀 값** | `gh secret set 이름` | 등록 |
<img width="45%"  alt="image" src="https://github.com/user-attachments/assets/f4a08a3e-8443-46bb-956b-f6e89b7cfe76" />  
<img width="45%"  alt="image" src="https://github.com/user-attachments/assets/7ac3ce5b-63ab-4712-bfef-5a9aa022923e" />


## git과의 차이

| | `git` | `gh` |
|---|---|---|
| 다루는 것 | 파일의 변경 이력 | GitHub의 기능 |
| 예시 | commit, push, 브랜치 | 이슈, Pull request, Actions |
| GitHub 반영 | `push`해야 반영 | 바로 반영 |

## 함께 쓰는 흐름

```bash
gh issue create --title "카페 추가"      # 할 일 등록
git switch -c add-cafe                  # 브랜치에서 파일 수정
git commit -am "카페 추가"
git push -u origin add-cafe
gh pr create --fill                     # 커밋 내용으로 PR 만들기
gh pr merge --squash --delete-branch    # 합치기
```

<img width="45%"  alt="image" src="https://github.com/user-attachments/assets/31e758f9-8107-41e9-af3f-da160c3bbefc" />  

<img width="45%"  alt="image" src="https://github.com/user-attachments/assets/fdbd0c1f-584d-4b31-84f3-5d523639104f" />


## 알아두면 편한 것

- **옵션을 외우지 않아도 됩니다.** `gh issue create`만 입력하면 제목과 내용을 차례로 물어봅니다.
- **`--help`**를 붙이면 사용법이 나옵니다. 예: `gh pr --help`
- **`--web`**을 붙이면 브라우저에서 열립니다. 예: `gh pr view --web`

처음에는 `gh repo create`, `gh issue create`, `gh pr create`, `gh pr merge` **네 개만** 익혀도 기본 협업 흐름을 모두 진행할 수 있습니다.
