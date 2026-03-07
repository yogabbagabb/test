import os


class KVStore:
    def __init__(self, f: str):
        self.file_path = f

    def __enter__(self):
        if not os.path.exists(self.file_path):
            self.file = open(self.file_path, 'w+')
        else:
            self.file = open(self.file_path, "r+")

        return self

    def __exit__(self, *args):
        self.file.flush()
        self.file.close()

    def set(self, key: str, value: str):
        self.file.seek(0, os.SEEK_END)
        key_len, value_len = len(key), len(value)
        self.file.write(f"{key_len}\n{key}{value_len}\n{value}")

    def get(self, key: str) -> str | None:
        self.file.seek(0, os.SEEK_SET)
        latest_value = None

        while True:
            key_len = self.file.readline()

            if not key_len or key_len == "":
                break

            key_len = int(key_len)
            
            if key == self.file.read(key_len):
                value_len = int(self.file.readline())
                latest_value = self.file.read(value_len)
            else:
                value_len = int(self.file.readline())
                self.file.read(value_len)

        return latest_value
                
