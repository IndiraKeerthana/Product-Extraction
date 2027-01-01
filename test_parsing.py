import importlib.util
import pathlib
import sys
import types
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).parent
class FakeClient:
    def __init__(self, **kwargs):
        self.response = ""
        self.chat = types.SimpleNamespace(completions=types.SimpleNamespace(create=self.create))
    def create(self, **kwargs):
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content=self.response))])

def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    fake_openai = types.SimpleNamespace(OpenAI=FakeClient)
    fake_bs4 = types.SimpleNamespace(BeautifulSoup=None)
    fake_dotenv = types.SimpleNamespace(load_dotenv=lambda: None)
    with patch.dict(sys.modules, {"openai":fake_openai,"bs4":fake_bs4,"dotenv":fake_dotenv}):
        spec.loader.exec_module(module)
    return module

class ParsingTests(unittest.TestCase):
    def test_extraction_no_fabrication(self):
        extractor=load("extractor","agents/extractor.py")
        extractor.clean_html=lambda html: html
        for response in ["not json","42","[null, 7]"]:
            extractor.client.response=response
            self.assertEqual(extractor.extract_product_from_html("example"),[])
        extractor.client.response='\x60\x60\x60json\n[{"name":"Sample"}]\n\x60\x60\x60'
        self.assertEqual(extractor.extract_product_from_html("example"),[{"name":"Sample"}])
    def test_optimizer_json_and_benefits(self):
        optimizer=load("optimizer","agents/ProductOptimizer.py")
        original={"brand":"Demo","name":"Sample","price":"10","benefits":["Example"]}
        optimizer.client.response='\x60\x60\x60json\n{"name":"Sample"}\n\x60\x60\x60'
        self.assertEqual(optimizer.improve_product(original),{"name":"Sample"})
        optimizer.client.response="[]"
        self.assertEqual(optimizer.improve_product(original),original)
        self.assertEqual(optimizer.cleanproduct([{**original,"benefits":"not a list"},original,original]),[original])

if __name__=="__main__":
    unittest.main()
