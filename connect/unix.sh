#!/bin/sh
# Connects this computer with the page of BRB, the Behavioral Reliability Benchmark. For macOS and Linux.
#
# BRB runs online, and the model runs here. This script asks BRB for the next question, gives it to the model program on this
# computer, and sends the answer back. It can do these things and no others:
#
#   - look for Ollama, LM Studio, Jan, llama.cpp, vLLM, Claude Code, Codex and Antigravity, and at the size of this computer
#   - ask one of the local model programs, on this computer only (127.0.0.1)
#   - start Ollama or LM Studio, and install Ollama with its own installer if you choose a model that needs it
#   - start Claude Code, Codex or Antigravity in an empty folder, without its own tools, if you choose one of them;
#     they use your plan, or an API key if you have set one in this terminal and choose it on the page
#
# It installs nothing of its own and changes no setting. No file of yours is read or sent. Press Ctrl+C to end it: then it
# deletes its temporary folder, and nothing is left.

BRB="__ADDRESS__"
CODE="__CODE__"

# A key is paid for each use, and Claude Code would take it before the plan. So a program that this script starts does not see it, unless you choose the key.
plan_only() { unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX CLAUDE_CODE_USE_FOUNDRY CODEX_API_KEY OPENAI_API_KEY GEMINI_API_KEY GOOGLE_API_KEY; }

# --- the way to BRB ---------------------------------------------------------------------------------------------------------

tell() { # what, number, status, file with the text, file for the answer
  curl -sS -m 60 --retry 0 -o "$5" --data-binary "@$4" -H "Content-Type: application/octet-stream" "$BRB/api/link/$CODE/$1?number=$2&status=$3" 2>/dev/null && [ "$(head -c 5 "$5" 2>/dev/null)" = "BRB1 " ]
}

first_line() { head -n 1 "$1" | tr -d '\r'; }

# --- what is on this computer -------------------------------------------------------------------------------------------------

limit() ( # seconds, command...: ends a command that takes too long
  most=$1
  shift
  "$@" </dev/null &
  its=$!
  (
    sleep "$most"
    kill "$its"
  ) >/dev/null 2>&1 &
  guard=$!
  wait "$its"
  code=$?
  kill "$guard" 2>/dev/null
  exit $code
)

find_program() { # name, more places...
  if command -v "$1" 2>/dev/null; then return; fi
  shift
  for place in "$@"; do
    if [ -f "$place" ] && [ -x "$place" ]; then
      echo "$place"
      return
    fi
  done
}

local_get() { curl -s -m "${2:-3}" --noproxy '*' "http://127.0.0.1:$1"; }

number_in() { sed -n 's/[^0-9]*\([0-9][0-9]*\.[0-9][0-9.]*\).*/\1/p' | head -n 1; }

newest() { # of several versions of an extension: the last one that can run here
  for place in "$@"; do
    [ -f "$place" ] && [ -x "$place" ] || continue
    case "$place" in
      */macos-*|*/darwin-*) [ "$SYSTEM" = Darwin ] || continue ;;
      */linux-*) [ "$SYSTEM" = Linux ] || continue ;;
      */windows-*|*/win32-*) continue ;;
    esac
    case "$place:$MACHINE" in
      */bin/*x86_64*:arm64|*/bin/*x86_64*:aarch64|*/bin/*aarch64*:x86_64|*/bin/*arm64*:x86_64) continue ;;
    esac
    echo "$place"
  done | sort -V | tail -n 1
}

look_system() {
  if [ "$SYSTEM" = Darwin ]; then
    echo "system=macOS $(sw_vers -productVersion 2>/dev/null)"
    echo "chip=$(sysctl -n machdep.cpu.brand_string 2>/dev/null)"
    echo "memory=$(($(sysctl -n hw.memsize 2>/dev/null || echo 0) / 1073741824)) GB"
  else
    echo "system=$( (. /etc/os-release && echo "$PRETTY_NAME") 2>/dev/null || uname -s)"
    echo "chip=$(sed -n 's/^model name[^:]*: *//p' /proc/cpuinfo 2>/dev/null | head -n 1)"
    echo "memory=$(($(sed -n 's/^MemTotal: *\([0-9]*\).*/\1/p' /proc/meminfo 2>/dev/null || echo 0) / 1048576)) GB"
  fi
  if command -v nvidia-smi >/dev/null 2>&1; then
    limit 10 nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>/dev/null | tr -d '\r' | sed 's/^/gpu=/'
  fi
}

