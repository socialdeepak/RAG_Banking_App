"""Streamlit demo for a synthetic relationship-manager knowledge assistant."""

import base64
import json
import os
import time
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from chunking.recursive_chunker import RecursiveChunker
from config.settings import chunking
from database.db_connection import DatabaseConnection
from database.seed_synthetic_home_loans import seed_home_loans
from embedding.embedding_manager import EmbeddingManager
from embedding.embedding_model import EmbeddingModel
from ingestion.csv_loader import CSVLoader
from ingestion.document_loader import WordLoader
from ingestion.metadata_extractor import MetadataExtractor
from ingestion.pdf_loader import PDFLoader
from ingestion.remote_csv_loader import RemoteCSVLoader
from rag.rag_chain import RAGChain
from retrieval.retriever import Retriever
from retrieval.vector_store import VectorStore

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIRECTORY = PROJECT_ROOT / "data"
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".csv", ".txt"}

load_dotenv(PROJECT_ROOT / ".env", override=False)

_database_setting = Path(os.getenv("DATABASE_PATH", "data/banking_rag.db"))
DATABASE_PATH = _database_setting if _database_setting.is_absolute() else PROJECT_ROOT / _database_setting
HERO_IMAGE_PATH = PROJECT_ROOT / "assets" / "banking-hero.png"
HERO_IMAGE_URI = ""
if HERO_IMAGE_PATH.exists():
    HERO_IMAGE_URI = "data:image/png;base64," + base64.b64encode(HERO_IMAGE_PATH.read_bytes()).decode("ascii")




