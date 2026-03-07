import os
import struct
from os import SEEK_END, SEEK_SET


class KVStore:
    def __init__(self, f: str):
        self.file_path = f

    def __enter__(self):
        if not os.path.exists(self.file_path):
            open(self.file_path, "wb").close()
        self.opened_file = open(self.file_path, "r+b")
        return self

    def __exit__(self, *args):
        self.opened_file.flush()
        self.opened_file.close()

    def set(self, key, value):
        self.opened_file.seek(0, SEEK_END)
        encoded_key, encoded_value = key.encode("utf-8"), value.encode("utf-8")
        key_len, value_len = len(encoded_key), len(encoded_value)
        packed_value = struct.pack(">II", key_len, value_len)
        self.opened_file.write(packed_value + encoded_key + encoded_value)

    def get(self, key):
        self.opened_file.seek(0, SEEK_SET)
        latest_value = None
        while True:
            lengths = self.opened_file.read(8)
            if not lengths:
                break

            actual_key_len, actual_value_len = struct.unpack(">II", lengths)

            if self.opened_file.read(actual_key_len).decode("utf-8") == key:
                latest_value = self.opened_file.read(actual_value_len).decode("utf-8")
            else:
                self.opened_file.seek(actual_value_len, os.SEEK_CUR)

        return latest_value



if __name__ == "__main__":
    with KVStore("test.txt") as kvstore:
        kvstore.set("a","b")
        print(kvstore.get("a"))
        kvstore.set("a","c")
        print(kvstore.get("a"))
        kvstore.set("a","d")
        print(kvstore.get("a"))
        kvstore.set("zebra","lion")
        print(kvstore.get("lion"))
        print(kvstore.get("zebra"))