

class Malloc:
    def __init__(self, n):
        self.allocated_blocks = {}
        self.free_blocks = [[0, n]]

    def allocate(self, size: int) -> int:
        print("allocate", self.allocated_blocks, self.free_blocks)
        for idx, (block_address, block_size) in enumerate(self.free_blocks):
            if block_size >= size:
                start_address = block_address
                self.allocated_blocks[start_address] = size

                if size == block_size:
                    self.free_blocks.pop(idx)
                else:
                    self.free_blocks[idx] = [start_address + size, block_size - size]

                return start_address

        raise ValueError("No free space")

    def free(self, address: int, size: int) -> None:
        print("free", self.allocated_blocks, self.free_blocks)
        assert address in self.allocated_blocks and self.allocated_blocks[address] == size, (
            "Block not initialised as per your description"
        )

        del self.allocated_blocks[address]

        self.free_blocks.append([address, size])
        self.free_blocks.sort()

        self._coalesce()

    def _coalesce(self) -> None:
        print("_coalesce start", self.allocated_blocks, self.free_blocks)
        current_address = None
        current_size = None
        new_free_blocks = []

        for _, (start_address, size) in enumerate(self.free_blocks):
            if current_address is None:
                current_address = start_address
                current_size = size
            else:
                print("else")
                if current_address + current_size == start_address:
                    current_size += size
                else:
                    print("new_free_blocks before", new_free_blocks)
                    new_free_blocks.append([current_address, current_size])
                    print("new_free_blocks after", new_free_blocks)
                    current_address = start_address
                    current_size = size

        new_free_blocks.append([current_address, current_size])
        print("new_free_blocks end", new_free_blocks)
        self.free_blocks = new_free_blocks
        print("_coalesce end", self.allocated_blocks, self.free_blocks)
