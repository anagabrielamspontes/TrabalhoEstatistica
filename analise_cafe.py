"""
Trabalho de Estatística — Qualidade do café
Pergunta: Como umidade, quantidade de defeitos e altitude de cultivo
influenciam a pontuação final (total_cup_points)?

Parte em Python: limpeza, análise descritiva, gráficos e ajuste do modelo.
Gera também 'cafe_limpo.csv', que o script em R usa.
"""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots
import statsmodels.formula.api as smf
from scipy import stats

# Imagens exportadas com o kaleido (pip install plotly kaleido)
pio.templates.default = "plotly_white"
FIG = "figuras/"
AZUL, VERMELHO = "steelblue", "firebrick"

def salvar(fig, nome, largura, altura):
    """Salva o gráfico em PNG (para o relatório) e em HTML (interativo)."""
    fig.update_layout(width=largura, height=altura, margin=dict(l=60, r=30, t=50, b=60))
    fig.write_image(f"{FIG}{nome}.png", scale=2)

# ------------------------------------------------------------------
# 1. Leitura e limpeza
# ------------------------------------------------------------------
bruto = pd.read_csv("bases/coffee_ratings.csv")

cols = ["total_cup_points", "moisture", "category_one_defects",
        "category_two_defects", "quakers", "altitude_mean_meters", "species"]
cafe = bruto[cols].copy()
n0 = len(cafe)

# Cada filtro é justificado no relatório:
cafe = cafe[cafe.species == "Arabica"]               # Robusta usa outra escala de avaliação (n = 28)
cafe = cafe[cafe.total_cup_points > 0]               # 1 registro com nota 0 (erro de digitação)
cafe = cafe[cafe.moisture > 0]                       # umidade 0 = não medida (264 registros)
cafe = cafe[cafe.altitude_mean_meters.between(100, 3500)]  # remove NA e erros (ex.: 1 m, 190164 m)
cafe = cafe.dropna()

# Variáveis em unidades mais fáceis de interpretar
cafe["umidade"] = cafe.moisture * 100                # em %
cafe["altitude"] = cafe.altitude_mean_meters / 100   # em centenas de metros
cafe = cafe.rename(columns={"total_cup_points": "pontuacao",
                            "category_one_defects": "defeitos_cat1",
                            "category_two_defects": "defeitos_cat2"})
cafe = cafe[["pontuacao", "umidade", "defeitos_cat1", "defeitos_cat2",
             "quakers", "altitude"]]
print(f"Observações: {n0} no banco original -> {len(cafe)} após a limpeza")
cafe.to_csv("bases/cafe_limpo.csv", index=False)

rotulos = {"pontuacao": "Pontuação total",
           "umidade": "Umidade (%)",
           "defeitos_cat1": "Defeitos categoria 1",
           "defeitos_cat2": "Defeitos categoria 2",
           "quakers": "Quakers (grãos imaturos)",
           "altitude": "Altitude (centenas de m)"}

# ------------------------------------------------------------------
# 2. Análise descritiva
# ------------------------------------------------------------------
tab1 = cafe.agg(["mean", "std", "median", "min", "max"]).T
tab1.columns = ["Média", "Desvio Padrão", "Mediana", "Mínimo", "Máximo"]
tab1.index = [rotulos[c] for c in tab1.index]
print("\nTabela 1 — Descritiva\n", tab1.round(2))
tab1.round(2).to_csv("tabelas/tabela1_descritiva.csv")

tab2 = cafe.corr()["pontuacao"].drop("pontuacao").round(2)
print("\nTabela 2 — Correlação com a pontuação\n", tab2)

# 2.1 Histograma (densidade) + curva de densidade da variável resposta
kde = stats.gaussian_kde(cafe.pontuacao)
xs = np.linspace(cafe.pontuacao.min(), cafe.pontuacao.max(), 300)
fig = px.histogram(cafe, x="pontuacao", nbins=30, histnorm="probability density",
                   color_discrete_sequence=[AZUL])
fig.update_traces(marker_line_color="white", marker_line_width=1)
fig.add_scatter(x=xs, y=kde(xs), mode="lines", line=dict(color="black", width=2),
                showlegend=False)
fig.update_layout(xaxis_title="Pontuação total (total_cup_points)", yaxis_title="Densidade")
salvar(fig, "01_histograma_pontuacao", 750, 420)

# 2.2 Boxplots de todas as variáveis (escalas diferentes -> um painel cada)
fig = make_subplots(rows=2, cols=3, subplot_titles=[rotulos[c] for c in cafe.columns])
for i, c in enumerate(cafe.columns):
    fig.add_trace(go.Box(y=cafe[c], name="", marker_color=AZUL, marker_size=3,
                         showlegend=False), row=i // 3 + 1, col=i % 3 + 1)
salvar(fig, "02_boxplots", 1100, 650)

# 2.3 Dispersão de cada explicativa contra a pontuação, com reta de regressão
expl = ["umidade", "defeitos_cat1", "defeitos_cat2", "quakers", "altitude"]
fig = make_subplots(rows=2, cols=3, subplot_titles=[f"r = {tab2[c]:.2f}" for c in expl],
                    horizontal_spacing=0.08, vertical_spacing=0.15)
for i, c in enumerate(expl):
    r, col = i // 3 + 1, i % 3 + 1
    fig.add_trace(go.Scatter(x=cafe[c], y=cafe.pontuacao, mode="markers",
                             marker=dict(color=AZUL, size=5, opacity=.4),
                             showlegend=False), row=r, col=col)
    b1, b0 = np.polyfit(cafe[c], cafe.pontuacao, 1)
    xr = np.array([cafe[c].min(), cafe[c].max()])
    fig.add_trace(go.Scatter(x=xr, y=b0 + b1 * xr, mode="lines",
                             line=dict(color=VERMELHO, width=2.5), showlegend=False),
                  row=r, col=col)
    fig.update_xaxes(title_text=rotulos[c], row=r, col=col)
    fig.update_yaxes(title_text="Pontuação total", row=r, col=col)
salvar(fig, "03_dispersao", 1200, 750)

# 2.4 Mapa de correlação
corr = cafe.rename(columns=rotulos).corr().round(2)
fig = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r",
                zmin=-1, zmax=1, aspect="auto")
