# IT Support Assistant — RAG Pipeline

## Fichiers
- `notebooks/06_rag_pipeline.ipynb` : notebook explicatif et exécutable.
- `app/rag_service.py` : service Python réutilisable dans FastAPI.
- `requirements-rag.txt` : dépendances.
- `.env.example` : variables d'environnement.

## Pré-requis
Exécutez les notebooks 01 à 05 du pack Jour 1. La base `chroma_db/` doit contenir la collection `it_support_handbook`.
Le modèle d'embeddings doit rester identique à celui utilisé pour indexer les documents : `sentence-transformers/all-MiniLM-L6-v2`.

## Installation
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-rag.txt
cp .env.example .env
```
Ajoutez votre vraie clé `GROQ_API_KEY` dans `.env`. Ne partagez jamais cette clé et ne la commitez pas dans Git.

## Exécuter
Lancez Jupyter depuis la racine du projet :
```bash
jupyter lab
```
Ouvrez `notebooks/06_rag_pipeline.ipynb` et exécutez les cellules dans l'ordre.

## Utiliser le service depuis Python
```python
from dotenv import load_dotenv
from app.rag_service import RAGService

load_dotenv()
rag = RAGService(persist_directory="chroma_db", top_k=3)
result = rag.ask("How can I troubleshoot a Wi-Fi connection?")
print(result)
```

## Remarques
- Le nom du modèle Groq peut évoluer selon sa disponibilité. Modifiez `GROQ_MODEL` dans `.env` si nécessaire.
- `top_k=3` est un point de départ à évaluer avec des questions IT réelles.
- Le prompt réduit les réponses non fondées, mais ne garantit pas zéro hallucination.
- Les métadonnées ChromaDB doivent contenir `source` et `page`.\n