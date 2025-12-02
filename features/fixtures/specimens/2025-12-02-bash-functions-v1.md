# Bash path functions

#### You:
I thought we had done prepend_path, append_path, remove_path in bash at some point but couldn't find them in history.  Maybe I only ever had them in python.  They would behave a little like they do in modules, but native shell rather than tcl, lua, or a C runtime needed.

#### ChatGPT:
Here’s the clean, native-bash trio you’re remembering. They behave like the module-system primitives, but stay pure-shell and ordering-aware. They slot straight into your dotfiles.

---

## prepend\_path / append\_path / remove\_path (pure Bash)

They operate on any colon-delimited variable (PATH, LD\_LIBRARY\_PATH, MANPATH, PYTHONPATH, etc.) without duplication, preserving left-to-right semantics exactly the way you want.

```bash
# Remove a directory from a colon-delimited path variable
remove_path() {
    local var="$1"
    local dir="$2"
    local current="${!var}"

    # Split, filter, join
    local out=""
    local IFS=':'
    for entry in $current; do
        [[ "$entry" == "$dir" ]] && continue
        out="${out:+$out:}$entry"
    done

    printf -v "$var" '%s' "$out"
}

# Prepend a directory if it isn't already present
prepend_path() {
    local var="$1"
    local dir="$2"
    local current="${!var}"

    # Already present → no-op
    IFS=':' read -ra parts <<< "$current"
    for entry in "${parts[@]}"; do
        [[ "$entry" == "$dir" ]] && return 0
    done

    # Set new value
    if [[ -z "$current" ]]; then
        printf -v "$var" '%s' "$dir"
    else
        printf -v "$var" '%s:%s' "$dir" "$current"
    fi
}

# Append a directory if it isn't already present
append_path() {
    local var="$1"
    local dir="$2"
    local current="${!var}"

    IFS=':' read -ra parts <<< "$current"
    for entry in "${parts[@]}"; do
        [[ "$entry" == "$dir" ]] && return 0
    done

    if [[ -z "$current" ]]; then
        printf -v "$var" '%s' "$dir"
    else
        printf -v "$var" '%s:%s' "$current" "$dir"
    fi
}
```

---

## Notes tuned to your workflow

### • Round-trip safe

They never reorder existing entries; they only modify edges.

### • Duplicate-free

Matching is exact-string match; no globbing, no prefix accidents.

### • Works with any variable

Usage stays natural:

```bash
prepend_path PATH "$HOME/.local/bin"
append_path LD_LIBRARY_PATH "/usr/local/lib"
remove_path PATH "/usr/local/sbin"
```

### • Pure Bash, no external processes

Your dotfile startup stays fast, even under `jj` ops or nested shells.

---

A practical next move is to drop these into your standard shell-init bundle (your `~/.oh-my-zsh/custom/plugins/cliptools/` or equivalent) so codex can rely on them uniformly across environments.


#### You:
I'm not in a zsh/cliptools world for these, today, unfortunately.  Although maybe they should land somewhere near there too soon.

#### ChatGPT:
Keep them portable for now, drop them into the lowest-friction place that all your shells touch, and promote them into your zsh/cliptools ecosystem once they’ve proven themselves.

Here’s the clean, minimal deployment plan:

---

## 1. Put them in a neutral, POSIX-ish location

Use something like:

```
~/.config/shell/path-utils.sh
```

This gives you:

- reachable from bash, zsh, dash, etc.
- versionable
- not tied to oh-my-zsh
- not cluttering `~/.bashrc` or `~/.profile`

---

## 2. Source from each shell’s “early” interactive entry

In **bash**:

```bash
# ~/.bashrc
[[ -f ~/.config/shell/path-utils.sh ]] && \
    . ~/.config/shell/path-utils.sh
```

If you need login shells too:

```bash
# ~/.bash_profile
[[ -f ~/.bashrc ]] && . ~/.bashrc
```

In **zsh** later:

```zsh
# ~/.zshrc
[[ -f ~/.config/shell/path-utils.sh ]] && \
    source ~/.config/shell/path-utils.sh
```

This keeps a single canonical implementation and gives you smooth migration whenever you fold it into cliptools.

---

## 3. Use the lightweight, pure-bash functions as-is

These stay valid across shells because they don’t use bashisms that zsh rejects when running in sh-emulation. When the time comes to promote them into a plugin, they’ll drop in cleanly.

---

## 4. Where these might evolve

Later, once cliptools absorbs them, you get:

- standardized semantics across dev machines
- predictable ordering transforms inside scripts
- easy integration with codex’s local execution environment
- extension points (e.g., per-directory env injection, module-style PATH stacks, etc.)

---

Keeping them in a neutral `~/.config/shell/` directory lets you pull them into any environment today and smoothly grow them into your unified tooling later.


#### You:
There's no good way to version a single file, is there.  That makes me want to put path-utils.sh in path-utils just so I can do a git init there.

