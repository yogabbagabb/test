import uuid
from dataclasses import dataclass


class Message:

    SUBTREE_COUNT = "SUBTREE_COUNT"

    def __init__(self, count):
        self.payload = {self.SUBTREE_COUNT: count}
        self.id = uuid.uuid4()

    def get_count(self):
        return self.payload[self.SUBTREE_COUNT]

    def __hash__(self):
        return hash(f"({self.id},{self.SUBTREE_COUNT},{hash(self.payload[self.SUBTREE_COUNT])})")

    def __eq__(self, other):
        if not isinstance(other, Message):
            return NotImplemented
        return (
            self.id == other.id
            and self.payload[self.SUBTREE_COUNT] == other.payload[other.SUBTREE_COUNT]
        )


class Node:
    def __init__(self, id: str, children_ids: set[str], parent_id: str):
        self.id = id
        self.children_ids = children_ids
        self.children_ids_received_from: set[str] = set()
        self.total_count = 0
        self.parent_id = parent_id
        self.cache: set[Message] = set()

    def sendMessage(self, to_node_id: str, message: Message) -> None:
        pass

    def receiveMessage(self, from_node_id: str, message: Message) -> None:
        if message in self.cache:
            return
        else:
            self.cache.add(message)
        if from_node_id is None or from_node_id == self.parent_id:
            if self.children_ids:
                for cid in self.children_ids:
                    self.sendMessage(cid, message)
            else:
                if self.parent_id:
                    self.sendMessage(from_node_id, Message(1))
                else:
                    print(1)
        elif from_node_id in self.children_ids:
            if from_node_id not in self.children_ids_received_from:
                self.children_ids_received_from.add(from_node_id)
                self.total_count += message.get_count()
            if self.children_ids_received_from == self.children_ids:
                if self.parent_id:
                    self.sendMessage(self.parent_id, Message(self.total_count + 1))
                else:
                    print(self.total_count + 1)