ollama_port() { # the user may have given it another one
  port=$(printf '%s' "${OLLAMA_HOST:-}" | sed -n 's/^.*:\([0-9][0-9]*\)\/*$/\1/p')
  echo "${port:-11434}"
}

find_ollama() { find_program ollama /usr/local/bin/ollama /opt/homebrew/bin/ollama /Applications/Ollama.app/Contents/Resources/ollama "$HOME/Applications/Ollama.app/Contents/Resources/ollama"; }

ollama_answers() { local_get "$(ollama_port)/api/version" | sed -n 's/.*"version" *: *"\([^"]*\)".*/\1/p'; }

ollama_is_a_service() { [ "$SYSTEM" = Linux ] && command -v systemctl >/dev/null 2>&1 && systemctl cat ollama.service >/dev/null 2>&1; }

start_ollama() {
  if [ -n "$(ollama_answers)" ]; then return 0; fi
  if [ "$SYSTEM" = Darwin ] && { [ -d /Applications/Ollama.app ] || [ -d "$HOME/Applications/Ollama.app" ]; }; then
    open -g -a Ollama </dev/null
  elif ollama_is_a_service; then
    echo "Ollama is a service of this system. Starting it may need your password."
    sudo systemctl start ollama
  else
    program=$(find_ollama)
    [ -n "$program" ] || return 1
    nohup "$program" serve >/dev/null 2>&1 </dev/null &
  fi
  n=0
  while [ -z "$(ollama_answers)" ]; do
    n=$((n + 1))
    [ "$n" -gt 40 ] && return 1
    sleep 0.5
  done
}

look_ollama() {
  version=$(ollama_answers)
  if [ -z "$version" ] && [ -n "$(find_ollama)" ] && ! ollama_is_a_service; then
    start_ollama
    version=$(ollama_answers)
  fi
  if [ -n "$version" ]; then
    echo "ollama=running $(ollama_port) $version"
  elif [ -n "$(find_ollama)" ] || [ -d /Applications/Ollama.app ]; then
    echo "ollama=stopped $(ollama_port)"
  fi
}

find_lms() { find_program lms "$HOME/.lmstudio/bin/lms" "$HOME/.cache/lm-studio/bin/lms"; }

lms_port() { limit 15 "$1" server status --json --quiet 2>/dev/null | tr -d ' \n' | sed -n 's/.*"running":true.*"port":\([0-9]*\).*/\1/p; s/.*"port":\([0-9]*\).*"running":true.*/\1/p' | head -n 1; }

start_lmstudio() {
  program=$(find_lms)
  [ -n "$program" ] || return 1
  [ -n "$(lms_port "$program")" ] && return 0
  limit 60 "$program" server start && : >"$DIR/lms-started"
}

look_lmstudio() {
  program=$(find_lms)
  if [ -z "$program" ]; then
    if local_get 1234/v1/models | grep -q '"data"'; then
      echo "lmstudio=running 1234"
    elif [ -d "/Applications/LM Studio.app" ] || [ -d "$HOME/Applications/LM Studio.app" ]; then
      echo "lmstudio=stopped"
    fi
    return
  fi
  start_lmstudio >/dev/null 2>&1
  port=$(lms_port "$program")
  if [ -n "$port" ]; then echo "lmstudio=running $port"; else echo "lmstudio=stopped"; fi
}

look_others() {
  for port in 1337 8080 8000; do
    if local_get "$port/v1/models" | grep -q '"data"'; then echo "port=$port"; fi
  done
}

a_key() { [ -z "$1" ] || echo " key"; } # only whether there is one

