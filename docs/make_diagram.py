import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(13, 8.5))
ax.set_xlim(0, 13); ax.set_ylim(0, 8.5); ax.axis("off")

def box(x, y, w, h, text, color="#e8f0fe", edge="#3367d6", fs=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=color, ec=edge, lw=1.5))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs)

def arrow(x1, y1, x2, y2, label=""):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", lw=1.5, color="#444"))
    if label:
        ax.text((x1+x2)/2 + 0.1, (y1+y2)/2, label, fontsize=8, color="#444")

ax.text(6.5, 8.2, "Events & Hospitality AI Assistant - Architecture", ha="center", fontsize=14, weight="bold")

box(0.3, 6.6, 2.6, 1, "Attendee\n(web / mobile chat)")
box(3.7, 6.6, 3.0, 1, "API Gateway + Auth\nticket/JWT -> event_id\n(event is bound to session)", "#fff4e5", "#e37400")
box(7.5, 6.6, 2.6, 1, "Chat Service\n(Session + history)")
box(10.6, 6.6, 2.1, 1, "Logging\nJSONL -> Log Analytics", "#f3e8fd", "#8430ce")
arrow(2.9, 7.1, 3.7, 7.1); arrow(6.7, 7.1, 7.5, 7.1); arrow(10.1, 7.1, 10.6, 7.1)

box(0.5, 4.5, 3.4, 1.4, "1. Security guard (code, pre-LLM)\nprompt-injection patterns\ncross-event request check", "#fce8e6", "#d93025")
box(4.4, 4.5, 3.4, 1.4, "2. Escalation rules\nVIP / dissatisfied -> ticket\n+ human handoff queue", "#fce8e6", "#d93025")
box(8.3, 4.5, 4.4, 1.4, "3. Router\nbooking intent -> Booking tool\nelse -> RAG", "#e6f4ea", "#188038")
arrow(8.8, 6.6, 8.8, 5.9); arrow(3.9, 5.2, 4.4, 5.2); arrow(7.8, 5.2, 8.3, 5.2)
ax.text(6.0, 6.2, "every message passes through the guards first", fontsize=8, color="#d93025", ha="center")

box(0.5, 2.2, 3.6, 1.4, "Booking Tool\nget_booking_status(event_id, booking_id)\nevent_id comes from SESSION,\nnot from user text", "#e6f4ea", "#188038", 8)
box(4.8, 2.2, 3.6, 1.4, "RAG Retriever\nsearch(event_id, query)\nscore < threshold -> \"I don't know\"", "#e6f4ea", "#188038", 8)
box(9.0, 2.2, 3.7, 1.4, "LLM (Azure OpenAI)\nanswers ONLY from context\n(optional; falls back to\nretrieved text)", "#e8f0fe", "#3367d6", 8)
arrow(10.5, 4.5, 2.3, 3.6); arrow(10.5, 4.5, 6.6, 3.6); arrow(8.4, 2.9, 9.0, 2.9)

box(0.5, 0.2, 3.6, 1.2, "Booking API\n(mock now / real later)", "#f1f3f4", "#5f6368")
box(4.8, 0.2, 1.7, 1.2, "Index: Event A\n(vector store)", "#f1f3f4", "#5f6368", 8)
box(6.7, 0.2, 1.7, 1.2, "Index: Event B\n(vector store)", "#f1f3f4", "#5f6368", 8)
ax.text(6.65, 1.55, "separate index per event = hard isolation", fontsize=8, color="#188038", ha="center")
arrow(2.3, 2.2, 2.3, 1.4); arrow(5.65, 2.2, 5.65, 1.4); arrow(7.55, 2.2, 7.55, 1.4)
box(9.0, 0.2, 3.7, 1.2, "Azure: Container Apps (autoscale)\nKey Vault (secrets) | App Insights\nRedis cache | Azure AI Search", "#fff4e5", "#e37400", 8)

plt.savefig("docs/architecture.png", dpi=150, bbox_inches="tight")
plt.savefig("docs/architecture.pdf", bbox_inches="tight")
