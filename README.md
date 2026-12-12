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

---

# Parte 2: Simulação com dados reais de vento

Na parte 1, o vento era sorteado. Na parte 2 (`Projeto_parte2.py`), a simulação usa o **vento real, hora a hora, de todo o ano de 2025** em três cidades:

- **Natal (RN)**, no litoral
- **João Câmara (RN)**, um dos maiores polos eólicos do Brasil
- **Campinas (SP)**, no interior do Sudeste, para comparação

## Fonte dos dados

[Open-Meteo](https://open-meteo.com/), baseada na reanálise **ERA5** do centro europeu ECMWF: vento a 100 m de altura e temperatura, hora a hora.

## Densidade do ar real

A densidade do ar deixou de ser fixa (1,225 kg/m³) e passou a ser calculada a cada hora, com a altitude do local e a temperatura real:

- **Pressão:** P = e^(−1,185 × 10⁻⁴ × h)
- **Densidade:** ρ = P × 28,97 / (1000 × 8,206 × 10⁻⁵ × T)

Lugares mais altos e mais quentes têm ar menos denso, e a turbina gera menos com o mesmo vento.

## Resultado

![Geração mensal com vento real](geracao_mensal_2025.png)

**Principais conclusões:**

- **Safra dos ventos:** no Rio Grande do Norte, a geração é baixa no primeiro semestre e dispara de julho a outubro.
- **O local faz muita diferença:** com a mesma turbina, João Câmara gerou mais que Natal em todos os meses, e as duas ficaram bem acima de Campinas.
- **Intermitência sazonal:** a turbina só supera o consumo de 2.500 casas nos meses de mais vento. No resto do ano, seria preciso outra fonte de apoio.
- **Complementaridade com as hidrelétricas:** a época de mais vento no Nordeste coincide com o período seco, quando os reservatórios estão mais baixos.

## Limitação

Os dados de reanálise têm resolução de cerca de 25 km e suavizam o relevo. Parques eólicos reais ficam em pontos escolhidos (chapadas, serras), onde o vento é mais forte, e por isso tendem a gerar mais do que esta simulação.
