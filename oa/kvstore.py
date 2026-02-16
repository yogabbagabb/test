import logging
from os import SEEK_END, SEEK_SET
from pathlib import Path
from struct import pack, unpack

logging.basicConfig(level=logging.DEBUG, format="%(funcName)s %(message)s")


class KVStore:

    def __init__(self, file_path):
        self.file = Path(file_path)
        if not self.file.exists():
            raise ValueError("File does not exist")

    def set(self, key: str, value: str) -> None:
        self.opened_file.seek(0, SEEK_END)
        encoded_key, encoded_value = key.encode("utf-8"), value.encode("utf-8")
        key_size = pack("<I", len(encoded_key))
        value_size = pack("<I", len(encoded_value))
        self.opened_file.write(key_size)
        self.opened_file.write(value_size)
        self.opened_file.write(encoded_key)
        self.opened_file.write(encoded_value)
        self.opened_file.flush()

    def get(self, key: str) -> str:
        self.opened_file.seek(0, SEEK_SET)
        mappings = {}
        while True:
            header = self.opened_file.read(8)
            if len(header) < 8:
                break
            key_size, value_size = unpack("<I", header[0:4])[0], unpack("<I", header[4:])[0]
            print('before error')
            read_key, read_value = self.opened_file.read(key_size).decode(
                "utf-8"
            ), self.opened_file.read(value_size).decode("utf-8")
            mappings[read_key] = read_value
        return mappings.get(key)

    def __enter__(self):
        self.opened_file = self.file.open("wb+")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        print(exc_type, exc_val, exc_tb)
        self.opened_file.close()
