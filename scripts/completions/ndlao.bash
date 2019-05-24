_ndlao() {
  COMPREPLY=()
  local word="${COMP_WORDS[COMP_CWORD]}"

  if [ "$COMP_CWORD" -eq 1 ]; then
    COMPREPLY=( $(compgen -W "$(ndlao commands)" -- "$word") )
  else
    local command="${COMP_WORDS[@]:1:${#COMP_WORDS[@]}-2}"
    local completions="$(ndlao completions $command)"
    COMPREPLY=( $(compgen -W "$completions" -- "$word") )
  fi
}

complete -F _ndlao ndlao
