"""
PARTE 2 - Simulação com dados REAIS de vento

Na parte 1 o vento era sorteado (distribuição de Weibull).
Aqui usamos o vento real, hora a hora, de cidades brasileiras durante um ano inteiro.

Fonte dos dados: Open-Meteo (API de histórico do tempo), baseada na reanálise
ERA5 do centro europeu ECMWF. São dados de vento a 100 m de altura,
reconstruídos a partir de medições de estações, satélites e balões.

O modelo da turbina é o mesmo da parte 1:
  P = 0,5 * rho * A * v^3 * Cp   (limitado à potência nominal)

Novidade: a densidade do ar (rho) não é mais fixa. Ela é calculada a cada hora
a partir da altitude do local e da temperatura real:
  Pressão (eq. 2.12):   P_atm = e^(-1,185 x 10^-4 x h)        (h em metros)
  Densidade (eq. 2.11): rho = P_atm x M / (1000 x R x T)
    M = 28,97 g/mol (massa molar do ar)
    R = 8,206 x 10^-5 atm.m³/(mol.K)
    T = temperatura em kelvin (°C + 273,15)
"""

import json
import os
import urllib.parse
import urllib.request

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.animation import FuncAnimation

# ------------------------------------------------------------------
# 1. Parâmetros
# ------------------------------------------------------------------
CIDADES = {
    # nome: (latitude, longitude)
    "Natal (RN) - litoral": (-5.79, -35.21),
    "João Câmara (RN) - polo eólico": (-5.54, -35.82),
    "Campinas (SP) - interior": (-22.91, -47.06),
}

ANO = 2025

# Turbina de 1,5 MW (mesma da parte 1)
NOMINAL_KW = 1500
DIAMETRO_M = 77
ALTURA_TURBINA_M = 80    # altura do eixo do rotor (hub)

MASSA_MOLAR_AR = 28.97   # g/mol
R_GASES = 8.206e-5       # atm.m³/(mol.K)
EFICIENCIA = 0.45        # Cp
VEL_PARTIDA = 3.0        # m/s (cut-in)
VEL_CORTE = 25.0         # m/s (cut-out)
PERDAS = 0.10            # 10% de perdas (manutenção, cabos, turbulência)

CONSUMO_CASA_KWH_DIA = 5.3
NUM_CASAS = 2500

PASTA_DADOS = "dados_vento"


# ------------------------------------------------------------------
# 2. Download dos dados reais (com cache em CSV)
# ------------------------------------------------------------------
def baixar_vento(nome, lat, lon, ano=ANO):
    """Baixa o vento horário a 100 m de altura. Salva em CSV para não baixar de novo."""
    os.makedirs(PASTA_DADOS, exist_ok=True)
    arquivo = os.path.join(PASTA_DADOS, f"{nome.split(' (')[0]}_{ano}_v2.csv")

    if os.path.exists(arquivo):
        print(f"Lendo do arquivo salvo: {arquivo}")
        return pd.read_csv(arquivo, index_col="hora", parse_dates=True)

    print(f"Baixando dados de vento de {nome} ({ano})...")
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": f"{ano}-01-01",
        "end_date": f"{ano}-12-31",
        "hourly": "wind_speed_100m,temperature_2m",
        "wind_speed_unit": "ms",
        "timezone": "auto",
    }
    url = "https://archive-api.open-meteo.com/v1/archive?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as resp:
        dados = json.load(resp)

    df = pd.DataFrame({
        "hora": pd.to_datetime(dados["hourly"]["time"]),
        "vento_100m_m_s": dados["hourly"]["wind_speed_100m"],
        "temperatura_c": dados["hourly"]["temperature_2m"],
    }).set_index("hora")
    df["altitude_m"] = dados["elevation"]   # altitude do terreno no local
    df.to_csv(arquivo)
    return df


