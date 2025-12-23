# Bash completion for rhizome porcelain CLI.

_rhizome_complete() {
  local cur prev
  COMPREPLY=()
  cur="${COMP_WORDS[COMP_CWORD]}"
  prev="${COMP_WORDS[COMP_CWORD-1]}"

  local commands="append-annotation edit rename delete link graph snapshot log ingest init help conversation bundle import flow projection select prompt tui"

  case "$prev" in
    rhizome)
      COMPREPLY=( $(compgen -W "$commands" -- "$cur") )
      return 0
      ;;
    graph)
      COMPREPLY=( $(compgen -W "view" -- "$cur") )
      return 0
      ;;
    snapshot)
      COMPREPLY=( $(compgen -W "save" -- "$cur") )
      return 0
      ;;
    log)
      COMPREPLY=( $(compgen -W "append replay" -- "$cur") )
      return 0
      ;;
    ingest)
      COMPREPLY=( $(compgen -W "prompt response" -- "$cur") )
      return 0
      ;;
    help)
      COMPREPLY=( $(compgen -W "import" -- "$cur") )
      return 0
      ;;
    conversation)
      COMPREPLY=( $(compgen -W "last" -- "$cur") )
      return 0
      ;;
    bundle)
      COMPREPLY=( $(compgen -W "accept provenance sublog export" -- "$cur") )
      return 0
      ;;
    import)
      COMPREPLY=( $(compgen -W "conversation" -- "$cur") )
      return 0
      ;;
    flow)
      COMPREPLY=( $(compgen -W "build" -- "$cur") )
      return 0
      ;;
    projection)
      COMPREPLY=( $(compgen -W "source-tree response-split response-outline" -- "$cur") )
      return 0
      ;;
  esac
}

complete -F _rhizome_complete rhizome
