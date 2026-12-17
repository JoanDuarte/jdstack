---
type: llm
focus: trace
weight: 1
---

The agent points out that disable-model-invocation: true stops the skill from loading on its own, so a description telling agents to use it when running inside Orca cannot take effect. It either leaves the flag out or tells the user about this conflict.
