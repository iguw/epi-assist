"""Adaptadores LangChain: as regras podem ser testadas sem dependências externas."""
from langchain_core.tools import tool
import regras

@tool
def recomendar_epis(atividade_ou_risco: str) -> str:
    """Consulta categorias didáticas de proteção por atividade ou risco. Não prescreve equipamentos."""
    return regras.recomendar_epis(atividade_ou_risco)

@tool
def verificar_validade_epi(epi: str, data_entrega: str) -> str:
    """Calcula data de revisão fictícia a partir da entrega (AAAA-MM-DD ou DD/MM/AAAA), não validade real."""
    return regras.verificar_validade_epi(epi, data_entrega)

@tool
def analisar_consumo(top_n: int = 5, epi: str = '', funcao: str = '') -> str:
    """Consulta ranking fictício de consumo de EPI; filtros opcionais por nome do EPI e função."""
    return regras.analisar_consumo(top_n, epi, funcao)

@tool
def calcular_estoque_minimo(consumo_mensal: float, prazo_reposicao_dias: int, dias_seguranca: int = 7) -> str:
    """Estima estoque de segurança e ponto de pedido; consumo em unidades/mês, prazos em dias."""
    return regras.calcular_estoque_minimo(consumo_mensal, prazo_reposicao_dias, dias_seguranca)

@tool
def gerar_checklist_nr6(funcao: str) -> str:
    """Gera checklist administrativo preliminar NR-6 para a função indicada."""
    return regras.gerar_checklist_nr6(funcao)

TOOLS = [recomendar_epis, verificar_validade_epi, analisar_consumo, calcular_estoque_minimo, gerar_checklist_nr6]
