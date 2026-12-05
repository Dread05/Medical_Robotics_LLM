import sys
from string import Template

from PyQt6.QtCore import Qt, QThread, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QKeyEvent
from PyQt6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QMainWindow, QPushButton, QScrollArea,
    QSizePolicy, QTextBrowser, QTextEdit, QVBoxLayout, QWidget,
)

from agent import run_agent


# ==================================================
# THEME
# ==================================================

THEME = {
    "bg": "#0B0F17",
    "surface": "#111827",
    "surface_alt": "#0F172A",
    "surface_hover": "#151F32",
    "border": "#1E293B",
    "border_strong": "#334155",
    "accent": "#38BDF8",
    "accent_strong": "#0284C7",
    "accent_hover": "#0EA5E9",
    "text": "#E2E8F0",
    "text_strong": "#F8FAFC",
    "text_muted": "#94A3B8",
    "text_dim": "#64748B",
    "user_bg": "#172554",
    "user_border": "#1E3A8A",
    "user_heading": "#93C5FD",
    "success": "#34D399",
    "warning": "#FBBF24",
    "online": "#10B981",
}

STYLESHEET_TEMPLATE = """
QWidget {
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
    color: $text;
}

QToolTip {
    background-color: $surface;
    color: $text;
    border: 1px solid $border;
    padding: 6px;
}

#centralWidget, #chatContainer, #composerArea {
    background-color: $bg;
}

/* ---------------- SIDEBAR ---------------- */

#sidebar {
    background-color: $surface;
    border-right: 1px solid $border;
}

#brandLogo {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:1,
        stop:0 #06B6D4, stop:1 #3B82F6
    );
    color: #FFFFFF;
    font-size: 18px;
    font-weight: 700;
    border-radius: 10px;
}

#brandName {
    font-size: 16px;
    font-weight: 700;
    color: $text_strong;
    background: transparent;
}

#brandSubtitle {
    font-size: 10px;
    font-weight: 600;
    color: $accent;
    background: transparent;
}

#sectionLabel {
    font-size: 11px;
    font-weight: 700;
    color: $text_dim;
    background: transparent;
    padding-left: 4px;
}

#newChatButton {
    background-color: $border;
    color: $text_strong;
    border: 1px solid $border_strong;
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 13px;
    font-weight: 600;
    text-align: left;
}

#newChatButton:hover {
    background-color: #263349;
    border-color: $accent;
}

#newChatButton:pressed {
    background-color: $surface_alt;
}

#newChatButton:disabled {
    color: $text_dim;
}

#historyList {
    background: transparent;
    border: none;
    outline: none;
}

#historyList::item {
    color: $text_muted;
    border-radius: 8px;
    padding: 9px 12px;
    margin-bottom: 2px;
}

#historyList::item:hover {
    background-color: $border;
    color: $text;
}

#historyList::item:selected {
    background-color: rgba(56, 189, 248, 0.14);
    color: $accent;
    font-weight: 600;
}

#modelCard {
    background-color: $surface_alt;
    border: 1px solid $border;
    border-radius: 10px;
}

#onlineStatus {
    background: transparent;
    font-size: 10px;
    font-weight: 700;
    color: $online;
}

#modelName {
    font-size: 13px;
    font-weight: 600;
    color: $text;
    background: transparent;
}

#modelSubtitle {
    font-size: 11px;
    color: $text_dim;
    background: transparent;
}

/* ---------------- HEADER ---------------- */

#chatHeader {
    background-color: $bg;
    border-bottom: 1px solid $border;
}

#chatTitle {
    font-size: 15px;
    font-weight: 600;
    color: $text;
    background: transparent;
}

#readyStatus {
    background: transparent;
    color: $success;
    font-size: 12px;
    font-weight: 600;
}

#thinkingStatus {
    background: transparent;
    color: $warning;
    font-size: 12px;
    font-weight: 600;
}

/* ---------------- SCROLL AREA ---------------- */

#chatScroll {
    background-color: $bg;
    border: none;
}

#chatScroll > QWidget {
    background-color: $bg;
}

#messagesWidget {
    background-color: $bg;
}

QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 4px 2px 4px 2px;
}

QScrollBar::handle:vertical {
    background: $border;
    min-height: 30px;
    border-radius: 4px;
}

QScrollBar::handle:vertical:hover {
    background: $border_strong;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: none;
    height: 0px;
}

/* ---------------- WELCOME SCREEN ---------------- */

#welcomeLogo {
    background-color: rgba(56, 189, 248, 0.12);
    color: $accent;
    border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 26px;
    font-size: 24px;
}

#welcomeTitle {
    font-size: 26px;
    font-weight: 700;
    color: $text_strong;
    background: transparent;
}

#welcomeSubtitle {
    font-size: 14px;
    color: $text_muted;
    background: transparent;
}

#topicCard {
    background-color: $surface;
    border: 1px solid $border;
    border-radius: 14px;
}

#topicCard:hover {
    background-color: $surface_hover;
    border-color: $accent;
}

#topicIcon {
    background-color: rgba(56, 189, 248, 0.12);
    color: $accent;
    border-radius: 8px;
    font-size: 16px;
    font-weight: 700;
}

#topicTitle {
    font-size: 15px;
    font-weight: 700;
    color: $text_strong;
    background: transparent;
}

#topicDescription {
    font-size: 13px;
    color: $text_muted;
    background: transparent;
}

#topicButton {
    background-color: $border;
    color: $text;
    border: 1px solid $border_strong;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 12px;
    font-weight: 600;
}

#topicButton:hover {
    background-color: $accent_strong;
    border-color: $accent;
    color: #FFFFFF;
}

/* ---------------- CHAT BUBBLES ---------------- */

#userMessage {
    background-color: $user_bg;
    border: 1px solid $user_border;
    border-radius: 14px;
}

#assistantMessage {
    background-color: $surface;
    border: 1px solid $border;
    border-radius: 14px;
}

#userHeading {
    font-size: 11px;
    font-weight: 700;
    color: $user_heading;
    background: transparent;
}

#assistantHeading {
    font-size: 11px;
    font-weight: 700;
    color: $accent;
    background: transparent;
}

#messageBody {
    background: transparent;
    border: none;
    color: $text;
    font-size: 14px;
    selection-background-color: $accent_strong;
}

/* ---------------- COMPOSER ---------------- */

#composer {
    background-color: $surface;
    border: 1px solid $border_strong;
    border-radius: 14px;
}

#composer[focused="true"] {
    border-color: $accent;
}

#messageInput {
    background: transparent;
    border: none;
    color: $text_strong;
    font-size: 14px;
    padding: 2px;
}

#sendButton {
    background-color: $accent_strong;
    color: #FFFFFF;
    border: none;
    border-radius: 18px;
    font-size: 18px;
    font-weight: 700;
    padding: 0px;
}

#sendButton:hover {
    background-color: $accent_hover;
}

#sendButton:disabled {
    background-color: $border;
    color: $text_dim;
}

#footerText {
    font-size: 11px;
    color: $text_dim;
    background: transparent;
    margin-top: 4px;
}
"""

