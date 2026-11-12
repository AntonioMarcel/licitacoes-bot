"""Testa a busca semântica: python scripts/99_testar_busca.py "pergunta" ..."""
import sys
from common import EMBEDDING_MODEL, openai_client, supabase_admin

PADRAO = ["o que é estudo técnico preliminar", "elementos do termo de referência",
          "limite de valor para dispensa de licitação", "quais são as modalidades de licitação",
          "sanções aplicáveis ao licitante", "prazo de vigência dos contratos de serviços contínuos"]
oa, sb = openai_client(), supabase_admin()
for q in sys.argv[1:] or PADRAO:
    emb = oa.embeddings.create(model=EMBEDDING_MODEL, input=q).data[0].embedding
    rows = sb.rpc("match_documents", {"query_embedding": emb, "match_count": 4}).execute().data
    print(f"\n{q}\n  " + "\n  ".join(f"{r['similarity']:.3f}  {r['metadata']['artigo_rotulo']} (parte {r['metadata']['parte']})" for r in rows))
