# Trabalho de Estatística — Qualidade do café (parte em R)
# Rode primeiro o analise_cafe.py: ele gera o 'cafe_limpo.csv' usado aqui.

library(tidyverse)
library(PerformanceAnalytics)
library(GGally)

cafe <- read.csv("bases/cafe_limpo.csv")   # CSV com vírgula, ponto decimal

dir.create("figuras", showWarnings = FALSE)

# ---- Análise descritiva -------------------------------------------
summary(cafe)

# Matriz de correlação com histogramas e dispersões (igual ao exemplo da aula)
png("figuras/R_01_chart_correlation.png", width = 2400, height = 2000, res = 200)
chart.Correlation(cafe, histogram = TRUE)
dev.off()

# Alternativas
png("figuras/R_02_ggcorr.png", width = 1600, height = 1200, res = 200)
print(ggcorr(cafe, label = TRUE, hjust = 0.85, layout.exp = 2))
dev.off()

png("figuras/R_03_ggpairs.png", width = 2400, height = 2000, res = 200)
print(ggpairs(cafe))
dev.off()

# ---- Ajuste do modelo ---------------------------------------------
ajuste <- lm(pontuacao ~ umidade + defeitos_cat1 + defeitos_cat2 + quakers + altitude,
             data = cafe)
summary(ajuste)   # defeitos_cat1 e quakers não são significativos

# Modelo retirando as variáveis não significativas
ajuste2 <- lm(pontuacao ~ umidade + defeitos_cat2 + altitude, data = cafe)
summary(ajuste2)

# Análise de resíduos
png("figuras/R_04_residuos.png", width = 2000, height = 1600, res = 200)
par(mfrow = c(2, 2))
plot(ajuste2)
dev.off()   # fecha o arquivo; o par() vale só para ele
shapiro.test(residuals(ajuste2))

# ---- Seleção de variáveis por stepwise (confirma o modelo acima) ---
ajuste_intercepto <- lm(pontuacao ~ 1, data = cafe)

forward_model <- step(ajuste_intercepto, direction = "forward",
                      scope = formula(ajuste))
summary(forward_model)

backward_model <- step(ajuste, direction = "backward")
summary(backward_model)

both_model <- step(ajuste, direction = "both")
summary(both_model)

# ---- Exemplo de estimativa ----------------------------------------
# Café com 11% de umidade, 3 defeitos de categoria 2 e cultivado a 1500 m
predict(ajuste2, newdata = data.frame(umidade = 11, defeitos_cat2 = 3, altitude = 15),
        interval = "confidence")
