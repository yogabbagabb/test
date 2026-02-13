import logging
from io import SEEK_END, SEEK_SET
from pathlib import Path
from struct import pack, unpack

logging.basicConfig(
    level=logging.DEBUG,
    format="[%(asctime)s] (%(funcName)s): %(message)s",
    datefmt="%H:%M:%S",
    force=True,
)


class KVStore:
    def __init__(self, file_path_param):
        file_path = Path(file_path_param)
        if not file_path.exists():
            raise ValueError(f"File {file_path_param} does not exist")
        self.file = file_path.open('ab+')

    def add(self, key: str, value: str) -> None:
        encoded_key = key.encode("utf-8")
        encoded_value = value.encode("utf-8")
        key_size, value_size = len(encoded_key), len(encoded_value)
        self.file.seek(0, SEEK_END)
        self.file.write(pack("<I", key_size))
        self.file.write(pack("<I", value_size))
        self.file.write(encoded_key)
        self.file.write(encoded_value)

    def flush(
        self,
    ) -> None:
        self.file.flush()

    def close(
        self,
    ) -> None:
        if self.file:
            self.flush()
            self.file.close()
            self.file = None

    def get(self, key: str) -> str | None:
        self.file.seek(0, SEEK_SET)
        mapping = {}
        while True:
            header = self.file.read(8)
            if len(header) < 8:
                break
            key_length, value_length = unpack("<I", header[:4])[0], unpack("<I", header[4:])[0]
            the_key, the_value = self.file.read(key_length).decode("utf-8"), self.file.read(
                value_length
            ).decode("utf-8")
            logging.debug(f"Key value pair: {the_key}, {the_value}")
            mapping[the_key] = the_value

        self.file.seek(0, SEEK_SET)
        return mapping.get(key)
