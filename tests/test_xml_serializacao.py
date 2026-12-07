
import os.path
import unittest
from lxml import etree
from pytrustnfe.xml import render_xml
from pytrustnfe.xml import sanitize_response


class test_xml_serializacao(unittest.TestCase):
    def test_nfe_ipi_e_ii_independentes(self):
        path = os.path.join(
            os.path.dirname(__file__), "..", "pytrustnfe", "nfe", "templates"
        )
        ns = {"nfe": "http://www.portalfiscal.inf.br/nfe"}
        ii = {"vBC": "100.00", "vDespAdu": "2.00", "vII": "10.00", "vIOF": "1.00"}
        ipi = {"cEnq": "999", "CST": "99", "vBC": "100.00", "pIPI": "5.00", "vIPI": "5.00"}

        for model, taxes, has_ipi, has_ii in (
            ("55", {"II": ii}, False, True),
            ("55", {"IPI": ipi, "II": ii}, True, True),
            ("55", {"IPI": ipi}, True, False),
            ("55", {}, False, False),
            ("65", {"IPI": ipi, "II": ii}, False, False),
            ("65", {"II": ii}, False, False),
        ):
            with self.subTest(model=model, taxes=taxes):
                xml = render_xml(
                    path, "NfeAutorizacao.xml", True,
                    idLote="1", indSinc="1",
                    NFes=[{"infNFe": {
                        "Id": "NFe123", "ide": {"mod": model},
                        "emit": {"enderEmit": {}},
                        "detalhes": [{
                            "prod": {},
                            "imposto": {
                                "PIS": {"CST": "01"}, "COFINS": {"CST": "01"},
                                **taxes,
                            },
                        }],
                        "total": {}, "transp": {}, "pag": {}, "infAdic": {},
                    }}],
                )
                imposto = xml.find(".//nfe:det/nfe:imposto", ns)
                self.assertIsNotNone(imposto)
                self.assertEqual(imposto.find("nfe:IPI", ns) is not None, has_ipi)
                ii_xml = imposto.find("nfe:II", ns)
                self.assertEqual(ii_xml is not None, has_ii)
                if has_ii:
                    self.assertEqual(
                        {element.tag.rsplit("}", 1)[-1]: element.text for element in ii_xml},
                        ii,
                    )

    def test_serializacao_default(self):
        path = os.path.join(os.path.dirname(__file__), "XMLs")
        xml = render_xml(
            path, "jinja_template.xml", False, tag1="oi", tag2="ola", tag3="comovai"
        )

        result = open(os.path.join(path, "jinja_result.xml"), "r").read()
        self.assertEqual(xml + "\n", result)

    def test_serializacao_remove_empty(self):
        path = os.path.join(os.path.dirname(__file__), "XMLs")
        xmlElem = render_xml(
            path, "jinja_template.xml", True, tag1="oi", tag2="ola", tag3="comovai"
        )
        xml = etree.tostring(xmlElem, encoding=str)
        result = open(os.path.join(path, "jinja_remove_empty.xml"), "r").read()
        self.assertEqual(xml + "\n", result)

    def test_sanitize_response(self):
        path = os.path.join(os.path.dirname(__file__), "XMLs")
        xml_to_clear = open(os.path.join(path, "jinja_result.xml"), "r").read()
        xml, obj = sanitize_response(xml_to_clear)
        self.assertEqual(xml, xml_to_clear)
        self.assertEqual(obj.tpAmb, "oi")
        self.assertEqual(obj.CNPJ, "ola")
        self.assertEqual(obj.indNFe, "")
        self.assertEqual(obj.indEmi, "comovai")