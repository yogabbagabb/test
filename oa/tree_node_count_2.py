class Node:
    def __init__(self, id, parent: "Node", children: list["Node"]):
        self.id = id
        self.count = 0
        self.parent = parent
        self.children = children
        self.children_ids = {c.id for c in self.children}
        self.children_ids_seen = set()
        self.parent_seen = False

    def receive_message(self, from_node_id, message):
        # print(from_node_id, message)

        # Leaf Case (No children)
        if not self.children:
            if not from_node_id:
                print(1)
            else:
                self.send_message(from_node_id, 1)

        # Intermediate Nodes (Downwards Propagation)
        elif message == "count":
            if not self.parent_seen:
                self.parent_seen = True
                self.children_ids_seen.clear()
                for c in self.children:
                    self.send_message(c.id, message)

        # Intermediate Nodes (Upwards Propagation)
        elif from_node_id in self.children_ids:
            if from_node_id not in self.children_ids_seen:
                self.children_ids_seen.add(from_node_id)
                self.count += message

                if len(self.children_ids_seen) == len(self.children_ids):
                    if not self.parent:
                        print(self.count + 1)
                    else:
                        self.send_message(self.parent.id, self.count + 1)

    def send_message(self, to_node_id, message):
        pass
