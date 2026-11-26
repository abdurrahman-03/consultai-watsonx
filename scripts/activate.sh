# Source from the repository root in bash or zsh: source scripts/activate.sh
if [ ! -f "$PWD/pyproject.toml" ] || [ ! -f "$PWD/frontend/package.json" ]; then
    echo "Run source scripts/activate.sh from the ConsultAI repository root." >&2
    return 1
fi
if [ ! -f "$PWD/.venv/bin/activate" ]; then
    echo "Backend environment missing. Run uv sync --locked first (see docs/setup.md)." >&2
    return 1
fi
# Reactivating a venv restores PATH; activate before selecting a local Node runtime.
source "$PWD/.venv/bin/activate"
export UV_CACHE_DIR="$PWD/.tools/uv-cache"
export UV_PYTHON_INSTALL_DIR="$PWD/.tools/python"
export UV_SYSTEM_CERTS=true
export npm_config_cache="$PWD/.tools/npm-cache"
# A normally installed Node stays on PATH. Support optional local runtimes too.
case "$(uname -s):$(uname -m)" in
    Darwin:arm64) consultai_node_platform="darwin-arm64" ;;
    Darwin:x86_64) consultai_node_platform="darwin-x64" ;;
    Linux:aarch64|Linux:arm64) consultai_node_platform="linux-arm64" ;;
    Linux:x86_64) consultai_node_platform="linux-x64" ;;
    *) consultai_node_platform="" ;;
esac
consultai_node_version="$(cat "$PWD/.nvmrc")"
consultai_node_bin="$PWD/.tools/node-v${consultai_node_version}-${consultai_node_platform}/bin"
if [ -n "$consultai_node_platform" ] && [ -x "$consultai_node_bin/node" ]; then
    case ":$PATH:" in
        *":$consultai_node_bin:"*) ;;
        *) export PATH="$consultai_node_bin:$PATH" ;;
    esac
fi
unset consultai_node_platform consultai_node_version consultai_node_bin
