# HoryNotes

Versão atual: `0.5`.

![HoryNotes](assets/HoryNotes-Lockup.svg)

Uma nota rápida para Linux e Windows em formato de bolinha com o símbolo `✦`.
Ela solicita ficar no topo quando o compositor permitir, abre um editor compacto
em tons escuros suaves ao clicar, anima a expansão/encolhimento e salva o texto
localmente.

## Rodar

No Linux:

```bash
./run.sh
```

Ou direto:

```bash
python3 horyhours_notes.py
```

O app pode ser encerrado normalmente com `Ctrl+C` quando iniciado por `./run.sh`.

No Windows, use `run.bat` (Prompt de Comando ou duplo clique) ou direto:

```bat
py -3 horyhours_notes.py
```

## Instalar

No Linux, instala em `~/.local/share/horynotes`, cria o comando `horynotes`,
instala os ícones e atualiza `~/.local/share/applications/horynotes.desktop`:

```bash
curl -fsSL https://raw.githubusercontent.com/horizzon3507/HoryNotes/main/install.sh | bash
```

No Windows (PowerShell), instala em `%LOCALAPPDATA%\HoryNotes`, instala o
ícone e cria atalhos no Menu Iniciar e na Área de Trabalho. Se o Python 3 não
estiver instalado, o script instala automaticamente via `winget` ou pelo
instalador oficial:

```powershell
irm https://raw.githubusercontent.com/horizzon3507/HoryNotes/main/install.ps1 | iex
```

Em sessões Wayland com XWayland disponível, o app usa XWayland automaticamente
para que o modo sempre no topo, o arraste da bolinha e o atalho global possam
funcionar. Para voltar ao backend Wayland nativo, use
`HORYHOURS_NATIVE_WAYLAND=1 ./run.sh`.
Para reduzir movimentos, use `HORYHOURS_REDUCED_MOTION=1 ./run.sh`.

No Hyprland, o app fixa a própria janela (`pin`) e a traz para o topo
(`alterzorder`) via `hyprctl`, inclusive sobre jogos em fullscreen como Among Us,
e reaplica isso quando a janela entra/sai de fullscreen ou troca de foco.
Passar o mouse sobre a bolinha ou sobre o painel aberto também foca a janela na
hora (`focuswindow`), sem precisar de `Alt+Tab`.

### Dependências

Se o PyQt6 não estiver instalado:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python horyhours_notes.py
```

No Windows:

```bat
py -3 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
run.bat
```

O `.hn` é texto UTF-8 sem dependência de plataforma: os exports usam `LF` no
Linux e `CRLF` no Windows. O formato é um JSON compacto (`format: "horynotes.hn"`,
`version: 3`) com uma linha do tempo de operações (`pos`, `remove`, `insert`); o
visualizador reconstrói o texto e controla a velocidade da reprodução. Arquivos
v2 (snapshots) e do formato antigo continuam abrindo.

## Controles

- arraste a bolinha `✦` para reposicionar; o anel verde indica uma partida com
  nota em andamento;
- clique na bolinha para abrir;
- use `Concluído` ao lado de HoryNotes para arquivar a nota da partida e começar
  outra; ele só fica disponível com texto no editor;
- use `◷` para consultar as notas arquivadas sem limite, exportar cada uma como
  `.txt` ou `.hn` (linha do tempo do texto) ou todas em um arquivo `.zip`; o
  histórico abre dentro da mesma janela;
- use `Ver .hn` no histórico para abrir o visualizador interno: ▶/⏸, velocidade
  de `0.25×` a `16×` e barra de progresso para avançar/voltar a qualquer momento;
- o histórico carrega em páginas de 40 partidas com o botão `Carregar mais`;
- use `⋯ → Abrir .hn...` para visualizar um arquivo `.hn` exportado; arquivos no
  formato antigo abrem como texto somente leitura;
- use `☷` para consultar as tarefas dentro da mesma janela; o seletor no topo
  abre sempre em The Skeld e também inclui MIRA HQ, Polus, The Airship e The
  Fungle;
- no The Skeld, alterne entre categoria e sala; em painéis estreitos, Histórico
  e Tarefas ficam no menu `⋯`;
- no histórico ou nas tarefas, o botão `×` vira `←` para voltar às notas (e
  `Esc` também volta);
- passar o mouse sobre a bolinha ou sobre o painel foca a janela imediatamente,
  inclusive sobre um jogo em fullscreen no Hyprland;
- use o botão de minimizar `—` ou `Esc` para encolher novamente;
- use o botão de fechar `×` (na tela de notas) para sair;
- `Ctrl+Shift+Space` abre/fecha a nota globalmente em X11/XWayland; no Wayland
  nativo e no Windows, ele funciona enquanto o HoryNotes estiver em foco devido
  às restrições de segurança do compositor/sistema.
- `Ctrl+Alt+Shift+H` alterna a presença no `Alt+Tab`; três cliques em `HoryNotes`
  fazem a mesma alternância.

As notas e o histórico ficam no armazenamento local do Qt (`QSettings`), sem
servidor. A posição e o tamanho da janela são restaurados ao reabrir, e cancelar
um diálogo de exportação não fecha o app.

## Identidade visual

A marca fica em [`assets/`](assets/):

| Arquivo | Uso |
|---|---|
| [`HoryNotes-Lockup.svg`](assets/HoryNotes-Lockup.svg) | marca + wordmark `HORY NOTES` (1244×394) |
| [`HoryNotes-Logo.svg`](assets/HoryNotes-Logo.svg) | só a marca: hexágono + estrela (356×394) |
| [`HoryNotes-Wordmark.svg`](assets/HoryNotes-Wordmark.svg) | só o texto `HORY NOTES` (850×326) |
| [`HoryNotes-Icon.svg`](assets/HoryNotes-Icon.svg) | ícone quadrado (434×434), para avatar |
| [`HoryNotes-Icon.ico`](assets/HoryNotes-Icon.ico) | ícone 256×256 para atalhos do Windows |
| [`HoryNotes-Identity-Preview.png`](assets/HoryNotes-Identity-Preview.png) | prévia das quatro variações |

Hexágono, estrela e wordmark em khaki `#A99A7A`, na família visual do HoryTools.
Exports PNG transparentes de 2400 px acompanham a marca, lockup e wordmark;
`HoryNotes-Icon-512.png` é a versão quadrada de 512 px.

Para regerar os assets: `python3 assets/generate-horynotes-logo.py`.
O gerador reaproveita o módulo do gerador do HoryTools (`generate-horytools-logo.py`)
para sair com o hexágono e o `HORY` byte a byte idênticos aos do HoryTools —
por isso ele espera essa pasta em `../assets/` (relativa a `HoryTools/`).
Os SVGs já prontos estão commitados; o gerador é necessário só para mudar algo.
