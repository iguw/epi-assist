"""Interface Streamlit: chat com agente e consulta manual explicitamente separada."""
import streamlit as st
import regras
from agente import chave_configurada, criar_agente, perguntar_detalhes

st.set_page_config(page_title='EPI Assist', page_icon='🦺', layout='centered')
st.title('🦺 EPI Assist')
st.caption('Agente acadêmico · Gestão de EPIs e NR-6')
st.info('Dados e prazos fictícios. Não substitui avaliação profissional nem certifica segurança.')

@st.cache_resource
def get_agente():
    return criar_agente()

EXEMPLOS = [
    'Quais categorias de proteção avaliar para pintura?',
    'Quais são os 5 EPIs mais consumidos?',
    'Qual a revisão estimada da luva nitrílica entregue em 10/08/2026?',
    'Calcule o estoque mínimo: 120 un/mês, reposição em 15 dias.',
    'Gere um checklist NR-6 para eletricista.',
]
if 'msgs' not in st.session_state:
    st.session_state.msgs = []
with st.sidebar:
    st.header('Navegação')
    modo = st.radio('Modo', ['Agente inteligente', 'Consulta manual'])
    st.caption('A consulta manual usa somente as regras locais, sem IA ou chave.')
    if modo == 'Agente inteligente':
        st.subheader('Perguntas de exemplo')
        for i, ex in enumerate(EXEMPLOS):
            if st.button(ex, key=f'ex_{i}', use_container_width=True, disabled=not chave_configurada()):
                st.session_state.pendente = ex
        if st.button('Limpar conversa', use_container_width=True):
            st.session_state.msgs = []
            st.session_state.pop('pendente', None)
            st.rerun()

if modo == 'Consulta manual':
    st.subheader('Ferramentas locais')
    escolha = st.selectbox('Ferramenta', ['Categorias de proteção', 'Revisão estimada', 'Consumo', 'Estoque', 'Checklist'])
    with st.form('consulta_manual'):
        if escolha == 'Categorias de proteção':
            atividade = st.text_input('Atividade ou risco', 'pintura')
        elif escolha == 'Revisão estimada':
            epi = st.text_input('EPI', 'luva nitrílica')
            entrega = st.date_input('Data de entrega')
        elif escolha == 'Consumo':
            top = st.number_input('Quantidade de resultados', 1, 100, 5)
            epi = st.text_input('Filtro por EPI (opcional)')
            funcao = st.text_input('Filtro por função (opcional)')
        elif escolha == 'Estoque':
            consumo = st.number_input('Consumo mensal', min_value=0.0, max_value=1e9, value=120.0)
            prazo = st.number_input('Reposição (dias)', 0, 3650, 15)
            margem = st.number_input('Margem (dias)', 0, 3650, 7)
        else:
            funcao = st.text_input('Função', 'eletricista')
        enviar = st.form_submit_button('Consultar')
    if enviar:
        if escolha == 'Categorias de proteção':
            resposta = regras.recomendar_epis(atividade)
        elif escolha == 'Revisão estimada':
            resposta = regras.verificar_validade_epi(epi, entrega.isoformat())
        elif escolha == 'Consumo':
            resposta = regras.analisar_consumo(int(top), epi, funcao)
        elif escolha == 'Estoque':
            resposta = regras.calcular_estoque_minimo(consumo, int(prazo), int(margem))
        else:
            resposta = regras.gerar_checklist_nr6(funcao)
        st.markdown(resposta)
    st.stop()

if not chave_configurada():
    st.warning('GROQ_API_KEY não configurada. Configure o .env ou use Consulta manual na barra lateral.')
    st.stop()
try:
    agente = get_agente()
except Exception:
    st.error('Não foi possível iniciar o agente. Confira as dependências, a chave e o modelo Groq.')
    st.stop()
for m in st.session_state.msgs:
    with st.chat_message(m['role']):
        st.markdown(m['content'])
        if m.get('chamadas'):
            st.caption('Ferramentas executadas: ' + ', '.join(m['chamadas']))
entrada = st.chat_input('Pergunte sobre gestão de EPIs...', max_chars=1500)
pendente = st.session_state.pop('pendente', None)
entrada = (entrada or pendente or '').strip()
if entrada:
    with st.chat_message('user'):
        st.markdown(entrada)
    with st.chat_message('assistant'):
        with st.spinner('Consultando agente...'):
            try:
                hist = [{'role': m['role'], 'content': m['content']} for m in st.session_state.msgs[-20:]]
                resposta, chamadas = perguntar_detalhes(agente, hist + [{'role': 'user', 'content': entrada}])
            except Exception:
                st.error('Falha na consulta. Confira conexão, chave, modelo ou limite da API e tente novamente.')
            else:
                st.markdown(resposta)
                if chamadas:
                    st.caption('Ferramentas executadas: ' + ', '.join(chamadas))
                st.session_state.msgs.extend([{'role': 'user', 'content': entrada},
                    {'role': 'assistant', 'content': resposta, 'chamadas': chamadas}])