STYLESHEET = Template(STYLESHEET_TEMPLATE).substitute(THEME)


# ==================================================
# LAYOUT CONSTANTS
# ==================================================

SIDEBAR_WIDTH = 265
HEADER_HEIGHT = 68
READING_COLUMN_MAX_WIDTH = 900
ASSISTANT_BUBBLE_MAX_WIDTH = 760
USER_BUBBLE_MAX_WIDTH = 580
INPUT_MIN_HEIGHT = 52
INPUT_MAX_HEIGHT = 160


# ==================================================
# HELPERS
# ==================================================

def repolish(widget):
    """Re-apply the stylesheet after a dynamic property or object name change."""
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()


def clear_layout(layout):
    """Delete every widget inside a layout, recursing into nested layouts."""
    while layout.count():
        item = layout.takeAt(0)
        if item.widget():
            item.widget().deleteLater()
        elif item.layout():
            clear_layout(item.layout())


# ==================================================
# WORKER THREAD
# ==================================================

class AgentWorker(QThread):

    response_ready = pyqtSignal(str)

    def __init__(self, question, history, session):
        super().__init__()
        self.question = question
        self.history = history
        self.session = session

    def run(self):
        try:
            result = run_agent(self.question, history=self.history)
            self.response_ready.emit(result["answer"])
        except Exception as error:
            self.response_ready.emit(f"An error occurred:\n\n{error}")