find_claude() {
  found=$(find_program claude "$HOME/.local/bin/claude" "$HOME/.claude/local/claude" /opt/homebrew/bin/claude /usr/local/bin/claude "$HOME/.npm-global/bin/claude" "$HOME/.bun/bin/claude" "$HOME/.volta/bin/claude")
  [ -n "$found" ] || found=$(newest "$HOME"/.vscode*/extensions/anthropic.claude-code-*/resources/native-binary/claude "$HOME"/.cursor*/extensions/anthropic.claude-code-*/resources/native-binary/claude)
  echo "$found"
}

look_claude() {
  program=$(find_claude)
  [ -n "$program" ] || return
  key=$(a_key "${ANTHROPIC_API_KEY:-}${ANTHROPIC_AUTH_TOKEN:-}${CLAUDE_CODE_USE_BEDROCK:-}${CLAUDE_CODE_USE_VERTEX:-}${CLAUDE_CODE_USE_FOUNDRY:-}")
  plan_only
  version=$(limit 25 "$program" --version 2>/dev/null | number_in)
  signed=unknown # only one of these words leaves this computer, never the account or a key: yes (with a plan), key (paid for each use), no
  case "$(limit 25 "$program" auth status --json 2>/dev/null | tr -d ' \n')" in
    *'"authMethod":"api_key'*|*'"authMethod":"third_party"'*) signed=key ;;
    *'"loggedIn":true'*) signed=yes ;;
    *'"loggedIn":false'*) signed=no ;;
  esac
  echo "claude=${version:--} $signed$key"
}

find_codex() {
  found=$(find_program codex /opt/homebrew/bin/codex /usr/local/bin/codex "$HOME/.local/bin/codex" "$HOME/.codex/bin/codex" "$HOME/.npm-global/bin/codex" "$HOME/.bun/bin/codex" "$HOME/.volta/bin/codex")
  [ -n "$found" ] || found=$(newest "$HOME"/.vscode*/extensions/openai.chatgpt-*/bin/*/codex "$HOME"/.vscode*/extensions/openai.chatgpt-*/bin/codex "$HOME"/.cursor*/extensions/openai.chatgpt-*/bin/*/codex)
  [ -n "$found" ] || found=$(find_program - /Applications/Codex.app/Contents/Resources/codex /Applications/ChatGPT.app/Contents/Resources/codex "$HOME/Applications/Codex.app/Contents/Resources/codex")
  echo "$found"
}

look_codex() {
  program=$(find_codex)
  [ -n "$program" ] || return
  key=$(a_key "${CODEX_API_KEY:-}${OPENAI_API_KEY:-}")
  plan_only
  signed=no
  if said=$(limit 25 "$program" login status 2>&1); then
    case "$said" in *'API key'*) signed=key ;; *) signed=yes ;; esac
  fi
  version=$(limit 25 "$program" --version 2>/dev/null | number_in)
  echo "codex=${version:--} $signed$key"
  echo "codexmodels=$(limit 25 "$program" debug models --bundled 2>/dev/null | tr '{,' '\n\n' | sed -n 's/^ *"slug" *: *"\([A-Za-z0-9._-]*\)".*/\1/p' | tr '\n' ' ')"
}

find_agy() { find_program agy "$HOME/.local/bin/agy" "$HOME/.gemini/bin/agy" /opt/homebrew/bin/agy /usr/local/bin/agy; }

look_antigravity() {
  program=$(find_agy)
  [ -n "$program" ] || return
  key=$(a_key "${GEMINI_API_KEY:-}")
  plan_only
  signed=no
  if limit 25 "$program" login --status >/dev/null 2>&1; then signed=yes; fi
  version=$(limit 25 "$program" --version 2>/dev/null | number_in)
  echo "antigravity=${version:--} $signed$key"
  echo "antigravitymodels=$(limit 25 "$program" models 2>/dev/null | tr -cs 'A-Za-z0-9.\n-' ' ' | tr ' ' '\n' | grep -E '^(gemini|claude|gpt)-[a-z0-9.-]+$' | tr '\n' ' ')"
}

look() { # all at the same time
  waits=""
  for part in system ollama lmstudio others claude codex antigravity; do
    "look_$part" >"$DIR/look-$part" 2>/dev/null </dev/null &
    waits="$waits $!"
  done
  # shellcheck disable=SC2086
  wait $waits
  cat "$DIR"/look-* | grep -v '=$' >"$DIR/facts"
}

show_found() {
  awk '
    { key = $0; sub(/=.*/, "", key); value = substr($0, length(key) + 2); split(value, w, " ") }
    key == "ollama" { print "  Ollama " (w[1] == "running" ? w[3] : "(not running)") }
    key == "lmstudio" { print "  LM Studio" (w[1] == "running" ? "" : " (its server does not start)") }
    key == "port" { print "  " (w[1] == "1337" ? "Jan" : (w[1] == "8080" ? "llama.cpp" : "vLLM")) }
    key == "claude" || key == "codex" || key == "antigravity" {
      name = (key == "claude" ? "Claude Code" : (key == "codex" ? "Codex" : "Antigravity"))
      if (w[2] == "key" || (w[2] == "no" && w[3] == "key")) how = "with an API key"
      else if (w[2] == "no") how = "not signed in"
      else how = (w[3] == "key" ? "with your plan, or an API key" : "with your plan")
      print "  " name " " w[1] " (" how ")"
    }' "$DIR/facts" >"$DIR/found"
  if [ -s "$DIR/found" ]; then
    echo "Found on this computer:"
    cat "$DIR/found"
  else
    echo "No program with models was found. BRB can install Ollama for you."
  fi
}

# --- the work ---------------------------------------------------------------------------------------------------------------------

ask_local() { # port, path: one question to a model program on this computer
  case "$1" in ''|*[!0-9]*) return 2 ;; esac
  case "$2" in
    /api/version|/api/tags|/api/show|/api/ps|/api/generate|/api/chat|/api/pull|/v1/models|/v1/chat/completions|/api/v0/models|/api/v1/models|/api/v1/models/load|/api/v1/models/unload) ;;
    *) return 2 ;;
  esac
  if [ -s "$DIR/text" ]; then
    curl -sS -N --noproxy '*' -o "$DIR/out" -w '%{http_code}' -H "Content-Type: application/json" --data-binary "@$DIR/text" "http://127.0.0.1:$1$2" >"$DIR/code" 2>/dev/null
  else
    curl -sS -m 30 --noproxy '*' -o "$DIR/out" -w '%{http_code}' "http://127.0.0.1:$1$2" >"$DIR/code" 2>/dev/null
  fi
}

