"""Regras determinísticas e didáticas; independentes do LLM e da interface."""
import calendar
import csv
import math
import unicodedata
from collections import Counter
from datetime import date, datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'data'
AVISO = ('Material didático: não autoriza a execução de atividades nem certifica segurança. '
         'A seleção real depende da avaliação de riscos, do PGR, das instruções do fabricante e do responsável técnico.')
CATALOGO = {
    'ruido': 'proteção auditiva', 'quimico': 'proteção química a avaliar',
    'poeira': 'proteção respiratória e ocular a avaliar', 'queda': 'proteção contra quedas a avaliar',
    'calor': 'proteção térmica a avaliar', 'corte': 'proteção de mãos e braços a avaliar',
    'impacto': 'proteção de cabeça, olhos e pés a avaliar', 'eletrico': 'proteção elétrica a avaliar',
    'soldagem': 'proteção facial, ocular e térmica a avaliar', 'umidade': 'proteção contra umidade a avaliar',
}
ATIVIDADES = {
    'motosserra': ['ruido', 'corte', 'impacto'], 'solda': ['soldagem', 'calor', 'poeira'],
    'pintura': ['quimico', 'poeira'], 'altura': ['queda', 'impacto'], 'telhado': ['queda', 'impacto'],
    'esmerilh': ['ruido', 'poeira', 'impacto'], 'eletric': ['eletrico', 'impacto'],
    'quimic': ['quimico'], 'forno': ['calor'], 'caldeira': ['calor', 'ruido'],
    'corte': ['corte', 'impacto'], 'lavagem': ['umidade', 'quimico'], 'carga': ['impacto'],
}
VIDA_UTIL_MESES = {'luva': 3, 'protetor auricular': 6, 'respirador': 3, 'oculos': 12,
                   'capacete': 24, 'bota': 12, 'cinturao': 60, 'talabarte': 60,
                   'mascara de solda': 24, 'avental': 12}


def _norm(txt: str) -> str:
    return ''.join(c for c in unicodedata.normalize('NFD', txt.casefold().strip())
                   if unicodedata.category(c) != 'Mn')


def recomendar_epis(atividade_ou_risco: str) -> str:
    """Lista categorias de proteção para avaliação didática por atividade ou risco."""
    q = _norm(atividade_ou_risco)
    riscos = {r for r in CATALOGO if r in q}
    for chave, rs in ATIVIDADES.items():
        if chave in q:
            riscos.update(rs)
    if not riscos:
        return 'Nenhum risco mapeado. Informe uma atividade ou risco mais específico. ' + AVISO
    return ('Categorias para avaliação (não são uma prescrição de EPI):\n' +
            '\n'.join(f'- {r}: {CATALOGO[r]}' for r in sorted(riscos)) + '\n\n' + AVISO)


def verificar_validade_epi(epi: str, data_entrega: str, *, hoje: date | None = None) -> str:
    """Calcula a data estimada de revisão usando prazos fictícios, nunca a validade real."""
    hoje = hoje or date.today()
    d = None
    for fmt in ('%Y-%m-%d', '%d/%m/%Y'):
        try:
            d = datetime.strptime(data_entrega.strip(), fmt).date()
            break
        except ValueError:
            continue
    if d is None:
        return 'Data inválida. Use AAAA-MM-DD ou DD/MM/AAAA.'
    if d > hoje:
        return 'Data de entrega futura. Informe uma data até hoje.'
    nome = _norm(epi)
    for chave, meses in VIDA_UTIL_MESES.items():
        if chave in nome:
            ano, mes0 = divmod(d.year * 12 + d.month - 1 + meses, 12)
            if ano > 9999:
                return 'Data fora do intervalo de cálculo.'
            mes = mes0 + 1
            revisao = date(ano, mes, min(d.day, calendar.monthrange(ano, mes)[1]))
            status = 'Revisão didática atingida' if hoje >= revisao else 'Revisão didática ainda não atingida'
            return (f'{epi}: referência fictícia de {meses} meses; revisão estimada em {revisao:%d/%m/%Y}. '
                    f'{status}. Isso não determina validade, aptidão ou necessidade real de troca. '
                    'Consulte o fabricante e o responsável técnico; a validade do CA é um conceito distinto.')
    return f'Sem referência didática para {epi!r}. Consulte o fabricante e o responsável técnico.'


