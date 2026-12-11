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
## Como funciona uma turbina eólica

Uma turbina eólica transforma a **energia do movimento do vento** (energia cinética) em **energia elétrica**. O processo acontece em etapas:

1. **O vento move as pás.** As pás têm formato parecido com a asa de um avião. Quando o vento passa, a diferença de pressão entre os dois lados da pá cria uma força de **sustentação**, que faz o rotor girar.
2. **O rotor gira o eixo.** As pás ficam presas a um cubo central (o rotor), que gira devagar: cerca de 10 a 20 rotações por minuto nas turbinas grandes.
3. **A caixa multiplicadora aumenta a velocidade.** Essa rotação lenta passa por uma caixa de engrenagens que a multiplica para algo em torno de 1.500 rotações por minuto, a velocidade que o gerador precisa. Alguns modelos modernos dispensam essa caixa e usam geradores especiais (*direct drive*).
4. **O gerador produz eletricidade.** Pelo princípio da indução eletromagnética, o giro de ímãs e bobinas dentro do gerador produz corrente elétrica.
5. **O transformador envia a energia para a rede.** A tensão é elevada para que a energia viaje pelas linhas de transmissão até as casas com menos perdas.

### Principais componentes

| Componente | Função |
|---|---|
| **Pás** | Captam a energia do vento (normalmente são 3) |
| **Rotor** | Une as pás e transmite o giro ao eixo |
| **Nacele** | "Cabine" no topo da torre que abriga a caixa multiplicadora e o gerador |
| **Caixa multiplicadora** | Aumenta a velocidade de rotação |
| **Gerador** | Converte o giro em energia elétrica |
| **Anemômetro e biruta** | Medem a velocidade e a direção do vento |
| **Sistema de guinada (*yaw*)** | Gira a nacele para manter as pás de frente para o vento |
| **Controle de passo (*pitch*)** | Ajusta o ângulo das pás para aproveitar melhor o vento ou freá-las com vento forte |
| **Torre** | Eleva o rotor, já que em altitude o vento é mais forte e constante |

### Por que a turbina desliga com vento forte?

Com ventos muito fortes (acima de cerca de 25 m/s, ou 90 km/h), o **controle de passo** gira as pás para que deixem de "pegar" vento, e um freio trava o rotor. Isso protege a estrutura contra danos. Depois que o vento diminui, a turbina volta a operar sozinha.
