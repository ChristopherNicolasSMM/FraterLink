
<p align="center">
  <img src="assets\icons\fraterlink.png" alt="Frater Link" width="180">
</p>

<p align="center"><strong>FraterLink By Christopher N. S. M. Mauricio</strong></p>

</br>

# 🔗 FraterLink

Sistema de envio automático de felicitações de aniversário via Telegram para membros de lojas maçônicas e seus parentes. Genérico o suficiente para qualquer sociedade, fraternidade ou ordem.

---
</br>

## Download da Distribuição

> Clique no link abaixo e faça o download da aplicação, faça a extração do .zip na pasta que desejar, e crie um atalho pra aplicação.
> Após descompactar basta executar o arquivo FraterLink.exe e o sistema ira abrir. 
> Nosso sistema não necessita de instalação de enquadrando como portable e atendendo aos critérios de compliance.

<div align="center">

[![Download FraterLink](https://img.shields.io/badge/Download-FraterLink_v1.0-blue?style=for-the-badge&logo=windows)](dist/FraterLink_v1.0_Windows.zip)

</div>

**Detalhes:**
- 📦 Formato: ZIP (portátil)
- 💾 Tamanho: ~60 MB
- 🪟 Sistema: Windows 10/11
- 🚀 Sem instalação necessária


</br>

---

## 🚀 Instalação, sistema código fonte / Para Devs

### Pré-requisitos
- Python 3.10 ou superior
- pip

### Passos

```bash
# 1. Clone ou descompacte o projeto
unzip FraterLink.zip
cd FraterLink

# 2. Crie ambiente virtual (recomendado)
python -m venv venv

# 3. Ative o ambiente virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Instale as dependências
pip install -r requirements.txt

# 5. Configure as variáveis de ambiente
cp .env.example .env
# Edite o .env com seus dados (opcional — pode configurar pela interface)

# 6. Execute o sistema
python main.py
```

---

## ⚙️ Configuração do Bot do Telegram

### 1. Criar o Bot
1. Abra o Telegram e procure por **@BotFather**
2. Envie: `/newbot`
3. Escolha um nome: `FraterLink Bot` (qualquer nome)
4. Escolha um username: `fraterlink_bot` (deve terminar em `bot`)
5. **Copie o token** que o BotFather enviar — você precisará dele

### 2. Adicionar o Bot ao Grupo/Canal
1. Abra seu grupo ou canal no Telegram
2. Vá em **Configurações → Administradores → Adicionar Administrador**
3. Busque pelo username do seu bot e adicione-o
4. Certifique-se de que ele tem permissão para **enviar mensagens**

### 3. Obter o Group ID
1. Envie qualquer mensagem no grupo
2. Acesse no navegador:
   ```
   https://api.telegram.org/bot<SEU_TOKEN>/getUpdates
   ```
3. Procure por `"chat":{"id":-1001234567890}` — esse número (negativo) é o **Group ID**

---

## 🖥️ Como Usar

### Executando
```bash
python main.py
```

### Interface — Abas

| Aba | Função |
|-----|--------|
| 📊 **Dashboard** | Resumo: próximos aniversários, totais, botão de envio manual |
| 👥 **Membros** | Cadastro completo de membros (nome, cargo, sexo, aniversário) |
| 👨‍👩‍👧 **Parentes** | Cadastro de parentes vinculados a membros |
| ⚙️ **Configurações** | Token, Group ID, horário de envio, tema, modo simulação |
| 📋 **Logs** | Histórico de envios com status, exportação para CSV |

### Funcionalidades

- **Tema Dark/Light** — alternável nas configurações
- **Modo Simulação** — registra tudo nos logs sem enviar mensagens reais
- **Mensagem Personalizada** — cada membro/parente pode ter uma mensagem específica
- **5 Templates** — alternados automaticamente (round-robin)
- **Tratamento de parentesco** — converte automaticamente o grau de parentesco para tratamento fraternal (sobrinho, cunhada, etc)
- **Backup automático** — botão para criar cópia do banco com timestamp
- **Exportar logs** — salva histórico de envios em CSV

---

## 📁 Estrutura do Projeto

```
FraterLink/
├── main.py                         # Ponto de entrada
├── database/
│   ├── excel_handler.py            # Operações com Excel (banco de dados)
│   └── fraterlink_data.xlsx        # Criado automaticamente na primeira execução
├── telegram_bot/
│   └── bot_sender.py               # Envio de mensagens via Telegram
├── scheduler/
│   └── job_scheduler.py            # Agendamento diário
├── ui/
│   ├── main_window.py              # Interface Tkinter principal
│   ├── dark_theme.py               # Paleta de cores dark
│   └── light_theme.py              # Paleta de cores light
├── utils/
│   ├── relationship_handler.py     # Tradutor de parentesco
│   ├── message_templates.py        # 5 templates de mensagem
│   └── logger.py                   # Sistema de logs
├── .env.example                    # Exemplo de configuração
├── requirements.txt
└── README.md
```

---

## 📖 Regras de Tratamento de Parentesco

| Parentesco | Sexo | Tratamento |
|------------|------|------------|
| filho/filha | M | sobrinho |
| filho/filha | F | sobrinha |
| esposo/esposa | F | cunhada |
| esposo/esposa | M | cunhado |
| irmão/irmã | M | irmão |
| irmão/irmã | F | irmã |
| pai | M | tio |
| mãe | F | tia |

---

## 🔧 Variáveis de Ambiente (.env)

```env
TELEGRAM_BOT_TOKEN=seu_token_aqui
TELEGRAM_GROUP_ID=-1001234567890
NOME_LOJA=Loja Fraternidade Universal
HORARIO_ENVIO=08:00
TEMA_INTERFACE=dark
```

> As variáveis do `.env` são aplicadas apenas uma vez na primeira execução, se os campos ainda estiverem vazios. Configurações salvas pela interface têm prioridade.

---

## 🐛 Problemas Comuns

**"Bot token inválido"**
→ Verifique se copiou o token completo do @BotFather (formato: `123456789:ABC...`)

**"Chat not found"**
→ O bot não está no grupo, ou o Group ID está incorreto (deve ser negativo para grupos)

**"Permission denied" no Excel**
→ Feche o arquivo `fraterlink_data.xlsx` se estiver aberto no Excel

**Agendador não dispara**
→ O programa precisa estar aberto no horário configurado. Para produção, use Task Scheduler (Windows) ou cron (Linux) para manter o processo ativo.

---

## 📄 Licença

MIT — use livremente para qualquer loja, ordem ou fraternidade.