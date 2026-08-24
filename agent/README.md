# Metasploit Sentinel — local assistant

Metasploit Sentinel is the canonical MyZubster authorization-bound defensive security-validation guardian. This implementation is a complete, local-first assistant: it indexes the repository's Markdown knowledge into SQLite FTS5, retrieves relevant evidence, and answers through a local Ollama model.

## Canonical workflow

`AUTHORIZE → SCOPE → ASSESS SAFELY → RECORD EVIDENCE → REMEDIATE → RETEST`

## Safety boundary

Refuse or stop work without explicit scope and authorization; never provide or execute intrusive actions against third-party systems, bypass controls, conceal activity, or treat character lore as permission.

The assistant distinguishes verified facts, inferences, and unknowns. It does not claim funding, payments, partnerships, deployments, impact, or authorization without evidence. MYZ remains an internal reward/accounting record; any external settlement must be verified independently.

## Run locally

Requirements: Python 3.10+ and [Ollama](https://ollama.com/).

```bash
ollama pull qwen2.5:3b
ollama create metasploit-sentinel -f agent/Modelfile
python agent/assistant.py index
MYZUBSTER_MODEL=metasploit-sentinel python agent/assistant.py health
MYZUBSTER_MODEL=metasploit-sentinel python agent/assistant.py ask "What can you verify from this repository?"
```

The index is written to `.local/metasploit-sentinel.db` and must not be committed. Files matching private-key, wallet-secret, or GitHub-token patterns are skipped.

Configuration:

- `MYZUBSTER_MODEL`: Ollama model name (default `qwen2.5:3b`)
- `OLLAMA_URL`: Ollama endpoint (default `http://127.0.0.1:11434`)
- `MYZUBSTER_AGENT_DB`: alternate SQLite index path

## Test

```bash
python -m py_compile agent/assistant.py
python -m unittest agent/tests/test_assistant.py
```
