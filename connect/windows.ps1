# Connects this computer with the page of BRB, the Behavioral Reliability Benchmark. For Windows.
#
# BRB runs online, and the model runs here. This script asks BRB for the next question, gives it to the model program on this
# computer, and sends the answer back. It can do these things and no others:
#
#   - look for Ollama, LM Studio, Jan, llama.cpp, vLLM, Claude Code, Codex and Antigravity, and at the size of this computer
#   - ask one of the local model programs, on this computer only (127.0.0.1)
#   - start Ollama or LM Studio, and install Ollama with its own installer if you choose a model that needs it
#   - start Claude Code, Codex or Antigravity in an empty folder, without its own tools, if you choose one of them;
#     they use your plan, or an API key if you have set one in this window and choose it on the page
#
# It installs nothing of its own and changes no setting. No file of yours is read or sent. Close the window or press Ctrl+C to
# end it: then it deletes its temporary folder, and nothing is left.

& {
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$Brb = '__ADDRESS__'
$Code = '__CODE__'
$Paths = '/api/version', '/api/tags', '/api/show', '/api/ps', '/api/generate', '/api/chat', '/api/pull', '/v1/models', '/v1/chat/completions', '/api/v0/models', '/api/v1/models', '/api/v1/models/load', '/api/v1/models/unload'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
[Net.ServicePointManager]::Expect100Continue = $false
Add-Type -AssemblyName System.Net.Http
$Utf8 = New-Object System.Text.UTF8Encoding $false
$Web = New-Object System.Net.Http.HttpClient
$Web.Timeout = [TimeSpan]::FromSeconds(60)
$handler = New-Object System.Net.Http.HttpClientHandler
$handler.UseProxy = $false
$Local = New-Object System.Net.Http.HttpClient $handler
$Local.Timeout = [Threading.Timeout]::InfiniteTimeSpan
$Dir = Join-Path ([IO.Path]::GetTempPath()) ('brb-' + [Guid]::NewGuid().ToString('N').Substring(0, 8))
$Me = @{ Facts = ''; Chat = 0; LmsStarted = $false; System = '' }
$Typed = $null
try { $Typed = [Console]::InputEncoding; [Console]::InputEncoding = $Utf8 } catch { } # otherwise Windows may put an invisible mark before a message

# --- the way to BRB ---------------------------------------------------------------------------------------------------------

function Send-Brb([string]$what, $number, [string]$status, [byte[]]$data) { # a running task with the answer
  $content = New-Object System.Net.Http.ByteArrayContent (, $data)
  $content.Headers.ContentType = New-Object System.Net.Http.Headers.MediaTypeHeaderValue 'application/octet-stream'
  , $Web.PostAsync("$Brb/api/link/$Code/${what}?number=$number&status=$status", $content)
}

function Read-Brb($task) { # the answer, or nothing if BRB cannot be reached
  try {
    $text = $task.GetAwaiter().GetResult().Content.ReadAsStringAsync().GetAwaiter().GetResult()
    if ($text.StartsWith('BRB1 ')) { return $text }
  } catch { }
  return ''
}

function Tell-Brb([string]$what, $number = 0, [string]$status = '-', [byte[]]$data = @()) { Read-Brb (Send-Brb $what $number $status $data) }

# --- what is on this computer -------------------------------------------------------------------------------------------------

function Find-Program([string]$name, [string[]]$places) {
  $found = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Where-Object { $_.Source -match '\.(exe|cmd|bat)$' } | Select-Object -First 1
  if ($found) { return $found.Source }
  $places | Where-Object { $_ -and (Test-Path -LiteralPath $_ -PathType Leaf) } | Select-Object -First 1
}

function Find-Extension([string]$pattern) { # the newest version of an extension of VS Code and its relatives
  $editors = '.vscode', '.vscode-server', '.vscode-insiders', '.cursor', '.windsurf' | ForEach-Object { Join-Path $HOME "$_\extensions" }
  Get-ChildItem -Path ($editors | ForEach-Object { Join-Path $_ $pattern }) -File -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch '\\(linux|macos|darwin)-' -and $_.FullName -notmatch '\\bin\\[^\\]*(arm64|aarch64)' } |
    Sort-Object { $v = [regex]::Match($_.FullName, '-(\d+)\.(\d+)\.(\d+)'); if ($v.Success) { [version]($v.Value.Substring(1)) } else { [version]'0.0' } } | Select-Object -Last 1 -ExpandProperty FullName
}

