# Ingest and Import

Rhizome distinguishes between quick capture (ingest) and structured import.

## Ingest prompt/response

Capture raw prompt/response text from stdin:

```bash
rhizome ingest prompt --log .rhizome/events/events.jsonl
rhizome ingest response --log .rhizome/events/events.jsonl
```

## Import conversation transcripts

Import a conversation transcript into append_message events:

```bash
rhizome import conversation path/to/transcript.md
rhizome import conversation path/to/openai_export.json
```

Notes:

- Use `--log` to target a specific events.jsonl path.
- Use `rhizome help import` or `rhizome import conversation --help` for details.

## Import Contract

- There is one conversation import entry point; users should not have to specify
  format or artifact type when the input is unambiguous.
- The import path should infer the format (markdown vs JSON) and schema
  (OpenAI-style exports vs other variants) from the input itself.
- Container artifacts are valid inputs; one file may yield N conversations.
- Errors should describe what was detected and why import stopped, not internal
  invariants.
- For structural bundle output (nodes/edges), use:
  `python -m rhizome.tools.conversation_bundle --mode structural`
  `--md path/to/transcript.md --out bundle.json`

## Refusal Boundary

- Refuse when the input cannot be parsed or is ambiguous about its format.
- Proceed with diagnostics when inference succeeds, even if some content is not
  supported yet.
- Refusals should describe what was inferred and why import stopped.

## Semantic Resources vs Runtime Context

- External artifacts referenced by Definitions are semantic dependencies.
- Runtime state (environment, cache, transient files) is not canonical input.
- Replay failure due to missing resources is distinct from execution failure.

## Shell completion

Source the completion script to expose import commands:

```bash
source scripts/completions/rhizome.bash
```
