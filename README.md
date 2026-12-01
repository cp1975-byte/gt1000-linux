# GT-1000 Editor

Editor livre e open-source para **BOSS GT-1000 / GT-1000CORE**, feito para Linux. Lê, edita e grava patches por MIDI SysEx, usando o mapa de endereços do documento oficial *MIDI Implementation* (GT-1000 v4.01 / GT-1000CORE v2.01).

> Projeto independente. Não é o BOSS Tone Studio e não tem ligação à BOSS/Roland. "BOSS" e "GT-1000" são marcas dos respetivos donos e só aparecem aqui para indicar compatibilidade.

![Captura do editor em modo demo](docs/screenshot.png)

## Funcionalidades

- Interface tipo pedaleira: cadeia de efeitos com pedais (interruptor em cada um), ecrã LCD com número e nome do patch, botões rotativos (arrastar, roda do rato, setas, duplo clique para escrever o valor)
- Mudar a ordem da cadeia e ligar/desligar blocos
- Edição em tempo real de todos os blocos: COMP, DS1/2, AIRD Preamp 1/2, NS, EQ1–4, FX1–4 (os 34 tipos), Chorus, Delay1–4, Master Delay, Reverb, Pedal FX, Foot Volume, Send/Return, Looper, Speaker Sim, Divider/Mixer, Master, Assigns 1–16, LEDs
- Lista dos 250 patches de utilizador; clicar num patch seleciona-o na pedaleira
- Gravação numa memória de utilizador, com verificação
- Guardar e abrir patches em `.gt1000.json` e em `.syx`
- Separador **Sistema** (definições globais) e separador **Avançado** (acesso a qualquer bloco)
- **Modo Demo** com um GT-1000 simulado, para experimentar sem a pedaleira
- Monitor MIDI para diagnóstico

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
| Sem instalar nada | `gt1000-editor.html` | abrir no Chromium ou no Chrome |

Há pacotes para x64 e arm64; o `.pacman` é só x64.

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
make arch          # pacote nativo Arch via makepkg
```

Os pacotes ficam em `release/`. Para gerar o `.rpm` é preciso o `rpmbuild` (pacote `rpm-build` no Fedora, `rpm` no Debian/Ubuntu); o `.rpm` é feito com um spec próprio em `packaging/rpm/`, e para o `.pacman` é preciso o `bsdtar` (pacote `libarchive-tools`).

### Publicar uma versão

```sh
npm version 0.2.0           # atualiza package.json e cria a tag v0.2.0
git push --follow-tags      # o GitHub Actions constrói e publica a Release
```

Lembra-te de atualizar também `pkgver` em `packaging/arch/PKGBUILD`.

## Estrutura

```
src/app.html            interface e lógica (HTML/CSS/JS, sem dependências)
data/gt1000map.json     mapa de parâmetros (endereços, intervalos, rótulos)
scripts/build-html.mjs  junta os dois em dist/gt1000-editor.html
electron/main.js        janela desktop (só concede permissão MIDI/SysEx)
packaging/              .desktop e PKGBUILD do Arch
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

---

**English:** Free, open-source patch editor for the BOSS GT-1000/GT-1000CORE on Linux, built on the official MIDI Implementation address map. Desktop builds (deb, rpm, pacman, AppImage, tar.gz) come from Electron via GitHub Actions; there is also a single-file HTML version that runs in Chromium (Web MIDI). It has not been tested on real hardware yet, so feedback is welcome.