# ------------------------------------------------------------------
# 3. Modelo da turbina
# ------------------------------------------------------------------
def ajustar_altura(v_100m, altura=ALTURA_TURBINA_M):
    """Converte o vento de 100 m para a altura da turbina (lei de potência, alfa = 0,14)."""
    return v_100m * (altura / 100) ** 0.14


def pressao_atm(altitude_m):
    """Equação 2.12: pressão atmosférica em função da altitude."""
    return np.exp(-1.185e-4 * altitude_m)


def densidade_ar(altitude_m, temperatura_c):
    """Equação 2.11: densidade do ar (kg/m³) pela lei dos gases ideais."""
    t_kelvin = temperatura_c + 273.15
    return pressao_atm(altitude_m) * MASSA_MOLAR_AR / (1000 * R_GASES * t_kelvin)


def potencia_kw(v, rho):
    area = np.pi * (DIAMETRO_M / 2) ** 2
    p = 0.5 * rho * area * v**3 * EFICIENCIA / 1000
    p = np.minimum(p, NOMINAL_KW)
    p = np.where((v < VEL_PARTIDA) | (v >= VEL_CORTE), 0.0, p)
    return p * (1 - PERDAS)


def simular_cidade(nome, lat, lon):
    df = baixar_vento(nome, lat, lon)
    df["vento_m_s"] = ajustar_altura(df["vento_100m_m_s"].astype(float))
    # a turbina fica ALTURA_TURBINA_M acima do terreno
    altitude_rotor = df["altitude_m"] + ALTURA_TURBINA_M
    df["densidade_kg_m3"] = densidade_ar(altitude_rotor, df["temperatura_c"].astype(float))
    df["potencia_kw"] = potencia_kw(df["vento_m_s"].to_numpy(), df["densidade_kg_m3"].to_numpy())

    diario = df.resample("D").agg(
        vento_medio_m_s=("vento_m_s", "mean"),
        temperatura_media_c=("temperatura_c", "mean"),
        densidade_media=("densidade_kg_m3", "mean"),
        geracao_kwh=("potencia_kw", "sum"),
    )
    diario["altitude_m"] = df["altitude_m"].iloc[0]
    diario["casas_atendidas"] = (diario["geracao_kwh"] / CONSUMO_CASA_KWH_DIA).astype(int)
    diario["atendeu"] = diario["geracao_kwh"] >= NUM_CASAS * CONSUMO_CASA_KWH_DIA
    return diario


