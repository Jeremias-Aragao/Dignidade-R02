#!/bin/bash

# Script para rodar servidor Flask em desenvolvimento

set -e

VENV_DIR="venv"

# Criar venv se não existir
if [ ! -d "$VENV_DIR" ]; then
    echo "🔧 Criando ambiente virtual..."
    python3 -m venv "$VENV_DIR"
fi

# Ativar venv
source "$VENV_DIR/bin/activate"

# Instalar/atualizar dependências se requirements.txt foi modificado
if [ requirements.txt -nt "$VENV_DIR/pyvenv.cfg" ]; then
    echo "📦 Atualizando dependências..."
    pip install -r requirements.txt
fi

# Rodar Flask
echo "🚀 Iniciando servidor Flask..."
python app.py
