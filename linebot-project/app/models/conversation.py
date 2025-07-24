"""
会話履歴を管理するモデル（メモリ版）
line_logsテーブルと併用して使用
将来的にDBテーブルに移行予定
"""
from typing import List, Dict
from datetime import datetime
from dataclasses import dataclass, field

@dataclass
class Message:
    """
    個別のメッセージを表すクラス

    Attributes:
        role: 発言者の役割（"user" または "assistant"）
        content: メッセージの内容
        timestamp: メッセージの送信時刻
    """
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class Conversation:
    """
    ユーザーとの会話セッションを管理するクラス

    Attributes:
        user_id: LINEのユーザーID
        messages: メッセージのリスト
        created_at: 会話開始時刻
    """
    user_id: str
    messages: List[Message] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

    def add_message(self, role: str, content: str):
        """
        新しいメッセージを会話に追加

        Args:
            role: "user" または "assistant"
            content: メッセージ内容
        """
        self.messages.append(Message(role=role, content=content))

        # メモリ節約のため、20件を超えたら古いものを削除
        if len(self.messages) > 20:
            self.messages = self.messages[-20:]

    def get_history_for_openai(self, limit: int = 10) -> List[Dict[str, str]]:
        """
        OpenAI API用のフォーマットで会話履歴を取得

        Args:
            limit: 取得する履歴の最大件数

        Returns:
            [{"role": "user", "content": "こんにちは"}, ...]形式のリスト
        """
        # 最新のメッセージから limit 件取得
        recent_messages = self.messages[-limit:] if len(self.messages) > limit else self.messages

        return [
            {"role": msg.role, "content": msg.content}
            for msg in recent_messages
        ]

# メモリ内で会話を管理（サーバー再起動で消える）
# key: LINE user_id, value: Conversationオブジェクト
conversations: Dict[str, Conversation] = {}

def get_or_create_conversation(user_id: str) -> Conversation:
    """
    会話セッションを取得、なければ新規作成

    Args:
        user_id: LINEのユーザーID

    Returns:
        該当ユーザーのConversationオブジェクト
    """
    if user_id not in conversations:
        conversations[user_id] = Conversation(user_id=user_id)
    return conversations[user_id]

# デバッグ用の関数
def debug_print_conversations():
    """現在メモリに保存されている会話の状態を出力"""
    print(f"=== 会話履歴デバッグ情報 ===")
    print(f"アクティブな会話数: {len(conversations)}")
    for user_id, conv in conversations.items():
        print(f"\nユーザーID: {user_id[:10]}...")
        print(f"メッセージ数: {len(conv.messages)}")
        print(f"会話開始: {conv.created_at}")
        if conv.messages:
            print(f"最新メッセージ: {conv.messages[-1].content[:30]}...")