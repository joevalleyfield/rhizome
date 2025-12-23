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
rhizome import conversation --md path/to/transcript.md
rhizome import conversation --json path/to/openai_export.json
```

Notes:

- Use `--log` to target a specific events.jsonl path.
- Use `rhizome help import` or `rhizome import conversation --help` for details.
- For structural bundle output (nodes/edges), use:
  `python -m rhizome.tools.conversation_bundle --mode structural --md path/to/transcript.md --out bundle.json`

## Shell completion

Source the completion script to expose import commands:

```bash
source scripts/completions/rhizome.bash
```
