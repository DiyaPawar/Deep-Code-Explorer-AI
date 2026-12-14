import streamlit as st
import os, zipfile, shutil, stat, time

from ingest import process_repo
from rag_pipeline import ask_question, repo_summary
from graph_builder import render_graph
from function_parser import find_function

UPLOAD_DIR = "uploaded_repo"

st.set_page_config(page_title="Deep Code Explorer", layout="wide")

# -------- FONT -------- #
st.markdown("""
<style>
html, body, [class*="css"] { font-size: 18px; }
h1 { font-size: 34px !important; }
h2 { font-size: 26px !important; }
h3 { font-size: 22px !important; }
button, input, textarea { font-size: 17px !important; }
</style>
""", unsafe_allow_html=True)

# -------- SAFE DELETE -------- #
def remove_readonly(func, path, exc_info):
    os.chmod(path, stat.S_IWRITE)
    func(path)

def reset_dirs():
    if os.path.exists(UPLOAD_DIR):
        try:
            shutil.rmtree(UPLOAD_DIR, onerror=remove_readonly)
        except Exception:
            time.sleep(1)
            try:
                shutil.rmtree(UPLOAD_DIR, onerror=remove_readonly)
            except Exception:
                st.warning("Could not fully clear previous upload. Continuing...")

    os.makedirs(UPLOAD_DIR, exist_ok=True)

# -------- HEADER -------- #
st.title("Deep Code Explorer")
st.markdown("AI-Powered Repository Analysis System")

st.divider()

# -------- UPLOAD -------- #
st.subheader("Upload Repository")

files = st.file_uploader("Upload ZIP or files", accept_multiple_files=True)

if files:
    reset_dirs()

    for f in files:
        path = os.path.join(UPLOAD_DIR, f.name)

        with open(path, "wb") as file:
            file.write(f.read())

        if f.name.endswith(".zip"):
            try:
                with zipfile.ZipFile(path, "r") as z:
                    z.extractall(UPLOAD_DIR)
            except:
                st.warning("ZIP extraction issue with one file")

    st.success("Repository uploaded")

    with st.spinner("Processing..."):
        ok = process_repo(UPLOAD_DIR)

    if ok:
        st.info(repo_summary())
    else:
        st.error("No valid files found")

st.divider()

# -------- QUERY -------- #
st.subheader("Query")

if not os.path.exists(UPLOAD_DIR):
    st.warning("Upload repository first")
    st.stop()

mode = st.selectbox("Mode", [
    "Ask Question",
    "Explain File",
    "Architecture",
    "Function (AI)",
    "Function (Exact)"
])

level = st.selectbox("Level", ["Introductory", "Moderate", "Advanced"])

query = ""

if mode == "Ask Question":
    query = st.text_input("Enter question")

elif mode == "Explain File":
    f = st.text_input("Enter file name")
    if f:
        query = f"Explain file {f}"

elif mode == "Architecture":
    query = "Explain full architecture"

elif mode == "Function (AI)":
    fn = st.text_input("Enter function name")
    if fn:
        query = f"Explain function {fn}"

elif mode == "Function (Exact)":
    fn = st.text_input("Enter function name")
    if fn:
        results = find_function(UPLOAD_DIR, fn)

        if results:
            for r in results:
                st.markdown(f"### {r['name']}")
                st.write(f"File: {r['file']}")
                st.write(f"Line: {r['lineno']}")
                st.write(f"Arguments: {r['args']}")
                st.write(f"Docstring: {r['doc']}")
        else:
            st.warning("No function found")

if query:
    with st.spinner("Analyzing..."):
        answer = ask_question(query, level)

    st.subheader("Result")
    st.write(answer)

st.divider()

# -------- GRAPH -------- #
st.subheader("Dependency Graph")

if st.button("Generate Graph"):
    graph_file = render_graph(UPLOAD_DIR)

    if graph_file and os.path.exists(graph_file):
        with open(graph_file, "r", encoding="utf-8") as f:
            st.components.v1.html(f.read(), height=650)
    else:
        st.warning("Graph available only for Python repositories")