function Find-Ollama { Find-Program 'ollama' @("$env:LOCALAPPDATA\Programs\Ollama\ollama.exe") }
function Find-Lms { Find-Program 'lms' @("$HOME\.lmstudio\bin\lms.exe", "$HOME\.cache\lm-studio\bin\lms.exe") }
function Find-Claude { $p = Find-Program 'claude' @("$HOME\.local\bin\claude.exe"); if ($p) { $p } else { Find-Extension 'anthropic.claude-code-*\resources\native-binary\claude.exe' } }
function Find-Codex { $p = Find-Program 'codex' @("$HOME\.local\bin\codex.exe"); if ($p) { $p } else { $p = Find-Extension 'openai.chatgpt-*\bin\*\codex.exe'; if ($p) { $p } else { Find-Extension 'openai.chatgpt-*\bin\codex.exe' } } }
function Find-Agy { Find-Program 'agy' @("$HOME\.local\bin\agy.exe", "$env:LOCALAPPDATA\agy\bin\agy.exe", "$HOME\.gemini\bin\agy.exe") }

function Quote-Word([string]$word) { # as the programs of Windows read their command line
  if ($word -ne '' -and $word -notmatch '[\s"]') { return $word }
  '"' + ([regex]::Replace([regex]::Replace($word, '(\\*)"', '$1$1\"'), '(\\+)$', '$1$1')) + '"'
}

