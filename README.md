# Trabalho de estatística (U3)
Como os parâmetros físicos e de controle pós-colheita (umidade, quantidade de defeitos e altitude de cultivo) influenciam na pontuação final de qualidade (`total_cup_points`) do café?

## Requisitos

O Python e o R devem estar instalados no seu computador.
Para instalar o Python, siga este tutorial: [Clique aqui](https://hub.asimov.academy/tutorial/como-instalar-python-um-guia-completo-para-iniciantes/) <br>
Para instalar o R, siga este tutorial: [Clique aqui](https://www.hashtagtreinamentos.com/instalar-o-r-e-rstudio-r) (não é necessário instalar o RStudio)

## Como executar

Abra o aplicativo `Terminal` e siga os seguintes passos:

1. Entrar na `venv`:

* Windows:
```bash
python -m venv .cafe
.cafe\Scripts\activate
pip install -r requirements.txt
```

* MacOS / Linux:
```bash
python -m venv .cafe
source .cafe/bin/activate
pip install -r requirements.txt
```

2. Executar o arquivo Python:

```bash
python analise_cafe.py
```

3. Executar o arquivo R:
```bash
Rscript analise_cafe.R
```