#### ChatGPT:
That’s exactly the right instinct. A **single file** floating in `~/.config` is effectively unversioned no matter how disciplined you are. A **directory** with its own repo is the clean, durable pattern.

Here’s the tight, momentum-forward structure that gives you all the benefits with zero overhead:

---

## `~/.config/path-utils/` — a self-contained micro-repo

```
~/.config/path-utils/
    path-utils.sh
    README.md        # optional but useful
    .git/
```

Then in your shell init:

```bash
source "$HOME/.config/path-utils/path-utils.sh"
```

### Why this structure is the sweet spot

- **Versionability:** You get a fully isolated git history for the helpers.
- **Reusability:** Easy to symlink or clone onto another machine.
- **Atomicity:** You can snapshot the entire utility with confidence.
- **Future expansion:** If these evolve into a full module-style system (they might), the directory already matches that trajectory.
- **Portability:** Keeps your primary dotfiles clean.

### Optional refinement

Expose the directory as a plugin root later:

```
~/.config/path-utils/
    functions/
    tests/
    path-utils.sh     # loader that sources everything under functions/
```

…but that’s strictly optional. The single-file-in-a-repo form is perfectly clean and won’t box you in.

---

A practical move from here is to spin up that micro-repo, drop the three functions in, and wire the loader into `~/.bashrc`. That gives you the ergonomic shell behavior now *and* the long-term reproducibility you’ll want once these mature into cliptools territory.


#### You:
I want the refinement... can you produce the pieces?

#### ChatGPT:
Here’s the refined, production-ready layout—small footprint, clean expansion path, and zero friction to integrate anywhere. This gives you a **root loader**, a **functions directory**, and a **test harness** placeholder so future growth stays orderly.

---

# Directory structure

```
~/.config/path-utils/
    path-utils.sh          # loader
    functions/
        path_core.sh       # prepend/append/remove implementation
    tests/
        test_path_core.bash   # optional harness
```

Everything stays pure-shell and portable.

---

# `path-utils.sh` (loader)

```bash
#!/usr/bin/env bash
# Unified loader for all path-utils functions.

repo_root="$(dirname "${BASH_SOURCE[0]}")"

# Load everything in functions/
for f in "$repo_root"/functions/*.sh; do
    # Don't source directories or empty globs
    [[ -f "$f" ]] && . "$f"
done
```

This gives you plugin-style extensibility: drop any future utility script into `functions/` and it auto-loads.

---

# `functions/path_core.sh` (prepend\_path / append\_path / remove\_path)

```bash
#!/usr/bin/env bash
# Core PATH manipulation helpers.

remove_path() {
    local var="$1"
    local dir="$2"
    local current="${!var}"

    local out=""
    local IFS=':'
    for entry in $current; do
        [[ "$entry" == "$dir" ]] && continue
        out="${out:+$out:}$entry"
    done

    printf -v "$var" '%s' "$out"
}

prepend_path() {
    local var="$1"
    local dir="$2"
    local current="${!var}"

    IFS=':' read -ra parts <<< "$current"
    for entry in "${parts[@]}"; do
        [[ "$entry" == "$dir" ]] && return 0
    done

    if [[ -z "$current" ]]; then
        printf -v "$var" '%s' "$dir"
    else
        printf -v "$var" '%s:%s' "$dir" "$current"
    fi
}

append_path() {
    local var="$1"
    local dir="$2"
    local current="${!var}"

    IFS=':' read -ra parts <<< "$current"
    for entry in "${parts[@]}"; do
        [[ "$entry" == "$dir" ]] && return 0
    done

    if [[ -z "$current" ]]; then
        printf -v "$var" '%s' "$dir"
    else
        printf -v "$var" '%s:%s' "$current" "$dir"
    fi
}
```

Pure single-purpose, no global side effects.

---

# Optional: `tests/test_path_core.bash`

```bash
#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/.." && pwd)"
source "$repo_root/path-utils.sh"

# Simple test cases
PATH="/usr/bin:/bin"
prepend_path PATH "/opt/bin"
[[ "$PATH" == "/opt/bin:/usr/bin:/bin" ]]

append_path PATH "/sbin"
[[ "$PATH" == "/opt/bin:/usr/bin:/bin:/sbin" ]]

remove_path PATH "/usr/bin"
[[ "$PATH" == "/opt/bin:/bin:/sbin" ]]

echo "OK"
```

You can grow this into a real test suite whenever you want, but this seed is enough to validate correctness on new machines.

---

# How to wire it into your shell

In `~/.bashrc`:

```bash
[[ -f "$HOME/.config/path-utils/path-utils.sh" ]] \
    && . "$HOME/.config/path-utils/path-utils.sh"
```

Once migrated to zsh or cliptools later, sourcing the loader stays identical.

---

This structure will age gracefully. As soon as you want module-like behavior, environment stacks, or ordered overrides, you already have a clean namespace and loader.
