"""
Simulação da geração diária de energia eólica com pandas.

Modelo:
  P = 0,5 * rho * A * v^3 * Cp   (limitado à potência nominal)
  - abaixo da velocidade de partida (cut-in): 0
  - acima da velocidade de corte (cut-out): desligamento de segurança -> 0
  - vento horário sorteado por distribuição de Weibull (padrão em estudos eólicos)
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# 1. Parâmetros
# ------------------------------------------------------------------
RHO = 1.225  # densidade do ar ao nível do mar (kg/m³)

TURBINAS = {
    # nome: potência nominal (kW), diâmetro do rotor (m)
    "Pequena 100 kW": {"nominal_kw": 100, "diametro_m": 21},
    "Grande 1,5 MW": {"nominal_kw": 1500, "diametro_m": 77},
    "Grande 3 MW": {"nominal_kw": 3000, "diametro_m": 112},
    "Grande 10 MW": {"nominal_kw": 10000, "diametro_m": 190},
}

LOCAIS = {
    # Weibull: escala (m/s) ~ ventos médios do local, k = forma
    "Costeiro": {"escala": 8.5, "k": 2.2},
    "Interior": {"escala": 6.0, "k": 1.9},
}

VEL_PARTIDA = 3.0    # m/s (cut-in)
VEL_NOMINAL = 12.0   # m/s (a partir daqui gera a potência nominal)
VEL_CORTE = 25.0     # m/s (cut-out: desligamento de segurança)
EFICIENCIA = 0.45    # Cp: entre 40% e 50% (limite teórico de Betz = 59,3%)

CONSUMO_CASA_KWH_DIA = 5.3  # ~160 kWh/mês, média de uma residência brasileira
DIAS = 30
SEMENTE = 42


# ------------------------------------------------------------------
# 2. Funções
# ------------------------------------------------------------------
def potencia_kw(v, nominal_kw, diametro_m, cp=EFICIENCIA):
    """Potência elétrica (kW) para um vetor de velocidades de vento (m/s)."""
    area = np.pi * (diametro_m / 2) ** 2
    p = 0.5 * RHO * area * v**3 * cp / 1000  # W -> kW
    p = np.minimum(p, nominal_kw)
    p[(v < VEL_PARTIDA) | (v >= VEL_CORTE)] = 0.0
    return p


def simular(turbina, local, dias=DIAS, semente=SEMENTE):
    """DataFrame horário com vento e potência."""
    rng = np.random.default_rng(semente)
    t, l = TURBINAS[turbina], LOCAIS[local]

    horas = pd.date_range("2026-01-01", periods=dias * 24, freq="h")
    vento = l["escala"] * rng.weibull(l["k"], size=len(horas))

    df = pd.DataFrame({"vento_m_s": vento.round(2)}, index=horas)
    df["potencia_kw"] = potencia_kw(vento, t["nominal_kw"], t["diametro_m"])
    df["desligada_seguranca"] = vento >= VEL_CORTE
    df["turbina"], df["local"] = turbina, local
    return df


def resumo_diario(df_horario):
    """Agrega a simulação horária em geração por dia."""
    nominal = TURBINAS[df_horario["turbina"].iloc[0]]["nominal_kw"]
    diario = df_horario.resample("D").agg(
        vento_medio_m_s=("vento_m_s", "mean"),
        vento_max_m_s=("vento_m_s", "max"),
        geracao_kwh=("potencia_kw", "sum"),  # 1 h * kW = kWh
        horas_desligada=("desligada_seguranca", "sum"),
    )
    diario["fator_capacidade_%"] = diario["geracao_kwh"] / (nominal * 24) * 100
    diario["casas_atendidas"] = (diario["geracao_kwh"] / CONSUMO_CASA_KWH_DIA).astype(int)
    diario.index = diario.index.date
    diario.index.name = "dia"
    return diario.round(1)


# ------------------------------------------------------------------
# 3. Execução
# ------------------------------------------------------------------
if __name__ == "__main__":
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 20)

    # Geração diária: turbina de 1,5 MW em local costeiro
    diario = resumo_diario(simular("Grande 1,5 MW", "Costeiro"))
    print("=== Turbina 1,5 MW | Costeiro | geração por dia ===")
    print(diario.head(10))

    # Comparação de todos os cenários
    linhas = []
    for turbina in TURBINAS:
        for local in LOCAIS:
            d = resumo_diario(simular(turbina, local))
            linhas.append({
                "turbina": turbina,
                "local": local,
                "vento_medio_m_s": d["vento_medio_m_s"].mean(),
                "kwh_dia_medio": d["geracao_kwh"].mean(),
                "kwh_dia_min": d["geracao_kwh"].min(),
                "kwh_dia_max": d["geracao_kwh"].max(),
                "fator_capacidade_%": d["fator_capacidade_%"].mean(),
                "casas_atendidas": int(d["casas_atendidas"].mean()),
                "horas_desligada_mes": int(d["horas_desligada"].sum()),
            })
    comparacao = pd.DataFrame(linhas).round(1)
    print("\n=== Média de", DIAS, "dias por cenário ===")
    print(comparacao.to_string(index=False))

    # Exporta para CSV
    diario.to_csv("geracao_diaria_1_5MW_costeiro.csv")
    comparacao.to_csv("comparacao_cenarios.csv", index=False)

    # --------------------------------------------------------------
    # 4. Gráfico animado: os pontos vão aparecendo dia a dia
    # --------------------------------------------------------------
    from matplotlib.animation import FuncAnimation

    NUM_CASAS = 2500          # quantas casas você quer abastecer
    VELOCIDADE_MS = 300       # tempo entre um ponto e outro (milissegundos)
    consumo_dia = NUM_CASAS * CONSUMO_CASA_KWH_DIA

    dias_num = np.arange(1, len(diario) + 1)
    geracao = diario["geracao_kwh"].to_numpy()

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, len(diario) + 1)
    ax.set_ylim(0, geracao.max() * 1.15)
    ax.set_xlabel("Dia")
    ax.set_ylabel("Geração (kWh)")
    ax.set_title("Turbina 1,5 MW (costeiro): geração x consumo")
    ax.axhline(consumo_dia, color="black", linestyle="--",
               label=f"Consumo de {NUM_CASAS} casas ({consumo_dia:,.0f} kWh)")
    ax.grid(alpha=0.3)

    linha, = ax.plot([], [], color="tab:blue", alpha=0.5)
    pontos = ax.scatter([], [], s=60, zorder=3)
    texto = ax.text(0.02, 0.95, "", transform=ax.transAxes, va="top", fontsize=11,
                    bbox=dict(facecolor="white", alpha=0.8))
    ax.scatter([], [], color="tab:green", label="Gerou o suficiente")
    ax.scatter([], [], color="tab:red", label="Faltou energia")
    ax.legend(loc="lower right")

    def atualizar(i):
        x, y = dias_num[: i + 1], geracao[: i + 1]
        linha.set_data(x, y)
        pontos.set_offsets(np.column_stack([x, y]))
        pontos.set_color(["tab:green" if g >= consumo_dia else "tab:red" for g in y])
        casas = int(geracao[i] / CONSUMO_CASA_KWH_DIA)
        total_mwh = y.sum() / 1000
        texto.set_text(f"Dia {i + 1}: {geracao[i]:,.0f} kWh  |  {casas} casas\n"
                       f"Total acumulado: {total_mwh:,.1f} MWh")
        return linha, pontos, texto

    anim = FuncAnimation(fig, atualizar, frames=len(diario),
                         interval=VELOCIDADE_MS, repeat=False)

    # Para salvar a animação como GIF, tire o # da linha abaixo:
    # anim.save("geracao_animada.gif", writer="pillow", fps=4)

    plt.tight_layout()
    plt.show()