import re
import streamlit as st
import os
import tempfile

from src.pipeline import initialize_prep, ask_question

def display_sources(sources):
    if not sources:
        return

    valid_citations=sources.get("valid_citations", [])
    valid_citations=list(dict.fromkeys(valid_citations))

    if valid_citations:
        with st.expander(f"📚 Sources ({len(valid_citations)})"):
            for citation in valid_citations:
                source_name, separator, page_info=citation.partition(", Page: ")
                with st.container(border=True):
                    st.markdown(f"📄 **{source_name}**")
                    if separator and page_info != "None":
                        st.caption(f"PDF Document · Page {page_info}")
                    else:
                        st.caption("Text document · No page number")

st.set_page_config(page_title="PrepWise AI",page_icon="🎓",layout="wide")

# Custom CSS
st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: #0E1117;
    color: #F1F5F9;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1100px;
}

/* Main heading */
h1 {
    color: #A78BFA !important;
    font-weight: 700 !important;
}

/* Subheadings */
h2, h3 {
    color: #E2E8F0 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #161B27;
    border-right: 1px solid #293244;
}

/* Buttons */
.stButton > button {
    background-color: #7C3AED;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.6rem 1rem;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background-color: #6D28D9;
    color: white;
    border: none;
}

/* Chat input */
[data-testid="stChatInput"] {
    border-radius: 12px;
}

/* Dividers */
hr {
    border-color: #293244;
}

/* Info messages */
[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Chat workspace */
[data-testid="stChatMessage"] {
    background-color: #171D29;
    border: 1px solid #293244;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 14px;
}

/* Chat message text */
[data-testid="stChatMessage"] p {
    color: #E2E8F0;
    line-height: 1.7;
    font-size: 15px;
}

/* Source expander */
[data-testid="stExpander"] {
    background-color: #171D29;
    border: 1px solid #344054;
    border-radius: 10px;
    margin-top: 12px;
}

/* Chat input */
[data-testid="stChatInput"] {
    border: 1px solid #475569;
    border-radius: 14px;
    background-color: #171D29;
}

/* Captions */
.stCaption {
    color: #94A3B8;
}

/* Welcome panel */
.welcome-panel {
    background: linear-gradient(135deg, #1B2233, #252044);
    border: 1px solid #41416A;
    border-radius: 18px;
    padding: 30px;
    margin: 20px 0;
}

.welcome-panel h2 {
    color: #C4B5FD !important;
    margin-bottom: 12px;
}

.welcome-panel p {
    color: #CBD5E1;
    line-height: 1.7;
}

</style>
""", unsafe_allow_html=True)

# Initialize session state
if "pipeline" not in st.session_state:
    st.session_state.pipeline = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "loaded_file_names" not in st.session_state:
    st.session_state.loaded_file_names = []

# Heading
st.title("🎓 PrepWise AI")
st.subheader("Your AI-powered study and interview preparation assistant")

st.write(
    "Upload your study materials and ask questions. "
    "PrepWise AI will find relevant information from your documents."
)

st.divider()

# Sidebar
with st.sidebar:
    st.header("📚 Knowledge Base")
    uploaded_files = st.file_uploader("Upload PDF or TXT files",type=["pdf", "txt"],accept_multiple_files=True)

    if uploaded_files:
        st.write("### Selected Documents")
        for file in uploaded_files:
            st.write(f"📄 {file.name}")

    selected_names = [file.name for file in uploaded_files] if uploaded_files else []

    knowledge_base_ready = (
        st.session_state.pipeline is not None
        and selected_names == st.session_state.loaded_file_names
    )

    st.divider()

    st.write("### Your Knowledge Base")

    if knowledge_base_ready:
        st.success("🟢 Knowledge Base Ready")
        st.caption(f"{len(st.session_state.loaded_file_names)} documents loaded")

        for name in st.session_state.loaded_file_names:
            st.write(f"📄 {name}")

    elif st.session_state.pipeline is not None:
        st.warning("Document selection changed. Initialize again.")

    else:
        st.info("No knowledge base initialized yet.")

    st.divider()

    # Initialize button
    if st.button("Initialize Knowledge Base", use_container_width=True):

        if not uploaded_files:
            st.warning("Please upload at least one document.")

        else:
            try:
                with st.spinner("Building your knowledge base..."):

                    upload_directory = tempfile.mkdtemp(prefix="prepwise_")

                    document_paths = []

                    for file in uploaded_files:
                        file_path = os.path.join(upload_directory,os.path.basename(file.name))

                        with open(file_path, "wb") as f:
                            f.write(file.getvalue())

                        document_paths.append(file_path)

                    try:
                        api_key = st.secrets.get("GEMINI_API_KEY")
                    except Exception:
                        api_key=None

                    st.session_state.pipeline=initialize_prep(document_paths,api_key=api_key)

                    st.session_state.loaded_file_names=[file.name for file in uploaded_files]

                    st.session_state.chat_history = []

                st.success("Knowledge Base Initialized Successfully!")
                st.rerun()

            except Exception as e:
                st.error(f"Error: {e}")

    st.divider()

# Clear chat button
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

# Chat Workspace

st.markdown("## 💬 Your Study Workspace")
st.caption("Your personal AI assistant for learning and interview preparation.")

if not knowledge_base_ready:

    with st.container(border=True):
        st.markdown("### 👋 Welcome to PrepWise AI!")

        st.write("Your personal document-based AI learning assistant.")

        st.info(
            "Upload your study materials from the sidebar "
            "and initialize your knowledge base to begin."
        )

        st.markdown("**What you can do with PrepWise AI:**")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("📚 **Learn**")
            st.caption("Understand concepts from your notes.")

        with col2:
            st.markdown("💡 **Ask**")
            st.caption("Get answers grounded in your documents.")

        with col3:
            st.markdown("🎯 **Prepare**")
            st.caption("Revise for technical interviews.")

else:
    if not st.session_state.chat_history:

        st.markdown("""
        <div class="welcome-panel">
            <h2>🎓 Ready to learn?</h2>
            <p>
                Your knowledge base is ready!
                Ask anything about your uploaded documents
                and let PrepWise AI help you understand it.
            </p>
        </div>
        """, unsafe_allow_html=True)

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.write(message["content"])

            if message["role"] == "assistant":
                display_sources(message.get("sources"))

    # Chat input
    question = st.chat_input("Ask anything about your study materials...")

    if question:
        # Display user message
        st.session_state.chat_history.append({"role": "user","content": question})

        with st.chat_message("user"):
            st.write(question)

        # Generate assistant response
        with st.chat_message("assistant"):
            with st.spinner("PrepWise AI is thinking..."):
                try:
                    result = ask_question(question,st.session_state.pipeline)
                    answer = result["answer"]
                    sources = result.get("sources", {})
                    answer = re.sub(r"(?is)\n\s*Sources\s*:\s*.*$","",answer).strip()

                    st.write(answer)
                    display_sources(sources)

                    # Save assistant response
                    st.session_state.chat_history.append({"role": "assistant","content": answer,"sources": sources})

                except Exception as e:
                    st.error(f"Something went wrong: {e}")
