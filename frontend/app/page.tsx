
"use client";

import { useEffect, useRef, useState } from "react";
import {
  Activity,
  Bot,
  Stethoscope,
  Scan,
  Plus,
  PanelLeftClose,
  PanelLeftOpen,
  MessageSquare,
  Sparkles,
  Trash2,
  Send,
  Cpu,
  RefreshCw,
  ArrowLeft,
} from "lucide-react";

type Message = {
  role: "user" | "assistant";
  content: string;
};

type Conversation = {
  id: number;
  title: string;
  messages: Message[];
};

type Model = {
  id: string;
  role: string;
  status: string;
};

const STORAGE_KEY = "medrob-ai-conversations";

const topics = [
  {
    name: "Robotics",
    description: "Explore robot arms, sensors, actuators and kinematics.",
    icon: Bot,
    question: "What is inverse kinematics?",
  },
  {
    name: "Medical Knowledge",
    description: "Learn about surgical instruments and medical terminology.",
    icon: Stethoscope,
    question: "What is a surgical needle holder?",
  },
  {
    name: "Medical Robotics",
    description: "Understand surgical robots and robotic technologies.",
    icon: Scan,
    question: "How does a surgical robot work?",
  },
];

export default function Home() {
  const [conversations, setConversations] = useState<Conversation[]>([
    { id: 1, title: "New conversation", messages: [] },
  ]);

  const [activeId, setActiveId] = useState(1);
  const [input, setInput] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const [loadingId, setLoadingId] = useState<number | null>(null);
  const [activeTab, setActiveTab] = useState<"chat" | "models">("chat");

  const [models, setModels] = useState<Model[]>([]);
  const [modelsLoading, setModelsLoading] = useState(false);
  const [modelsError, setModelsError] = useState("");

  const [storageLoaded, setStorageLoaded] = useState(false);
  const chatAreaRef = useRef<HTMLDivElement>(null);

  // Keep the desktop sidebar open, but start mobile users with the chat visible.
  useEffect(() => {
    if (window.matchMedia("(max-width: 600px)").matches) {
      setSidebarOpen(false);
    }
  }, []);

  const activeConversation = conversations.find(
    (conversation) => conversation.id === activeId
  );

  const messages = activeConversation?.messages ?? [];
  const loading = loadingId === activeId;

  // Automatically keep the latest chat message in view.
  useEffect(() => {
    if (activeTab !== "chat") return;

    const chatArea = chatAreaRef.current;
    if (!chatArea) return;

    chatArea.scrollTo({
      top: chatArea.scrollHeight,
      behavior: "smooth",
    });
  }, [messages, loading, activeId, activeTab]);


  // =========================================
  // RESTORE CONVERSATIONS FROM LOCAL STORAGE
  // =========================================

  useEffect(() => {
    try {
      const savedData = localStorage.getItem(STORAGE_KEY);

      if (savedData) {
        const parsedData = JSON.parse(savedData);

        if (
          parsedData &&
          Array.isArray(parsedData.conversations)
        ) {
          const restoredConversations: Conversation[] =
            parsedData.conversations.filter(
              (conversation: any) =>
                conversation &&
                typeof conversation.id === "number" &&
                typeof conversation.title === "string" &&
                Array.isArray(conversation.messages)
            );

          if (restoredConversations.length > 0) {
            setConversations(restoredConversations);

            const savedActiveId = parsedData.activeId;

            const activeExists = restoredConversations.some(
              (conversation) => conversation.id === savedActiveId
            );

            if (activeExists) {
              setActiveId(savedActiveId);
            } else {
              setActiveId(restoredConversations[0].id);
            }
          }
        }
      }
    } catch (error) {
      console.error(
        "Unable to restore conversations:",
        error
      );
    } finally {
      setStorageLoaded(true);
    }
  }, []);

  // =========================================
  // AUTOMATICALLY SAVE CONVERSATIONS
  // =========================================

  useEffect(() => {
    if (!storageLoaded) return;

    try {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({
          conversations,
          activeId,
        })
      );
    } catch (error) {
      console.error(
        "Unable to save conversations:",
        error
      );
    }
  }, [conversations, activeId, storageLoaded]);

  // =========================================
  // CREATE NEW CONVERSATION
  // =========================================

  function newConversation() {
    const id = Date.now();

    setConversations((previous) => [
      {
        id,
        title: "New conversation",
        messages: [],
      },
      ...previous,
    ]);

    setActiveId(id);
    setInput("");
    setActiveTab("chat");
  }

  // =========================================
  // LOAD AVAILABLE MODELS
  // =========================================

  async function loadModels() {
    setModelsLoading(true);
    setModelsError("");

    try {
      const response = await fetch(
        "/api/models"
      );

      if (!response.ok) {
        throw new Error("Unable to retrieve models.");
      }

      const data = await response.json();

      setModels(data.models ?? []);
    } catch (error) {
      console.error(error);

      setModelsError(
        "Unable to retrieve models. Check that Bionic and FastAPI are running."
      );
    } finally {
      setModelsLoading(false);
    }
  }

  function openModels() {
    setActiveTab("models");
    loadModels();
  }

  function backToChat() {
    setActiveTab("chat");
  }

  // =========================================
  // SEND MESSAGE TO PYTHON BACKEND
  // =========================================

  async function sendMessage(text?: string) {
    const question = (text ?? input).trim();

    if (!question || loadingId !== null) return;

    const conversationId = activeId;

    const previousMessages =
      conversations.find(
        (conversation) => conversation.id === conversationId
      )?.messages ?? [];

    const updatedMessages: Message[] = [
      ...previousMessages,
      {
        role: "user",
        content: question,
      },
    ];

    setConversations((previous) =>
      previous.map((conversation) =>
        conversation.id === conversationId
          ? {
              ...conversation,
              title:
                conversation.messages.length === 0
                  ? question.slice(0, 32)
                  : conversation.title,
              messages: updatedMessages,
            }
          : conversation
      )
    );

    setInput("");
    setLoadingId(conversationId);

    try {
      const response = await fetch(
        "/api/chat",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            message: question,
            history: previousMessages,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to get a response."
        );
      }

      if (typeof data.answer !== "string") {
        throw new Error("The AI returned an invalid response.");
      }

      const assistantMessage: Message = {
        role: "assistant",
        content: data.answer,
      };

      setConversations((previous) =>
        previous.map((conversation) =>
          conversation.id === conversationId
            ? {
                ...conversation,
                messages: [
                  ...conversation.messages,
                  assistantMessage,
                ],
              }
            : conversation
        )
      );
    } catch (error) {
      console.error(error);

      setConversations((previous) =>
        previous.map((conversation) =>
          conversation.id === conversationId
            ? {
                ...conversation,
                messages: [
                  ...conversation.messages,
                  {
                    role: "assistant",
                    content:
                      "I couldn't connect to the AI backend. Please check Bionic and the Python API, then try again.",
                  },
                ],
              }
            : conversation
        )
      );
    } finally {
      setLoadingId(null);
    }
  }

  // =========================================
  // DELETE CONVERSATION
  // =========================================

  function deleteConversation(id: number) {
    if (loadingId === id) return;

    const remaining = conversations.filter(
      (conversation) => conversation.id !== id
    );

    if (remaining.length === 0) {
      const newId = Date.now();

      setConversations([
        {
          id: newId,
          title: "New conversation",
          messages: [],
        },
      ]);

      setActiveId(newId);
      return;
    }

    setConversations(remaining);

    if (activeId === id) {
      setActiveId(remaining[0].id);
    }
  }

  // =========================================
  // USER INTERFACE
  // =========================================

  return (
    <main className="app-shell">

      {/* SIDEBAR */}

      {sidebarOpen && (
        <aside className="sidebar">

          <div className="brand">
            <div className="brand-icon">
              <Activity size={23} />
            </div>

            <div>
              <h1>MedRob AI</h1>
              <span>KNOWLEDGE ASSISTANT</span>
            </div>
          </div>

          <button
            className="new-chat-button"
            onClick={newConversation}
          >
            <Plus size={18} />
            New conversation
          </button>

          <div className="sidebar-section">

            <span className="section-label">
              YOUR CONVERSATIONS
            </span>

            <div className="conversation-list">

              {conversations.map((conversation) => (

                <div
                  key={conversation.id}
                  className={`conversation-item ${
                    activeId === conversation.id ? "active" : ""
                  }`}
                  onClick={() => {
                    setActiveId(conversation.id);
                    setActiveTab("chat");
                  }}
                >
                  <MessageSquare size={16} />

                  <span>{conversation.title}</span>

                  <button
                    className="delete-chat"
                    title="Delete conversation"
                    disabled={loadingId === conversation.id}
                    onClick={(event) => {
                      event.stopPropagation();
                      deleteConversation(conversation.id);
                    }}
                  >
                    <Trash2 size={14} />
                  </button>

                </div>

              ))}

            </div>
          </div>

          {/* CLICKABLE MODEL CARD */}

          <div className="sidebar-bottom">

            <button
              type="button"
              className="model-card"
              onClick={openModels}
              title="View model details"
            >
              <div className="model-status">
                <span className="status-dot" />
                LOCAL AI MODEL
              </div>

              <strong>Qwen2.5-3B Instruct</strong>

              <span>Connected through Python API</span>
            </button>

          </div>

        </aside>
      )}

      {sidebarOpen && (
        <button
          type="button"
          className="sidebar-backdrop"
          aria-label="Close navigation"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* MAIN PANEL */}

      <section className="main-panel">

        <header className="topbar">

          <div className="topbar-left">

            <button
              className="icon-button"
              onClick={() => setSidebarOpen(!sidebarOpen)}
              title="Toggle sidebar"
            >
              {sidebarOpen ? (
                <PanelLeftClose size={19} />
              ) : (
                <PanelLeftOpen size={19} />
              )}
            </button>

            <span className="topbar-title">
              {activeTab === "chat"
                ? activeConversation?.title ?? "New conversation"
                : "Model Details"}
            </span>

          </div>

          <div className="connection-status">
            <span className="status-dot" />
            AI Connected
          </div>

        </header>

        {/* CONTENT AREA */}

        <div className="chat-area" ref={chatAreaRef}>

          {/* MODELS PAGE */}

          {activeTab === "models" ? (

            <div className="models-screen">

              <div className="models-heading">

                <div>
                  <h2>Running Models</h2>
                  <p>
                    Models available through your local Bionic server.
                  </p>
                </div>

                <button
                  className="refresh-models"
                  onClick={loadModels}
                  disabled={modelsLoading}
                >
                  <RefreshCw size={15} />
                  Refresh
                </button>

              </div>

              <div className="models-summary">

                <div>
                  <Cpu size={20} />
                  <span>Available models</span>
                  <strong>{models.length}</strong>
                </div>

              </div>

              <h3 className="models-section-title">
                Installed Models
              </h3>

              {modelsLoading ? (

                <p className="models-message">
                  Checking available models...
                </p>

              ) : modelsError ? (

                <p className="models-message">
                  {modelsError}
                </p>

              ) : models.length === 0 ? (

                <p className="models-message">
                  No models found. Check your Bionic server.
                </p>

              ) : (

                <div className="models-list">

                  {models.map((model) => (

                    <div
                      className="model-item"
                      key={model.id}
                    >

                      <div className="model-item-icon">
                        <Bot size={22} />
                      </div>

                      <div className="model-item-details">
                        <strong>{model.id}</strong>
                        <span>{model.role}</span>
                      </div>

                      <span className="model-available">
                        <span className="status-dot" />
                        {model.status}
                      </span>

                    </div>

                  ))}

                </div>

              )}

              <div className="models-note">
                Model availability is reported by the local
                inference server. It does not indicate GPU
                utilization or active generation.
              </div>

              <button
                className="back-to-chat"
                onClick={backToChat}
              >
                <ArrowLeft size={16} />
                Back to Chat
              </button>

            </div>

          ) : messages.length === 0 ? (

            /* WELCOME SCREEN */

            <div className="welcome-screen">

              <div className="welcome-icon">
                <Sparkles size={29} />
              </div>

              <h2>How can I help you today?</h2>

              <p className="welcome-description">
                Your intelligent assistant for robotics,
                medical knowledge and medical robotics.
              </p>

              <div className="topic-grid">

                {topics.map((topic) => {
                  const Icon = topic.icon;

                  return (

                    <button
                      key={topic.name}
                      className="topic-card"
                      onClick={() => sendMessage(topic.question)}
                      disabled={loadingId !== null}
                    >

                      <div className="topic-icon">
                        <Icon size={23} />
                      </div>

                      <h3>{topic.name}</h3>

                      <p>{topic.description}</p>

                      <span className="topic-explore">
                        Explore topic <span>→</span>
                      </span>

                    </button>

                  );
                })}

              </div>

            </div>

          ) : (

            /* CHAT MESSAGES */

            <div className="messages-container">

              {messages.map((message, index) => (

                <div
                  key={index}
                  className={`message-row ${message.role}`}
                >

                  {message.role === "assistant" && (
                    <div className="message-avatar">
                      <Sparkles size={17} />
                    </div>
                  )}

                  <div className="message-content">

                    <span className="message-author">
                      {message.role === "user"
                        ? "You"
                        : "MedRob AI"}
                    </span>

                    <p>{message.content}</p>

                  </div>

                </div>

              ))}

              {/* ANIMATED THINKING BUBBLE */}

              {loading && (

                <div className="message-row assistant">

                  <div className="message-avatar">
                    <Sparkles size={17} />
                  </div>

                  <div className="message-content">

                    <span className="message-author">
                      MedRob AI
                    </span>

                    <div className="thinking-bubble">
                      <span className="thinking-dot" />
                      <span className="thinking-dot" />
                      <span className="thinking-dot" />
                      <span className="thinking-label">
                        Thinking
                      </span>
                    </div>

                  </div>

                </div>

              )}

            </div>

          )}

        </div>

        {/* MESSAGE INPUT */}

        {activeTab === "chat" && (

          <footer className="composer-area">

            <form
              className="composer"
              onSubmit={(event) => {
                event.preventDefault();
                sendMessage();
              }}
            >

              <textarea
                value={input}
                onChange={(event) => setInput(event.target.value)}
                placeholder="Message MedRob AI..."
                rows={1}
                onKeyDown={(event) => {
                  if (event.key === "Enter" && !event.shiftKey) {
                    event.preventDefault();
                    sendMessage();
                  }
                }}
              />

              <button
                type="submit"
                className="send-button"
                disabled={!input.trim() || loadingId !== null}
                title="Send message"
              >
                <Send size={18} />
              </button>

            </form>

            <p className="disclaimer">
              MedRob AI can make mistakes. Educational prototype,
              not for clinical or surgical decisions.
            </p>

          </footer>

        )}

      </section>

    </main>
  );
}