# ------------------------------------------------------------------
# 4. Execução
# ------------------------------------------------------------------
if __name__ == "__main__":
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 20)

    resultados = {nome: simular_cidade(nome, *coord) for nome, coord in CIDADES.items()}

    # Resumo anual por cidade
    linhas = []
    for nome, d in resultados.items():
        linhas.append({
            "cidade": nome,
            "altitude_m": d["altitude_m"].iloc[0],
            "temp_media_c": d["temperatura_media_c"].mean(),
            "densidade_kg_m3": round(d["densidade_media"].mean(), 3),
            "vento_medio_m_s": d["vento_medio_m_s"].mean(),
            "geracao_anual_MWh": d["geracao_kwh"].sum() / 1000,
            "kwh_dia_medio": d["geracao_kwh"].mean(),
            "fator_capacidade_%": d["geracao_kwh"].sum() / (NOMINAL_KW * 24 * len(d)) * 100,
            "casas_atendidas_media": int(d["casas_atendidas"].mean()),
            f"dias_atendeu_{NUM_CASAS}_casas": int(d["atendeu"].sum()),
            "dias_no_ano": len(d),
        })
    resumo = pd.DataFrame(linhas)
    resumo = resumo.round(1).assign(densidade_kg_m3=resumo["densidade_kg_m3"].round(3))
    print(f"\n=== Turbina 1,5 MW | dados reais de {ANO} ===")
    print(resumo.to_string(index=False))
    resumo.to_csv(f"resumo_cidades_{ANO}.csv", index=False)

    # Geração por mês (MWh)
    mensal = pd.DataFrame({
        nome: d["geracao_kwh"].resample("MS").sum() / 1000 for nome, d in resultados.items()
    })
    MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
             "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
    mensal.index = [MESES[m - 1] for m in mensal.index.month]
    mensal.index.name = "mês"
    print("\n=== Geração mensal (MWh) ===")
    print(mensal.round(0).to_string())

    # --------------------------------------------------------------
    # Gráfico 1: geração mês a mês em cada cidade
    # --------------------------------------------------------------
    ax = mensal.plot(kind="bar", figsize=(12, 6), width=0.8)
    consumo_mes_mwh = NUM_CASAS * CONSUMO_CASA_KWH_DIA * 30 / 1000
    ax.axhline(consumo_mes_mwh, color="black", linestyle="--",
               label=f"Consumo de {NUM_CASAS} casas (~{consumo_mes_mwh:,.0f} MWh/mês)")
    ax.set_title(f"Geração mensal de uma turbina de 1,5 MW com vento real ({ANO})")
    ax.set_ylabel("MWh por mês")
    ax.set_xlabel("Mês")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(f"geracao_mensal_{ANO}.png", dpi=150)

    # --------------------------------------------------------------
    # Gráfico 2: animação dia a dia da cidade escolhida
    # --------------------------------------------------------------
    CIDADE_ANIMACAO = "João Câmara (RN) - polo eólico"
    VELOCIDADE_MS = 30  # milissegundos entre um ponto e outro

    d = resultados[CIDADE_ANIMACAO]
    consumo_dia = NUM_CASAS * CONSUMO_CASA_KWH_DIA
    datas = d.index
    geracao = d["geracao_kwh"].to_numpy()

    fig, ax2 = plt.subplots(figsize=(13, 6))
    ax2.set_xlim(datas[0], datas[-1])
    ax2.set_ylim(0, max(geracao.max(), consumo_dia) * 1.15)
    ax2.set_title(f"{CIDADE_ANIMACAO}: geração diária com vento real ({ANO})")
    ax2.set_ylabel("Geração (kWh)")
    ax2.axhline(consumo_dia, color="black", linestyle="--",
                label=f"Consumo de {NUM_CASAS} casas ({consumo_dia:,.0f} kWh)")
    ax2.grid(alpha=0.3)

    linha, = ax2.plot([], [], color="tab:blue", alpha=0.4)
    pontos = ax2.scatter([], [], s=18, zorder=3)
    texto = ax2.text(0.02, 0.95, "", transform=ax2.transAxes, va="top", fontsize=11,
                     bbox=dict(facecolor="white", alpha=0.8))
    ax2.scatter([], [], color="tab:green", label="Gerou o suficiente")
    ax2.scatter([], [], color="tab:red", label="Faltou energia")
    ax2.legend(loc="lower right")

    def atualizar(i):
        x, y = datas[: i + 1], geracao[: i + 1]
        linha.set_data(x, y)
        pontos.set_offsets(np.column_stack([plt.matplotlib.dates.date2num(x), y]))
        pontos.set_color(["tab:green" if g >= consumo_dia else "tab:red" for g in y])
        dias_ok = int((y >= consumo_dia).sum())
        texto.set_text(f"{datas[i]:%d/%m/%Y}: {geracao[i]:,.0f} kWh\n"
                       f"Dias atendidos: {dias_ok} de {i + 1}\n"
                       f"Total acumulado: {y.sum() / 1000:,.0f} MWh")
        return linha, pontos, texto

    anim = FuncAnimation(fig, atualizar, frames=len(d),
                         interval=VELOCIDADE_MS, repeat=False)

    # Para salvar a animação como GIF, tire o # da linha abaixo:
    # anim.save(f"geracao_real_{ANO}.gif", writer="pillow", fps=20)

    plt.tight_layout()
    plt.show()