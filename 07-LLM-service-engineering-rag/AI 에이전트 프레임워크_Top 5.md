# AI 에이전트 프레임워크 종합 비교 (개발 주체 및 국가 포함)

| 순위 | 프레임워크 | 개발 주체 (창시자) | 국가 (본사 기준) | 주력 언어 / 라이선스 | 핵심 포지션 및 추천 대상 |
| --- | --- | --- | --- | --- | --- |
| **Top 1** | **LangGraph** | LangChain Inc.<br>*(Harrison Chase 등)* | 미국<br>*(샌프란시스코)* | Python / JS<br>*(MIT)* | **실무·엔터프라이즈 표준 1위.** 상태 그래프 기반 정밀 제어 및 복구. 대규모 상용 서비스 추천 |
| **Top 2** | **CrewAI** | CrewAI Inc.<br>*(João Moura)* | 미국<br>*(실리콘밸리 / 창시자: 브라질 출신)* | Python<br>*(MIT)* | **대중성·입문 편의성 1위.** 역할(Role) 기반 멀티 에이전트 협업. 빠른 MVP 및 교육용 추천 |
| **Top 3** | **Pydantic AI** | Pydantic<br>*(Samuel Colvin)* | 영국 / 미국<br>*(창시자 영국 기반, 원격 중심 팀)* | Python<br>*(MIT)* | **타입 안정성·실용성 1위.** 구조화된 출력 검증 및 FastAPI 등 Python 백엔드 통합에 최적 |
| **Top 4** | **OpenAI Agents SDK** | OpenAI | 미국<br>*(샌프란시스코)* | Python / JS<br>*(MIT)* | **경량 모델 네이티브 1위.** 최소 코드로 에이전트 핸드오프(Handoff) 및 가드레일 구현 시 추천 |
| **Top 5** | **Mastra** *(또는 Vercel AI SDK)* | Mastra *(Sam Bhagwat)* / Vercel | 미국<br>*(샌프란시스코)* | TypeScript<br>*(Apache 2.0 / MIT)* | **웹 풀스택 1위.** Next.js, React, Node.js 등 JS/TS 환경에서 에이전트 구축 시 추천 |

---

<table>
  <thead>
    <tr>
      <th>순위</th>
      <th>프레임워크</th>
      <th>개발 주체 (창시자)</th>
      <th>국가 (본사 기준)</th>
      <th>주력 언어 / 라이선스</th>
      <th>핵심 포지션 및 추천 대상</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Top 1</strong></td>
      <td><strong>LangGraph</strong></td>
      <td>LangChain Inc.<br><em>(Harrison Chase 등)</em></td>
      <td>미국<br><em>(샌프란시스코)</em></td>
      <td>Python / JS<br><em>(MIT)</em></td>
      <td><strong>실무·엔터프라이즈 표준 1위.</strong> 상태 그래프 기반 정밀 제어 및 복구. 대규모 상용 서비스 추천</td>
    </tr>
    <tr>
      <td><strong>Top 2</strong></td>
      <td><strong>CrewAI</strong></td>
      <td>CrewAI Inc.<br><em>(João Moura)</em></td>
      <td>미국<br><em>(실리콘밸리 / 창시자: 브라질 출신)</em></td>
      <td>Python<br><em>(MIT)</em></td>
      <td><strong>대중성·입문 편의성 1위.</strong> 역할(Role) 기반 멀티 에이전트 협업. 빠른 MVP 및 교육용 추천</td>
    </tr>
    <tr>
      <td><strong>Top 3</strong></td>
      <td><strong>Pydantic AI</strong></td>
      <td>Pydantic<br><em>(Samuel Colvin)</em></td>
      <td>영국 / 미국<br><em>(창시자 영국 기반, 원격 중심 팀)</em></td>
      <td>Python<br><em>(MIT)</em></td>
      <td><strong>타입 안정성·실용성 1위.</strong> 구조화된 출력 검증 및 FastAPI 등 Python 백엔드 통합에 최적</td>
    </tr>
    <tr>
      <td><strong>Top 4</strong></td>
      <td><strong>OpenAI Agents SDK</strong></td>
      <td>OpenAI</td>
      <td>미국<br><em>(샌프란시스코)</em></td>
      <td>Python / JS<br><em>(MIT)</em></td>
      <td><strong>경량 모델 네이티브 1위.</strong> 최소 코드로 에이전트 핸드오프(Handoff) 및 가드레일 구현 시 추천</td>
    </tr>
    <tr>
      <td><strong>Top 5</strong></td>
      <td><strong>Mastra</strong> <em>(또는 Vercel AI SDK)</em></td>
      <td>Mastra <em>(Sam Bhagwat)</em> / Vercel</td>
      <td>미국<br><em>(샌프란시스코)</em></td>
      <td>TypeScript<br><em>(Apache 2.0 / MIT)</em></td>
      <td><strong>웹 풀스택 1위.</strong> Next.js, React, Node.js 등 JS/TS 환경에서 에이전트 구축 시 추천</td>
    </tr>
  </tbody>
</table>

---

### 주요 배경 특징

* **미국(실리콘밸리·샌프란시스코) 중심의 생태계:** Top 5 프레임워크의 법인 및 본사는 모두 미국 샌프란시스코 일대에 거점을 두고 있습니다.
* **유럽·남미 출신 오픈소스 리더들의 활약:** 법인은 미국에 두었더라도, **CrewAI**는 브라질 출신 엔지니어 조앙 모우라(João Moura)가 시작했고, **Pydantic AI**는 영국 케임브리지 출신의 사무엘 콜빈(Samuel Colvin)이 이끄는 원격 중심 팀이 개발을 주도하는 등 글로벌 오픈소스 커뮤니티 성격이 강합니다.
* **모두 오픈소스(MIT/Apache 2.0) 채택:** 5개 프레임워크 모두 코어 엔진을 상업적 이용이 자유로운 오픈소스 라이선스로 공개하고, 기업용 모니터링·배포 플랫폼(LangSmith, CrewAI AMP, Pydantic Logfire 등)으로 수익화하는 모델을 취하고 있습니다.
