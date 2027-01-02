<p align="center">
  <img width="180" alt="Ícone do HoryNotes" src="assets/HoryNotes-Icon-512.png" />
</p>

<h1 align="center">Boas-vindas ao HoryNotes!</h1>
<br>

<p align="center">
  <a href="https://github.com/horizzon3507/HoryNotes/releases">
    <img src="https://img.shields.io/github/downloads/horizzon3507/HoryNotes/total?style=for-the-badge&color=red"/>
  </a>
  <a href="https://github.com/horizzon3507/HoryNotes/releases/latest">
    <img src="https://img.shields.io/github/downloads/horizzon3507/HoryNotes/latest/total?style=for-the-badge"/>
  </a>
</p>

<p align="center">
  <b>Português</b> · <a href="README.en.md">English</a> · <a href="README.es.md">Español</a>
</p>

<p align="center">
  Versão atual: <code>0.6</code>
</p>

O HoryNotes é uma nota rápida flutuante para Linux e Windows. Ele fica no seu desktop como uma bolinha `✦`, abre um editor escuro e compacto com um clique e guarda cada nota de partida em um histórico local que pode ser exportado como `.txt`, `.hn` ou um único `.zip`. Na mesma janela também ficam o guia de tarefas do Among Us e um visualizador de linha do tempo de digitação `.hn`.

Ele pede ao compositor para ficar sempre no topo, fixa a janela sobre jogos em fullscreen no Hyprland e fala inglês, português e espanhol de fábrica.

# 💡 Como Instalar:

Abra um terminal e cole uma linha. O instalador baixa o app, cria um ambiente Python privado, instala os ícones e adiciona um atalho. Rode de novo para atualizar.

**Linux**
```bash
curl -fsSL https://raw.githubusercontent.com/horizzon3507/HoryNotes/main/install.sh | bash
```

**Windows, PowerShell**
```powershell
irm https://raw.githubusercontent.com/horizzon3507/HoryNotes/main/install.ps1 | iex
```

O instalador do Windows procura o Python 3 e o instala automaticamente pelo `winget` ou pelo instalador oficial quando ele não existe. Ele cria atalhos no Menu Iniciar e na Área de Trabalho.

| Opção | Linux, antes da linha | Windows, antes da linha |
| --- | --- | --- |
| Escolher a pasta de instalação | `HORYNOTES_INSTALL_DIR="$HOME/.local/share/horynotes"` | `$env:HORYNOTES_INSTALL_DIR = "C:\path\HoryNotes"` |
| Escolher outra branch | `HORYNOTES_BRANCH="main"` | `$env:HORYNOTES_BRANCH = "main"` |

### Manualmente
- Instale o Python 3.10 ou mais novo e o PyQt6.
- Clone o repositório e rode o app pela pasta.

**Linux**
```bash
./run.sh
```
ou direto:
```bash
python3 horyhours_notes.py
```
O app fecha com `Ctrl+C` quando iniciado por `./run.sh`.

**Windows**
```bat
run.bat
```
ou direto:
```bat
py -3 horyhours_notes.py
```

### Dependências
Se o PyQt6 ainda não estiver instalado:

**Linux**
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python horyhours_notes.py
```

**Windows**
```bat
py -3 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
run.bat
```

O `requirements.txt` instala `PyQt6>=6.6` em todo lugar e adiciona `python-xlib>=0.33` no Linux.

# ✅ Compatibilidade

| Plataforma | Status |
| --- | --- |
| Linux, X11 e XWayland | ✅ Testado. Sempre no topo, arraste, redimensionamento e atalho global funcionam |
| Hyprland | ✅ Testado. Fixa a janela e a levanta sobre jogos em fullscreen com `hyprctl` |
| Linux, Wayland nativo | 🟡 Suportado com `HORYHOURS_NATIVE_WAYLAND=1`. Sempre no topo e atalho global dependem do compositor |
| Windows 10 e 11 | ✅ Testado. Instalador PowerShell, atalhos e exports nativos com `CRLF` |
| macOS | ❌ Não suportado |

Em sessões Wayland com XWayland disponível, o HoryNotes usa XWayland automaticamente para que o modo sempre no topo, o arraste da bolinha e o atalho global funcionem. Para voltar ao backend Wayland nativo:

```bash
HORYHOURS_NATIVE_WAYLAND=1 ./run.sh
```

# 🎮 Recursos (v0.6):

## <b>🪟 Nota e janela:</b>
- Uma bolinha `✦` que arrasta para qualquer lugar da tela e abre um editor escuro e compacto.
- Clique na bolinha, aperte `Enter` ou `Space` com ela em foco, ou use `Ctrl+Shift+Space` para abrir e fechar a nota.
- A janela pede para ficar sempre no topo e lembra a última posição e o tamanho.
- No Hyprland ela se fixa e sobe sobre jogos em fullscreen, incluindo Among Us, e foca na hora quando o ponteiro passa sobre a bolinha ou o painel.
- Animação suave de abrir, encolher e trocar de visualização. Use `HORYHOURS_REDUCED_MOTION=1` ou desligue as animações no GNOME para deixar toda transição instantânea.
- Redimensione a nota arrastando a alça no canto inferior direito ou com as setas quando a alça está em foco.
- `Ctrl+Alt+Shift+H` ou três cliques no título `HoryNotes` alternam o app no `Alt+Tab`.

## <b>📝 Escrita e arquivamento:</b>
- A nota atual é salva localmente enquanto você digita, sem servidor, conta ou telemetria.
- `Concluído` arquiva a nota como uma partida, começa outra e acende o anel verde da bolinha enquanto existe uma nota em andamento.
- O histórico guarda todas as notas arquivadas sem limite. Ele carrega em páginas de 40 com `Carregar mais`.
- Exporte uma partida como `.txt` ou `.hn`, ou todas as partidas em um único `.zip` com os dois formatos.
- Remover uma partida pede confirmação antes.
- O visualizador `.hn` embutido reproduz a linha do tempo de digitação com ▶/⏸, velocidade de `0.25×` a `16×` e uma barra de progresso que você pode arrastar.
- Use `☰ → Abrir .hn...` para inspecionar um arquivo `.hn` exportado. Arquivos no formato antigo abrem como texto somente leitura.
- Datas e nomes de arquivos exportados seguem o idioma selecionado.

## <b>✅ Guia de tarefas:</b>
- Uma referência rápida para todos os mapas: The Skeld, MIRA HQ, Polus, The Airship e The Fungle.
- No The Skeld, alterne entre tarefas por categoria e por sala.
- Nomes de tarefas, salas, categorias e avisos de tarefas visuais são traduzidos em inglês, português e espanhol.

## <b>🌍 Idiomas:</b>
- Inglês, português e espanhol são de primeira classe: rótulos da janela, menus, diálogos, dicas, nomes de acessibilidade, guias de tarefas e formatos de data.
- Escolha o idioma em `☰ → Idioma`. A escolha é salva e aplicada na hora, sem reiniciar.
- Na primeira execução o HoryNotes abre em português (pt-BR). A escolha fica salva e pode ser trocada a qualquer momento.

## <b>🪟 Um menu só:</b>
- O `☰` reúne `Histórico de partidas`, `Tarefas`, `Abrir .hn...` e o submenu `Idioma`.
- O menu funciona com mouse e teclado: `Tab` chega ao botão, `Space` abre, as setas navegam e `Enter` ativa.

## <b>🔒 Privacidade:</b>
- Notas, histórico e configurações ficam só no armazenamento local do Qt (`QSettings`).
- Sem conta, sem nuvem, sem requisições de rede em tempo de execução.

# 🎛️ Controles

| Controle | Ação |
| --- | --- |
| Clicar na bolinha `✦` | Abrir a nota |
| Arrastar a bolinha `✦` | Mover a janela |
| `Enter` ou `Space` na bolinha em foco | Abrir a nota |
| `Concluído` | Arquivar a nota atual e começar outra partida |
| `☰` | Abrir o menu de histórico, tarefas, arquivo `.hn` e idioma |
| `—` | Encolher de volta para a bolinha |
| `×` | Sair na tela de notas |
| `←` | Voltar para as notas a partir do histórico, tarefas ou visualizador `.hn` |
| `Esc` | Voltar para as notas, ou encolher a nota |
| Alça inferior direita | Redimensionar com o ponteiro, ou com as setas quando em foco |
| `Ctrl+Shift+Space` | Abrir ou fechar a nota globalmente em X11/XWayland; no Wayland nativo e no Windows enquanto o HoryNotes estiver em foco |
| `Ctrl+Alt+Shift+H` | Alternar o app no `Alt+Tab` |
| Três cliques em `HoryNotes` | O mesmo `Alt+Tab` sem o atalho |

# 📦 O formato `.hn`

O `.hn` é um texto UTF-8 portátil sem dependência de plataforma. Os exports usam quebra de linha `LF` no Linux e `CRLF` no Windows.

- `format: "horynotes.hn"`, `version: 3`.
- O documento guarda uma linha do tempo compacta de operações de edição (`t`, `pos`, `remove`, `insert`), além de `initialText`, `finalText`, `startedAt`, `savedAt` e `duration`.
- O visualizador reconstrói o texto aos poucos durante a reprodução e a rolagem.
- Arquivos v2 de snapshots e o formato antigo baseado em linhas continuam abrindo.

# 🎨 Identidade visual

A marca fica em [`assets/`](assets/):

| Arquivo | Uso |
| --- | --- |
| [`HoryNotes-Lockup.svg`](assets/HoryNotes-Lockup.svg) | Marca + wordmark `HORY NOTES` (1244×394) |
| [`HoryNotes-Logo.svg`](assets/HoryNotes-Logo.svg) | Só a marca: hexágono + estrela (356×394) |
| [`HoryNotes-Wordmark.svg`](assets/HoryNotes-Wordmark.svg) | Só o texto `HORY NOTES` (850×326) |
| [`HoryNotes-Icon.svg`](assets/HoryNotes-Icon.svg) | Ícone quadrado (434×434) para avatares |
| [`HoryNotes-Icon.ico`](assets/HoryNotes-Icon.ico) | Ícone 256×256 para atalhos do Windows |
| [`HoryNotes-Identity-Preview.png`](assets/HoryNotes-Identity-Preview.png) | Prévia das quatro variações |

Hexágono, estrela e wordmark usam khaki `#A99A7A`, na mesma família visual do HoryTools. Exports PNG transparentes de 2400 px acompanham a marca, o lockup e o wordmark; `HoryNotes-Icon-512.png` é a versão quadrada de 512 px.

Para regerar os assets: `python3 assets/generate-horynotes-logo.py`. O gerador reaproveita o módulo do gerador do HoryTools para sair com o hexágono e o `HORY` byte a byte idênticos aos do HoryTools — por isso espera essa pasta em `../assets/` relativa a `HoryTools/`. Os SVGs estão commitados; o gerador só é necessário quando algo muda.

# 🛠️ Desenvolvimento

Rode uma checagem rápida de inicialização sem deixar a janela aberta:

```bash
python3 horyhours_notes.py --smoke-test
```

Variáveis de ambiente úteis:

| Variável | Efeito |
| --- | --- |
| `HORYHOURS_REDUCED_MOTION=1` | Pula as animações de abrir, encolher e trocar de visualização |
| `HORYHOURS_NATIVE_WAYLAND=1` | Mantém o backend Wayland nativo do Qt em vez do XWayland |

O app inteiro é um arquivo só, `horyhours_notes.py`. Os textos da interface e os três catálogos do guia de tarefas ficam no início desse arquivo, em `_UI_STRINGS` e `TASK_TEXT`.

# 📄 Licença

Este projeto está licenciado sob a Licença Apache, Versão 2.0. Veja o arquivo [LICENSE](LICENSE) para os detalhes.
