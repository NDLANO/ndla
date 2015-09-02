if [[ ! -o interactive ]]; then
    return
fi

compctl -K _ndla ndla

_ndla() {
  local word words completions
  read -cA words
  word="${words[2]}"

  if [ "${#words}" -eq 2 ]; then
    completions="$(ndla commands)"
  else
    completions="$(ndla completions "${word}")"
  fi

  reply=("${(ps:\n:)completions}")
}
