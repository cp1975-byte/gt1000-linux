# GT-1000 Editor

🇬🇧 [English](README.md) · 🇵🇹 Português

Editor livre e open-source para **BOSS GT-1000 / GT-1000CORE**, feito para Linux e também disponível para Windows. Lê, edita e grava patches por MIDI SysEx, usando o mapa de endereços do documento oficial *MIDI Implementation* (GT-1000 v4.01 / GT-1000CORE v2.01).

> Projeto independente. Não é o BOSS Tone Studio e não tem ligação à BOSS/Roland. "BOSS" e "GT-1000" são marcas dos respetivos donos e só aparecem aqui para indicar compatibilidade.

![Captura do editor em modo demo](docs/screenshot.png)

![CTL/EXP](docs/ctl-exp.png)

## Funcionalidades

**Editor**
- Ecrã tipo pedaleira: cadeia de efeitos com pedais, LCD com número e nome do patch, botões rotativos (arrastar, roda do rato, setas, duplo clique para escrever o valor)
- Cadeia desenhada como um grafo do sinal: cada **DIV → MIX** divide-se em dois ramos paralelos (A em cima, B em baixo)
- Clicar num pedal seleciona-o, clicar de novo liga/desliga; **arrastar pedais com o rato para mudar a ordem**, incluindo para dentro e entre os ramos A/B
- Edição em tempo real de todos os blocos: COMP, DS1/2, AIRD Preamp 1/2, NS, EQ1–4, FX1–4 (os 34 tipos), Chorus, Delay1–4, Master Delay, Reverb, Pedal FX, Foot Volume, Send/Return, Looper, Speaker Sim, Divider/Mixer, Master
- Listas **USER / PRESET / PEDALBOARD**; o modo PEDALBOARD muda o CONTROL MODE e edita o pedalboard diretamente (só GT-1000)
- **WRITE / CLEAR** para qualquer memória de utilizador (com mudança de nome antes de gravar)
- **CTL/EXP**: CONTROL FUNCTION, MANUAL FUNCTION, ASSIGN 1–16, PATCH MIDI 1–4, CONTROL LED COLOR
- Separador **Sistema** (definições globais) e **Avançado** (qualquer bloco)

**Librarian**
- Até 30 livesets × 300 patches, guardados no computador
- **Importar da GT-1000** (os 250 patches de utilizador + PEDALBOARD) e **Exportar para a GT-1000**
- Arrastar para copiar, **Alt+arrastar para mover**, largar *em cima* de um patch para substituir ou *entre* patches para inserir; Shift/Ctrl+clique para seleção múltipla; tecla Delete; mudar nomes; reordenar livesets
- Arrastar patches do liveset para a lista da GT-1000 grava-os; arrastar da GT-1000 para um liveset faz cópia
- Duplo clique abre o patch no editor
- Livesets em ficheiros `.gt1000set.json`

**Menu**
- **ALL DATA BACKUP / RESTORE**: todos os patches de utilizador, PEDALBOARD e definições de sistema num só ficheiro

**Outros**
- Interface em inglês ou português (automático; seletor EN/PT no rodapé)
- Patches em `.gt1000.json` ou `.syx`
- **Modo Demo** com um GT-1000 simulado; Monitor MIDI

**Não disponível** (não está na documentação pública): IR Loader, BOSS TONE EXCHANGE, menu STOMPBOX e os formatos de ficheiro `.tsl` / `.alb` / `.stx` do Tone Studio.

## Instalação

Os pacotes ficam em [Releases](../../releases), gerados pelo GitHub Actions:

| Distribuição | Ficheiro | Instalar |
|---|---|---|
| Debian, Ubuntu, Mint, Pop!_OS | `.deb` | `sudo apt install ./gt1000-editor-*.deb` |
| Fedora, openSUSE, RHEL | `.rpm` | `sudo dnf install ./gt1000-editor-*.rpm` |
| Arch, Manjaro, EndeavourOS | `.pacman` | `sudo pacman -U gt1000-editor-*.pacman` |
| Arch (nativo, usa o `electron` do sistema) | `packaging/arch/PKGBUILD` | `make arch` |
| Qualquer distribuição | `.AppImage` | `chmod +x *.AppImage && ./gt1000-editor-*.AppImage` |
| Qualquer distribuição | `.tar.gz` | extrair e correr `./gt1000-editor` |
| Windows 10/11 | `…-setup-x64.exe` (ou `arm64`) | correr o instalador |
| Windows 10/11 | `…-portable-x64.exe` | correr diretamente, sem instalar |
| Sem instalar nada | `gt1000-editor.html` | abrir no Chromium ou no Chrome |