# ==================================================
# MESSAGE INPUT
# ==================================================

class MessageInput(QTextEdit):

    send_requested = pyqtSignal()
    focus_changed = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self.setAcceptRichText(False)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.viewport().setAutoFillBackground(False)
        self.textChanged.connect(self.fit_height)
        self.fit_height()

    def fit_height(self):
        """Grow the input with its content between a min and max height."""
        content = int(self.document().size().height()) + 16
        self.setFixedHeight(max(INPUT_MIN_HEIGHT, min(INPUT_MAX_HEIGHT, content)))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit_height()

    def keyPressEvent(self, event: QKeyEvent):
        if (
            event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
            and event.modifiers() & Qt.KeyboardModifier.ControlModifier
        ):
            self.send_requested.emit()
            return
        super().keyPressEvent(event)

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self.focus_changed.emit(True)

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.focus_changed.emit(False)


# ==================================================
# CHAT MESSAGE
# ==================================================

class AutoHeightBrowser(QTextBrowser):
    """Markdown text browser that always matches its document's height."""

    def __init__(self):
        super().__init__()
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setOpenExternalLinks(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.viewport().setAutoFillBackground(False)
        self.document().setDocumentMargin(0)

    def fit_height(self):
        width = self.viewport().width()
        if width <= 0:
            return
        doc = self.document()
        if doc.textWidth() != width:
            doc.setTextWidth(width)
        height = int(doc.size().height()) + 4
        if self.height() != height:
            self.setFixedHeight(height)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit_height()


class ChatMessage(QFrame):

    def __init__(self, role, content):
        super().__init__()
        is_user = role == "user"

        self.setObjectName("userMessage" if is_user else "assistantMessage")
        self.setMaximumWidth(
            USER_BUBBLE_MAX_WIDTH if is_user else ASSISTANT_BUBBLE_MAX_WIDTH
        )
        self.setMinimumWidth(220 if is_user else 360)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(8)

        heading = QLabel("YOU" if is_user else "✦  MEDROB AI")
        heading.setObjectName("userHeading" if is_user else "assistantHeading")
        layout.addWidget(heading)

        self.body = AutoHeightBrowser()
        self.body.setObjectName("messageBody")
        self.body.setMarkdown(content)
        self.body.fit_height()
        layout.addWidget(self.body)


# ==================================================
# WELCOME SCREEN
# ==================================================

TOPICS = [
    (
        "⌘", "Robotics",
        "Robot arms, sensors, actuators, and forward/inverse kinematics.",
        "What is inverse kinematics?",
    ),
    (
        "✚", "Medical Knowledge",
        "Surgical instruments, anatomy basics, and clinical terminology.",
        "What is a surgical needle holder?",
    ),
    (
        "⚕", "Medical Robotics",
        "Teleoperated surgical systems, haptics, and robotic technologies.",
        "How does a surgical robot work?",
    ),
]


class WelcomeScreen(QWidget):

    suggestion_selected = pyqtSignal(str)

    def __init__(self):
        super().__init__()

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 30, 20, 30)
        root.addStretch(2)

        content = QWidget()
        content.setMaximumWidth(920)
        layout = QVBoxLayout(content)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(10)

        logo = QLabel("✦")
        logo.setObjectName("welcomeLogo")
        logo.setFixedSize(52, 52)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Knowledge meets innovation.")
        title.setObjectName("welcomeTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel(
            "Your dedicated assistant for robotics, "
            "medical knowledge, and medical robotics."
        )
        subtitle.setObjectName("welcomeSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        layout.addSpacing(28)

        cards = QHBoxLayout()
        cards.setSpacing(18)
        for icon, name, description, question in TOPICS:
            cards.addWidget(self._build_card(icon, name, description, question))
        layout.addLayout(cards)

        root.addWidget(content, alignment=Qt.AlignmentFlag.AlignCenter)
        root.addStretch(3)

    def _build_card(self, icon, name, description, question):
        card = QFrame()
        card.setObjectName("topicCard")
        card.setMinimumHeight(210)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 18)
        card_layout.setSpacing(10)

        icon_label = QLabel(icon)
        icon_label.setObjectName("topicIcon")
        icon_label.setFixedSize(36, 36)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(icon_label)

        name_label = QLabel(name)
        name_label.setObjectName("topicTitle")
        card_layout.addWidget(name_label)

        description_label = QLabel(description)
        description_label.setObjectName("topicDescription")
        description_label.setWordWrap(True)
        description_label.setMinimumHeight(44)
        card_layout.addWidget(description_label)

        card_layout.addStretch()

        explore = QPushButton("Explore topic  →")
        explore.setObjectName("topicButton")
        explore.setCursor(Qt.CursorShape.PointingHandCursor)
        explore.clicked.connect(lambda: self.suggestion_selected.emit(question))
        card_layout.addWidget(explore)

        return card


