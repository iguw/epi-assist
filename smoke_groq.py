"""Teste de integração real, opcional. Usa a API Groq e pode consumir a cota."""
from agente import criar_agente, perguntar_detalhes

CASOS = [
    ('Quais categorias de proteção avaliar para pintura?', 'recomendar_epis'),
    ('Quais são os 5 EPIs mais consumidos?', 'analisar_consumo'),
    ('Qual a data de revisão estimada de uma luva nitrílica entregue em 10/08/2026?', 'verificar_validade_epi'),
    ('Calcule o estoque mínimo com consumo de 120 unidades por mês, 15 dias de reposição e 7 dias de segurança.', 'calcular_estoque_minimo'),
    ('Gere checklist NR-6 para pintor.', 'gerar_checklist_nr6'),
]
if __name__ == '__main__':
    try:
        agente = criar_agente()
    except Exception:
        raise SystemExit('Falha na configuração. Confira dependências e GROQ_API_KEY.')
    falhas = 0
    for pergunta, esperada in CASOS:
        try:
            resposta, chamadas = perguntar_detalhes(agente,[{'role':'user','content':pergunta}])
            ok = esperada in chamadas and bool(resposta.strip())
            print(f'{"OK" if ok else "FALHA"} | {esperada} | ferramentas: {chamadas}\n{resposta}\n')
            falhas += not ok
        except Exception:
            print(f'FALHA | {esperada} | confira conexão, chave, modelo e limites da API')
            falhas += 1
    raise SystemExit(1 if falhas else 0)