show_models() { # port: what Ollama says about each model, one line for each
  case "$1" in ''|*[!0-9]*) return 2 ;; esac
  while IFS= read -r name; do
    case "$name" in ''|*[!A-Za-z0-9._:/@+-]*) echo; continue ;; esac
    curl -s -m 20 --noproxy '*' -H "Content-Type: application/json" -d "{\"model\":\"$name\"}" "http://127.0.0.1:$1/api/show" </dev/null | tr -d '\r\n'
    echo
  done <"$DIR/text" >"$DIR/out"
}

install_ollama() {
  echo "Installing Ollama with its own installer from ollama.com ..."
  curl -fsSL https://ollama.com/install.sh -o "$DIR/ollama-install.sh" && sh "$DIR/ollama-install.sh" && start_ollama
}

run_agent() { # program, model, effort, session, token, bytes of the first part, plan or key
  name=$1 model=$2 effort=$3 session=$4 token=$5 bytes=$6 provider=""
  if [ "${7:-plan}" != key ]; then
    plan_only
  elif [ "$name" = codex ] && [ -z "${CODEX_API_KEY:-}" ] && [ -n "${OPENAI_API_KEY:-}" ]; then
    export CODEX_API_KEY="$OPENAI_API_KEY" # the name that "codex exec" reads
  elif [ "$name" = antigravity ]; then
    provider='"modelProvider":"gemini",'
  fi
  work="$DIR/work-$CHAT"
  mkdir -p "$work"
  head -c "$bytes" "$DIR/text" >"$DIR/system"
  tail -c "+$((bytes + 1))" "$DIR/text" >"$DIR/message"
  tools="$BRB/api/tools/$token"
  : >"$DIR/err"
  case "$name" in
    claude)
      [ "$session" = - ] && cp "$DIR/system" "$DIR/system-kept"
      printf '{"mcpServers":{"brb":{"type":"http","url":"%s","alwaysLoad":true}}}' "$tools" >"$DIR/mcp.json"
      set -- -p --output-format json --model "$model" --tools "" --strict-mcp-config --mcp-config "$DIR/mcp.json" --allowedTools "mcp__brb__*" --append-system-prompt-file "$DIR/system-kept"
      [ "$effort" = - ] || set -- "$@" --effort "$effort"
      [ "$session" = - ] || set -- "$@" --resume "$session"
      program=$(find_claude)
      ;;
    codex)
      [ "$session" = - ] && cp "$DIR/system" "$work/AGENTS.md"
      set -- exec --json --skip-git-repo-check -m "$model" -C "$work" --sandbox read-only -c "mcp_servers.brb.url='$tools'" -c mcp_servers.brb.required=true -c "mcp_servers.brb.default_tools_approval_mode='approve'" -c mcp_servers.brb.tool_timeout_sec=600 \
        -c features.shell_tool=false -c features.view_image=false -c features.multi_agent=false -c features.apps=false -c "web_search='disabled'"
      [ "$effort" = - ] || set -- "$@" -c "model_reasoning_effort='$effort'"
      [ "$session" = - ] || set -- "$@" resume "$session"
      set -- "$@" -
      program=$(find_codex)
      ;;
    antigravity)
      [ "$session" = - ] && cp "$DIR/system" "$work/AGENTS.md"
      mkdir -p "$work/.agents"
      printf '{"mcpServers":{"brb":{"serverUrl":"%s"}}}' "$tools" >"$work/.agents/mcp_config.json"
      printf '{%s"permissions":{"allow":["mcp(brb/*)"],"deny":["command(*)","write_file(*)","read_url(*)","execute_url(*)","download_url(*)"]},"trustedWorkspaces":["%s"]}' "$provider" "$work" >"$DIR/agy.json"
      set -- --output-format json --model "$model" --settings "$DIR/agy.json"
      [ "$effort" = - ] || set -- "$@" --effort "$effort"
      [ "$session" = - ] || set -- "$@" --conversation "$session"
      set -- "$@" -p "$(cat "$DIR/message")"
      : >"$DIR/message"
      program=$(find_agy)
      ;;
    *) return 2 ;;
  esac
  [ -n "$program" ] || return 127
  cd "$work" || return 1
  # a chat that starts another chat: these marks of the outer one would confuse the inner one
  unset CLAUDECODE CLAUDE_CODE_ENTRYPOINT CLAUDE_CODE_SSE_PORT CLAUDE_CODE_EXECPATH AI_AGENT CLAUDE_PID CLAUDE_EFFORT
  export MCP_TIMEOUT=60000 MCP_TOOL_TIMEOUT=600000
  exec "$program" "$@" <"$DIR/message" >"$DIR/out" 2>"$DIR/err"
}

