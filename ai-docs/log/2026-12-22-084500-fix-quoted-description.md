## [2026-12-22] fix | The description is valid YAML (0.2.4)

`skillevaluator harness-check` (NVIDIA) reported that Copilot CLI, OpenCode, OpenClaw and pi drop the skill, because the description held an unquoted colon and space. It is quoted now and a test holds it. After the change all seven agents load the skill.
