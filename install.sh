#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${HORYNOTES_REPO:-https://github.com/horizzon3507/HoryNotes}"
BRANCH="${HORYNOTES_BRANCH:-main}"
INSTALL_DIR="${HORYNOTES_INSTALL_DIR:-$HOME/.local/share/horynotes}"
DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
APPLICATIONS_DIR="$DATA_HOME/applications"
ICONS_DIR="$DATA_HOME/icons/hicolor"
BIN_DIR="$HOME/.local/bin"
DESKTOP_FILE="$APPLICATIONS_DIR/horynotes.desktop"

say() {
    printf '==> %s\n' "$*"
}

die() {
    printf 'erro: %s\n' "$*" >&2
    exit 1
}

command -v python3 >/dev/null 2>&1 || die "python3 não encontrado"
command -v curl >/dev/null 2>&1 || die "curl não encontrado"

SCRIPT_DIR=""
if [[ -n "${BASH_SOURCE[0]:-}" && -f "${BASH_SOURCE[0]}" ]]; then
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

TMP_DIR=""
cleanup() {
    if [[ -n "$TMP_DIR" && -d "$TMP_DIR" ]]; then
        rm -rf "$TMP_DIR"
    fi
}
trap cleanup EXIT

if [[ -n "$SCRIPT_DIR" && -f "$SCRIPT_DIR/horyhours_notes.py" ]]; then
    SRC_DIR="$SCRIPT_DIR"
else
    command -v tar >/dev/null 2>&1 || die "tar não encontrado"
    TMP_DIR="$(mktemp -d)"
    say "Baixando HoryNotes ($BRANCH)..."
    curl -fsSL "$REPO_URL/archive/refs/heads/$BRANCH.tar.gz" -o "$TMP_DIR/horynotes.tar.gz"
    tar -xzf "$TMP_DIR/horynotes.tar.gz" -C "$TMP_DIR"
    SRC_DIR=""
    for candidate in "$TMP_DIR"/*/; do
        if [[ -f "${candidate}horyhours_notes.py" ]]; then
            SRC_DIR="${candidate%/}"
            break
        fi
    done
    [[ -n "$SRC_DIR" ]] || die "não foi possível localizar o código-fonte baixado"
fi

say "Instalando em $INSTALL_DIR..."
mkdir -p "$INSTALL_DIR/assets"
install -m 0644 "$SRC_DIR/horyhours_notes.py" "$INSTALL_DIR/horyhours_notes.py"
install -m 0644 "$SRC_DIR/requirements.txt" "$INSTALL_DIR/requirements.txt"
cp -a "$SRC_DIR/assets/." "$INSTALL_DIR/assets/"
if [[ -f "$SRC_DIR/README.md" ]]; then
    install -m 0644 "$SRC_DIR/README.md" "$INSTALL_DIR/README.md"
fi

if [[ ! -x "$INSTALL_DIR/.venv/bin/python" ]]; then
    say "Criando ambiente Python..."
    python3 -m venv "$INSTALL_DIR/.venv"
fi
say "Instalando dependências..."
"$INSTALL_DIR/.venv/bin/python" -m pip install --disable-pip-version-check -q -r "$INSTALL_DIR/requirements.txt"

say "Instalando ícones..."
mkdir -p "$ICONS_DIR/512x512/apps" "$ICONS_DIR/scalable/apps"
install -m 0644 "$INSTALL_DIR/assets/HoryNotes-Icon-512.png" "$ICONS_DIR/512x512/apps/horynotes.png"
install -m 0644 "$INSTALL_DIR/assets/HoryNotes-Icon.svg" "$ICONS_DIR/scalable/apps/horynotes.svg"

mkdir -p "$BIN_DIR"
cat > "$BIN_DIR/horynotes" <<EOF
#!/usr/bin/env bash
exec "$INSTALL_DIR/.venv/bin/python" "$INSTALL_DIR/horyhours_notes.py" "\$@"
EOF
chmod 0755 "$BIN_DIR/horynotes"

say "Atualizando $DESKTOP_FILE..."
mkdir -p "$APPLICATIONS_DIR"
cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=HoryNotes
Comment=Nota rápida flutuante para Among Us
Exec="$BIN_DIR/horynotes"
Icon=$ICONS_DIR/512x512/apps/horynotes.png
Terminal=false
Categories=Utility;Office;
StartupNotify=false
StartupWMClass=HoryNotes
EOF

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPLICATIONS_DIR" >/dev/null 2>&1 || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "$ICONS_DIR" >/dev/null 2>&1 || true
fi

say "HoryNotes instalado."
say "Abra pelo menu de aplicativos ou rode: horynotes"
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    say "Adicione $BIN_DIR ao PATH para usar o comando 'horynotes'."
fi
