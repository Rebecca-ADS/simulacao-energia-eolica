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

---

# Parte 3: Mapeamento dos aerogeradores com QGIS

Nas partes 1 e 2, a simulação respondia **quanto** uma turbina gera. Na parte 3, o foco passa a ser **onde** as turbinas estão. Com o QGIS, fiz o levantamento de todos os aerogeradores num raio de **20 km de João Câmara (RN)**, a mesma cidade da parte 2, que é um dos maiores polos eólicos do Brasil.

![Mapa dos aerogeradores no entorno de João Câmara](Mapa_aerogeradores_joao_camara.png)

## Objetivo

- Mapear e contar os aerogeradores e parques eólicos da região de João Câmara.
- Calcular a potência instalada na área.
- Verificar a qualidade dos dados públicos antes de usá-los.
- Criar uma visualização 2D (mapa) e 3D da região.

## Área de estudo

- **Município:** João Câmara (RN)
- **Recorte:** um raio (buffer) de **20 km** em volta do limite do município. Os parques eólicos não respeitam a divisa da cidade, e muitas fileiras de torres ficam nos municípios vizinhos. O buffer pega o polo eólico inteiro.
- **Sistema de coordenadas:** SIRGAS 2000 / UTM zona 25S (**EPSG:31985**), em metros, o que permite medir distâncias e áreas corretamente.

## Fontes dos dados

| Dado | Fonte | Formato |
|---|---|---|
| Aerogeradores (localização, potência, altura, empresa, situação) | **ANEEL / SIGEL**, Sistema de Informações Georreferenciadas do Setor Elétrico (serviço ArcGIS REST, pasta `PORTAL / Camadas_Downloads`) | Vetor (pontos) |
| Limite do município | **IBGE**, Malha Municipal Digital 2024 (RN) | Shapefile |
| Mapa de fundo | **OpenStreetMap** | Tiles XYZ |

> Os registros da ANEEL usados têm datas de atualização entre **24/10/2022** (quando boa parte da base foi carregada de uma vez) e **15/12/2025**. A situação de cada torre (em operação ou não) vale para a data da última atualização do registro.

## Passo a passo no QGIS

1. **Conexão com a ANEEL:** o QGIS foi conectado direto ao servidor ArcGIS REST do SIGEL, e a camada **Aerogeradores** foi carregada como vetor (pontos, com tabela de atributos).
2. **Sistema de coordenadas:** o projeto foi configurado em **EPSG:31985**.
3. **Município:** a malha do IBGE foi filtrada com a expressão `"NM_MUN" LIKE 'Jo%o C%mara'` (o curinga `%` evita problemas com os acentos) e salva em GeoPackage.
4. **Buffer de 20 km:** ferramenta *Vetor → Geoprocessamento → Buffer*, com distância de 20.000 m e resultado dissolvido.
5. **Recorte:** ferramenta *Vetor → Geoprocessamento → Recortar*, mantendo só as torres dentro do buffer.
6. **Análise:** estatísticas da camada, lista de valores únicos e seleção por expressão (detalhes abaixo).
7. **Correção dos dados:** criação de uma coluna de potência corrigida com a calculadora de campo.
8. **Visualização:** mapa 2D no layout de impressão e mapa 3D.

Todas as camadas tratadas foram salvas em **GeoPackage (.gpkg)**, um formato aberto que guarda várias camadas num único arquivo (por dentro, é um banco SQLite).

## Resultados

| Indicador | Valor |
|---|---|
| Aerogeradores no raio de 20 km | **1.479** |
| Em operação | **1.213 (82%)** |
| Fora de operação (em construção ou planejados) | **266 (18%)** |
| Parques eólicos diferentes | **139** |
| Média de torres por parque | cerca de **10,6** |
| Potência instalada total | **4.248,77 MW (cerca de 4,25 GW)** |
| Potência por turbina | de **1,5 MW** a **6,75 MW** |
| Mediana da potência | **2,1 MW** |
| Média da potência | **2,87 MW** |

Como as torres são contadas só dentro do buffer, os parques que ficam na borda entram com apenas parte das torres.

**Como cada número foi obtido:**

- **Total de torres:** contagem de feições da camada recortada.
- **Torres em operação:** seleção por expressão `"OPERACAO" = 'Sim'`.
- **Parques:** ferramenta *Lista de valores únicos* na coluna `NOME_EOL`.
- **Potência:** painel de *Estatísticas* (Σ) na coluna corrigida `POT_MW_DEC`.

