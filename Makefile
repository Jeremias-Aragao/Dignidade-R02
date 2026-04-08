.PHONY: help install dev test clean

help:
	@echo "Dignidade em Ação - Comandos disponíveis:"
	@echo ""
	@echo "  make install    - Instalar dependências"
	@echo "  make dev        - Rodar servidor de desenvolvimento"
	@echo "  make test       - Rodar testes"
	@echo "  make clean      - Limpar cache e arquivos temporários"

install:
	pip install -r requirements.txt

dev:
	source venv/bin/activate 2>/dev/null || true && python app.py

test:
	@echo "Testes não configurados ainda"

clean:
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete
	find . -type d -name '.pytest_cache' -delete
	rm -rf build/ dist/ *.egg-info/

dev-install: install
	@echo "✓ Ambiente pronto para desenvolvimento"
	@echo ""
	@echo "Para rodar a aplicação, execute:"
	@echo "  source venv/bin/activate"
	@echo "  python app.py"
	@echo ""
	@echo "Ou use:"
	@echo "  make dev"
