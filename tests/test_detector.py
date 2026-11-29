import unittest

from multiversal_agent.detector import detect, score_paths, select_files


class DetectorTests(unittest.TestCase):
    def test_agente_por_nome_e_conteudo(self):
        tree = [
            {"path": "agent.py", "type": "blob", "size": 120},
            {"path": "README.md", "type": "blob", "size": 40},
        ]

        def fetch(path):
            return "from openai import OpenAI\nagent = Agent(system_prompt='oi')\n"

        result = detect("dono", "repo", tree, fetch)
        self.assertTrue(result.is_agent)
        self.assertGreaterEqual(result.score, result.threshold)
        self.assertIn("agent.py", result.scanned_files)
        self.assertTrue(any(s.label == "codigo de agente" for s in result.signals))

    def test_projeto_comum_nao_e_agente(self):
        tree = [
            {"path": "main.py", "type": "blob", "size": 40},
            {"path": "README.md", "type": "blob", "size": 40},
        ]
        result = detect("dono", "repo", tree, lambda path: "print('ola')\n")
        self.assertFalse(result.is_agent)

    def test_readme_sozinho_nao_e_agente(self):
        tree = [
            {"path": "README.md", "type": "blob", "size": 200},
        ]
        result = detect(
            "dono",
            "repo",
            tree,
            lambda path: "Este projeto usa OpenAI, Gemini e um Agent.",
        )
        self.assertFalse(result.is_agent)

    def test_arquivos_de_instrucoes_pontuam_alto(self):
        score, signals = score_paths(["AGENTS.md", ".cursorrules"])
        self.assertGreaterEqual(score, 6)
        self.assertEqual(len(signals), 2)

    def test_selecao_prefere_arquivos_relevantes(self):
        tree = [
            {"path": "docs/notes.txt", "type": "blob", "size": 10},
            {"path": "src/agent.py", "type": "blob", "size": 100},
        ]
        chosen = select_files(tree, limit=1)
        self.assertEqual(chosen[0]["path"], "src/agent.py")

    def test_arvore_incompleta_pede_confirmacao(self):
        tree = [{"path": "main.py", "type": "blob", "size": 10}]
        result = detect("dono", "repo", tree, lambda path: "")
        result.check_incomplete = True
        self.assertTrue(result.needs_confirmation)


if __name__ == "__main__":
    unittest.main()