## Qualidade dos dados: o erro de kW e MW

Antes de somar a potência, as estatísticas mostraram algo estranho na coluna `POT_MW`:

- **Mediana:** 2,1 MW
- **Máximo:** **6.750 MW**
- **Desvio padrão:** cerca de **283**

Uma única turbina de 6.750 MW seria do tamanho de meia usina de Itaipu. A seleção `"POT_MW" > 10` encontrou **9 torres** (0,6% dos registros) cadastradas em **kW** em vez de **MW**. Mesmo sendo poucas, elas distorciam completamente a soma.

**Correção:** em vez de alterar o dado original, criei uma coluna nova com a calculadora de campo:

```
CASE WHEN "POT_MW" > 10 THEN "POT_MW" / 1000 ELSE "POT_MW" END
```

Ou seja: se o valor for maior que 10, ele é dividido por 1000 (kW → MW). A coluna original foi mantida, para registrar o que foi alterado e por quê. A mesma lógica em Python com pandas seria:

```python
df["POT_MW_DEC"] = df["POT_MW"].where(df["POT_MW"] <= 10, df["POT_MW"] / 1000)
```

Um cuidado no caminho: a primeira tentativa criou a coluna como **número inteiro**, e o QGIS arredondou 1,6 MW para 2 e 2,7 MW para 3, o que inflava a soma. A coluna final foi criada como **número decimal (real)**.

## O que o mapa mostra

- **Concentração:** as torres se concentram no **norte e no oeste** de João Câmara, e boa parte delas fica **fora** do limite do município.
- **Fileiras alinhadas:** as torres formam linhas quase paralelas, na direção sudoeste-nordeste. Os parques costumam ser montados com as fileiras perpendiculares ao vento predominante, para uma turbina não ficar na "sombra" da outra.
- **Complexos eólicos:** muitos nomes se repetem com números (São Domingos I, II, III…; Asa Branca IV a VIII; Campo dos Ventos I a V), o que mostra que as empresas constroem vários parques vizinhos em etapas.

## Visualização 3D

![Mapa 3D dos aerogeradores](mapa_3d_joao_camara/mapa_3d_joao_camara.png)

Na visualização 3D do QGIS, cada torre virou um **cilindro** sobre o mapa, com o mar ao fundo. Para as torres aparecerem numa vista de toda a região, o tamanho foi **exagerado** (raio de 40 m e altura de 600 m). As torres reais têm entre 80 e 98 m de altura (coluna `ALT_TORRE`) e até cerca de 150 m até a ponta da pá (`ALT_TOTAL`).

## Ligação com a parte 2: estimativa de geração

Na parte 2, a turbina simulada em João Câmara teve **fator de capacidade de 31,4%**. Aplicando esse fator à potência total da região:

- 4.248,77 MW × 8.760 h/ano × 0,314 ≈ **11,7 milhões de MWh por ano (cerca de 11,7 TWh)**
- Com o consumo médio de 5,3 kWh por dia por residência, isso daria para abastecer cerca de **6 milhões de casas**.

> É uma estimativa simplificada: o fator de capacidade veio de uma única turbina de 1,5 MW, simulada num ponto só, e a soma da potência inclui as 266 torres que ainda não operam.

## Contexto nacional

Segundo a ABEEólica, o Brasil fechou 2025 com cerca de **36 GW** de potência eólica instalada, quase toda no Nordeste. Os cerca de **4,25 GW** do raio de 20 km em volta de João Câmara equivalem a algo perto de **12%** desse total. A comparação é aproximada, porque as datas das duas fontes são diferentes.

## Dados públicos e infraestrutura crítica

Os dados do SIGEL são públicos e trazem a localização exata de cada aerogerador. Isso é ótimo para transparência e pesquisa, mas parques eólicos também são **infraestrutura crítica** do setor elétrico, e os sistemas que os controlam (SCADA/OT) são alvos possíveis de ataques cibernéticos. Ao trabalhar com esse tipo de dado, vale pensar no que faz sentido publicar e com que nível de detalhe, um ponto que liga geoprocessamento e segurança da informação.

## As perguntas sobre a análise