Há pacotes para x64 e arm64; o `.pacman` e o `.exe` portátil são só x64.

**Notas para Windows:** instala primeiro o *GT-1000 Driver* oficial da página de suporte da BOSS. O `.exe` não tem assinatura digital, por isso o SmartScreen pode mostrar “O Windows protegeu o seu PC” — carrega em *Mais informações* → *Executar mesmo assim*. Fecha o BOSS Tone Studio antes de ligar: no Windows, só um programa de cada vez pode usar a porta MIDI da pedaleira.

## Ligar a pedaleira

1. Liga o GT-1000 por USB e confirma que o Linux o vê como dispositivo MIDI:
   ```sh
   amidi -l     # deve aparecer algo como "GT-1000 MIDI 1"
   ```
   Se não aparecer, o kernel não está a reconhecer a ligação MIDI USB do GT-1000. Em alternativa, usa as fichas MIDI IN/OUT com um interface USB-MIDI.
2. Abre o editor. Normalmente as portas são detetadas sozinhas. Carrega em **Ligar**.
3. As alterações vão para o patch *temporário*. Para as guardares na pedaleira, usa **Gravar…**.

⚠️ Antes de gravar pela primeira vez, faz uma cópia de segurança dos teus patches.

**Problemas comuns**
- *O AppImage não abre no Ubuntu 24.04 ou mais recente* (erro de sandbox): corre-o com `./gt1000-editor-*.AppImage --no-sandbox`, ou instala o `.deb`.
- *Não aparecem portas MIDI*: confirma com `amidi -l` e `aconnect -l`. Depois de ligares o cabo, reabre o editor.
- *Sem resposta da pedaleira*: liga o **Monitor MIDI** e vê se aparecem mensagens `←`. Se o *device ID* do GT-1000 tiver sido mudado no menu MIDI, o editor deteta-o pela resposta de identificação.

## Compilar a partir do código

Precisas de Node.js 18 ou mais recente.

```sh
git clone https://github.com/cp1975-byte/gt1000-linux && cd gt1000-linux
make test          # gera dist/gt1000-editor.html e verifica o mapa de parâmetros
make run           # abre a app (Electron)
make deb           # ou: make rpm | make pacman | make appimage | make packages (todos)
make win           # instalador e .exe portátil para Windows (correr no Windows)
make arch          # pacote nativo Arch via makepkg
```

Os pacotes ficam em `release/`. Para o `.rpm` é preciso o `rpmbuild` (pacote `rpm-build` no Fedora, `rpm` no Debian/Ubuntu); é feito com um spec próprio em `packaging/rpm/`. Para o `.pacman` é preciso o `bsdtar` (pacote `libarchive-tools`).

### Publicar uma versão

Cada push para `main` compila todos os pacotes e atualiza automaticamente a release **v&lt;versão&gt;** (a versão do `package.json`). Para publicar uma versão nova:

```sh
npm version 0.2.0 --no-git-tag-version   # muda a versão no package.json
git commit -am "Release 0.2.0" && git push
```

Lembra-te de atualizar também `pkgver` em `packaging/arch/PKGBUILD`.

## Estrutura

```
src/app.html            interface e lógica (HTML/CSS/JS, sem dependências)
data/gt1000map.json     mapa de parâmetros (endereços, intervalos, rótulos)
scripts/build-html.mjs  junta os dois em dist/gt1000-editor.html
electron/main.js        janela desktop (só concede permissão MIDI/SysEx)
packaging/              .desktop, PKGBUILD do Arch e spec RPM
tools/                  regenerar o mapa a partir do PDF oficial
tests/                  verificação do mapa e teste de ponta a ponta (Playwright)
```

### Regenerar o mapa de parâmetros

O PDF da Roland **não** está incluído neste repositório. Descarrega-o da página de suporte do GT-1000 e corre:

```sh
tools/extract-map.sh GT-1000_GT-1000CORE_MIDI_Imple_eng12_W.pdf   # requer poppler-utils
```

## Estado

- Testado contra o simulador incluído (`tests/e2e_test.py`). **Ainda não foi testado com uma pedaleira real.** Relatórios com o Monitor MIDI ligado são muito bem-vindos.
- Os ficheiros `.tsl` do Tone Studio ainda não abrem.
- Alguns parâmetros (por exemplo, o TARGET dos Assigns) aparecem como valor interno, porque dependem de tabelas que o documento remete para outro sítio.

## Licença

[MIT](LICENSE)

