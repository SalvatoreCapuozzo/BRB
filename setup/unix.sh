#!/bin/sh
# Prepares Ollama for the page of BRB, the Behavioral Reliability Benchmark. For macOS and Linux.
#
#   1. If Ollama is not on this computer, its own installer from ollama.com is started.
#   2. The address of the page is added to the setting OLLAMA_ORIGINS, so that Ollama answers the page.
#   3. Ollama is started again, because it reads this setting only at the start.
#
# Nothing else is changed. To take it back:
#   macOS:  launchctl unsetenv OLLAMA_ORIGINS, then start Ollama again (a restart of the Mac does the same)
#   Linux:  sudo rm /etc/systemd/system/ollama.service.d/brb.conf && sudo systemctl daemon-reload && sudo systemctl restart ollama

set -eu
PAGE="__PAGE__"

with_page() {  # the old value with the page added, if it is not there yet
  case ",$1," in
    ,,) echo "$PAGE" ;;
    *",$PAGE,"*) echo "$1" ;;
    *) echo "$1,$PAGE" ;;
  esac
}

main() {
  if ! command -v ollama >/dev/null 2>&1 && [ ! -d /Applications/Ollama.app ]; then
    echo "Installing Ollama with its own installer from ollama.com ..."
    curl -fsSL https://ollama.com/install.sh | sh
  fi

  if [ "$(uname -s)" = "Darwin" ]; then
    launchctl setenv OLLAMA_ORIGINS "$(with_page "$(launchctl getenv OLLAMA_ORIGINS || true)")"
    osascript -e 'quit app "Ollama"' >/dev/null 2>&1 || true
    sleep 2
    open -a Ollama
  elif command -v systemctl >/dev/null 2>&1 && systemctl cat ollama.service >/dev/null 2>&1; then
    OLD="$(systemctl show ollama.service -p Environment --value | tr ' ' '\n' | sed -n 's/^OLLAMA_ORIGINS=//p' | tail -n 1)"
    echo "Ollama is a service of this system. Changing its setting needs your password."
    sudo mkdir -p /etc/systemd/system/ollama.service.d
    printf '[Service]\nEnvironment="OLLAMA_ORIGINS=%s"\n' "$(with_page "$OLD")" | sudo tee /etc/systemd/system/ollama.service.d/brb.conf >/dev/null
    sudo systemctl daemon-reload
    sudo systemctl restart ollama
  else
    OLLAMA_ORIGINS="$(with_page "${OLLAMA_ORIGINS:-}")"
    export OLLAMA_ORIGINS
    pkill -x ollama >/dev/null 2>&1 || true
    sleep 1
    nohup ollama serve >/dev/null 2>&1 &
  fi

  n=0
  until curl -fs -o /dev/null -H "Origin: $PAGE" http://127.0.0.1:11434/api/version; do
    n=$((n + 1))
    if [ "$n" -gt 30 ]; then
      echo "Ollama does not answer yet. Please start it, and go back to the page of BRB."
      exit 1
    fi
    sleep 1
  done
  echo "Done. Go back to the page of BRB: it goes on by itself."
}

main  # at the end, so that nothing runs if the download of this file is cut off