Uma forma útil de organizar um projeto de dados é pelas quatro perguntas da análise: **o que aconteceu**, **isso vale para o todo**, **o que vai acontecer** e **o que devemos fazer**. Cada uma corresponde a um tipo de análise. Veja onde este projeto se encaixa em cada uma.

### O que aconteceu? (análise descritiva)

É a parte mais forte do projeto.

- **Parte 2:** a geração mês a mês com o vento real de 2025 mostrou a "safra dos ventos": geração baixa no primeiro semestre e alta de julho a outubro.
- **Parte 3:** 1.479 aerogeradores, 139 parques, 82% em operação e cerca de 4,25 GW de potência no raio de 20 km.
- Foi também na etapa descritiva que apareceu o **outlier**: 9 torres cadastradas em kW, com um máximo de 6.750 "MW". Olhar a mediana, o máximo e o desvio padrão antes de somar evitou um resultado errado.

### Isso vale para o todo? (análise inferencial)

- As 1.479 torres **não são uma amostra**: são **todas** as torres do raio de 20 km, segundo a ANEEL. Os números da parte 3 descrevem a população inteira e não precisam de inferência.
- O passo inferencial do projeto está na **estimativa de geração**: o fator de capacidade de **uma turbina simulada num único ponto** (31,4%) foi aplicado à região inteira. É uma generalização simplificada, e por isso aparece nas limitações.
- **Correlação não é causalidade:** "as torres ficam onde venta mais" é uma hipótese razoável, mas só poderia ser confirmada cruzando as torres com um mapa de vento.

### O que vai acontecer? (análise preditiva)

- As **266 torres fora de operação** indicam a capacidade que ainda pode entrar no sistema na região.
- A simulação da parte 2 usou **um único ano** (2025). Uma previsão confiável da geração precisaria de vários anos de dados e de um **intervalo de incerteza**, porque o vento varia de um ano para o outro.

### O que devemos fazer? (análise prescritiva)

- **Onde instalar novos parques:** cruzar vento, relevo, linhas de transmissão e áreas livres para montar um mapa de aptidão (ver próximos passos).
- **Como lidar com a intermitência:** a parte 2 mostrou que a eólica sozinha não atende o consumo o ano todo, mas se complementa com as hidrelétricas, porque a época de mais vento no Nordeste coincide com o período seco.

**Resumo:** hoje o projeto é forte na análise **descritiva**, tem uma inferência **simplificada e assumida**, e os próximos passos apontam para as análises **preditiva** e **prescritiva**.

## Limitações

- Os registros da ANEEL foram atualizados entre **outubro de 2022 e dezembro de 2025**, e uma parte das torres marcadas como fora de operação pode já ter entrado em operação depois disso.
- A coluna `OPERACAO` só indica **Sim/Não**, sem a data de entrada em operação. Por isso não foi possível mostrar a evolução ano a ano.
- 9 registros tinham erro de unidade (corrigidos).
- A estimativa de geração é simplificada (ver acima).

## Próximos passos

- Incluir o mapa de vento do **Global Wind Atlas** e um modelo de relevo, para verificar se as torres estão nas áreas de vento mais forte.
- Buscar a **data de operação** de cada parque para mostrar o crescimento ao longo dos anos.
- Separar no mapa as torres **em operação** e **fora de operação**.
- Publicar o mapa interativo com o plugin **qgis2web**.

## Estrutura dos arquivos da parte 3

```
├── parte3_qgis/
│   └── joao_camara.qgz                ← projeto do QGIS (com o layout)
├── dados_tratados/
│   ├── parte3_qgis.gpkg               ← município de João Câmara
│   ├── aerogeradores_buffer20km.gpkg  ← torres recortadas (com POT_MW_DEC)
│   └── buffer_20km.gpkg               ← raio de 20 km
├── mapa_3d_joao_camara/
│   └── mapa_3d_joao_camara.png        ← vista 3D
├── Mapa_aerogeradores_joao_camara.png ← mapa final 2D
└── lista_parques_eolicos.html         ← lista dos 139 parques
```

## Ferramentas

- **QGIS 3.44**: geoprocessamento, análise, layout e visualização 3D
- **Expressões do QGIS / SQL**: filtros, seleção e calculadora de campo
- **GeoPackage**: armazenamento dos dados
- **Python + pandas**: simulação de geração (partes 1 e 2)

---

**Autora:** Rebecca Corrêa · [GitHub](https://github.com/Rebecca-ADS)
