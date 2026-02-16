import uuid
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Message:

    count: int | None
    id: int = field(default_factory=uuid.uuid4)

    def get_count(self):
        return self.count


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

    def _report(self, node_id, count) -> None:
        if self.parent_id:
            self.sendMessage(node_id, Message(count))
        else:
            print(count)

    def receiveMessage(self, from_node_id: str, message: Message) -> None:
        if message in self.cache:
            return
        self.cache.add(message)
        if from_node_id is None or from_node_id == self.parent_id:
            if self.children_ids:
                for cid in self.children_ids:
                    self.sendMessage(cid, message)
            else:
                self._report(from_node_id, 1)
        elif from_node_id in self.children_ids:
            if from_node_id not in self.children_ids_received_from:
                self.children_ids_received_from.add(from_node_id)
                self.total_count += message.get_count()
            if self.children_ids_received_from == self.children_ids:
                self._report(self.parent_id, self.total_count + 1)