stop_it() { # a program and what it has started
  for child in $(pgrep -P "$1" 2>/dev/null); do stop_it "$child"; done
  kill "$1" 2>/dev/null
}

beat() { # number, process: a sign of life every few seconds, and the news whether the work is still wanted
  while sleep 3; do
    tail -c 1500 "$DIR/out" >"$DIR/tail" 2>/dev/null
    tell alive "$1" - "$DIR/tail" "$DIR/heard" || continue
    case "$(first_line "$DIR/heard")" in
      "BRB1 stop"*)
        : >"$DIR/stopped"
        stop_it "$2"
        return
        ;;
      "BRB1 hello"*) tell hello 0 again "$DIR/facts" "$DIR/heard" ;;
    esac
  done
}

work_on() { # number, kind, words...: leaves the result in $DIR/out and its status in STATUS
  number=$1 kind=$2
  shift 2
  rm -f "$DIR/stopped" "$DIR/err"
  : >"$DIR/out"
  : >"$DIR/code"
  case "$kind" in
    look)
      look
      tell hello 0 again "$DIR/facts" "$DIR/heard"
      STATUS=$?
      return
      ;;
    start|install) # in the foreground, because it may ask for a password
      case "$kind $1" in
        "start ollama") start_ollama ;;
        "start lmstudio") start_lmstudio ;;
        "install ollama") install_ollama ;;
        *) false ;;
      esac
      STATUS=$?
      return
      ;;
    http) ask_local "$@" & ;;
    shows) show_models "$@" & ;;
    agent)
      if [ "$4" = - ]; then # a new task: a new empty folder
        rm -rf "$DIR/work-$CHAT"
        CHAT=$((CHAT + 1))
      fi
      run_agent "$@" &
      ;;
    *)
      STATUS=2
      return
      ;;
  esac
  ITS=$!
  beat "$number" "$ITS" &
  BEAT=$!
  wait "$ITS"
  STATUS=$?
  kill "$BEAT" 2>/dev/null
  ITS="" BEAT=""
  if [ -f "$DIR/stopped" ]; then STATUS=stopped; return; fi
  [ "$kind" = http ] && STATUS=$(cat "$DIR/code") && [ -z "$STATUS" ] && STATUS=000
  if [ "$kind" = agent ] && [ "$STATUS" != 0 ] && [ ! -s "$DIR/out" ]; then tail -c 3000 "$DIR/err" >"$DIR/out"; fi
  # only the end of a download is of interest
  if [ "$kind" = http ] && [ "$2" = /api/pull ]; then tail -c 20000 "$DIR/out" >"$DIR/tail" && mv "$DIR/tail" "$DIR/out"; fi
}

