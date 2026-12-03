# Agent

Lightweight Python CLI for recipe-based Linux automation and SSH remote execution.

## Setup

```bash
sudo apt install -y pipx
mkdir -p ~/bin
```

Add to `~/.bashrc`:

```bash
export PIPX_BIN_DIR="${PIPX_BIN_DIR:-$HOME/bin}"
[[ ":$PATH:" != *":$PIPX_BIN_DIR:"* ]] &&
    export PATH="$PIPX_BIN_DIR:$PATH"
```

From the project directory:

```bash
source ~/.bashrc
pipx install -e .
```

## Usage

```bash
agent list
agent <recipe>                        # Preview
agent <recipe> --run                  # Local
agent <recipe> --host user@host --run  # Remote
agent guide remote                    # SSH guide
```

## Workflow

Load → Validate → Preview → Confirm → Transfer → Execute → Verify → Report

*Automatic transfer for remote tasks. Rollback on failure when defined.*