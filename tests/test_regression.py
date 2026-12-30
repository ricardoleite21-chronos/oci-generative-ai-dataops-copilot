"""Regression suite for CLI, input validation and offline cloud adapter contracts."""
import contextlib
import io
import json
import os
import runpy
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

from copilot.api import build_app
from copilot.cloud import OracleIndex, LangChainGenerator, cloud_settings, make_cloud
from copilot.evaluation import evaluate
from copilot.retrieval import load_chunks, Hit
from copilot.service import Copilot, ROOT
from test_copilot import FakeConnection, FakeEmbedding


def cli(*args):
    with patch.object(sys, "argv", ["copilot", *args]), contextlib.redirect_stdout(io.StringIO()) as result:
        runpy.run_module("copilot", run_name="__main__")
    return result.getvalue()


class RegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)

    def test_cli_local_and_trace(self):
        trace = self.path / "trace.jsonl"
        result = json.loads(cli("ask", "atraso workflow ETL SLA", "--trace", str(trace)))
        self.assertEqual(result["status"], "answered")
        self.assertTrue(result["sources"])
        self.assertNotIn("atraso workflow", trace.read_text())

    def test_cli_eval_files(self):
        output = self.path / "nested" / "result.json"
        summary = json.loads(cli("evaluate", "--output", str(output)))
        self.assertEqual(summary["passed"], 22)
        self.assertEqual(len(json.loads(output.read_text())["rows"]),22)

    def test_cli_cloud_ingest_requires_confirmation(self):
        with patch("copilot.cloud.make_cloud") as make:
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
                cli("ingest-cloud")
            self.assertEqual(exc.exception.code,2)
            make.assert_not_called()
            make.return_value.index.ingest.return_value=20
            self.assertIn("20",cli("ingest-cloud","--confirm"))
            make.return_value.index.ingest.assert_called_once_with()

    def test_cli_cloud_ask_uses_adapter(self):
        trace = self.path / "trace.jsonl"
        with patch("copilot.cloud.make_cloud", return_value=Copilot.local()) as make:
            r=json.loads(cli("ask","atraso workflow ETL SLA","--mode","oci","--trace",str(trace)))
        self.assertEqual(r["status"],"answered")
        make.assert_called_once_with(trace_path=trace)

    def test_api_factory_and_failure_redaction(self):
        with patch.dict(os.environ, {"COPILOT_MODE":"local","TRACE_FILE":str(self.path/"trace.jsonl")}, clear=True):
            client=TestClient(build_app())
            self.assertEqual(client.get("/health").json()["mode"],"local-extractive")
        with patch.dict(os.environ, {"COPILOT_MODE":"invalid"}, clear=True):
            with self.assertRaisesRegex(ValueError,"COPILOT_MODE inválido"):
                build_app()
        service=Copilot.local()
        with patch.dict(os.environ, {"COPILOT_MODE":"oci","TRACE_FILE":str(self.path/"trace.jsonl")}, clear=True), patch("copilot.cloud.make_cloud",return_value=service) as make:
            client=TestClient(build_app())
            make.assert_called_once_with(trace_path=self.path/"trace.jsonl")
            with patch.object(service,"ask",side_effect=RuntimeError("private test marker")):
                response=client.post("/ask",json={"question":"erro"})
                self.assertEqual(response.status_code,503)
                self.assertNotIn("private test marker",response.text)

    def test_chunk_validation(self):
        with self.assertRaisesRegex(ValueError,"Chunking inválido"):
            load_chunks(self.path,max_words=2,overlap=2)
        (self.path/"empty.md").write_text("",encoding="utf-8")
        (self.path/"title.md").write_text("# Title only",encoding="utf-8")
        (self.path/"source.md").write_text("# Source\n\nconteúdo de teste",encoding="utf-8")
        self.assertEqual(len(load_chunks(self.path)),1)
        (self.path/"large.md").write_text("x"*100_001,encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"grande demais"):
            load_chunks(self.path)

    def test_empty_evaluation(self):
        f=self.path/"empty.json";f.write_text("[]")
        with self.assertRaisesRegex(ValueError,"vazio"):
            evaluate(path=f)

    def test_mismatched_embeddings(self):
        chunks=load_chunks(ROOT/"data/runbooks")[:2]
        fake=Mock()
        fake.embed_documents.return_value=[[1,0],[1,0,0]]
        connect=Mock()
        with self.assertRaisesRegex(ValueError,"inconsistente"):
            OracleIndex(chunks,fake,connect,"fake").ingest()
        connect.assert_not_called()

    def test_non_text_response(self):
        chunk=load_chunks(ROOT/"data/runbooks")[0]
        chat=Mock()
        chat.invoke.return_value=types.SimpleNamespace(content=[{"type":"unknown"}])
        self.assertEqual(LangChainGenerator(chat).generate("pergunta",[Hit(chunk,0.9)]),"SEM_EVIDENCIA")

    def test_cloud_missing_and_valid_settings(self):
        with patch.dict(os.environ,{"COPILOT_ALLOW_CLOUD":"1"},clear=True):
            with self.assertRaisesRegex(ValueError,"OCI_REGION"):
                cloud_settings()
        with patch.dict(os.environ,{"COPILOT_ALLOW_CLOUD":"1","OCI_REGION":"us-ashburn-1","OCI_COMPARTMENT_ID":"synthetic","OCI_CONFIG_FILE":str(self.path/"config")},clear=True):
            settings=cloud_settings()
            self.assertEqual(settings["service_endpoint"],"https://inference.generativeai.us-ashburn-1.oci.oraclecloud.com")
            self.assertEqual(settings["auth_profile"],"DEFAULT")

    def test_make_cloud_contract_with_fake_vendor_modules(self):
        # No real account, keys, or network—test construction and connection
        # binding against in-memory doubles of the optional SDKs.
        values={"COPILOT_ALLOW_CLOUD":"1","OCI_REGION":"us-ashburn-1",
                "OCI_COMPARTMENT_ID":"synthetic-test","OCI_EMBED_MODEL":"test-embedding",
                "OCI_CHAT_MODEL":"test-chat","ORACLE_USER":"test-user",
                "ORACLE_PASSWORD":"synthetic-placeholder","ORACLE_DSN":"test-dsn",
                "OCI_CONFIG_FILE":str(self.path/"config"),"OCI_MIN_SIMILARITY":"0.7"}
        langchain=types.ModuleType("langchain_oci")
        langchain.ChatOCIGenAI=Mock()
        langchain.OCIGenAIEmbeddings=Mock(return_value=FakeEmbedding())
        oracle=types.ModuleType("oracledb");oracle.connect=Mock(return_value=FakeConnection())
        with patch.dict(sys.modules,{"langchain_oci":langchain,"oracledb":oracle}), patch.dict(os.environ,values,clear=True):
            service=make_cloud(trace_path=self.path/"trace.jsonl")
            self.assertEqual(service.threshold,0.7)
            self.assertEqual(service.generator.name,"oci-langchain")
            self.assertEqual(service.index.ingest(),20)
            oracle.connect.assert_called_once_with(user="test-user",password="synthetic-placeholder",dsn="test-dsn")
            self.assertEqual(langchain.ChatOCIGenAI.call_args.kwargs["model_kwargs"]["temperature"],0)
            with patch.dict(os.environ,{"OCI_MIN_SIMILARITY":"1.1"}):
                with self.assertRaisesRegex(ValueError,"OCI_MIN_SIMILARITY"):
                    make_cloud()
        
if __name__ == "__main__":
    unittest.main()