def analisar_consumo(top_n: int = 5, epi: str = '', funcao: str = '') -> str:
    """Ranking de consumo fictício; filtra por EPI e/ou função quando informado."""
    if not isinstance(top_n, int) or not 1 <= top_n <= 100:
        return 'Top N inválido: informe um inteiro entre 1 e 100.'
    try:
        with (DATA / 'consumo.csv').open(encoding='utf-8-sig', newline='') as arquivo:
            reader = csv.DictReader(arquivo, delimiter=';')
            if not {'epi', 'qtd', 'funcao'}.issubset(reader.fieldnames or []):
                return 'CSV inválido: faltam as colunas epi, qtd e funcao.'
            ranking = Counter()
            total = 0
            for row in reader:
                qtd = int(row['qtd'])
                if qtd < 0 or not row['epi'].strip() or not row['funcao'].strip():
                    raise ValueError('registro inválido')
                if _norm(epi) not in _norm(row['epi']) or _norm(funcao) not in _norm(row['funcao']):
                    continue
                total += qtd
                ranking[row['funcao'] if epi else row['epi']] += qtd
    except FileNotFoundError:
        return 'Arquivo data/consumo.csv não encontrado.'
    except (OSError, ValueError, TypeError, AttributeError, csv.Error):
        return 'Não foi possível ler o CSV: confira o formato e as quantidades.'
    if not ranking:
        return 'Nenhum registro de consumo para os filtros informados.'
    itens = sorted(ranking.items(), key=lambda x: (-x[1], x[0]))[:top_n]
    tipo = 'Consumo por função' if epi else 'Ranking de EPIs'
    return (f'{tipo} — dados fictícios. Total do filtro: {total} un.\n' +
            '\n'.join(f'- {nome}: {qtd} un.' for nome, qtd in itens))


def calcular_estoque_minimo(consumo_mensal: float, prazo_reposicao_dias: int, dias_seguranca: int = 7) -> str:
    """Estima estoque de segurança e ponto de pedido; mês de 30 dias, margem padrão de 7 dias."""
    if (not math.isfinite(consumo_mensal) or consumo_mensal <= 0 or consumo_mensal > 1e9
        or not isinstance(prazo_reposicao_dias, int) or not 0 <= prazo_reposicao_dias <= 3650
        or not isinstance(dias_seguranca, int) or not 0 <= dias_seguranca <= 3650):
        return 'Valores inválidos: consumo positivo e finito; prazos inteiros entre 0 e 3650 dias.'
    diario = consumo_mensal / 30
    seguranca = math.ceil(diario * dias_seguranca)
    ponto = math.ceil(diario * prazo_reposicao_dias) + seguranca
    return (f'Consumo diário ≈ {diario:.2f} un. Estoque de segurança = {seguranca} un. '
            f'Ponto de pedido = {ponto} un. Premissas: mês de 30 dias, reposição em '
            f'{prazo_reposicao_dias} dias, margem de {dias_seguranca} dias; arredondamento para cima.')


def gerar_checklist_nr6(funcao: str) -> str:
    """Gera checklist administrativo preliminar para uma função, sem certificar conformidade."""
    if not funcao.strip():
        return 'Informe a função para identificar o checklist.'
    return (f'Checklist preliminar NR-6 — função: {funcao.strip()}\n\n'
            '- [ ] Seleção de EPI documentada conforme avaliação de riscos\n'
            '- [ ] Verificação da aprovação aplicável (CA) e orientações do fabricante\n'
            '- [ ] Registro de fornecimento (ficha, livro ou sistema eletrônico)\n'
            '- [ ] Orientações e treinamento, quando aplicável\n'
            '- [ ] Conservação, higienização e manutenção conforme orientações\n'
            '- [ ] Procedimento de substituição por dano ou extravio\n'
            '- [ ] Validação pelo responsável técnico\n\n' + AVISO)
