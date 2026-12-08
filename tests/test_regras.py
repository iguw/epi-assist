import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import regras as r

class TestRegras(unittest.TestCase):
    def test_risco(self):
        self.assertIn('auditiva', r.recomendar_epis('RUÍDO'))
    def test_atividade(self):
        self.assertIn('quimico', r.recomendar_epis('Pintura'))
    def test_risco_desconhecido(self):
        self.assertIn('Nenhum risco', r.recomendar_epis(''))
    def test_revisao_limite(self):
        self.assertIn('Revisão didática atingida', r.verificar_validade_epi('luva','31/01/2026',hoje=date(2026,4,30)))
    def test_revisao_antes_limite(self):
        self.assertIn('ainda não atingida', r.verificar_validade_epi('luva','2026-01-31',hoje=date(2026,4,29)))
    def test_data_invalida(self):
        self.assertIn('Data inválida', r.verificar_validade_epi('luva','31/02/2026'))
    def test_data_futura(self):
        self.assertIn('futura', r.verificar_validade_epi('luva','2027-01-01',hoje=date(2026,12,7)))
    def test_epi_desconhecido(self):
        self.assertIn('Sem referência', r.verificar_validade_epi('abc','2026-01-01',hoje=date(2026,12,7)))
    def test_ranking(self):
        out = r.analisar_consumo()
        self.assertIn('297 un.',out)
        self.assertIn('Luva nitrílica: 89 un.',out)
        self.assertEqual(out.count('\n- '),5)
    def test_filtro_epi(self):
        self.assertIn('89 un.',r.analisar_consumo(epi='LUVA NITRILICA'))
    def test_filtro_funcao(self):
        self.assertIn('21 un.',r.analisar_consumo(epi='luva nitrílica',funcao='soldador'))
    def test_sem_registro(self):
        self.assertIn('Nenhum registro',r.analisar_consumo(epi='zzzzz'))
    def test_top_invalido(self):
        self.assertIn('inválido',r.analisar_consumo(0))
    def test_csv_ausente(self):
        with TemporaryDirectory() as tmp, patch.object(r,'DATA',Path(tmp)):
            self.assertIn('não encontrado',r.analisar_consumo())
    def test_csv_corrompido(self):
        with TemporaryDirectory() as tmp, patch.object(r,'DATA',Path(tmp)):
            (Path(tmp)/'consumo.csv').write_text('epi;qtd;funcao\nluva;abc;pintor\n',encoding='utf-8')
            self.assertIn('Não foi possível',r.analisar_consumo())
    def test_estoque(self):
        out=r.calcular_estoque_minimo(120,15)
        self.assertIn('segurança = 28',out)
        self.assertIn('pedido = 88',out)
    def test_estoque_arredondamento(self):
        self.assertIn('pedido = 2',r.calcular_estoque_minimo(1,1,1))
    def test_estoque_invalido(self):
        for args in [(0,15,7),(120,-1,7),(120,15,-1),(float('nan'),15,7),(float('inf'),15,7)]:
            with self.subTest(args=args): self.assertIn('inválidos',r.calcular_estoque_minimo(*args))
    def test_checklist(self):
        out=r.gerar_checklist_nr6('Pintor')
        self.assertIn('Pintor',out)
        self.assertEqual(out.count('- [ ]'),7)
    def test_checklist_vazio(self):
        self.assertIn('Informe a função',r.gerar_checklist_nr6('  '))

if __name__ == '__main__': unittest.main()