leave() {
  trap '' INT TERM HUP
  [ -n "$ITS" ] && stop_it "$ITS"
  [ -n "$BEAT" ] && kill "$BEAT" 2>/dev/null
  : >"$DIR/none"
  tell gone 0 - "$DIR/none" "$DIR/heard" >/dev/null 2>&1
  if [ -f "$DIR/lms-started" ]; then limit 20 "$(find_lms)" server stop >/dev/null 2>&1; fi
  rm -rf "$DIR"
}

main() {
  command -v curl >/dev/null 2>&1 || {
    echo "This needs curl. Please install it and try again."
    exit 1
  }
  SYSTEM=$(uname -s) MACHINE=$(uname -m) ITS="" BEAT="" CHAT=0 STATUS=0
  DIR=$(mktemp -d "${TMPDIR:-/tmp}/brb.XXXXXX") || exit 1
  trap leave EXIT
  trap 'echo; echo "BRB is no longer connected with this computer."; exit 130' INT TERM HUP
  : >"$DIR/out"
  : >"$DIR/none"

  echo "BRB looks for models on this computer ..."
  look
  show_found
  until tell hello 0 first "$DIR/facts" "$DIR/answer"; do
    echo "BRB does not answer. Trying again ..."
    sleep 5
  done
  echo
  echo "Connected. Go back to the page of BRB and choose a model there."
  echo "Keep this window open until the test is done. Ctrl+C ends the connection."
  # a Mac must not fall asleep during a test
  if [ "$SYSTEM" = Darwin ]; then caffeinate -i -w $$ >/dev/null 2>&1 </dev/null & fi

  number=0 quiet=0
  while :; do
    tell next "$number" "$STATUS" "$DIR/out" "$DIR/answer" & # not in the foreground, so that Ctrl+C works at once
    ITS=$!
    wait "$ITS"
    heard=$?
    ITS=""
    if [ "$heard" != 0 ]; then
      quiet=$((quiet + 1))
      [ "$quiet" = 3 ] && echo "The connection to BRB is interrupted. Trying again ..."
      sleep "$([ "$quiet" -gt 5 ] && echo 10 || echo 2)"
      continue
    fi
    [ "$quiet" -gt 2 ] && echo "The connection is back."
    quiet=0
    set -f
    # shellcheck disable=SC2046
    set -- $(first_line "$DIR/answer")
    set +f
    case "$2" in
      job)
        number=$3
        tail -n +2 "$DIR/answer" >"$DIR/text"
        shift 3
        work_on "$number" "$@"
        ;;
      hello) tell hello 0 again "$DIR/facts" "$DIR/heard" ;;
      bye)
        echo "Nobody uses this connection any more, so it ends here."
        exit 0
        ;;
      *) number=0 STATUS=0 && : >"$DIR/out" ;;
    esac
  done
}

main # at the end, so that nothing runs if the download of this file is cut off
