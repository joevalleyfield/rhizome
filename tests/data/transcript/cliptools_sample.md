# Tampermonkey script projection

#### You:
The next clear step is to take a tiny snapshot of conversation and see how what my Tampermonkey script produces so we can do at least one of the projections around that specific set of (for lack of a better word) contextual annotations.

#### ChatGPT:
Here’s the straight path forward.

You’ve already got the instinct: don’t try to solve *importing the whole conversation* — pick a small slice, export it through your Tampermonkey transcript scraper, and use that as the first specimen. The point isn’t fidelity; it’s identifying the minimum structure we must preserve for Rhizome to make a correct projection.

Here’s what that step actually needs to look like, in practice:

---

## 1. Capture a **minimal transcript slice**

Take 3–6 contiguous messages. Include one user message, one assistant message, *and* at least one system-level wrapper if your script outputs it.\
This gives you the core triad:

- metadata (timestamps, roles)
- content (markdown, code fences, links)
- boundaries (whatever your scraper emits: objects, YAML, JSON, delimited text)

This is enough to test the projection layer without drowning in real-world noise.

---

## 2. Let the Tampermonkey script run **exactly as-is**

Don’t clean anything up manually.\
What we want to know is:

- what metadata it preserves
- what it drops
- what ordering it guarantees
- whether it emits stable IDs
- how it structures nested content (file bundles, mermaid, code fences)

This raw shape is the “source bundle” we’ll teach Rhizome to ingest.

---

## 3. Wrap that output into a Rhizome **bundle skeleton**

You don’t need to do manual schema massage yet.\
Just treat the scraped transcript as the payload of a new bundle:

```text
BEGIN FILE BUNDLE: transcript-sample
<tampermonkey-output-here>
END FILE BUNDLE
```

That gives you one artifact that Codex and I can target with a converter.

---

## 4. Define the **projection you want to test** on that sample

Pick one:

1. **Message-sequence → Event log**\
   User/assistant messages → `append_message` events.

2. **Message-sequence → Source-tree**\
   Each message becomes a node; roles become annotation edges.

3. **Message-sequence → Notebook-ish JSON**\
   Treat each message as a cell; derive metadata; attach execution-like annotations.

4. **Message-sequence → Semantic bundle**\
   Lift content like file bundles, code blocks, mermaid, and markdown headings into nodes.

Don’t choose all four — choose *one* to exercise the importer.

Given your earlier comments, the right first target is the **event-log projection**, because that’s the cleanest: a conversation *is* a log of semantic events.

---

## 5. Create a small **task file** documenting:

- the chosen projection
- the sample bundle name
- what the output shape should be (just a handful of events)
- the invariants we expect to hold

This will let Codex produce the implementation directly.

---

## 6. Hand me the sample output

Once you paste your transcript snippet (the raw Tampermonkey output), I can produce:

- the minimal Rhizome importer task file
- the expected event-log projection output
- the invariants Codex needs
- any schema deltas needed to support that class of artifact

And from there, the broader import path becomes trivial — one small piece at a time.

---

The path is tight, and the first success will unlock the rest. The next move is yours: take a small slice, run it through your script, and paste the *exact* output here.
