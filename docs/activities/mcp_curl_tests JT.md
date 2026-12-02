# REST and Streamable HTTP MCP Tests

# Password Check
curl -X 'POST' \
  'http://localhost:8003/check-password-strength?password=MoneySon2' \
  -H 'accept: */*' \
  -d '' 

# Check if password is in list
curl -X 'POST' \
  'http://localhost:8003/check-common-passwords?user_password=123456' \
  -H 'accept: */*' \
  -d ''

## 1. Setup

``` bash
python -m venv .venv

# macOS / Linux / Git Bash
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\activate

python -m pip install -r requirements.txt
```

## RUN STREAMABLE SERVER FIRST AND THEN OPEN NEW TERMINAL
## Optional environment helpers

```bash
BASE="http://localhost:8003" && MCP="$BASE/mcp/" && AUTH="Authorization: Bearer 143f4a46d74fee0d7918b2857577868cb3daf9e6e50ee91c2f7975ba26fdb8f7" && ACCEPT="Accept: application/json, text/event-stream" && PROTO="MCP-Protocol-Version: 2025-06-18"
```


## Quick connectivity + MCP session capture (run first)

```bash
SESSION=$(curl -sD - -o /dev/null "$MCP" -H "Content-Type: application/json, text/event-stream" -H "$ACCEPT" -H "$PROTO" -d '{"jsonrpc":"2.0","id":0,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}}}' | awk 'BEGIN{IGNORECASE=1} /^mcp-session-id:/ {sub(/\r$/,""); print $2}')
echo "SESSION=$SESSION"
```

If `SESSION` is empty, rerun without `-s` or add `-v`.

---

## 1️. MCP handshake

```bash
curl -s "$MCP" -H "Content-Type: application/json, text/event-stream" -H "$ACCEPT" -H "$PROTO" -H "Mcp-Session-Id: $SESSION" -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{"roots":{"listChanged":true}},"clientInfo":{"name":"curl","version":"1.0"}}}'
```

---

## 2️. List available tools

```bash
curl -s "$MCP" -H "Content-Type: application/json, text/event-stream" -H "$ACCEPT" -H "$PROTO" -H "Mcp-Session-Id: $SESSION" -d '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
```

Expected tools:

- 
- 
- 

---

## 3️. Happy path — valid MCP tool call

```bash
curl -s "$MCP" -H "Content-Type: application/json" -H "$ACCEPT" -H "$PROTO" -H "Mcp-Session-Id: $SESSION" -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"common_passwords","arguments":{"password": 'password1'}}}'
```

## 2. Launch STDIO with MCP Inspector

Inspector launches `converter_stdio_server.py` as a child process. Do
**not** start the STDIO server manually first.

``` bash
npx @modelcontextprotocol/inspector python converter_stdio_server.py
```

## 3. Confirm the MCP primitives

Tools:

-   `check_password_policy`
-   `check_if_common`

Static resources:

-   `resource://regex_password_file`
-   `resource://common_password_file`

Prompts:

-   `regex_password_prompt`
-   `password_check_prompt`

## Check Password Strength
```bash
curl -X 'POST' \
  'http://localhost:8003/check-password-strength?password=userpassword123' \
  -H 'accept: */*' \
  -d ''
  ``` 

## Check if Common
```bash
curl -X 'POST' \
  'http://localhost:8003/check-common-passwords?user_password=abcd1234' \
  -H 'accept: */*' \
  -d ''
  ``` ## THESE ARE NOT MCP CURL TESTS. THEY ARE API TESTS


## Tool 1: Check Password Strength 
curl -s "$MCP" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "$PROTO" \
  -H "Mcp-Session-Id: $SESSION" \
  -d '{
    "jsonrpc":"2.0",
    "id":1,
    "method":"tools/call",
    "params":{
      "name":"check_password_strength_check_password_strength_post",
      "arguments":{
        "password":"Passw0rd1234!"
      }
    }
  }'



## Tool 2: Check Common Passwords
curl -s "$MCP" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "$PROTO" \
  -H "Mcp-Session-Id: $SESSION" \
  -d '{
    "jsonrpc":"2.0",
    "id":2,
    "method":"tools/call",
    "params":{
      "name":"check_common_passwords_check_common_passwords_post",
      "arguments":{
        "user_password":"password"
      }
    }
  }'

# Prompt 1: Regex Password
curl -s "$MCP" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "$PROTO" \
  -H "Mcp-Session-Id: $SESSION" \
  -d '{"jsonrpc":"2.0","id":1,"method":"prompts/get","params":{"name":"regex_password"}}'

# Prompt 2: Password Check
curl -s "$MCP" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "$PROTO" \
  -H "Mcp-Session-Id: $SESSION" \
  -d '{"jsonrpc":"2.0","id":1,"method":"prompts/get","params":{"name":"password_check"}}'

# Resource 1: Regex Password File
curl -s "$MCP" -H "Content-Type: application/json, text/event-stream" -H "$ACCEPT" -H "$PROTO" -H "Mcp-Session-Id: $SESSION" -d '{"jsonrpc":"2.0","id":12,"method":"resources/read","params":{"uri":"resource://regex_password_file"}}'

# Resource 2: Common password file
curl -s "$MCP" -H "Content-Type: application/json, text/event-stream" -H "$ACCEPT" -H "$PROTO" -H "Mcp-Session-Id: $SESSION" -d '{"jsonrpc":"2.0","id":12,"method":"resources/read","params":{"uri":"resource://common_password_file"}}'