salvar(fig, "04_correlacao", 800, 650)

# ------------------------------------------------------------------
# 3. Ajuste do modelo de regressão linear
# ------------------------------------------------------------------
completo = smf.ols("pontuacao ~ umidade + defeitos_cat1 + defeitos_cat2 + quakers + altitude",
                   data=cafe).fit()
print("\nModelo completo\n", completo.summary())

# Retirando as variáveis não significativas (defeitos_cat1 e quakers)
final = smf.ols("pontuacao ~ umidade + defeitos_cat2 + altitude", data=cafe).fit()
print("\nModelo final\n", final.summary())

def tabela_coef(m):
    t = pd.DataFrame({"Estimativa": m.params, "Erro Padrão": m.bse,
                      "Valor t": m.tvalues, "Pr(>|t|)": m.pvalues})
    return t.round(4)
tabela_coef(completo).to_csv("tabelas/tabela3_modelo_completo.csv")
tabela_coef(final).to_csv("tabelas/tabela4_modelo_final.csv")

# ------------------------------------------------------------------
# 4. Análise de resíduos (equivalente ao plot(ajuste) do R)
# ------------------------------------------------------------------
infl = final.get_influence()
ajust = final.fittedvalues
res = final.resid
res_pad = infl.resid_studentized_internal
alav = infl.hat_matrix_diag

(teo, obs), _ = stats.probplot(res_pad, dist="norm")
fig = make_subplots(rows=2, cols=2, subplot_titles=[
    "Resíduos x Valores Ajustados", "Normal Q-Q",
    "Escala-Localização", "Resíduos x Alavancagem"])
pts = dict(mode="markers", marker=dict(color=AZUL, size=5, opacity=.5), showlegend=False)
fig.add_trace(go.Scatter(x=ajust, y=res, **pts), row=1, col=1)
fig.add_trace(go.Scatter(x=teo, y=obs, **pts), row=1, col=2)
q1, q3 = np.percentile(obs, [25, 75]); t1, t3 = stats.norm.ppf([.25, .75])
inc = (q3 - q1) / (t3 - t1); xr = np.array([teo.min(), teo.max()])
fig.add_trace(go.Scatter(x=xr, y=q1 + inc * (xr - t1), mode="lines",
                         line=dict(color=VERMELHO), showlegend=False), row=1, col=2)
fig.add_trace(go.Scatter(x=ajust, y=np.sqrt(np.abs(res_pad)), **pts), row=2, col=1)
fig.add_trace(go.Scatter(x=alav, y=res_pad, **pts), row=2, col=2)
for r, c in [(1, 1), (2, 2)]:
    fig.add_hline(y=0, line_dash="dash", line_color="grey", row=r, col=c)
eixos = [("Valores Ajustados", "Resíduos"), ("Quantis Teóricos", "Resíduos Padronizados"),
         ("Valores Ajustados", "Raiz Quad. |Resíduos Padronizados|"),
         ("Alavancagem", "Resíduos Padronizados")]
for i, (xt, yt) in enumerate(eixos):
    fig.update_xaxes(title_text=xt, row=i // 2 + 1, col=i % 2 + 1)
    fig.update_yaxes(title_text=yt, row=i // 2 + 1, col=i % 2 + 1)
salvar(fig, "05_residuos", 1000, 800)

# Testes formais (complementam os gráficos)
print("\nShapiro-Wilk nos resíduos:", stats.shapiro(res))
from statsmodels.stats.diagnostic import het_breuschpagan
print("Breusch-Pagan (p-valor):", het_breuschpagan(res, final.model.exog)[1])

atipicos = cafe.index[np.abs(res_pad) > 3]
print(f"\nPontos atípicos (|resíduo padronizado| > 3): {len(atipicos)}")
print(cafe.loc[atipicos])

# Sensibilidade: o modelo muda muito sem os atípicos?
sem_at = smf.ols("pontuacao ~ umidade + defeitos_cat2 + altitude",
                 data=cafe.drop(atipicos)).fit()
print("\nModelo final sem pontos atípicos\n", tabela_coef(sem_at), "\nR² =", round(sem_at.rsquared, 3))

b = final.params
print(f"\nEquação ajustada:\n pontuação = {b.Intercept:.4f} {b.umidade:+.4f}*umidade(%) "
      f"{b.defeitos_cat2:+.4f}*defeitos_cat2 {b.altitude:+.4f}*altitude(100 m)")
print("R² =", round(final.rsquared, 3), " R² ajustado =", round(final.rsquared_adj, 3))
