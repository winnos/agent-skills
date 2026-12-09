#!/bin/bash

repo_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P) || exit 1
available_skills=()
for skill_dir in "$repo_dir"/skills/*; do
    if [[ -f "$skill_dir/SKILL.md" ]]; then
        available_skills+=("${skill_dir##*/}")
    fi
done

if [[ ${#available_skills[@]} -eq 0 ]]; then
    printf '%s\n' 'No skills found next to install.sh. Run it from the cloned repository.' >&2
    exit 2
fi

usage() {
    printf '%s\n' \
        'Usage: install.sh --agent <claude|codex|grok|devin|all> [--agent <name> ...] [--copy] [skill ...]' \
        '       install.sh --help' \
        '' 'Available skills:'
    printf '  %s\n' "${available_skills[@]}"
}

usage_error() {
    printf '%s\n\n' "$1" >&2
    usage >&2
    exit 2
}

if [[ $# -eq 1 && $1 == --help ]]; then
    usage
    exit 0
fi

agents=()
skills=()
mode='link'
while [[ $# -gt 0 ]]; do
    case "$1" in
        --agent)
            case "${2-}" in
                all) agents+=(claude codex grok devin) ;;
                claude|codex|grok|devin) agents+=("$2") ;;
                *) usage_error '--agent requires claude, codex, grok, devin, or all.' ;;
            esac
            shift 2
            ;;
        --copy)
            mode='copy'
            shift
            ;;
        *)
            if [[ ! $1 =~ ^[a-z0-9-]+$ || ! -f "$repo_dir/skills/$1/SKILL.md" ]]; then
                usage_error "Unknown option or skill: $1"
            fi
            skills+=("$1")
            shift
            ;;
    esac
done

[[ ${#agents[@]} -gt 0 ]] || usage_error 'Choose at least one --agent.'
if [[ ${#skills[@]} -eq 0 ]]; then
    skills=("${available_skills[@]}")
fi

: "${HOME:?HOME is required}"
claude_dir="$HOME/.claude/skills"
codex_dir="$HOME/.agents/skills"
grok_dir="$HOME/.grok/skills"
devin_dir="$HOME/.config/devin/skills"

entry_exists() {
    [[ -e $1 || -L $1 ]]
}

same_link() {
    [[ -L $2 && $(readlink "$2") == "$1" ]]
}

same_copy() {
    [[ -d $2 && ! -L $2 ]] &&
        [[ -z $(find "$2" -type l -print -quit) ]] &&
        diff -rq -x __pycache__ -x .DS_Store "$1" "$2" >/dev/null
}

report_conflict() {
    printf 'Existing entry left untouched: %s\n' "$1" >&2
}

install_skill() {
    local source_dir=$1 target_dir=$2 target=$3
    if entry_exists "$target"; then
        if { [[ $mode == 'link' ]] && same_link "$source_dir" "$target"; } ||
           { [[ $mode == 'copy' ]] && same_copy "$source_dir" "$target"; }; then
            printf 'Already installed: %s\n' "$target"
            return 0
        fi
        report_conflict "$target"
        return 1
    fi

    mkdir -p "$target_dir" || return 1
    if [[ $mode == 'copy' ]]; then
        # Reserve the destination before copying so another install cannot be overwritten.
        mkdir "$target" || return 1
        if ! cp -RP "$source_dir/." "$target/"; then
            printf 'Copy failed. Remove the partial entry at %s before retrying.\n' "$target" >&2
            return 1
        fi
    else
        ln -s "$source_dir" "$target" || return 1
    fi
    printf 'Installed: %s\n' "$target"
}

install_for_devin() {
    local source_dir=$1 skill=$2 shared found=0 conflict=0
    for shared in "$codex_dir/$skill" "$claude_dir/$skill"; do
        entry_exists "$shared" || continue
        found=1
        if same_link "$source_dir" "$shared" || same_copy "$source_dir" "$shared"; then
            printf 'Already available to Devin through %s\n' "$shared"
        else
            report_conflict "$shared"
            printf 'Skipped the Devin install of %s: %s was not installed from this clone.\n' \
                "$skill" "$shared" >&2
            conflict=1
        fi
    done
    if [[ $found -eq 1 ]]; then
        return "$conflict"
    fi
    install_skill "$source_dir" "$devin_dir" "$devin_dir/$skill"
}

status=0
for agent in claude codex grok devin; do
    case " ${agents[*]} " in
        *" $agent "*) ;;
        *) continue ;;
    esac
    case "$agent" in
        claude) target_dir=$claude_dir ;;
        codex) target_dir=$codex_dir ;;
        grok) target_dir=$grok_dir ;;
        devin) target_dir=$devin_dir ;;
    esac

    for skill in "${skills[@]}"; do
        source_dir="$repo_dir/skills/$skill"
        target="$target_dir/$skill"
        if [[ $agent == devin ]]; then
            install_for_devin "$source_dir" "$skill" || status=1
        elif install_skill "$source_dir" "$target_dir" "$target"; then
            if [[ $agent == codex || $agent == claude ]] &&
               { same_link "$source_dir" "$devin_dir/$skill" || same_copy "$source_dir" "$devin_dir/$skill"; }; then
                printf 'Devin may list this skill twice (%s and %s). Remove %s yourself if you want only one.\n' \
                    "$target" "$devin_dir/$skill" "$devin_dir/$skill" >&2
            fi
        else
            status=1
        fi
    done
done
exit "$status"
