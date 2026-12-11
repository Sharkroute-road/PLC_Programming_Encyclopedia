# 이 저장소의 Codex 스킬

리포지토리를 연 Codex 세션에서 `$docs-editor`, `$mermaid-studio`, `$doc-coauthoring`으로 스킬을 지정할 수 있다.

| 스킬 | 용도 | 원본 |
| --- | --- | --- |
| `docs-editor` | 매뉴얼 원고의 기술 설명, 용어, 코드와 예제 결과 검토 | [OpenAI Cookbook](https://github.com/openai/openai-cookbook/tree/b95ea38718e42c0ebe69c52811f0920a94f2913d/.codex/skills/docs-editor) |
| `mermaid-studio` | Mermaid로 흐름도와 상태도 작성, 검증 및 렌더링 | [Tech Leads Club · Felipe Rodrigues](https://github.com/tech-leads-club/agent-skills/tree/790fa0e270b08398d381de1d759c1883d7daf810/packages/skills-catalog/skills/%28tooling%29/mermaid-studio) |
| `doc-coauthoring` | 기획서나 기술 문서의 구조를 잡고 독자 관점에서 검토 | [Anthropic](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/doc-coauthoring) |

원본 스킬 파일과 함께 제공되는 리소스를 위 커밋에서 가져왔다. `docs-editor`의 Cookbook 전용 검사 명령은 해당 파일이나 도구가 있는 저장소에서 적용한다. `mermaid-studio`는 렌더러가 필요한 환경에서 해당 스킬의 초기 설정 스크립트로 의존성을 설치한다. Mermaid Studio 스킬의 표기 라이선스는 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)이다.
