"""Retrieval-augmented generation: ingestion on the left, answering on the right."""
from cloudsketch import Diagram


def build():
    d = Diagram("Retrieval-Augmented Generation Application")

    user = d.block("User", "Asks a Question", 0, 40, category="external")
    chat = d.block("Chat Application", "Web, Sessions", 270, 40, category="compute")
    orchestrator = d.block("Orchestrator", "Prompt Assembly, Tools", 540, 40, category="compute")
    guard = d.block("Guardrails", "Input and Output Checks", 810, 40, category="security")
    model = d.block("Large Language Model", "Generates the Answer", 1080, 40, category="ai")

    docs = d.block("Source Documents", "Wikis, PDFs, Tickets", 0, 230, category="external")
    ingest = d.block("Ingestion Pipeline", "Parse, Chunk, Schedule", 270, 230, category="compute")
    index = d.block("Vector Database", "Embeddings, Metadata", 540, 206, h=110, category="data", shape="db")
    embed = d.block("Embedding Model", "Text to Vectors", 270, 380, category="ai")

    ops = d.row([("Prompt and Trace Logs", "Every Request"), ("Evaluation", "Quality, Groundedness"),
                 ("Cost and Usage", "Tokens per Team")], x=810, y=230, w=190, gap=0, category="platform")
    for i, block in enumerate(ops):
        block.x, block.y = 810 + (i % 2) * 270, 230 + (i // 2) * 110
    d.frame("Answering Path", [chat, model], pad=28)
    d.frame("Knowledge Ingestion", [ingest, embed], pad=28)

    d.chain(user, chat, orchestrator, guard, model, flow="ingress")
    d.connect(orchestrator, index, label="Retrieve", flow="data", both=True)
    d.chain(docs, ingest, index, flow="data")
    d.connect(ingest, embed, label="Embed", both=True)
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("rag_application.png")
    diagram.save_drawio("rag_application.drawio")