st.set_page_config(
    page_title="Northstar Banking | Knowledge Desk",
    page_icon=":material/account_balance:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      :root { --ink:#102a43; --muted:#64748b; --blue:#1e4fa3; --navy:#123d73; --canvas:#f7f9fc; }
      .stApp { background:var(--canvas); color:var(--ink); }
      .block-container { max-width:1320px; padding-top:.55rem; padding-bottom:3rem; }
      [data-testid="stSidebar"] { display:none; }
      header[data-testid="stHeader"] { background:transparent; }
      .bank-nav { background:linear-gradient(90deg,#123d73 0%,#1d5aaa 100%); color:white;
        margin:-.55rem -1.5rem 1rem -1.5rem; padding:.85rem 2.2rem;
        display:flex; align-items:center; justify-content:space-between; }
      .bank-nav .brand { font-size:1.15rem; font-weight:800; letter-spacing:.2px; }
      .bank-nav .nav-links { color:#d9e7f7; font-size:.86rem; }
      .hero { background:linear-gradient(90deg,rgba(13,70,135,.94) 0%,rgba(24,92,150,.72) 42%,rgba(24,92,150,.05) 75%),
        url("__HERO_IMAGE_URI__") center 48%/cover no-repeat;
        color:white; min-height:210px; border-radius:12px; margin:.15rem 0 1.1rem;
        padding:2.2rem 2.8rem; box-shadow:0 10px 24px rgba(27,72,120,.10); }
      .hero h1 { color:white; margin:0 0 .6rem; font-size:2.15rem; text-shadow:0 2px 8px rgba(10,43,82,.35); }
      .hero p { color:#edf5ff; margin:0; max-width:520px; font-size:1rem; text-shadow:0 1px 6px rgba(10,43,82,.35); }
      .demo-banner { border:1px solid #dbe6f1; background:white; color:#52667a;
        border-radius:8px; padding:.65rem .9rem; margin:.45rem 0 1rem; }
      .metric-card { background:white; border:1px solid #e2e8f0; border-radius:10px;
        padding:.85rem 1rem; min-height:78px; box-shadow:0 3px 12px rgba(30,65,100,.04); }
      .metric-label { color:#7b8ba0; font-size:.78rem; }
      .metric-value { color:#173e70; font-size:1.35rem; font-weight:800; margin-top:.15rem; }
      .stChatMessage { border:1px solid #e3e9f0; border-radius:12px; background:white; }
      div[data-testid="stExpander"] { border-color:#dbe5eb; border-radius:10px; }
      .small-note { color:#667b8b; font-size:.82rem; }
    </style>
    """.replace("__HERO_IMAGE_URI__", HERO_IMAGE_URI),
    unsafe_allow_html=True,
)


def find_documents():
    """Find supported source files using paths anchored to this project."""
    if not DATA_DIRECTORY.exists():
        return []
    return sorted(
        path for path in DATA_DIRECTORY.rglob("*")
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
        and "__pycache__" not in path.parts
    )


def document_library_signature(documents):
    file_signature = tuple(
        (str(path), path.stat().st_mtime_ns, path.stat().st_size)
        for path in documents
    )
    database_path = DATABASE_PATH
    database_signature = (
        str(database_path), database_path.stat().st_mtime_ns, database_path.stat().st_size
    ) if database_path.exists() else None
    embedding_signature = (
        EmbeddingModel.provider(),
        os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
        os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text"),
        os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        chunking["chunk_size"],
        chunking["overlap"],
    )
    llm_provider = os.getenv("LLM_PROVIDER", "openai" if os.getenv("OPENAI_API_KEY") else "ollama")
    llm_signature = (
        llm_provider,
        os.getenv("OPENAI_CHAT_MODEL", "gpt-5.1"),
        os.getenv("OLLAMA_CHAT_MODEL", "qwen2.5:3b"),
        os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
    )
    return file_signature, database_signature, embedding_signature, llm_signature


def load_file(file_path):
    """Extract text from supported document types; kept as a simple testable helper."""
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        records = PDFLoader.load_pdf(file_path)
        return "\n\n".join(record["text"] for record in records)
    if suffix == ".docx":
        records = WordLoader.load_word(file_path)
        return "\n\n".join(record["text"] for record in records)
    if suffix == ".csv":
        return CSVLoader.to_text(file_path)
    return file_path.read_text(encoding="utf-8")


def _text_from_row(row):
    return "\n".join(f"{key.replace('_', ' ').title()}: {value}" for key, value in row.items() if value)


def _product_for_document(path):
    stem = path.stem.lower()
    mapping = {
        "home": "Home Purchase Loan", "vehicle": "Vehicle Purchase Loan",
        "auto": "Vehicle Purchase Loan", "education": "Education Loan",
        "personal": "Personal Loan", "business": "Small Business Loan",
    }
    for token, label in mapping.items():
        if token in stem:
            return label
    return "General Banking"


@st.cache_resource(show_spinner="Preparing the demo library…")
def create_document_library(signature):
    documents = find_documents()
    store = VectorStore()
    embedding_manager = EmbeddingManager()
    chunker = RecursiveChunker(chunk_size=chunking["chunk_size"], overlap=chunking["overlap"])
    indexed_documents, failed_documents = [], []
    synthetic_customer_count = 0

    for document in documents:
        relative_path = str(document.relative_to(DATA_DIRECTORY))
        base_metadata = MetadataExtractor.extract_metadata(document)
        base_metadata.update({
            "source": relative_path,
            "loan_type": _product_for_document(document),
            "synthetic": True,
        })
        try:
            if document.suffix.lower() == ".csv":
                rows = CSVLoader.load_csv(document)
                texts, metadatas = [], []
                for row in rows:
                    text = _text_from_row(row)
                    if not text.strip():
                        continue
                    metadata = dict(base_metadata)
                    metadata.update({key: value for key, value in row.items() if key in {
                        "case_id", "customer_id", "loan_type", "record_type", "is_synthetic"
                    } and value})
                    if row.get("loan_type"):
                        metadata["loan_type"] = row["loan_type"]
                    metadata["record_type"] = "synthetic_case" if row.get("case_id") else "document_catalog"
                    texts.append(text)
                    metadatas.append(metadata)
                if texts:
                    store.add(texts, embeddings=embedding_manager.get_embeddings(texts), metadatas=metadatas)
                indexed_documents.append(relative_path)
                continue

            chunks = chunker.chunk_text(load_file(document))
            if not chunks:
                continue
            store.add(
                chunks,
                embeddings=embedding_manager.get_embeddings(chunks),
                metadatas=[dict(base_metadata) for _ in chunks],
            )
            indexed_documents.append(relative_path)
        except Exception as exc:  # noqa: BLE001 - report unreadable source files without stopping the library
            failed_documents.append((relative_path, f"{type(exc).__name__}: {exc}"))

    database = DatabaseConnection(DATABASE_PATH)
    loan_types = (
        ("home_loans", "Home Purchase Loan", "synthetic_home_loan_customer"),
        ("vehicle_loans", "Vehicle Purchase Loan", "synthetic_vehicle_loan_customer"),
        ("education_loans", "Education Loan", "synthetic_education_loan_customer"),
        ("personal_loans", "Personal Loan", "synthetic_personal_loan_customer"),
        ("small_business_loans", "Small Business Loan", "synthetic_small_business_loan_customer"),
    )
    for table_name, loan_type, record_type in loan_types:
        rows = database.execute(
            f"SELECT customer_id, name, profile_json FROM {table_name} WHERE is_synthetic = 1 ORDER BY customer_id",
            fetchall=True,
        )
        texts, metadatas = [], []
        for row in rows or []:
            profile = dict(row)
            details = json.loads(profile["profile_json"])
            texts.append(
                f"Synthetic {loan_type} customer profile. "
                + " ".join(f"{key.replace('_', ' ')}: {value}." for key, value in details.items())
            )
            metadatas.append({
                "source": f"SQLite:{table_name}", "customer_id": profile["customer_id"],
                "record_type": record_type, "loan_type": loan_type, "synthetic": True,
            })
        if texts:
            store.add(texts, embeddings=embedding_manager.get_embeddings(texts), metadatas=metadatas)
        synthetic_customer_count += len(texts)

    return RAGChain(Retriever(store, embedding_manager)), store, indexed_documents, failed_documents, synthetic_customer_count


@st.cache_resource
def seed_demo_database(database_path):
    return seed_home_loans(database_path)

current_provider = "OpenAI" if os.getenv("LLM_PROVIDER", "").lower() == "openai" else "Ollama"
st.session_state.setdefault("model_provider", current_provider)

st.markdown(
    '<div class="bank-nav"><div class="brand">🏦 Northstar Bank</div>'
    '<div class="nav-links">Personal Banking &nbsp;|&nbsp; Relationship Manager Desk &nbsp;|&nbsp; Support</div></div>',
    unsafe_allow_html=True,
)

provider_row = st.container(horizontal=True, horizontal_alignment="right")
with provider_row:
    provider = st.segmented_control(
        "Provider",
        ["Ollama", "OpenAI"],
        key="model_provider",
        width="content",
    )
    if provider == "Ollama":
        os.environ["LLM_PROVIDER"] = "ollama"
        os.environ["EMBEDDING_PROVIDER"] = "ollama"
        st.caption(f"Chat: {os.getenv('OLLAMA_CHAT_MODEL', 'qwen2.5:3b')}")
        st.caption(f"Embedding: {os.getenv('OLLAMA_EMBEDDING_MODEL', 'nomic-embed-text')}")
    else:
        os.environ["LLM_PROVIDER"] = "openai"
        openai_key = os.getenv("OPENAI_API_KEY", "").strip()
        os.environ["EMBEDDING_PROVIDER"] = "openai" if openai_key else "hash"
        st.caption(f"Chat: {os.getenv('OPENAI_CHAT_MODEL', 'gpt-5.1')}")
        if openai_key:
            st.caption(f"Embedding: {os.getenv('OPENAI_EMBEDDING_MODEL', 'text-embedding-3-small')}")
        else:
            st.warning("Configure OPENAI_API_KEY in .env.")


def load_remote_fraud_dataset():
    try:
        rows = RemoteCSVLoader.load_via_curl()
        st.session_state.fraud_dataset = rows
        st.session_state.fraud_dataset_error = None
        st.session_state.fraud_dataset_loaded_at = time.time()
    except RuntimeError as exc:
        st.session_state.fraud_dataset = []
        st.session_state.fraud_dataset_error = str(exc)
        st.session_state.fraud_dataset_loaded_at = time.time()


st.session_state.setdefault("fraud_dataset", None)
st.session_state.setdefault("fraud_dataset_error", None)
st.session_state.setdefault("fraud_dataset_loaded_at", None)
try:
    remote_refresh_minutes = max(1, int(os.getenv("REMOTE_DATA_REFRESH_MINUTES", "60")))
except ValueError:
    remote_refresh_minutes = 60
remote_refresh_seconds = remote_refresh_minutes * 60
if RemoteCSVLoader.is_stale(
    st.session_state.fraud_dataset_loaded_at,
    remote_refresh_seconds,
):
    with st.spinner("Loading the remote credit-card fraud dataset with curl…"):
        load_remote_fraud_dataset()


@st.fragment(run_every=f"{remote_refresh_seconds}s")
def refresh_remote_fraud_if_stale():
    if RemoteCSVLoader.is_stale(
        st.session_state.fraud_dataset_loaded_at,
        remote_refresh_seconds,
    ):
        load_remote_fraud_dataset()

seed_demo_database(str(DATABASE_PATH))
documents = find_documents()
signature = document_library_signature(documents)
st.session_state.setdefault("document_library_signature", signature)
latest_signature = document_library_signature(documents)
if latest_signature != st.session_state.document_library_signature:
    st.session_state.document_library_signature = latest_signature
    create_document_library.clear()
rag_chain, vector_store, indexed_documents, failed_documents, synthetic_customer_count = create_document_library(
    latest_signature
)

case_file = DATA_DIRECTORY / "raw" / "csv" / "synthetic_rm_cases.csv"
demo_cases = CSVLoader.load_csv(case_file) if case_file.exists() else []

products = sorted({str(case.get("loan_type", "")) for case in demo_cases if case.get("loan_type")})

st.markdown(
    '<section class="hero"><h1>Knowledge solutions tailored for relationship managers</h1>'
    '<p>Find policy guidance, product checklists, and documented next steps for everyday banking conversations.</p></section>',
    unsafe_allow_html=True,
)
effective_product = st.pills(
    "Explore loan solutions",
    ["All products", *products],
    default="All products",
    selection_mode="single",
)
st.markdown(
    '<div class="demo-banner"><strong>Fictional training environment</strong> · '
    'Policy documents and customer cases are synthetic. Verify all rates and eligibility in approved systems.</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    heading, refresh = st.columns([5, 1], vertical_alignment="center")
    with heading:
        st.subheader("Credit-card compromise check", divider=False)
        st.caption("Search the remotely loaded synthetic transaction dataset by customer or card ID.")
    with refresh:
        if st.button("Refresh data", icon=":material/refresh:", width="stretch"):
            with st.spinner("Refreshing the remote fraud dataset with curl…"):
                load_remote_fraud_dataset()
            st.rerun()

    fraud_rows = st.session_state.fraud_dataset or []
    if st.session_state.fraud_dataset_error:
        st.warning(st.session_state.fraud_dataset_error)
    elif fraud_rows:
        st.caption(f"{len(fraud_rows):,} remote transactions loaded")
    if st.session_state.fraud_dataset_loaded_at:
        loaded_at = time.strftime(
            "%Y-%m-%d %H:%M:%S",
            time.localtime(st.session_state.fraud_dataset_loaded_at),
        )
        st.caption(f"Last remote refresh: {loaded_at}")

    lookup, lookup_action = st.columns([4, 1], vertical_alignment="bottom")
    with lookup:
        lookup_value = st.text_input(
            "Customer ID or card ID",
            placeholder="Example: CU00022008 or CA000000001",
            key="fraud_lookup",
        )
    with lookup_action:
        run_lookup = st.button("Check compromise", type="primary", width="stretch")

    if run_lookup:
        lookup_value = lookup_value.strip().upper()
        if not lookup_value:
            st.info("Enter a customer ID or card ID.")
        elif not fraud_rows:
            st.warning("The remote fraud dataset is unavailable. Use Refresh data and try again.")
        else:
            matches = [
                row for row in fraud_rows
                if lookup_value in {
                    str(row.get("customer_id", "")).upper(),
                    str(row.get("card_id", "")).upper(),
                    str(row.get("transaction_id", "")).upper(),
                }
            ]
            if not matches:
                st.success("No matching customer, card, or transaction was found in the loaded dataset.")
            else:
                fraud_matches = [
                    row for row in matches
                    if str(row.get("is_fraud", "")).strip() == "1"
                ]
                card_ids = sorted({
                    str(row.get("card_id", "")).strip()
                    for row in matches if row.get("card_id")
                })
                customer_ids = sorted({
                    str(row.get("customer_id", "")).strip()
                    for row in matches if row.get("customer_id")
                })

                if fraud_matches:
                    st.error(
                        f"Potential compromise indicators: {len(fraud_matches):,} "
                        f"fraud-labeled transaction(s) found."
                    )
                else:
                    st.success("No fraud-labeled transaction found for this lookup.")

                st.caption(
                    f"{len(matches):,} matching transaction(s) · "
                    f"{len(card_ids)} card(s) · "
                    f"{len(customer_ids)} customer(s)"
                )

                fraud_matches.sort(
                    key=lambda row: str(row.get("transaction_datetime", "")),
                    reverse=True,
                )
                display_rows = fraud_matches[:10] if fraud_matches else matches[:10]
                st.dataframe(
                    [
                        {
                            "Transaction": row.get("transaction_id"),
                            "Date/time": row.get("transaction_datetime"),
                            "Card": row.get("card_id"),
                            "Customer": row.get("customer_id"),
                            "Fraud type": row.get("fraud_type"),
                            "Amount": row.get("fraud_amount_lost") or row.get("transaction_amount"),
                            "Outcome": row.get("post_transaction_outcome"),
                        }
                        for row in display_rows
                    ],
                    hide_index=True,
                    width="stretch",
                )
                st.caption(
                    "This is a synthetic dataset lookup, not a real-time bank security decision. "
                    "Confirm suspected compromise through authorized card-security systems."
                )

metric_columns = st.columns(4)
metrics = [
    ("Source files", str(len(indexed_documents))),
    ("Search records", f"{len(vector_store):,}"),
    ("Demo cases", str(len(demo_cases))),
    ("Loan profiles", str(synthetic_customer_count)),
]
for column, (label, value) in zip(metric_columns, metrics):
    column.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div></div>', unsafe_allow_html=True,
    )

top_actions = st.container(horizontal=True, horizontal_alignment="right")
with top_actions:
    if st.button("Refresh RAG library", icon=":material/refresh:", width="content"):
        st.session_state.document_library_signature = document_library_signature(find_documents())
        create_document_library.clear()
        st.rerun()
    if st.button("Clear conversation", icon=":material/delete_sweep:", width="content"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "suggested_question" not in st.session_state:
    st.session_state.suggested_question = None

st.markdown("#### Try a workflow question")
prompt_columns = st.columns(4)
suggestions = [
    "Which documents are still missing, and what should the RM request next?",
    "What can we safely tell the customer about the current status?",
    "Which team should handle the next step and what needs verification?",
    "Summarize the product checklist and cite the source documents.",
]
for column, suggestion in zip(prompt_columns, suggestions):
    if column.button(suggestion, width="stretch", key=f"suggest-{suggestions.index(suggestion)}"):
        st.session_state.suggested_question = suggestion
        st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="🏦" if message["role"] == "assistant" else None):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("sources"):
            st.caption("Sources: " + " · ".join(message["sources"]))
            with st.expander("Review evidence used"):
                for evidence in message.get("evidence", []):
                    metadata = evidence.get("metadata", {})
                    st.markdown(f"**{metadata.get('source', 'Source')}** · relevance {evidence.get('score', 0):.2f}")
                    st.write(evidence.get("text", ""))

typed_question = st.chat_input("Ask about a policy, checklist, or demo case")
question = st.session_state.suggested_question or typed_question
st.session_state.suggested_question = None
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    filters = {"loan_type": effective_product} if effective_product != "All products" else None
    extra_context = None
    history = st.session_state.messages[-7:-1]
    with st.chat_message("assistant", avatar="🏦"):
        with st.spinner("Searching the library and preparing a source-grounded response…"):
            response = rag_chain.ask(
                question, k=5, filters=filters, extra_context=extra_context, history=history
            )
        st.markdown(response["answer"])
        if response["sources"]:
            st.caption("Sources: " + " · ".join(response["sources"]))
            with st.expander("Review evidence used"):
                for evidence in response.get("results", []):
                    metadata = evidence.get("metadata", {})
                    st.markdown(f"**{metadata.get('source', 'Source')}** · relevance {evidence.get('score', 0):.2f}")
                    st.write(evidence.get("text", ""))
        else:
            st.warning("No supporting passages matched. Try another phrase or broaden the product scope.")
    st.session_state.messages.append({
        "role": "assistant", "content": response["answer"],
        "sources": response.get("sources", []), "evidence": response.get("results", []),
    })
