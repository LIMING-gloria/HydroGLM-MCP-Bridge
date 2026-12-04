# Set up HydroGLM MCP Bridge in the current client

HydroGLM MCP Bridge runs as a local Python stdio MCP server and exposes `ask_hydroglm`. Identify the client that hosts this conversation, or use the target the user explicitly named. Use that client's authorized local MCP settings and the machine and account that will run its MCP subprocess. If you cannot identify the target reliably, ask which client to configure. If you only have a remote shell or the client does not support local stdio, explain the limitation and point the user to the [manual setup guide](https://github.com/LIMING-gloria/HydroGLM-MCP-Bridge/blob/main/docs/%E4%BD%BF%E7%94%A8%E8%AF%B4%E6%98%8E.md).

## Fetch and verify the release

1. Confirm that your shell is running on the machine that will launch the MCP subprocess. Find the absolute path of a Python 3.10 or newer interpreter and use it throughout setup. On Windows, `py -3 -c "import sys; print(sys.executable)"` can find the interpreter.
2. Download `manifest.json` from the published GitHub Release assets. Use the absolute HTTPS download URL and follow GitHub's redirect.

   - By default, download [manifest.json from the latest Release](https://github.com/LIMING-gloria/HydroGLM-MCP-Bridge/releases/latest/download/manifest.json).
   - For a specific stable version requested by the user, download `https://github.com/LIMING-gloria/HydroGLM-MCP-Bridge/releases/download/v<version>/manifest.json` and require its `release` to match the request.

   Require `schemaVersion` to be `hydroglm.agent-setup.v1`, `revision` to be a 40-character hexadecimal Git commit ID, and `release` to be a numeric `major.minor.patch` version. If the release asset is unavailable, stop and report the failure.

3. Require exactly these four file paths, each once: `server.py`, `generate_config.py`, `configure_key.py` and `diagnose.py`. For each entry, require its URL to equal `https://raw.githubusercontent.com/LIMING-gloria/HydroGLM-MCP-Bridge/<revision>/<path>`. Download the files to a staging directory over HTTPS. Before running any downloaded code, verify the byte length against `sizeBytes` and the lowercase SHA-256 hex digest against `sha256`. If GitHub Raw is unreachable, the same commit's file can be obtained from `https://api.github.com/repos/LIMING-gloria/HydroGLM-MCP-Bridge/contents/<path>?ref=<revision>` by base64-decoding its `content` and applying the same checks. Stop if any file fails verification.
4. Place the verified files and the release manifest in a durable user-owned directory such as `~/.hydroglm-mcp-bridge/releases/<release>-<first 12 characters of revision>/`, or a directory the user selected. Reuse an installed copy only if every manifest file matches. Preserve any modified copy and report the conflict. Use absolute paths when registering the server.

## Register the server in the target client

5. Use the verified `generate_config.py` with the resolved interpreter and the option indicated below. Register `hydroglm_bridge` using the active profile or project where applicable. Reuse an equivalent entry. The repository's one-line install request also upgrades an existing managed installation to the selected release. If the entry points to a prior release that matches its saved manifest, update its command and arguments. Preserve the entry's other settings and the user's other servers. Ask before replacing an unrelated or unverified entry. Check the configuration with the client's own validation command or parse the edited TOML or JSON.

   - **Codex:** Use `--client codex`. Merge `[mcp_servers.hydroglm_bridge]` with its timeouts into the active user configuration at `$CODEX_HOME/config.toml` when set, or `~/.codex/config.toml`. If available, use `codex mcp get hydroglm_bridge` to verify the entry.
   - **Claude Code:** Use `--client generic` for the launch command and arguments. For a new user-wide entry, run `claude mcp add --transport stdio --scope user hydroglm_bridge -- "<python>" -X utf8 "<server.py>"` with the real, absolute paths and the user's shell quoting. Use the requested scope, or preserve the scope of an existing entry on upgrade. Check with `claude mcp get hydroglm_bridge` and, when accessible, `/mcp`. [Claude Code MCP docs](https://code.claude.com/docs/en/mcp)
   - **Claude Desktop:** Use `--client claude`. In the client's local configuration, merge the generated `mcpServers.hydroglm_bridge` entry into `claude_desktop_config.json`. Use Developer / Edit Config when available, then restart the app. [Claude Desktop local MCP docs](https://modelcontextprotocol.io/docs/develop/connect-local-servers)
   - **WorkBuddy:** Use `--client workbuddy` and add or import its generated JSON in the client's MCP settings. The entry uses `type: "stdio"` and the generated command and arguments. [WorkBuddy MCP docs](https://open.workbuddy.cn/docs/connector)
   - **QwenPaw (formerly CoPaw):** Use `--client generic`. In the target agent's console, go to Settings → MCP → Create Client → JSON Import and use the generated `mcpServers` JSON. Set the display name and the `stdio` transport if requested by the installed version. Existing CoPaw installations may have a different layout, so follow the settings for the installed version. [QwenPaw MCP docs](https://github.com/agentscope-ai/QwenPaw/blob/main/website/public/docs/mcp.zh.md#mcp)
   - **DeepSeek Harness:** Use `--client generic` for the launch command and arguments. In the Desktop profile, add a local stdio server through the MCP Server Manager in Settings. For a profile configured in Cordis YAML, use the intended scope's `@deepseek-ai/dsh-mcp-client` entry with `serverName: hydroglm_bridge`, `transport: stdio`, and the generated `command` and `args`. [DeepSeek Harness MCP docs](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/mcp.md#configuration)
   - **Other local stdio clients:** Use `--client generic` and adapt the server name, absolute command path, and arguments to the client's documented stdio settings.

   If the client's settings require user interaction or you cannot write them, provide the generated configuration or exact command with resolved paths and the steps for that client. Report that registration still needs the user's action.

## Set up credentials

6. Use the requested model, defaulting to `HydroGLM`. From the verified directory use Python to check `server.read_api_key(agent)` and report only whether a key is available. Reuse an existing key for the selected model. If a key is missing, prepare a command that runs the installed `configure_key.py --agent HydroGLM` (or `--agent HydroGLM-plus`) with the resolved Python interpreter. Use both absolute paths.

   - If you can open a visible, interactive terminal under the same account as the MCP subprocess, start the command there for the user. Use the client's terminal feature if it keeps user input out of tool transcripts, or use the system terminal launcher. For example, where available on Linux, run `xdg-terminal-exec -- "<python>" "<configure_key.py>" --agent HydroGLM` with the resolved arguments. Use a non-blocking launch when available so the user can see your message while the terminal waits. Keep the window open after the command ends when supported so the user can see the save result.
   - If you cannot open an eligible terminal or it fails to launch, give the user one copyable command to run in their local terminal under the same account. Quote paths for their shell. In Windows PowerShell, put the call operator (`&`) before the quoted Python path.

   At the terminal's `Enter a newly issued API key for …` prompt, the user pastes their own Hanhai API key and presses Enter. The terminal hides the input. Keep credential entry in that terminal and its value out of chat, command arguments, and tool transcripts. Confirm completion from the credential script's successful exit or from the user's confirmation that the script reported the key was saved. Until then, report credential setup as pending.

## Verify and report

7. Launch the proposed command over stdio and send newline-delimited JSON-RPC `initialize` (MCP protocol version `2025-06-18`), `notifications/initialized`, and `tools/list`. Confirm that `serverInfo.version` matches the manifest and that `ask_hydroglm` is listed. Check that the target client discovers the tool after reloading if its tool list is accessible. Report the standalone handshake and client tool discovery separately.
8. With a key available, use the verified `diagnose.py --agent <agent>` to check the Hanhai models endpoint. Keep credentials and raw diagnostic bodies out of the report. If the user requests a live answer check, call `ask_hydroglm` from the configured client with a short public hydrology question and the selected model. This uses one model request.

Report the installed release and path, the target client and server entry, the model, which checks passed, and whether registration, a restart, credentials, or verification is still pending. Do not run shell pipelines from the network or send local project files to the provider.