function Start-Hidden([string]$program, [string[]]$words, [string]$folder, [string]$pay = 'plan') {
  $line = ($words | ForEach-Object { Quote-Word $_ }) -join ' '
  $start = New-Object System.Diagnostics.ProcessStartInfo
  if ($program -match '\.(cmd|bat)$') { $start.FileName = "$env:SystemRoot\System32\cmd.exe"; $start.Arguments = "/d /s /c `"`"$program`" $line`"" } else { $start.FileName = $program; $start.Arguments = $line }
  $start.UseShellExecute = $false
  $start.CreateNoWindow = $true
  $start.RedirectStandardInput = $true
  $start.RedirectStandardOutput = $true
  $start.RedirectStandardError = $true
  $start.StandardOutputEncoding = $Utf8
  $start.StandardErrorEncoding = $Utf8
  if ($folder) { $start.WorkingDirectory = $folder }
  # a chat that starts another chat: these marks of the outer one would confuse the inner one
  foreach ($name in 'CLAUDECODE', 'CLAUDE_CODE_ENTRYPOINT', 'CLAUDE_CODE_SSE_PORT', 'CLAUDE_CODE_EXECPATH', 'AI_AGENT', 'CLAUDE_PID', 'CLAUDE_EFFORT') { $start.EnvironmentVariables.Remove($name) }
  # a key is paid for each use, and Claude Code would take it before the plan: without your choice on the page, the program does not see it
  if ($pay -eq 'key') {
    if (-not $env:CODEX_API_KEY -and $env:OPENAI_API_KEY) { $start.EnvironmentVariables['CODEX_API_KEY'] = $env:OPENAI_API_KEY } # the name that "codex exec" reads
  } else { foreach ($name in 'ANTHROPIC_API_KEY', 'ANTHROPIC_AUTH_TOKEN', 'CLAUDE_CODE_USE_BEDROCK', 'CLAUDE_CODE_USE_VERTEX', 'CLAUDE_CODE_USE_FOUNDRY', 'CODEX_API_KEY', 'OPENAI_API_KEY', 'GEMINI_API_KEY', 'GOOGLE_API_KEY') { $start.EnvironmentVariables.Remove($name) } }
  $start.EnvironmentVariables['MCP_TIMEOUT'] = '60000'
  $start.EnvironmentVariables['MCP_TOOL_TIMEOUT'] = '600000'
  [System.Diagnostics.Process]::Start($start)
}

function Stop-Tree($process) { if (-not $process.HasExited) { & "$env:SystemRoot\System32\taskkill.exe" /PID $process.Id /T /F 2>&1 | Out-Null } }

function Ask-Program([string]$program, [string[]]$words, [int]$seconds = 25) { # @{ code; text } of a short, harmless call
  if (-not $program) { return $null }
  try {
    $p = Start-Hidden $program $words $HOME
    $p.StandardInput.Close()
    $out = $p.StandardOutput.ReadToEndAsync()
    $err = $p.StandardError.ReadToEndAsync()
    if (-not $p.WaitForExit($seconds * 1000)) { Stop-Tree $p; return $null }
    $text = if ($out.Wait(3000)) { $out.Result } else { '' }
    return @{ code = $p.ExitCode; text = $(if ($text.Trim()) { $text } elseif ($err.Wait(3000)) { $err.Result } else { '' }) } # Codex tells its state on the error channel
  } catch { return $null }
}

function Get-Local([string]$rest, [int]$seconds = 3) { # the text that a program on this computer answers, or nothing
  $ask = $Local.GetAsync("http://127.0.0.1:$rest")
  try { if ($ask.Wait($seconds * 1000) -and $ask.Result.IsSuccessStatusCode) { return $ask.Result.Content.ReadAsStringAsync().Result } } catch { }
  return ''
}

function Get-OllamaPort { if ("$env:OLLAMA_HOST" -match ':(\d+)/*$') { $Matches[1] } else { '11434' } }
function Get-OllamaVersion { if ((Get-Local "$(Get-OllamaPort)/api/version") -match '"version"\s*:\s*"([^"]+)"') { $Matches[1] } }

function Start-Ollama {
  if (Get-OllamaVersion) { return 0 }
  $program = Find-Ollama
  if (-not $program) { return 1 }
  $app = Join-Path (Split-Path $program) 'ollama app.exe'
  if (Test-Path -LiteralPath $app) { Start-Process -FilePath $app -ArgumentList 'hidden' } else { Start-Process -FilePath $program -ArgumentList 'serve' -WindowStyle Hidden }
  foreach ($n in 1..40) { if (Get-OllamaVersion) { return 0 }; Start-Sleep -Milliseconds 500 }
  return 1
}

function Get-LmsPort([string]$program) {
  $said = (Ask-Program $program @('server', 'status', '--json', '--quiet') 15).text
  if ($said -match '"running"\s*:\s*true' -and $said -match '"port"\s*:\s*(\d+)') { $Matches[1] }
}

function Start-LmStudio {
  $program = Find-Lms
  if (-not $program) { return 1 }
  if (Get-LmsPort $program) { return 0 }
  $done = Ask-Program $program @('server', 'start') 60
  if ($done -and $done.code -eq 0) { $Me.LmsStarted = $true; return 0 }
  return 1
}

function Look-Around { # lines like "ollama=running 11434 0.40.1"
  $facts = New-Object System.Collections.Generic.List[string]
  $os = Get-CimInstance Win32_OperatingSystem
  $facts.Add("system=$($os.Caption -replace '^Microsoft ', '') $($os.Version)")
  $facts.Add("chip=$((Get-CimInstance Win32_Processor | Select-Object -First 1).Name.Trim())")
  $facts.Add("memory=$([math]::Round($os.TotalVisibleMemorySize / 1MB)) GB")
  $cards = Ask-Program (Find-Program 'nvidia-smi' @("$env:SystemRoot\System32\nvidia-smi.exe")) @('--query-gpu=name,memory.total', '--format=csv,noheader') 10
  if ($cards -and $cards.code -eq 0) { $cards.text -split '\r?\n' | Where-Object { $_.Trim() } | ForEach-Object { $facts.Add("gpu=$($_.Trim())") } }

  $version = Get-OllamaVersion
  if (-not $version -and (Find-Ollama)) { $null = Start-Ollama; $version = Get-OllamaVersion }
  if ($version) { $facts.Add("ollama=running $(Get-OllamaPort) $version") } elseif (Find-Ollama) { $facts.Add("ollama=stopped $(Get-OllamaPort)") }

  $lms = Find-Lms
  if ($lms) {
    $null = Start-LmStudio
    $port = Get-LmsPort $lms
    if ($port) { $facts.Add("lmstudio=running $port") } else { $facts.Add('lmstudio=stopped') }
  } elseif ((Get-Local '1234/v1/models') -match '"data"') { $facts.Add('lmstudio=running 1234') } elseif (Test-Path -LiteralPath "$env:LOCALAPPDATA\Programs\LM Studio\LM Studio.exe") { $facts.Add('lmstudio=stopped') }
  foreach ($port in 1337, 8080, 8000) { if ((Get-Local "$port/v1/models") -match '"data"') { $facts.Add("port=$port") } }

  $number = { param($said) if ("$($said.text)" -match '\d+\.\d+[\d.]*') { $Matches[0] } else { '-' } }
  $key = { param($found) if ($found) { ' key' } } # only whether there is one
  if ($program = Find-Claude) {
    $signed = 'unknown' # only one of these words leaves this computer, never the account or a key: yes (with a plan), key (paid for each use), no
    $said = (Ask-Program $program @('auth', 'status', '--json')).text
    if ($said -match '"authMethod"\s*:\s*"(api_key|third_party)') { $signed = 'key' } elseif ($said -match '"loggedIn"\s*:\s*true') { $signed = 'yes' } elseif ($said -match '"loggedIn"\s*:\s*false') { $signed = 'no' }
    $facts.Add("claude=$(& $number (Ask-Program $program @('--version'))) $signed$(& $key ($env:ANTHROPIC_API_KEY + $env:ANTHROPIC_AUTH_TOKEN + $env:CLAUDE_CODE_USE_BEDROCK + $env:CLAUDE_CODE_USE_VERTEX + $env:CLAUDE_CODE_USE_FOUNDRY))")
  }
  if ($program = Find-Codex) {
    $status = Ask-Program $program @('login', 'status')
    $signed = if (-not $status -or $status.code) { 'no' } elseif ($status.text -match 'API key') { 'key' } else { 'yes' }
    $facts.Add("codex=$(& $number (Ask-Program $program @('--version'))) $signed$(& $key ($env:CODEX_API_KEY + $env:OPENAI_API_KEY))")
    $names = [regex]::Matches("$((Ask-Program $program @('debug', 'models', '--bundled')).text)", '"slug"\s*:\s*"([A-Za-z0-9._-]+)"') | ForEach-Object { $_.Groups[1].Value }
    if ($names) { $facts.Add("codexmodels=$($names -join ' ')") }
  }
  if ($program = Find-Agy) {
    $status = Ask-Program $program @('login', '--status')
    $signed = if ($status -and $status.code -eq 0) { 'yes' } else { 'no' }
    $facts.Add("antigravity=$(& $number (Ask-Program $program @('--version'))) $signed$(& $key $env:GEMINI_API_KEY)")
    $names = [regex]::Matches("$((Ask-Program $program @('models')).text)", '(?m)(?<![\w.-])(?:gemini|claude|gpt)-[a-z0-9.-]*[a-z0-9]') | ForEach-Object { $_.Value } | Select-Object -Unique
    if ($names) { $facts.Add("antigravitymodels=$($names -join ' ')") }
  }
  $Me.Facts = ($facts -join "`n") + "`n"
}

function Show-Found {
  $names = @{ 'port=1337' = 'Jan'; 'port=8080' = 'llama.cpp'; 'port=8000' = 'vLLM'; 'lmstudio=stopped' = 'LM Studio (its server does not start)' }
  $lines = foreach ($line in $Me.Facts -split "`n") {
    if ($line -match '^ollama=running \d+ (.+)$') { "Ollama $($Matches[1])" } elseif ($line -match '^ollama=stopped') { 'Ollama (not running)' } elseif ($line -match '^lmstudio=running') { 'LM Studio' } elseif ($names[$line]) { $names[$line] }
    elseif ($line -match '^(claude|codex|antigravity)=(\S+) (.+)$') { @{ claude = 'Claude Code'; codex = 'Codex'; antigravity = 'Antigravity' }[$Matches[1]] + " $($Matches[2])" + $(switch ($Matches[3]) { 'no' { ' (not signed in)' } { $_ -in 'key', 'no key', 'key key' } { ' (with an API key)' } { $_ -in 'yes key', 'unknown key' } { ' (with your plan, or an API key)' } default { ' (with your plan)' } }) }
  }
  if ($lines) { Write-Host 'Found on this computer:'; $lines | ForEach-Object { Write-Host "  $_" } } else { Write-Host 'No program with models was found. BRB can install Ollama for you.' }
}

# --- the work ---------------------------------------------------------------------------------------------------------------------

function Wait-Work($tasks, [int]$number, [scriptblock]$tail) { # until one of the tasks is done, with a sign of life every few seconds; $false if the work is not wanted any more
  while ($true) {
    if ([Threading.Tasks.Task]::WaitAny([Threading.Tasks.Task[]]$tasks, 3000) -ge 0) { return $true }
    $said = Tell-Brb 'alive' $number '-' $Utf8.GetBytes((& $tail))
    if ($said.StartsWith('BRB1 stop')) { return $false }
    if ($said.StartsWith('BRB1 hello')) { $null = Tell-Brb 'hello' 0 'again' $Utf8.GetBytes($Me.Facts) }
  }
}

function Ask-Local([int]$number, [string]$port, [string]$path, [string]$text) { # one question to a model program on this computer
  if ($port -notmatch '^\d{1,5}$' -or $Paths -cnotcontains $path) { return '2', [byte[]]@() }
  $cancel = New-Object Threading.CancellationTokenSource
  $got = New-Object IO.MemoryStream
  try {
    $request = New-Object System.Net.Http.HttpRequestMessage ($(if ($text) { [System.Net.Http.HttpMethod]::Post } else { [System.Net.Http.HttpMethod]::Get })), "http://127.0.0.1:$port$path"
    if ($text) { $request.Content = New-Object System.Net.Http.StringContent $text, $Utf8, 'application/json' }
    $answer = $Local.SendAsync($request, [System.Net.Http.HttpCompletionOption]::ResponseHeadersRead, $cancel.Token)
    if (-not (Wait-Work @($answer) $number { '' })) { $cancel.Cancel(); return 'stopped', [byte[]]@() }
    $reply = $answer.GetAwaiter().GetResult()
    $stream = $reply.Content.ReadAsStreamAsync().GetAwaiter().GetResult()
    $buffer = New-Object byte[] 65536
    $last = { $all = $got.ToArray(); $most = [math]::Min(1500, $all.Length); $Utf8.GetString($all, $all.Length - $most, $most) }
    $beat = [Diagnostics.Stopwatch]::StartNew()
    while ($true) {
      $read = $stream.ReadAsync($buffer, 0, $buffer.Length)
      if (-not (Wait-Work @($read) $number $last)) { $cancel.Cancel(); return 'stopped', [byte[]]@() }
      $n = $read.GetAwaiter().GetResult()
      if ($n -le 0) { break }
      $got.Write($buffer, 0, $n)
      if ($path -eq '/api/pull' -and $got.Length -gt 200000) { $all = $got.ToArray(); $got.SetLength(0); $got.Write($all, $all.Length - 20000, 20000) } # only the end of a download is of interest
      if ($beat.ElapsedMilliseconds -gt 3000) { # a download never pauses, so its sign of life comes from here
        $beat.Restart()
        if ((Tell-Brb 'alive' $number '-' $Utf8.GetBytes((& $last))).StartsWith('BRB1 stop')) { $cancel.Cancel(); return 'stopped', [byte[]]@() }
      }
    }
    return "$([int]$reply.StatusCode)", $got.ToArray()
  } catch { return '000', [byte[]]@() }
}

function Show-Models([string]$port, [string]$text) { # what Ollama says about each model, one line for each
  $lines = foreach ($name in $text -split "`n" | Where-Object { $_ }) {
    $said = ''
    if ($port -match '^\d{1,5}$' -and $name -match '^[A-Za-z0-9._:/@+-]+$') {
      try { $said = $Local.PostAsync("http://127.0.0.1:$port/api/show", (New-Object System.Net.Http.StringContent "{`"model`":`"$name`"}", $Utf8, 'application/json')).Result.Content.ReadAsStringAsync().Result -replace '[\r\n]', '' } catch { }
    }
    $said
  }
  return '0', $Utf8.GetBytes((($lines -join "`n") + "`n"))
}

function Install-Ollama {
  Write-Host 'Downloading Ollama from ollama.com. This is about 2 GB ...'
  $setup = Join-Path $Dir 'OllamaSetup.exe'
  & "$env:SystemRoot\System32\curl.exe" -fL --retry 5 -o $setup https://ollama.com/download/OllamaSetup.exe | Out-Host
  if ($LASTEXITCODE) { return 1 }
  $by = Get-AuthenticodeSignature $setup
  if ($by.Status -ne 'Valid' -or $by.SignerCertificate.Subject -notmatch 'O=Ollama Inc') { Write-Host 'The downloaded file is not signed by Ollama, so it is not started.'; return 1 }
  Write-Host 'Installing Ollama ...'
  $p = Start-Process -FilePath $setup -ArgumentList '/VERYSILENT', '/NORESTART', '/SUPPRESSMSGBOXES' -PassThru -Wait
  if ($p.ExitCode) { return 1 }
  Start-Ollama
}

function Run-Agent([int]$number, [string]$name, [string]$model, [string]$effort, [string]$session, [string]$token, [int]$bytes, [string]$pay, [byte[]]$data) {
  if ($session -eq '-') { # a new task: a new empty folder
    Remove-Item -LiteralPath (Join-Path $Dir "work-$($Me.Chat)") -Recurse -Force -ErrorAction SilentlyContinue
    $Me.Chat++
    $Me.System = $Utf8.GetString($data, 0, $bytes)
  }
  $work = Join-Path $Dir "work-$($Me.Chat)"
  $null = New-Item -ItemType Directory -Force -Path $work
  $message = New-Object byte[] ($data.Length - $bytes)
  [Array]::Copy($data, $bytes, $message, 0, $message.Length)
  $tools = "$Brb/api/tools/$token"
  $write = { param($path, $text) [IO.File]::WriteAllText($path, $text, $Utf8) }
  switch ($name) {
    'claude' {
      $program = Find-Claude
      & $write "$Dir\system.txt" $Me.System
      & $write "$Dir\mcp.json" "{`"mcpServers`":{`"brb`":{`"type`":`"http`",`"url`":`"$tools`",`"alwaysLoad`":true}}}"
      $words = '-p', '--output-format', 'json', '--model', $model, '--tools', '', '--strict-mcp-config', '--mcp-config', "$Dir\mcp.json", '--allowedTools', 'mcp__brb__*', '--append-system-prompt-file', "$Dir\system.txt"
      if ($effort -ne '-') { $words += '--effort', $effort }
      if ($session -ne '-') { $words += '--resume', $session }
    }
    'codex' {
      $program = Find-Codex
      & $write "$work\AGENTS.md" $Me.System
      $words = @('exec', '--json', '--skip-git-repo-check', '-m', $model, '-C', $work, '--sandbox', 'read-only')
      foreach ($setting in "mcp_servers.brb.url='$tools'", 'mcp_servers.brb.required=true', "mcp_servers.brb.default_tools_approval_mode='approve'", 'mcp_servers.brb.tool_timeout_sec=600', 'features.shell_tool=false', 'features.view_image=false', 'features.multi_agent=false', 'features.apps=false', "web_search='disabled'") { $words += '-c', $setting }
      if ($effort -ne '-') { $words += '-c', "model_reasoning_effort='$effort'" }
      if ($session -ne '-') { $words += 'resume', $session }
      $words += '-'
    }
    'antigravity' {
      $program = Find-Agy
      & $write "$work\AGENTS.md" $Me.System
      $null = New-Item -ItemType Directory -Force -Path "$work\.agents"
      & $write "$work\.agents\mcp_config.json" "{`"mcpServers`":{`"brb`":{`"serverUrl`":`"$tools`"}}}"
      & $write "$Dir\agy.json" ($(if ($pay -eq 'key') { @{ modelProvider = 'gemini' } } else { @{} }) + @{ permissions = @{ allow = @('mcp(brb/*)'); deny = @('command(*)', 'write_file(*)', 'read_url(*)', 'execute_url(*)', 'download_url(*)') }; trustedWorkspaces = @($work) } | ConvertTo-Json -Depth 5 -Compress)
      $words = '--output-format', 'json', '--model', $model, '--settings', "$Dir\agy.json"
      if ($effort -ne '-') { $words += '--effort', $effort }
      if ($session -ne '-') { $words += '--conversation', $session }
      $words += '-p', $Utf8.GetString($message)
      $message = [byte[]]@()
    }
    default { return '2', [byte[]]@() }
  }
  if (-not $program) { return '127', [byte[]]@() }
  $p = Start-Hidden $program $words $work $pay
  try {
    $out = $p.StandardOutput.ReadToEndAsync()
    $err = $p.StandardError.ReadToEndAsync()
    try { $p.StandardInput.BaseStream.Write($message, 0, $message.Length); $p.StandardInput.Close() } catch { }
    if (-not (Wait-Work @($out) $number { '' })) { return 'stopped', [byte[]]@() }
    $null = $p.WaitForExit(15000)
    $said = $out.Result
    if (-not $said.Trim() -and $err.Wait(3000)) { $said = $err.Result; if ($said.Length -gt 3000) { $said = $said.Substring($said.Length - 3000) } }
    return "$(if ($p.HasExited) { $p.ExitCode } else { 0 })", $Utf8.GetBytes($said)
  } finally { Stop-Tree $p }
}

function Do-Job([int]$number, [string]$kind, [string[]]$words, [string]$text) { # status, output
  switch ("$kind $(if ($kind -in 'start', 'install') { $words[0] })".Trim()) {
    'look' { Look-Around; $null = Tell-Brb 'hello' 0 'again' $Utf8.GetBytes($Me.Facts); return '0', [byte[]]@() }
    'start ollama' { return "$(Start-Ollama)", [byte[]]@() }
    'start lmstudio' { return "$(Start-LmStudio)", [byte[]]@() }
    'install ollama' { return "$(Install-Ollama)", [byte[]]@() }
    'http' { return Ask-Local $number $words[0] $words[1] $text }
    'shows' { return Show-Models $words[0] $text }
    'agent' { return Run-Agent $number $words[0] $words[1] $words[2] $words[3] $words[4] ([int]$words[5]) "$($words[6])" $Utf8.GetBytes($text) }
  }
  return '2', [byte[]]@()
}

try {
  $null = New-Item -ItemType Directory -Force -Path $Dir
  Write-Host 'BRB looks for models on this computer ...'
  Look-Around
  Show-Found
  while (-not (Tell-Brb 'hello' 0 'first' $Utf8.GetBytes($Me.Facts))) { Write-Host 'BRB does not answer. Trying again ...'; Start-Sleep 5 }
  Write-Host ''
  Write-Host 'Connected. Go back to the page of BRB and choose a model there.' -ForegroundColor Green
  Write-Host 'Keep this window open until the test is done. Ctrl+C ends the connection.'
  try { # the computer must not fall asleep during a test
    $power = Add-Type -PassThru -Name BrbPower -Namespace Brb -MemberDefinition '[System.Runtime.InteropServices.DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint flags);'
    $null = $power::SetThreadExecutionState([uint32]'0x80000001')
  } catch { }
  $number = 0; $status = '-'; $out = [byte[]]@(); $quiet = 0
  while ($true) {
    $asked = Send-Brb 'next' $number $status $out
    while (-not $asked.IsCompleted) { $null = [Threading.Tasks.Task]::WaitAny([Threading.Tasks.Task[]]@($asked), 500) } # short waits, so that Ctrl+C works
    $said = Read-Brb $asked
    if (-not $said) {
      $quiet++
      if ($quiet -eq 3) { Write-Host 'The connection to BRB is interrupted. Trying again ...' }
      Start-Sleep $(if ($quiet -gt 5) { 10 } else { 2 })
      continue
    }
    if ($quiet -gt 2) { Write-Host 'The connection is back.' }
    $quiet = 0
    $cut = $said.IndexOf("`n")
    $line, $text = $said.Substring(0, $cut).Trim(), $said.Substring($cut + 1)
    $words = $line -split ' '
    if ($words[1] -eq 'job') {
      $number = [int]$words[2]
      try { $status, $out = Do-Job $number $words[3] ([string[]]@($words | Select-Object -Skip 4)) $text } catch { $status = '1'; $out = $Utf8.GetBytes("$($_.Exception.Message)") }
      if ($null -eq $out) { $out = [byte[]]@() }
    } elseif ($words[1] -eq 'hello') { $null = Tell-Brb 'hello' 0 'again' $Utf8.GetBytes($Me.Facts) }
    elseif ($words[1] -eq 'bye') { Write-Host 'Nobody uses this connection any more, so it ends here.'; break }
    else { $number = 0; $status = '-'; $out = [byte[]]@() }
  }
} finally {
  $null = Tell-Brb 'gone'
  if ($Me.LmsStarted) { $null = Ask-Program (Find-Lms) @('server', 'stop') 20 }
  try { if ($Typed) { [Console]::InputEncoding = $Typed } } catch { }
  Remove-Item -LiteralPath $Dir -Recurse -Force -ErrorAction SilentlyContinue
}
}