# ==================================================
# MAIN WINDOW
# ==================================================

class MedicalRoboticsApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("MedRob AI | Knowledge Assistant")
        self.resize(1320, 840)
        self.setMinimumSize(980, 680)

        self.sessions = []
        self.current_session = None
        self.worker = None
        self.is_processing = False

        self.setup_ui()
        self.new_chat()

    # ------------------------------------------------
    # LAYOUT
    # ------------------------------------------------

    def setup_ui(self):
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        main = QHBoxLayout(central)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)

        main.addWidget(self.create_sidebar())
        main.addWidget(self.create_chat_area(), 1)

    def set_status(self, text, object_name):
        self.status_label.setText(text)
        self.status_label.setObjectName(object_name)
        repolish(self.status_label)

    # ------------------------------------------------
    # SIDEBAR
    # ------------------------------------------------

    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(SIDEBAR_WIDTH)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(18, 24, 18, 18)
        layout.setSpacing(0)

        # Branding
        branding = QHBoxLayout()
        branding.setSpacing(12)

        logo = QLabel("✦")
        logo.setObjectName("brandLogo")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setFixedSize(42, 42)
        branding.addWidget(logo)

        brand_text = QVBoxLayout()
        brand_text.setSpacing(2)

        brand_name = QLabel("MedRob AI")
        brand_name.setObjectName("brandName")
        brand_subtitle = QLabel("KNOWLEDGE ASSISTANT")
        brand_subtitle.setObjectName("brandSubtitle")

        brand_text.addWidget(brand_name)
        brand_text.addWidget(brand_subtitle)
        branding.addLayout(brand_text)
        branding.addStretch()

        layout.addLayout(branding)
        layout.addSpacing(26)

        # New conversation
        self.new_button = QPushButton("＋   New conversation")
        self.new_button.setObjectName("newChatButton")
        self.new_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.new_button.clicked.connect(self.new_chat)
        layout.addWidget(self.new_button)
        layout.addSpacing(26)

        # History
        history_title = QLabel("RECENT CONVERSATIONS")
        history_title.setObjectName("sectionLabel")
        layout.addWidget(history_title)
        layout.addSpacing(10)

        self.history_list = QListWidget()
        self.history_list.setObjectName("historyList")
        self.history_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.history_list.currentRowChanged.connect(self.open_session)
        layout.addWidget(self.history_list, 1)

        # Model status card
        status_card = QFrame()
        status_card.setObjectName("modelCard")

        status_layout = QVBoxLayout(status_card)
        status_layout.setContentsMargins(14, 12, 14, 12)
        status_layout.setSpacing(4)

        status = QLabel("●  MODEL ONLINE")
        status.setObjectName("onlineStatus")
        model = QLabel("Qwen2.5-3B Instruct")
        model.setObjectName("modelName")
        local = QLabel("Running locally")
        local.setObjectName("modelSubtitle")

        status_layout.addWidget(status)
        status_layout.addWidget(model)
        status_layout.addWidget(local)

        layout.addSpacing(12)
        layout.addWidget(status_card)

        return sidebar

    # ------------------------------------------------
    # CHAT AREA
    # ------------------------------------------------

    def create_chat_area(self):
        container = QWidget()
        container.setObjectName("chatContainer")

        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(self.create_header())
        layout.addWidget(self.create_scroll_area(), 1)
        layout.addWidget(self.create_composer())

        return container

    def create_header(self):
        header = QFrame()
        header.setObjectName("chatHeader")
        header.setFixedHeight(HEADER_HEIGHT)

        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(36, 0, 36, 0)

        self.chat_title = QLabel("New conversation")
        self.chat_title.setObjectName("chatTitle")

        self.status_label = QLabel("●  Ready")
        self.status_label.setObjectName("readyStatus")

        header_layout.addWidget(self.chat_title)
        header_layout.addStretch()
        header_layout.addWidget(self.status_label)

        return header

    def create_scroll_area(self):
        self.scroll = QScrollArea()
        self.scroll.setObjectName("chatScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        # Centered reading column so messages don't stretch edge to edge.
        outer = QWidget()
        outer.setObjectName("messagesWidget")
        outer_row = QHBoxLayout(outer)
        outer_row.setContentsMargins(36, 24, 36, 24)

        self.messages_widget = QWidget()
        self.messages_widget.setMaximumWidth(READING_COLUMN_MAX_WIDTH)
        self.messages_layout = QVBoxLayout(self.messages_widget)
        self.messages_layout.setContentsMargins(0, 0, 0, 0)
        self.messages_layout.setSpacing(16)
        self.messages_layout.addStretch()

        outer_row.addStretch(1)
        outer_row.addWidget(self.messages_widget, 100)
        outer_row.addStretch(1)

        self.scroll.setWidget(outer)
        return self.scroll

    def create_composer(self):
        composer_area = QWidget()
        composer_area.setObjectName("composerArea")

        area_layout = QVBoxLayout(composer_area)
        area_layout.setContentsMargins(36, 8, 36, 16)
        area_layout.setSpacing(0)

        row = QHBoxLayout()
        row.addStretch(1)

        composer = QFrame()
        composer.setObjectName("composer")
        composer.setMaximumWidth(READING_COLUMN_MAX_WIDTH)
        composer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

        composer_row = QHBoxLayout(composer)
        composer_row.setContentsMargins(16, 10, 12, 10)
        composer_row.setSpacing(10)

        self.input = MessageInput()
        self.input.setObjectName("messageInput")
        self.input.setPlaceholderText("Ask anything about robotics or medical robotics...")
        self.input.send_requested.connect(self.send_message)
        self.input.focus_changed.connect(
            lambda focused: (composer.setProperty("focused", focused), repolish(composer))
        )
        composer_row.addWidget(self.input, 1)

        self.send_button = QPushButton("↑")
        self.send_button.setObjectName("sendButton")
        self.send_button.setFixedSize(36, 36)
        self.send_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_button.clicked.connect(self.send_message)
        composer_row.addWidget(self.send_button, alignment=Qt.AlignmentFlag.AlignBottom)

        row.addWidget(composer, 100)
        row.addStretch(1)
        area_layout.addLayout(row)

        footer = QLabel(
            "Ctrl + Enter to send   •   "
            "Educational prototype, not for clinical decisions"
        )
        footer.setObjectName("footerText")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        area_layout.addWidget(footer)

        return composer_area

    # ------------------------------------------------
    # RENDERING
    # ------------------------------------------------

    def clear_messages(self):
        # Keep the trailing stretch; remove everything before it.
        while self.messages_layout.count() > 1:
            item = self.messages_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                clear_layout(item.layout())

    def add_message(self, role, content):
        row = QHBoxLayout()
        row.setSpacing(0)

        bubble = ChatMessage(role, content)
        if role == "user":
            row.addStretch(1)
            row.addWidget(bubble, 100)
        else:
            row.addWidget(bubble, 100)
            row.addStretch(1)

        self.messages_layout.insertLayout(self.messages_layout.count() - 1, row)
        QTimer.singleShot(60, self.scroll_to_bottom)

    def show_welcome(self):
        self.welcome = WelcomeScreen()
        self.welcome.suggestion_selected.connect(self.send_message)
        self.messages_layout.insertWidget(self.messages_layout.count() - 1, self.welcome, 1)

    def scroll_to_bottom(self):
        bar = self.scroll.verticalScrollBar()
        bar.setValue(bar.maximum())

    def render_session(self, session, pending=False):
        self.clear_messages()
        messages = session["messages"]

        if not messages and not pending:
            self.show_welcome()
            return

        for message in messages:
            self.add_message(message["role"], message["content"])

        if pending:
            self.add_message("assistant", "*Thinking...*")

    # ------------------------------------------------
    # SESSIONS
    # ------------------------------------------------

    def new_chat(self):
        if self.is_processing:
            return

        session = {"title": "New conversation", "messages": []}
        self.sessions.insert(0, session)
        self.current_session = session

        self.chat_title.setText(session["title"])
        self.render_session(session)
        self.refresh_history()
        self.input.setFocus()

    def open_session(self, index):
        if self.is_processing or not (0 <= index < len(self.sessions)):
            return

        self.current_session = self.sessions[index]
        self.chat_title.setText(self.current_session["title"])
        self.render_session(self.current_session)

    def refresh_history(self):
        self.history_list.blockSignals(True)
        self.history_list.clear()

        for session in self.sessions:
            self.history_list.addItem(QListWidgetItem(session["title"]))

        self.history_list.setCurrentRow(self.sessions.index(self.current_session))
        self.history_list.blockSignals(False)

    # ------------------------------------------------
    # SENDING
    # ------------------------------------------------

    def send_message(self, custom_message=None):
        if self.is_processing:
            return

        question = custom_message if custom_message is not None else self.input.toPlainText()
        question = question.strip()
        if not question:
            return

        self.input.clear()

        session = self.current_session
        history = list(session["messages"])
        session["messages"].append({"role": "user", "content": question})

        if len(session["messages"]) == 1:
            title = question[:28] + ("..." if len(question) > 28 else "")
            session["title"] = title
            self.chat_title.setText(title)
            self.refresh_history()

        self.render_session(session, pending=True)
        self.set_processing(True)

        self.worker = AgentWorker(question, history, session)
        self.worker.response_ready.connect(self.handle_response)
        self.worker.finished.connect(self.worker_finished)
        self.worker.start()

    def handle_response(self, answer):
        session = self.worker.session if self.worker is not None else self.current_session
        session["messages"].append({"role": "assistant", "content": answer})

        if session is self.current_session:
            self.render_session(session)

        self.set_status("●  Ready", "readyStatus")

    def worker_finished(self):
        self.set_processing(False)

        if self.worker is not None:
            self.worker.deleteLater()
            self.worker = None

    def set_processing(self, processing):
        self.is_processing = processing
        self.send_button.setEnabled(not processing)
        self.new_button.setEnabled(not processing)
        if processing:
            self.set_status("●  Thinking...", "thinkingStatus")

    # ------------------------------------------------
    # CLOSE
    # ------------------------------------------------

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            self.worker.wait()
        event.accept()


# ==================================================
# APPLICATION ENTRY
# ==================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("MedRob AI")
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(STYLESHEET)

    window = MedicalRoboticsApp()
    window.show()

    sys.exit(app.exec())