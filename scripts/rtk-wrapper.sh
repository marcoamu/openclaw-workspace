#!/bin/bash
# RTK wrapper for OpenClaw exec commands
# Usage: ./rtk-wrapper.sh <command>

export PATH="$HOME/.local/bin:$PATH"

case "$1" in
  ls|list) rtk ls "${@:2}" ;;
  cat|read) rtk read "$2" ;;
  git) rtk git "${@:2}" ;;
  git-status) rtk git status ;;
  git-diff) rtk git diff ;;
  test) rtk test "${@:2}" ;;
  docker) rtk docker "${@:2}" ;;
  *) "$@" ;;
esac
