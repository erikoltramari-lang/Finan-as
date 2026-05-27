# Gerenciador de Atalhos para WhatsApp (Windows)

Aplicativo em **Python + customtkinter** para expandir comandos como `/1`, `/2`, `/3` em mensagens prontas, com digitação simulada.

## Recursos

- Cadastro de atalhos com:
  - comando
  - mensagem
  - ativo/inativo
- Botões para adicionar, editar, excluir e salvar.
- Monitoramento global do teclado.
- Configuração de:
  - delay mínimo por caractere
  - delay máximo por caractere
  - delay antes de enviar Enter
  - envio automático com Enter (ligado/desligado)
- Persistência em `config.json`.

## Estrutura do projeto

- `main.py`
- `config_manager.py`
- `hotkey_engine.py`
- `requirements.txt`
- `README.md`

## Requisitos

- Windows 10/11
- Python 3.10+

## Instalação

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Execução

```bash
python main.py
```

## Como usar

1. Abra o app.
2. Cadastre atalhos (`/1`, `/2`, etc.) com suas mensagens.
3. Ajuste delays e envio automático.
4. Clique em **Salvar configurações**.
5. Clique em **Iniciar monitoramento**.
6. Em qualquer campo de texto (incluindo WhatsApp Web/App), digite um comando cadastrado.
7. O comando será apagado e substituído pela mensagem configurada.

> Observação: em alguns cenários no Windows, pode ser necessário executar como administrador para captura global de teclado funcionar em apps elevados.

## Gerar executável (.exe) com PyInstaller

### 1) Instale dependências

```bash
pip install -r requirements.txt
```

### 2) Gere o executável

```bash
pyinstaller --noconfirm --onefile --windowed --name WhatsAppShortcutManager main.py
```

### 3) Saída

O `.exe` será gerado em:

- `dist\WhatsAppShortcutManager.exe`

### 4) Dica (opcional)

Para incluir ícone:

```bash
pyinstaller --noconfirm --onefile --windowed --name WhatsAppShortcutManager --icon app.ico main.py
```

## Observações técnicas

- Captura global: `keyboard`.
- Simulação de digitação: `pyautogui`.
- A biblioteca `pynput` está no projeto como alternativa futura.
