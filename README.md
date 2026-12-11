# Simulação de Geração de Energia Eólica

Simulação em Python da geração diária de energia de turbinas eólicas, comparando a energia gerada com o consumo de residências.

## Como funciona

A potência da turbina é calculada pela fórmula:

**P = ½ · ρ · A · v³ · Cp**

- **ρ**: densidade do ar (1,225 kg/m³)
- **A**: área varrida pelas pás
- **v**: velocidade do vento
- **Cp**: eficiência da turbina (45%; limite teórico de Betz = 59,3%)

Regras de operação:

- abaixo de **3 m/s** (cut-in): não gera
- a partir de **12 m/s**: gera a potência nominal máxima
- a partir de **25 m/s** (cut-out): desliga por segurança

O vento é sorteado hora a hora com a **distribuição de Weibull**, o padrão em estudos eólicos. O pandas agrega as horas em **kWh por dia** e calcula o fator de capacidade e quantas casas são atendidas (consumo médio de 5,3 kWh/dia por residência).

## Cenários simulados

- Turbinas de 100 kW, 1,5 MW, 3 MW e 10 MW
- Locais costeiro (ventos mais fortes) e interior

## Gráfico

Gráfico animado em que os pontos aparecem dia a dia:

- 🟢 **verde**: a turbina gerou energia suficiente para as casas
- 🔴 **vermelho**: faltou energia (vento fraco)
- **linha tracejada**: consumo das residências

## Como executar

    pip install pandas numpy matplotlib
    python Projeto.py

## Tecnologias

- Python 3.12
- pandas
- NumPy
- Matplotlib

> Os resultados vêm de uma simulação com vento sorteado, não de medições reais.
