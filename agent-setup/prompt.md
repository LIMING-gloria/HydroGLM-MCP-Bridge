# Set up HydroGLM MCP Bridge in Codex

Carry out this setup for the user on the machine and under the account that runs their Codex client. HydroGLM MCP Bridge runs as a local Python stdio MCP server and exposes `ask_hydroglm`. Use only the filesystem and Codex configuration the user has authorized.

## Fetch and verify the release

1. Confirm that your shell is running on the machine that hosts the user's Codex. Find the absolute path of a Python 3.10 or newer interpreter and use it throughout setup. On Windows, `py -3 -c "import sys; print(sys.executable)"` can find the interpreter.
2. Fetch the [latest GitHub Release manifest](https://github.com/LIMING-gloria/HydroGLM-MCP-Bridge/releases/latest/download/manifest.json) over HTTPS, following GitHub's download redirect. Require `schemaVersion` to be `hydroglm.agent-setup.v1`. The `revision` must be a 40-character hexadecimal Git commit ID and `release` a numeric `major.minor.patch` version. If the release asset is unavailable, stop and report the failure.
3. Require exactly these four file paths, each once: `server.py`, `generate_config.py`, `configure_key.py` and `diagnose.py`. For each entry, require its URL to equal `https://raw.githubusercontent.com/LIMING-gloria/HydroGLM-MCP-Bridge/<revision>/<path>`. Download the files to a staging directory over HTTPS. Before running any downloaded code, verify the byte length against `sizeBytes` and the lowercase SHA-256 hex digest against `sha256`. If GitHub Raw is unreachable, the same commit's file can be obtained from `https://api.github.com/repos/LIMING-gloria/HydroGLM-MCP-Bridge/contents/<path>?ref=<revision>` by base64-decoding its `content` and applying the same checks. Stop if any file fails verification.
4. Place the verified files and the release manifest in a durable user-owned directory such as `~/.hydroglm-mcp-bridge/releases/<release>-<first 12 characters of revision>/`, or a directory the user selected. Reuse an installed copy only if every manifest file matches. Preserve any modified copy and report the conflict. Use absolute paths when registering the server.

## Set up credentials and register the server in Codex

5. Run the verified `generate_config.py --client codex` with the resolved interpreter. Merge the generated `[mcp_servers.hydroglm_bridge]` table, including its timeouts, into the active Codex user configuration at `$CODEX_HOME/config.toml` if `CODEX_HOME` is set, or `~/.codex/config.toml` otherwise. Reuse an equivalent entry. For an upgrade requested by the user, an entry pointing to a prior release that matches its saved release manifest can be updated to the newly verified command and arguments while preserving all other settings. Ask before replacing a differently configured or unverified entry. Verify that the updated TOML parses. If the `codex` CLI is available, use `codex mcp get hydroglm_bridge` to confirm the registration. If Codex requires a restart, tell the user to restart it before checking the tool list.

   If the active configuration file cannot be determined or written, provide the generated TOML and state which Codex setting the user needs to update.

6. Use the requested model, defaulting to `HydroGLM`. From the verified directory use Python to check `server.read_api_key(agent)` and report only whether a key is available. Reuse an existing key for the selected model. If a key is missing, give the user one copyable command that runs the installed `configure_key.py --agent HydroGLM` (or `--agent HydroGLM-plus`) with the resolved Python interpreter. Fill in both absolute paths and quote them for the user's shell. On Windows, use PowerShell's call operator (`&`) before the quoted Python path.

   Tell the user to open a local terminal (PowerShell on Windows) under the same account as Codex and run the command there. At the `Enter a newly issued API key for …` prompt, they should paste their Hanhai API key and press Enter. The terminal hides the input. Ask them to confirm that the script reports the key was saved. The only input needed in Codex chat is that confirmation.

## Verify and report

7. Launch the registered command over stdio and send newline-delimited JSON-RPC `initialize` (MCP protocol version `2025-06-18`), `notifications/initialized`, and `tools/list`. Confirm that `serverInfo.version` matches the manifest and that `ask_hydroglm` is listed. Check that Codex discovers the tool after reloading if its tool list is accessible. Report the standalone handshake and Codex tool discovery separately.
8. With a key available, use the verified `diagnose.py --agent <agent>` to check the Hanhai models endpoint. Keep credentials and raw diagnostic bodies out of the report. If the user requests a live answer check, call `ask_hydroglm` from their configured Codex with a short public hydrology question and the selected model. This uses one model request.

Report the installed release and path, the configured Codex entry, the model, which checks passed, and whether a restart, credentials, or verification is still pending. Do not run shell pipelines from the network or send local project files to the provider.
