# Source this file from .zshrc to enable the launcher in Konsole.
if [[ -n ${KONSOLE_VERSION:-} ]] &&
   (( ${+commands[codex-konsole]} && ! ${+aliases[codex]} && ! ${+functions[codex]} )); then
    function codex {
        command codex-konsole "$@"
    }
fi
