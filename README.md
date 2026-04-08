# Dignidade em Ação

Plataforma para gerenciamento de voluntários e doações.

## Instalação Local

### Pré-requisitos
- Python 3.11+
- pip

### Setup

1. Clone o repositório:
```bash
git clone <seu-repositorio>
cd dignidade
```

2. Crie um ambiente virtual:
```bash
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Configure as variáveis de ambiente:
```bash
cp .env.example .env
# Edite .env com suas configurações se necessário
```

5. Execute a aplicação:
```bash
python app.py
```

A aplicação estará disponível em `http://localhost:5000`

## Deploy

### Com Heroku

1. Instale o Heroku CLI
2. Faça login: `heroku login`
3. Crie uma app: `heroku create seu-app-name`
4. Deploy:
```bash
git push heroku main
```

### Com Git
```bash
git add .
git commit -m "Sua mensagem"
git push origin main
```

## Estrutura do Projeto

```
├── app.py                 # Aplicação principal
├── requirements.txt       # Dependências Python
├── SQL_MIGRATIONS.sql     # Migrações do banco
├── static/               # Arquivos estáticos (CSS, JS)
├── templates/            # Templates HTML
└── instance/             # Banco de dados (auto-criado)
```

## Banco de Dados

O projeto usa SQLite com Supabase para armazenamento em nuvem.

## Credenciais Padrão

- Usuário admin: `admin`
- Senha: `proj.inter`

⚠️ **Altere essas credenciais em produção!**
