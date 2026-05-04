<div align="center">

# 🎥 Monitor de Presença

**Sistema de monitoramento de presença em tempo real com reconhecimento facial**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![MySQL](https://img.shields.io/badge/MySQL-8.0+-4479A1?logo=mysql&logoColor=white)](https://mysql.com)
[![Built with Claude AI](https://img.shields.io/badge/Built%20with-Claude%20AI-D97706?logo=anthropic&logoColor=white)](https://claude.ai)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> Projeto desenvolvido com auxílio de **Inteligência Artificial (Claude — Anthropic)** como parte de um estudo acadêmico sobre automação, visão computacional e desenvolvimento web moderno.

</div>

---

## 📋 Sobre o Projeto

O **Monitor de Presença** é um sistema completo de controle de presença que utiliza reconhecimento facial em tempo real via webcam. Através de um dashboard web moderno, é possível:

- Detectar e identificar pessoas automaticamente pela câmera
- Registrar logs de presença com data, hora e confiança da detecção
- Capturar snapshots automáticos dos rostos detectados
- Gerar relatórios e gráficos de atividade
- Cadastrar usuários via câmera ou upload de fotos

---

## ✨ Funcionalidades

| Funcionalidade | Descrição |
|---|---|
| 📸 Detecção em tempo real | Reconhecimento facial via webcam com WebSocket |
| 👤 Cadastro de usuários | Via câmera ao vivo ou upload de fotos |
| 📊 Dashboard completo | Gráficos de linha do tempo, presença e status |
| 🗂️ Logs detalhados | Histórico filtrável com exportação CSV |
| 🖼️ Galeria de snapshots | Lightbox com navegação por teclado |
| 🌙 Dark / Light mode | Tema alternável com persistência |
| 📱 Design responsivo | Adaptável para desktop e mobile |
| 🔒 Thread-safe no Apple Silicon | Executor dedicado para dlib / ANE |

---

## 🛠️ Tecnologias

**Backend**
- [FastAPI](https://fastapi.tiangolo.com/) — API REST + WebSocket
- [face_recognition](https://github.com/ageitgey/face_recognition) — Reconhecimento facial (dlib)
- [OpenCV](https://opencv.org/) — Captura e processamento de vídeo
- [SQLAlchemy](https://sqlalchemy.org/) — ORM para MySQL
- [Uvicorn](https://www.uvicorn.org/) — Servidor ASGI

**Frontend**
- HTML5 + CSS3 + JavaScript puro
- [Chart.js](https://www.chartjs.org/) — Gráficos interativos
- Google Fonts + Material Icons

---

## 📁 Estrutura do Projeto

```
monitor-presenca/
├── backend/
│   ├── main.py            # FastAPI app + WebSocket + pipeline de detecção
│   ├── face_service.py    # Reconhecimento facial (thread-safe)
│   ├── camera_service.py  # Captura de vídeo via OpenCV
│   ├── config.py          # Configurações via variáveis de ambiente
│   ├── database.py        # Conexão SQLAlchemy
│   ├── models.py          # Modelos ORM (usuarios, logs, snapshots)
│   ├── schemas.py         # Schemas Pydantic
│   ├── requirements.txt   # Dependências Python
│   ├── .env.example       # Modelo de variáveis de ambiente
│   ├── run.py             # Script de inicialização
│   └── routers/
│       ├── users.py       # Cadastro e gerenciamento de usuários
│       ├── logs.py        # Consulta e exportação de logs
│       ├── snapshots.py   # Gerenciamento de snapshots
│       └── stats.py       # Estatísticas para os gráficos
├── frontend/
│   ├── index.html         # Dashboard principal
│   └── js/
│       ├── app.js         # Lógica WebSocket, detecção, UI, tabs
│       └── charts.js      # Configuração e atualização dos gráficos
├── database/
│   └── schema.sql         # Script SQL para criação manual das tabelas
├── snapshots/             # Imagens capturadas (gerado automaticamente)
├── logs/                  # Logs de sistema (gerado automaticamente)
└── README.md
```

---

## ⚙️ Instalação

### Pré-requisitos

| Ferramenta | Versão | Download |
|---|---|---|
| Python | 3.10+ | [python.org](https://python.org/downloads) |
| MySQL Server | 8.0+ | [mysql.com](https://dev.mysql.com/downloads/) |
| CMake | qualquer | via gerenciador de pacotes |

---

### 🍎 macOS

#### 1. Instalar dependências do sistema

```bash
# Instalar Homebrew (se ainda não tiver)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Dependências necessárias para compilar o dlib
brew install cmake pkg-config openblas

# MySQL (se não tiver instalado)
brew install mysql
brew services start mysql
```

#### 2. Clonar o repositório

```bash
git clone https://github.com/SEU_USUARIO/monitor-presenca.git
cd monitor-presenca
```

#### 3. Criar e ativar ambiente virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### 4. Instalar dependências Python

```bash
pip install --upgrade pip
pip install -r backend/requirements.txt
```

> ⚠️ A compilação do `dlib` pode levar **5–10 minutos** na primeira instalação.

#### 5. Configurar variáveis de ambiente

```bash
cp backend/.env.example backend/.env
nano backend/.env   # edite com seus dados de banco
```

#### 6. Iniciar o servidor

```bash
python -m backend.run
```

---

### 🪟 Windows

#### 1. Instalar dependências do sistema

- **Python 3.10+** → [python.org/downloads](https://python.org/downloads)  
  ✅ Marque **"Add Python to PATH"** durante a instalação

- **CMake** → [cmake.org/download](https://cmake.org/download) ou via winget:
  ```powershell
  winget install cmake
  ```

- **Visual Studio Build Tools** (necessário para compilar dlib):  
  [Baixar Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)  
  Durante a instalação, selecione **"Desenvolvimento para desktop com C++"**

- **MySQL 8.0** → [dev.mysql.com/downloads/installer](https://dev.mysql.com/downloads/installer/)

#### 2. Clonar o repositório

```powershell
git clone https://github.com/SEU_USUARIO/monitor-presenca.git
cd monitor-presenca
```

#### 3. Criar e ativar ambiente virtual

```powershell
python -m venv .venv
.venv\Scripts\activate
```

#### 4. Instalar dependências Python

```powershell
pip install --upgrade pip
pip install cmake
pip install dlib
pip install -r backend/requirements.txt
```

> ⚠️ Se a instalação do `dlib` falhar, use a versão pré-compilada:
> ```powershell
> pip install dlib-bin
> ```

#### 5. Configurar variáveis de ambiente

```powershell
copy backend\.env.example backend\.env
notepad backend\.env   # edite com seus dados de banco
```

#### 6. Iniciar o servidor

```powershell
python -m backend.run
```

---

## 🔧 Variáveis de Ambiente

Edite o arquivo `backend/.env` com suas configurações:

```env
# Banco de Dados MySQL
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=sua_senha_aqui
DB_NAME=presenca_db

# Câmera (0 = câmera padrão; mude se tiver múltiplas câmeras)
CAMERA_INDEX=0

# Reconhecimento Facial (0.0 a 1.0; menor = mais exigente)
CONFIDENCE_THRESHOLD=0.55

# Servidor
HOST=0.0.0.0
PORT=8000
```

---

## 🚀 Usando o Sistema

Após iniciar o servidor, acesse **http://localhost:8000** no navegador.

### Abas do Dashboard

| Aba | Função |
|---|---|
| **Início** | Câmera ao vivo + gráficos + snapshots recentes |
| **Logs** | Histórico completo de detecções com filtros |
| **Snapshots** | Galeria de imagens capturadas (lightbox) |
| **Usuários** | Gerenciamento de pessoas cadastradas |

### Atalhos de Teclado

| Tecla | Ação |
|---|---|
| `1` / `2` / `3` / `4` | Navegar entre abas |
| `N` | Abrir cadastro de usuário |
| `←` / `→` | Navegar no lightbox |
| `Esc` | Fechar modal / lightbox |

### Cadastrar Usuário

1. Clique no ícone **＋pessoa** (canto superior direito) ou pressione `N`
2. Digite o nome completo
3. Escolha: **Capturar pela Câmera** ou **Enviar Foto**
4. Aguarde a confirmação

---

## 📡 API REST

Documentação interativa disponível em: **http://localhost:8000/docs**

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/health` | Status do sistema |
| `GET` | `/usuarios/` | Listar usuários ativos |
| `POST` | `/usuarios/cadastrar-camera` | Cadastrar via câmera |
| `POST` | `/usuarios/cadastrar-imagem` | Cadastrar via upload |
| `DELETE` | `/usuarios/{id}` | Remover usuário |
| `GET` | `/logs/` | Listar logs (filtros via query params) |
| `GET` | `/logs/exportar-csv` | Exportar logs em CSV |
| `GET` | `/snapshots/` | Listar snapshots |
| `GET` | `/snapshots/{id}/imagem` | Obter imagem |
| `GET` | `/stats/` | Estatísticas para gráficos |
| `WS` | `/ws` | Stream de vídeo + detecção |

---

## 🐛 Solução de Problemas

<details>
<summary><b>CMake não encontrado</b></summary>

**macOS:**
```bash
brew install cmake
```

**Windows:**
```powershell
winget install cmake
# reinicie o terminal após instalar
```
</details>

<details>
<summary><b>Erro ao compilar dlib (Windows)</b></summary>

Instale o Visual Studio Build Tools com o componente **"Desenvolvimento para desktop com C++"**.  
Ou use a versão pré-compilada:
```powershell
pip install dlib-bin
```
</details>

<details>
<summary><b>Câmera não abre</b></summary>

- Verifique se outro app está usando a câmera
- Tente `CAMERA_INDEX=1` no `.env`
- **macOS:** Ajustes → Privacidade → Câmera → permita o Terminal
- **Windows:** Ajustes → Privacidade → Câmera → permita o Python
</details>

<details>
<summary><b>Erro de conexão com MySQL</b></summary>

- Confirme que o MySQL está rodando:
  - macOS: `brew services list | grep mysql`
  - Windows: abra o **Services** e verifique "MySQL80"
- Verifique usuário e senha no `.env`
- Teste a conexão no MySQL Workbench antes de iniciar
</details>

<details>
<summary><b>Servidor cai ao cadastrar usuário (macOS Apple Silicon)</b></summary>

Este problema é causado por concorrência no Apple Neural Engine (ANE) ao usar dlib.  
Já está corrigido na versão atual com `ThreadPoolExecutor(max_workers=1)` no `face_service.py`.  
Certifique-se de que está usando a versão mais recente do repositório.
</details>

---

## 🤖 Sobre o Uso de Inteligência Artificial

Este projeto foi **desenvolvido com auxílio ativo de IA** — especificamente o modelo **Claude (Anthropic)**.

A IA foi utilizada para:
- Arquitetura do sistema (FastAPI + WebSocket + face_recognition)
- Correção de bugs críticos (crash do dlib no Apple Silicon M4)
- Design e implementação do dashboard (CSS, JS, UX/UI)
- Escrita e revisão do código backend (Python, SQLAlchemy)
- Criação desta documentação

> O uso de IA não diminui a autoria do projeto — todas as decisões de produto, requisitos e validação foram feitas pelo desenvolvedor. A IA funcionou como uma ferramenta de aceleração e aprendizado.

---

## 📄 Licença

Distribuído sob a licença **MIT**. Veja [LICENSE](LICENSE) para mais informações.

---

<div align="center">

Feito com 💙 e IA · **Rafael Berton Martins**

</div>
