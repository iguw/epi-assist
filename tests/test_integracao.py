"""Testes sem chamadas externas. Pulados quando as dependências não estão instaladas."""
import importlib.util
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import agente
from pathlib import Path

class TestAdaptador(unittest.TestCase):
    def test_sem_chave(self):
        with patch.dict('os.environ', {'GROQ_API_KEY':''}):
            with self.assertRaises(RuntimeError): agente.criar_agente()
    def test_placeholder(self):
        with patch.dict('os.environ', {'GROQ_API_KEY':'coloque_sua_chave_aqui'}):
            self.assertFalse(agente.chave_configurada())
    def test_resultado_simulado(self):
        hist=[{'role':'user','content':'estoque'}]
        class AgenteSimulado:
            def invoke(self, data, config):
                return {'messages':data['messages']+[SimpleNamespace(type='tool',name='calcular_estoque_minimo'),SimpleNamespace(content='88 unidades')]}
        self.assertEqual(agente.perguntar_detalhes(AgenteSimulado(),hist),('88 unidades',['calcular_estoque_minimo']))
    def test_resposta_em_blocos(self):
        class AgenteSimulado:
            def invoke(self,data,config):
                return {'messages':[SimpleNamespace(content=[{'type':'text','text':'Olá'}])]}
        self.assertEqual(agente.perguntar(AgenteSimulado(),[]),'Olá')

@unittest.skipUnless(importlib.util.find_spec('langchain_core'), 'LangChain não instalado')
class TestTools(unittest.TestCase):
    def test_cinco_tools(self):
        from tools import TOOLS
        self.assertEqual(len({t.name for t in TOOLS}),5)
        entradas=[{'atividade_ou_risco':'ruído'}, {'epi':'luva','data_entrega':'2026-01-01'}, {'top_n':5}, {'consumo_mensal':120,'prazo_reposicao_dias':15}, {'funcao':'pintor'}]
        for tool,entrada in zip(TOOLS,entradas):
            with self.subTest(tool=tool.name): self.assertTrue(tool.invoke(entrada))

@unittest.skipUnless(importlib.util.find_spec('streamlit'), 'Streamlit não instalado')
class TestInterface(unittest.TestCase):
    def test_interface_sem_chave(self):
        from streamlit.testing.v1 import AppTest
        with patch.dict('os.environ',{'GROQ_API_KEY':''}):
            app_path = Path(__file__).resolve().parents[1] / "app.py"
            at = AppTest.from_file(str(app_path)).run()
            self.assertFalse(at.exception)
            self.assertTrue(at.warning)
            at.radio[0].set_value('Consulta manual').run()
            at.selectbox[0].set_value('Estoque').run()
            next(b for b in at.button if b.label == 'Consultar').click().run()
            self.assertFalse(at.exception)
            self.assertTrue(any('pedido = 88' in x.value for x in at.markdown))
